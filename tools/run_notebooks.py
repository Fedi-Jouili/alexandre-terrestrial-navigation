"""Exécute les notebooks dans des noyaux neufs et vérifie qu'ils ne modifient pas les données en douce.

    python tools/run_notebooks.py                 # notebooks 02 à 14
    python tools/run_notebooks.py 04 13           # seulement ceux dont le nom commence par 04 ou 13

Chaque notebook est exécuté de haut en bas dans un noyau Python neuf (nbclient), sur place, depuis notebooks/.
Avant et après, l'outil calcule l'empreinte SHA-256 de chaque fichier de Data/, results/ et visualisations/ :
le rapport liste tout fichier créé, modifié ou supprimé, pour que rien ne change sans être vu. Data/raw/ doit
rester identique. L'ancienne version de chaque fichier modifié ou supprimé est archivée dans
results/archive_runs/<date>/ (aucun résultat n'est perdu). Un PDF dont seule la date de création change est
signalé comme tel. Rapport : results/v2/validation/notebooks_execution.json.

Le notebook 01 n'est pas réexécuté par défaut : il télécharge des sources externes et réécrit l'inventaire et le
journal de téléchargement. Ses sorties enregistrées sont seulement contrôlées (aucune cellule en erreur).
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"
WATCHED = ("Data", "results", "visualisations")
REPORT = ROOT / "results" / "v2" / "validation" / "notebooks_execution.json"
ARCHIVE = ROOT / "results" / "archive_runs"
_PDF_DATE = re.compile(rb"/CreationDate \(D:[^)]*\)")
SKIP_BY_DEFAULT = {"01": "téléchargements externes et réécriture de l'inventaire : non réexécuté, sorties contrôlées"}


def snapshot() -> dict[str, str]:
    out = {}
    for top in WATCHED:
        for p in (ROOT / top).rglob("*"):
            if (p.is_file() and "__pycache__" not in p.parts and ARCHIVE not in p.parents
                    and not p.name.startswith("notebooks_execution")):
                out[p.relative_to(ROOT).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def stored_errors(path: Path) -> int:
    nb = nbformat.read(path, as_version=4)
    return sum(1 for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.output_type == "error")


def execute(path: Path, timeout: int) -> dict:
    nb = nbformat.read(path, as_version=4)
    t0 = time.perf_counter()
    status, message = "ok", ""
    try:
        NotebookClient(nb, timeout=timeout, kernel_name="python3", resources={"metadata": {"path": str(NB)}}).execute()
    except CellExecutionError as e:
        status, message = "erreur", str(e).strip().splitlines()[-1][:400]
    finally:
        nbformat.write(nb, path)          # même en cas d'erreur : la cellule fautive reste visible
    errors = sum(1 for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.output_type == "error")
    return dict(notebook=path.name, statut=status if errors == 0 else "erreur", secondes=round(time.perf_counter() - t0, 1),
                cellules_code=sum(1 for c in nb.cells if c.cell_type == "code"), cellules_en_erreur=errors,
                message=message)


def backup() -> Path:
    """Copie temporaire des fichiers générés (tout sauf Data/raw, qui ne doit jamais changer)."""
    tmp = Path(tempfile.mkdtemp(prefix="ro_nb_backup_"))
    for top in WATCHED:
        for p in (ROOT / top).rglob("*"):
            rel = p.relative_to(ROOT)
            if p.is_file() and rel.parts[:2] != ("Data", "raw") and ARCHIVE not in p.parents:
                (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, tmp / rel)
    return tmp


def pdf_date_only(tmp: Path, rel: str) -> bool:
    if not rel.endswith(".pdf") or not (tmp / rel).exists():
        return False
    return _PDF_DATE.sub(b"", (tmp / rel).read_bytes()) == _PDF_DATE.sub(b"", (ROOT / rel).read_bytes())


def main(argv: list[str]) -> int:
    wanted = argv or None
    books = sorted(NB.glob("[0-9][0-9]_*.ipynb"))
    before = snapshot()
    tmp = backup()
    stamp = time.strftime("%Y%m%dT%H%M%S")
    results = []
    for path in books:
        num = path.name[:2]
        if wanted and not any(path.name.startswith(w) for w in wanted):
            continue
        if not wanted and num in SKIP_BY_DEFAULT:
            results.append(dict(notebook=path.name, statut="non réexécuté", raison=SKIP_BY_DEFAULT[num],
                                cellules_en_erreur_enregistrees=stored_errors(path)))
            print(f"{path.name:50s} non réexécuté ({SKIP_BY_DEFAULT[num]})")
            continue
        r = execute(path, timeout=1800)
        results.append(r)
        print(f"{path.name:50s} {r['statut']:6s} {r['secondes']:7.1f} s  erreurs={r['cellules_en_erreur']} {r['message']}")
    after = snapshot()
    changed = sorted(k for k in before.keys() & after.keys() if before[k] != after[k])
    created = sorted(after.keys() - before.keys())
    deleted = sorted(before.keys() - after.keys())
    raw_touched = [k for k in changed + created + deleted if k.startswith("Data/raw/")]
    date_only = [k for k in changed if pdf_date_only(tmp, k)]
    archived = []
    for rel in changed + deleted:                    # ancienne version conservée, identifiée
        if (tmp / rel).exists() and rel not in date_only:
            dst = ARCHIVE / stamp / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(tmp / rel, dst)
            archived.append(rel)
    if archived:
        (ARCHIVE / stamp / "LISEZMOI.md").write_text(
            f"# Versions antérieures archivées le {stamp}\n\nFichiers modifiés ou supprimés par la réexécution des "
            "notebooks (tools/run_notebooks.py), dans leur version d'avant l'exécution :\n\n"
            + "".join(f"- `{r}`\n" for r in archived), encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    report = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), python=sys.version.split()[0], notebooks=results,
                  fichiers_modifies=[k for k in changed if k not in date_only],
                  pdf_date_de_creation_seulement=date_only, fichiers_crees=created, fichiers_supprimes=deleted,
                  anciennes_versions_archivees=(f"results/archive_runs/{stamp}/" if archived else None),
                  data_raw_modifie=bool(raw_touched), fichiers_surveilles=len(before))
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=1, ensure_ascii=False)
    REPORT.write_text(text, encoding="utf-8")                                   # dernière exécution
    REPORT.with_name(f"notebooks_execution_{stamp}.json").write_text(text, encoding="utf-8")  # historique
    print(f"\nFichiers surveillés : {len(before)} ; modifiés : {len(changed) - len(date_only)} (+ {len(date_only)} PDF "
          f"dont seule la date change) ; créés : {len(created)} ; supprimés : {len(deleted)} ; "
          f"Data/raw modifié : {'OUI' if raw_touched else 'non'}")
    for k in [c for c in changed if c not in date_only] + created + deleted:
        print("   ", k)
    if archived:
        print(f"Anciennes versions archivées : results/archive_runs/{stamp}/ ({len(archived)} fichiers)")
    print("Rapport :", REPORT.relative_to(ROOT).as_posix())
    return 0 if all(r["statut"] in ("ok", "non réexécuté") for r in results) and not raw_touched else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
