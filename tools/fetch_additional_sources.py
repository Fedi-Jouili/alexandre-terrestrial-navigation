"""Télécharge les sources antiques complémentaires (approfondissement de la matrice de testabilité).

    python tools/fetch_additional_sources.py

| Source | Édition en ligne | Contenu utile |
|---|---|---|
| Quinte-Curce, Histoires d'Alexandre, livres III–X | texte latin, LacusCurtius (B. Thayer) | récit le plus détaillé de la tradition « vulgate » : marches, sièges, pertes, trésors |
| Strabon, Géographie 11.8 et 15.1–15.3 | trad. H. L. Jones (Loeb), LacusCurtius | distances d'Ératosthène le long de l'itinéraire (stades), trésors de Suse, Persépolis, Ecbatane |
| Pline l'Ancien, Histoire naturelle 6.21 | trad. J. Bostock et H. T. Riley (1855), Perseus | distances mesurées par les bématistes d'Alexandre (Diognète, Baeton), en milles |
| Justin, Abrégé de Trogue Pompée, livres XI–XX | trad. J. S. Watson (1853), tertullian.org | tradition « vulgate » abrégée : pertes, trésors |
| Hérodote, Histoires 5.52–54 | trad. A. D. Godley (Loeb, 1920), Perseus | Route royale de Sardes à Suse (relais, parasanges, conversion en stades) : géographie historique antérieure à 334 |
| Xénophon, Anabase I, 2 et 4 | trad. C. L. Brownson (Loeb, 1922), Perseus | étapes et parasanges de l'armée de Cyrus (401) entre la Cilicie, Issos et Myriandros |

Règles : un fichier déjà présent n'est jamais retéléchargé ni modifié ; chaque téléchargement est consigné dans
Data/metadata/download_log.csv avec son empreinte SHA-256 ; en cas d'échec, rien n'est écrit dans Data/raw.
"""
from __future__ import annotations

import csv
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data" / "raw" / "historical_texts"
LOG = ROOT / "Data" / "metadata" / "download_log.csv"
T = "https://penelope.uchicago.edu/Thayer/"
SOURCES = (
    [("curtius_latin", T + f"L/Roman/Texts/Curtius/{b}*.html", f"curtius_latin_book{b:02d}_thayer.html")
     for b in range(3, 11)]
    + [("strabo_thayer", T + f"E/Roman/Texts/Strabo/{p}*.html", f"strabo_{p}_jones_thayer.html")
       for p in ("11H", "15A1", "15A2", "15A3", "15B", "15C")]       # 15.1 (Inde) est découpé en trois pages
    + [("pliny_perseus", "https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.02.0137%3Abook%3D6%3Achapter%3D21",
        "pliny_nh_6_21_bostock_riley_perseus.html"),
       ("pliny_perseus", "https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.02.0137%3Abook%3D6%3Achapter%3D17",
        "pliny_nh_6_17_bostock_riley_perseus.html"),
       ("justin_tertullian", "https://www.tertullian.org/fathers/justinus_04_books11to20.htm",
        "justin_books11to20_watson_tertullian.htm")]
    + [("herodotus_perseus", f"https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.01.0126%3Abook%3D5%3Achapter%3D{c}",
        f"herodotus_5_{c}_godley_perseus.html") for c in (52, 53, 54)]
    + [("xenophon_perseus", f"https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.01.0202%3Abook%3D1%3Achapter%3D{c}",
        f"xenophon_anabasis_1_{c}_brownson_perseus.html") for c in (2, 4)]
)
MIN_BYTES = 5000            # une page plus petite est une erreur ou une redirection, pas un texte


def log_row(**row) -> None:
    with LOG.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=["timestamp", "source_id", "url", "local_path", "status", "http_status",
                                      "size_bytes", "sha256", "content_type", "message"]).writerow(row)


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    fails = 0
    for sid, url, name in SOURCES:
        dest = RAW / name
        rel = str(dest.relative_to(ROOT)).replace("/", "\\")
        stamp = time.strftime("%Y-%m-%dT%H:%M:%S")
        if dest.exists():
            data = dest.read_bytes()
            log_row(timestamp=stamp, source_id=sid, url=url, local_path=rel, status="Déjà disponible localement",
                    http_status="", size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type="",
                    message="fichier valide réutilisé")
            print(f"déjà présent : {name}")
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ro-sources/1.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data, status, ctype = r.read(), r.status, r.headers.get("Content-Type", "")
            if len(data) < MIN_BYTES:
                raise ValueError(f"réponse trop courte ({len(data)} octets)")
        except Exception as e:  # noqa: BLE001 - échec consigné, rien n'est écrit
            fails += 1
            log_row(timestamp=stamp, source_id=sid, url=url, local_path=rel, status="Échec", http_status="",
                    size_bytes=0, sha256="", content_type="", message=f"{type(e).__name__}: {str(e)[:150]}")
            print(f"ÉCHEC : {name} — {e}")
            continue
        dest.write_bytes(data)
        log_row(timestamp=stamp, source_id=sid, url=url, local_path=rel, status="Téléchargé et validé",
                http_status=status, size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), content_type=ctype,
                message="ok")
        print(f"téléchargé : {name} ({len(data):,} octets)")
        time.sleep(1.0)     # politesse envers les serveurs
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
