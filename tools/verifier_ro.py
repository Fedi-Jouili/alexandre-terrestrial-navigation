"""Contrôles locaux reproductibles, sans téléchargement, sans import et sans relancer les bancs."""
import csv
import gzip
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def controles_bruts():
    with (ROOT/"Data/metadata/download_log.csv").open(encoding="utf-8-sig") as h:
        rows = list(csv.DictReader(h))
    haches = {r["local_path"].replace(chr(92),"/"): r["sha256"] for r in rows if r["sha256"]}
    fichiers = sorted(f for f in (ROOT/"Data/raw").rglob("*") if f.is_file())
    doubles, locaux, erreurs = Counter(), [], []
    for p in fichiers:
        rel = p.relative_to(ROOT).as_posix()
        digest = sha(p.read_bytes())
        doubles[digest] += 1
        if rel not in haches:
            locaux.append(dict(fichier=rel, empreinte_locale=digest, octets=p.stat().st_size))
        elif digest != haches[rel]:
            erreurs.append(rel)
        if p.suffix == ".zip":
            with zipfile.ZipFile(p) as archive:
                if archive.testzip():
                    erreurs.append(rel)
        if p.suffix == ".gz":
            with gzip.open(p) as stream:
                while stream.read(2**20):
                    pass
    presents = {f.relative_to(ROOT).as_posix() for f in fichiers}
    return dict(fichiers=len(fichiers), conformes_journal=len(presents & haches.keys())-len(set(erreurs)),
                octets=sum(f.stat().st_size for f in fichiers), locaux=locaux,
                doublons=sum(n-1 for n in doubles.values()), erreurs=erreurs,
                journal_absents=sorted(set(haches)-presents))


def verifier_protocoles():
    exp = ROOT/"experiments"
    result = {}
    for nom in ("v2", "couplage_ABC"):
        for h, rel in re.findall(r"^([a-f0-9]{64})  (\S+)", (exp/f"PROTOCOL_{nom}_SHA256.txt").read_text(encoding="utf-8"), re.M):
            file = next((d/rel for d in (ROOT,exp,ROOT/"suivi") if (d/rel).exists()), None)
            if file:
                raw = file.read_bytes()
                lf = raw.replace(b"\r\n", b"\n")
                result[rel] = h in {sha(raw),sha(lf),sha(lf.replace(b"\n",b"\r\n"))}
            else:
                result[rel] = None
    texte = (exp/"PROTOCOL_v3_logistique_resistance.md").read_text(encoding="utf-8")
    hashes = re.findall("[a-f0-9]{64}", (exp/"PROTOCOL_v3_SHA256.txt").read_text(encoding="utf-8"))
    for section, part, h in zip(("A","B-G"), (texte[texte.index("## A."):texte.index("## B.")], texte[texte.index("## B."):]), hashes[1:], strict=True):
        result["v3 "+section] = any(sha(t.replace("\n", eol).encode()) == h
            for t in (part,part.rstrip(),part.rstrip()+"\n") for eol in ("\n","\r\n"))
    # Le séparateur Markdown qui précède B peut appartenir à la section suivante.
    a = texte[texte.index("## A."):texte.index("## B.")].rstrip().removesuffix("---").rstrip()
    result["v3 A"] |= any(sha((a+end).replace("\n", eol).encode()) == hashes[1]
                          for end in ("","\n","\n\n") for eol in ("\n","\r\n"))
    from tools.reference_geo import verifier_reference
    result["geo"] = verifier_reference()
    return result


def ecarts_documentes():
    """Les cinq divergences V2 et M04 sont admises uniquement pour les contenus examinés."""
    path = ROOT/"NIVEAU_A"/"filiation_v2.json"
    journal = json.loads(path.read_text(encoding="utf8"))
    etats = {x["fichier"]:x["actuel"] for x in journal["ecarts_initiaux"]}
    a = journal["evolution_A"]
    with zipfile.ZipFile(ROOT/"NIVEAU_A"/"sources_avant.zip") as z:
        code = z.read(a["fichier"]).replace(b"\r\n", b"\n")
    if a["avant"] not in (sha(code), sha(code.replace(b"\n", b"\r\n"))):
        raise ValueError("Ancien solveur V1 absent ou divergent")
    etats[a["fichier"]] = a["apres"]
    connus = set()
    for k, h in etats.items():
        lf = (ROOT/k).read_bytes().replace(b"\r\n", b"\n")
        if h in (sha(lf), sha(lf.replace(b"\n", b"\r\n"))):
            connus.add(k.removeprefix("suivi/"))
    return connus


