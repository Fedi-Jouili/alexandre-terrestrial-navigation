"""Sauvegarde locale des sources de travail et comparaison au périmètre audité."""
from pathlib import Path
import csv
import hashlib
import json
import sys
from zipfile import ZipFile, ZIP_DEFLATED

A = Path(__file__).resolve().parent
R = A.parent
E = R / "AUDIT_INDEPENDANT" / "evidence"


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def etat():
    with (E / "empreintes.csv").open(encoding="utf-8-sig") as stream:
        avant = {x["chemin"]: x["sha256"] for x in csv.DictReader(stream)}
    fichiers = {k: sha(R / k) for k in avant}
    for p in (R / 'AUDIT_INDEPENDANT').rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            fichiers[p.relative_to(R).as_posix()] = sha(p)
    return fichiers, [k for k in avant if fichiers[k] != avant[k]]


def main():
    actuel, ecarts = etat()
    path = A / "initial.json"
    if sys.argv[1:] == ['initial']:
        if path.exists():
            raise FileExistsError("État initial déjà enregistré")
        with ZipFile(A / "sources_avant.zip", "x", ZIP_DEFLATED) as z:
            for k in actuel:
                if (k.startswith(("src/", "tests/", "dashboard/", "tools/", "experiments/", "documentation/"))
                        and k.endswith((".py", ".md", ".txt", ".yaml", ".json", ".toml"))
                        or k in (".gitignore", ".dockerignore", "requirements.txt", "compose.yaml", "README.md", "suivi/Audit/10_DM2_Experimental_Protocol.md")):
                    z.write(R / k, k)
        with ZipFile(A / "sources_avant.zip") as z:
            assert all(hashlib.sha256(z.read(k)).hexdigest() == actuel[k] for k in z.namelist())
        path.write_text(json.dumps(dict(sha256=actuel, differences_audit=ecarts,
                        sources_zip=sha(A / "sources_avant.zip")), indent=1, ensure_ascii=False), encoding="utf8")
        print(len(actuel), "empreintes, écart initial", ecarts[:20])
    elif sys.argv[1:] == ['final']:
        old = json.loads(path.read_text(encoding="utf8"))
        assert old['sources_zip'] == sha(A / 'sources_avant.zip')
        changements = {k: [v, actuel.get(k)] for k, v in old['sha256'].items() if actuel.get(k) != v}
        interdits = [k for k in changements if k.startswith(('results/', 'AUDIT_INDEPENDANT/', 'Data/', 'experiments/', 'suivi/'))]
        (A / "comparaison.json").write_text(json.dumps(dict(modifications=changements, ecarts_proteges=interdits), indent=1, ensure_ascii=False), encoding='utf8')
        print(len(changements), "modifications, écarts protégés", interdits)
        assert not interdits
    else:
        raise SystemExit('Préciser initial ou final')


if __name__ == "__main__":
    main()
