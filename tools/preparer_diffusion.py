"""Crée une sélection locale du code, sans historique Git, données ni résultats individuels."""
import hashlib
import json
import os
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "archive/diffusion/RO_sources.zip"
FICHIERS = (
    "README.md", ".env.example", ".gitignore", ".dockerignore", "requirements.txt", "pytest.ini",
    "compose.yaml", "dashboard/.dockerignore", "dashboard/VERSION", "dashboard/README.md", "references/references.bib",
    "suivi/requirements_evolution.md", "suivi/BILAN_FINAL.md",
    "poster/poster_template.tex", "Data/metadata/licenses.md",
)
MOTIFS = ("src/**/*.py", "tools/*.py", "tests/**/*.py", "dashboard/**/*.py", "dashboard/Dockerfile*",
          "dashboard/requirements*.txt", "dashboard/**/*.css", ".streamlit/config.toml",
          "experiments/**/*.py", "experiments/PROTOCOL*.md", "experiments/PROTOCOL*.txt",
          "neo4j/schema/*.cypher", "neo4j/queries/**/*.cypher", "documentation/*.md")
SUSPECT = re.compile(rb"-----BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY-----|"
                     rb"gh[pousr]_[0-9a-zA-Z]{32,}|github_pat_[a-zA-Z0-9_]{40,}|"
                     rb"AKIA[0-9A-Z]{16}|sk-[a-zA-Z0-9_-]{42,}|"
                     rb"(?:bolt|neo4j|https?)://[^/\s:@]+:[^/\s@]{6,}@")
NOTICE = """# Sélection locale du code RO

Cette sélection exclut l'historique Git, les résultats détaillés et les données.
La démonstration complète demande la copie de recherche décrite dans le guide
de reproductibilité. Les notebooks sont fournis par leurs générateurs.
Le projet ne concède aucun droit sur les données tierces. Consulter les
conditions des fournisseurs avant de reconstituer les entrées.
Le manifeste donne les empreintes des seuls fichiers inclus.
"""


def elements():
    paths = {ROOT/p for p in FICHIERS}
    for motif in MOTIFS:
        paths.update(ROOT.glob(motif))
    for p in sorted(paths):
        rel = p.relative_to(ROOT).as_posix()
        if not p.is_file() or not p.resolve().is_relative_to(ROOT) or p.is_symlink():
            raise ValueError(rel)
        if any(a.startswith((".venv",".git","__pycache__")) or a in ("archive","backups","data","raw","screenshots")
               for a in p.relative_to(ROOT).parts[:-1]):
            continue
        yield rel, p.read_bytes()
    yield "LIRE_AVANT_DIFFUSION.md", NOTICE.encode()


def main():
    secret = os.getenv("NEO4J_PASSWORD","")
    if (ROOT/".env").exists():
        for line in (ROOT/".env").read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("NEO4J_PASSWORD="):
                secret = line.split("=",1)[1].strip().strip("'\"")
    contenu = dict(elements())
    signalements = []
    for rel,data in contenu.items():
        if (len(data)>5_000_000 or SUSPECT.search(data) or (secret and secret.encode() in data)
                or re.search(rb"[a-zA-Z]:[\\/]Users[\\/][^\\/\s]+[\\/]",data,re.I)):
            signalements.append(rel)
    if signalements:
        raise SystemExit("Contrôle manuel requis pour " + ", ".join(signalements))
    hashes = {rel:hashlib.sha256(data).hexdigest() for rel,data in contenu.items()}
    contenu["MANIFESTE.json"] = json.dumps(hashes,indent=2,ensure_ascii=False,sort_keys=True).encode()
    OUT.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(OUT,"w") as archive:
        for rel,data in sorted(contenu.items()):
            archive.writestr(zipfile.ZipInfo("RO/"+rel),data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() or len(archive.namelist()) != len(contenu):
            raise ValueError("archive incomplète")
        for rel,digest in hashes.items():
            if hashlib.sha256(archive.read("RO/"+rel)).hexdigest()!=digest:
                raise ValueError(rel)
    print(OUT.relative_to(ROOT),len(hashes),"fichiers contrôlés",OUT.stat().st_size,"octets")


if __name__=="__main__":
    main()
