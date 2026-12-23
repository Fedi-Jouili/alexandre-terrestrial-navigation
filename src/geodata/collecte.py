"""Téléchargement reproductible, idempotent et reprenable des sources brutes (Data/raw/).

Règles :
- un fichier brut présent et valide n'est jamais retéléchargé ni modifié ;
- le téléchargement s'écrit dans « <fichier>.part » ; après une interruption il reprend où il s'était arrêté
  (en-tête HTTP Range) si le serveur l'accepte, sinon il recommence ;
- erreurs réseau et réponses 429/5xx : nouvelles tentatives avec attente croissante ; 403/404 : pas de nouvelle
  tentative, l'échec est journalisé ;
- le format réel est vérifié (archive ZIP testée, en-tête TIFF, JSON/XML bien formés, PDF complet, GeoPackage
  lisible, marqueur de contenu attendu) ; une réponse invalide n'est jamais renommée en fichier brut ;
- l'empreinte SHA-256 est calculée et journalisée dans Data/metadata/download_log.csv ;
- doublon : si le même contenu (même SHA-256) est déjà journalisé sous un autre chemin existant, le fichier n'est
  pas conservé en double et le doublon est journalisé ;
- un fichier présent mais invalide est déplacé en quarantaine (Data/interim/quarantaine/), jamais réparé.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import sqlite3
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "Data" / "raw"
LOG = ROOT / "Data" / "metadata" / "download_log.csv"
QUARANTAINE = ROOT / "Data" / "interim" / "quarantaine"
COLONNES = ["timestamp", "source_id", "url", "local_path", "status", "http_status", "size_bytes", "sha256",
            "content_type", "message"]
UA = "Mozilla/5.0 (projet universitaire de recherche operationnelle; collecte de donnees ouvertes)"
OK = "Téléchargé et validé"
DEJA = "Déjà disponible localement"


@dataclass(frozen=True)
class Fichier:
    source_id: str
    url: str
    chemin: str                       # relatif à Data/raw/
    type: str                         # zip, tif, json, csv, pdf, xml, html, gpkg, docx, txt
    marqueur: str | None = None       # texte qui doit figurer dans le contenu (validation)
    membres: tuple[str, ...] = ()     # pour une archive : suffixes de membres attendus

    @property
    def local(self) -> Path:
        return RAW / self.chemin


def sha256(path: Path, bloc: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(bloc):
            h.update(b)
    return h.hexdigest()


def journaliser(f: Fichier, statut: str, http: str = "", taille: int | str = "", empreinte: str = "",
                ctype: str = "", msg: str = "ok", log: Path = LOG) -> None:
    neuf = not log.exists()
    with log.open("a", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=COLONNES)
        if neuf:
            w.writeheader()
        w.writerow(dict(timestamp=time.strftime("%Y-%m-%dT%H:%M:%S"), source_id=f.source_id, url=f.url,
                        local_path=str(f.local.relative_to(ROOT)).replace("/", "\\"), status=statut,
                        http_status=http, size_bytes=taille, sha256=empreinte, content_type=ctype, message=msg))


def _lire_log(log: Path = LOG) -> list[dict]:
    if not log.exists():
        return []
    with log.open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def valider(path: Path, f: Fichier) -> tuple[bool, str]:
    """Vérifie le format réel du fichier. Retourne (valide, message)."""
    if not path.exists():
        return False, "fichier absent"
    n = path.stat().st_size
    if n == 0:
        return False, "fichier vide"
    with open(path, "rb") as h:
        tete = h.read(4096)
    if f.type not in ("html", "xml") and tete.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html")):
        return False, "page HTML reçue à la place des données"
    try:
        if f.type in ("zip", "docx"):
            if not zipfile.is_zipfile(path):
                return False, "archive ZIP invalide"
            with zipfile.ZipFile(path) as z:
                mauvais = z.testzip()
                if mauvais:
                    return False, f"membre corrompu : {mauvais}"
                noms = z.namelist()
            attendus = f.membres or (("word/document.xml",) if f.type == "docx" else ())
            manquants = [m for m in attendus if not any(x.endswith(m) for x in noms)]
            if manquants:
                return False, f"membres attendus absents : {manquants}"
            return True, f"ZIP valide, {len(noms)} membres"
        if f.type == "tif":
            if tete[:4] not in (b"II*\x00", b"MM\x00*", b"II+\x00", b"MM\x00+"):
                return False, "en-tête TIFF absent"
            from PIL import Image
            Image.MAX_IMAGE_PIXELS = None
            with Image.open(path) as im:
                l, ha = im.size
            return True, f"TIFF {l}×{ha}"
        if f.type == "gpkg":
            if not tete.startswith(b"SQLite format 3\x00"):
                return False, "en-tête SQLite absent"
            con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
            try:
                couches = [r[0] for r in con.execute("SELECT table_name FROM gpkg_contents")]
            finally:
                con.close()
            return (bool(couches), f"GeoPackage, couches : {couches}")
        if f.type == "pdf":
            with open(path, "rb") as h:
                h.seek(max(0, n - 2048))
                fin = h.read()
            if not tete.startswith(b"%PDF") or b"%%EOF" not in fin:
                return False, "PDF incomplet ou invalide"
            return True, "PDF complet"
        texte = path.read_bytes().decode("utf-8", errors="strict" if f.type == "json" else "replace")
        if f.type == "json":
            json.loads(texte)
        elif f.type == "xml":
            import xml.etree.ElementTree as ET
            ET.fromstring(path.read_bytes())
        elif f.type == "csv":
            ligne = texte.splitlines()[0] if texte else ""
            if "," not in ligne and ";" not in ligne and "\t" not in ligne:
                return False, "en-tête CSV absent"
        if f.marqueur and f.marqueur not in texte:
            return False, f"marqueur attendu absent : {f.marqueur!r}"
        return True, f"{f.type} valide"
    except Exception as e:  # noqa: BLE001 — tout échec de lecture invalide le fichier
        return False, f"{type(e).__name__}: {str(e)[:120]}"


def _quarantaine(path: Path) -> Path:
    QUARANTAINE.mkdir(parents=True, exist_ok=True)
    cible = QUARANTAINE / f"{time.strftime('%Y%m%dT%H%M%S')}_{path.name}"
    shutil.move(str(path), cible)
    return cible


def telecharger(f: Fichier, *, tentatives: int = 4, attente: float = 2.0, timeout: float = 120,
                session: requests.Session | None = None, log: Path = LOG, bloc: int = 1 << 16) -> str:
    """Télécharge un fichier selon les règles du module. Retourne le statut journalisé (ou DEJA)."""
    dest, part = f.local, f.local.with_name(f.local.name + ".part")
    entrees = _lire_log(log)
    if dest.exists():
        ok, msg = valider(dest, f)
        if ok:
            h = sha256(dest)
            if not any(e["sha256"] == h and e["local_path"].replace("\\", "/") == str(dest.relative_to(ROOT)).replace(
                    "\\", "/") for e in entrees):
                journaliser(f, DEJA, taille=dest.stat().st_size, empreinte=h, msg=msg, log=log)
            return DEJA
        q = _quarantaine(dest)
        journaliser(f, "Invalide (quarantaine)", msg=f"{msg} ; déplacé vers {q.relative_to(ROOT)}", log=log)
    dest.parent.mkdir(parents=True, exist_ok=True)
    s = session or requests.Session()
    http, ctype, dernier = "", "", ""
    for essai in range(1, tentatives + 1):
        deja = part.stat().st_size if part.exists() else 0
        entetes = {"User-Agent": UA}
        if deja:
            entetes["Range"] = f"bytes={deja}-"
        try:
            with s.get(f.url, headers=entetes, stream=True, timeout=timeout, allow_redirects=True) as r:
                http, ctype = str(r.status_code), r.headers.get("Content-Type", "")
                if r.status_code in (401, 403, 404, 410):
                    statut = "Lien indisponible" if r.status_code in (404, 410) else "Authentification nécessaire"
                    journaliser(f, statut, http=http, ctype=ctype, msg=f"HTTP {r.status_code}", log=log)
                    return statut
                if r.status_code == 416 and deja:          # .part déjà complet
                    break
                if r.status_code == 429 or r.status_code >= 500:
                    raise requests.HTTPError(f"HTTP {r.status_code}")
                r.raise_for_status()
                mode = "ab" if (deja and r.status_code == 206) else "wb"
                total = r.headers.get("Content-Length")
                attendu = (int(total) + (deja if mode == "ab" else 0)) if total else None
                with open(part, mode) as h:
                    for morceau in r.iter_content(bloc):
                        h.write(morceau)
                if attendu is not None and part.stat().st_size != attendu:
                    raise OSError(f"taille reçue {part.stat().st_size} ≠ attendue {attendu}")
            break
        except (requests.RequestException, OSError) as e:
            dernier = f"{type(e).__name__}: {str(e)[:150]}"
            if essai == tentatives:
                journaliser(f, "Échec", http=http, ctype=ctype, msg=f"{dernier} (après {essai} tentatives ; "
                            f"{part.stat().st_size if part.exists() else 0} octets conservés dans .part)", log=log)
                return "Échec"
            time.sleep(attente * 2 ** (essai - 1))
    ok, msg = valider(part, f)
    if not ok:
        q = _quarantaine(part)
        journaliser(f, "Invalide (quarantaine)", http=http, ctype=ctype, msg=f"{msg} ; {q.relative_to(ROOT)}", log=log)
        return "Invalide (quarantaine)"
    h = sha256(part)
    for e in entrees:
        autre = ROOT / e["local_path"].replace("\\", "/")
        if e["sha256"] == h and autre != dest and autre.exists():
            part.unlink()
            journaliser(f, "Doublon détecté", http=http, taille=autre.stat().st_size, empreinte=h, ctype=ctype,
                        msg=f"contenu identique à {e['local_path']} : non conservé en double", log=log)
            return "Doublon détecté"
    os.replace(part, dest)
    journaliser(f, OK, http=http, taille=dest.stat().st_size, empreinte=h, ctype=ctype, msg=msg, log=log)
    return OK


def verifier_integrite(log: Path = LOG) -> list[dict]:
    """Recalcule l'empreinte de chaque fichier journalisé comme valide et la compare au journal (dernière entrée)."""
    dernieres: dict[str, dict] = {}
    for e in _lire_log(log):
        if e["status"] in (OK, DEJA) and e["sha256"]:
            dernieres[e["local_path"].replace("\\", "/")] = e
    res = []
    for chemin, e in sorted(dernieres.items()):
        p = ROOT / chemin
        res.append(dict(local_path=chemin, source_id=e["source_id"], present=p.exists(),
                        sha_ok=p.exists() and sha256(p) == e["sha256"]))
    return res