def verifier_notebooks():
    import nbformat
    out = {}
    for f in sorted((ROOT/"notebooks").glob("*.ipynb")):
        nb = nbformat.read(f, as_version=4)
        nbformat.validate(nb)
        cells = [c for c in nb.cells if c.cell_type == "code" and c.source.strip()]
        out[f.name[:2]] = dict(code=len(cells), non_executees=sum(c.execution_count is None for c in cells),
                               erreurs=sum(o.output_type=="error" for c in cells for o in c.outputs))
    return out


def publication():
    def git(*args):
        return subprocess.check_output(["git","--no-optional-locks", *args], cwd=ROOT)
    fichiers = [ROOT/p.decode() for p in git("ls-files","--cached","--others","--exclude-standard","-z").split(b"\0") if p]
    gros, suspects = [], []
    secret = next(x.partition("=")[2].strip() for x in (ROOT/".env").read_text().splitlines()
                  if x.startswith("NEO4J_PASSWORD=")).encode()
    for f in fichiers:
        if not f.is_file():
            continue
        rel = f.relative_to(ROOT).as_posix()
        if f.stat().st_size > 20*10**6:
            gros.append([rel,f.stat().st_size])
        if secret and secret in f.read_bytes():
            suspects.append(rel)
    return dict(fichiers=len(fichiers), gros=gros, mot_de_passe_actif=suspects,
                sensibles=[p.relative_to(ROOT).as_posix() for p in fichiers if p.name == ".env"
                           or p.name.endswith(".dump") or "worldclim_points" in p.name or p.name.startswith("wc2.1_")])


def main():
    from src.geodata.metrologie import verifier
    rapport = dict(bruts=controles_bruts(), gel=verifier_protocoles(), notebooks=verifier_notebooks(),
                   metrologie={r["id"]:r["verifiee"] for r in verifier()}, diffusion=publication())
    man = json.loads((ROOT / "Data/experimental/networks/manifest.json").read_text(encoding="utf-8"))
    rapport["reseaux_conformes"] = sum(sha((ROOT/x["fichier"]).read_bytes()) == x["sha256"] for x in man)
    # Les différences de code après gel restent visibles. Un état différent
    # de celui reçu au début de la reprise est une nouvelle alerte.
    suivis = ("experiments/run_e2.py", "src/optimization/testability.py", "tests/test_testability.py",
              "suivi/Audit/10_DM2_Experimental_Protocol.md", "experiments/PROTOCOL_v3_logistique_resistance.md",
              "results/final/abc.csv", "results/final/summary.json", "results/v2/e1/analysis/summary.json",
              "results/v2/e2/analysis/summary.json")
    rapport["identiques_au_depot"] = {rel: not subprocess.run(
        ["git", "--no-optional-locks", "diff", "HEAD", "--quiet", "--", rel], cwd=ROOT).returncode
        for rel in suivis if (ROOT/rel).is_file()}
    rapport['absents'] = [rel for rel in suivis if not (ROOT / rel).is_file()]
    exceptions_connues = ecarts_documentes()
    rapport["ecarts_documentes"] = sorted(exceptions_connues)
    rapport["ecarts_gel_inattendus"] = [k for k, v in rapport["gel"].items()
                                      if v is None or (not v and k not in exceptions_connues)]
    # Comparer à la version d'environnement documentée, y compris sur un poste à fins de ligne différentes.
    req = (ROOT/"requirements.txt").read_bytes().replace(b"\r\n",b"\n")
    historique = (ROOT/"suivi/requirements_evolution.md").read_text(encoding="utf-8")
    rapport["dependances_documentees"] = any(sha(x) in historique for x in (req,req.replace(b"\n",b"\r\n")))
    rapport["observations"] = json.loads((ROOT/"results/geo/chiffres_donnees_geo.json").read_text(
        encoding="utf-8"))["observations_verifiees"]
    texte = json.dumps(rapport, ensure_ascii=False, indent=2)
    (ROOT/"NIVEAU_A/controle_ro.json").write_text(texte, encoding="utf-8")
    print(texte)
    b, d = rapport["bruts"], rapport["diffusion"]
    return int(bool(b["erreurs"] or b["journal_absents"] or b["doublons"] or d["sensibles"] or d["mot_de_passe_actif"]
               or d["gros"] or rapport["absents"] or rapport["ecarts_gel_inattendus"]
               or not rapport["dependances_documentees"] or rapport["observations"] != 12
               or rapport["reseaux_conformes"] != 19 or not all(rapport["identiques_au_depot"].values())
               or any(not rapport["gel"][k] for k in ("experiments/PROTOCOL_v2.md","PROTOCOL_couplage_ABC.md","v3 B-G"))
               or not all(rapport["metrologie"].values()) or len(rapport["notebooks"])!=17
               or any(n["erreurs"] or n["non_executees"] for n in rapport["notebooks"].values())))


if __name__ == "__main__":
    raise SystemExit(main())
