"""Deux lots de vérification, sur liste positive. Aucun fichier de données externes."""
from etat import A, R, sha
from zipfile import ZipFile, ZIP_DEFLATED
from importlib.metadata import distribution
import json
import subprocess
import sys
import tempfile
from packaging.requirements import Requirement

public = ["NIVEAU_A/exemple.py"]
prive = public + ["src/logistics/model.py","src/optimization/exact.py","src/optimization/pareto.py",
                 "src/optimization/instance.py","src/optimization/scalar.py","src/optimization/simplex.py",
                 "tests/test_niveau_a.py","src/geonet/bicritere.py","src/geonet/modele.py"]
# Les quatre tests n'utilisent aucun calcul géographique. Les autres tests
# d'intégration restent dans le dépôt de travail.
prive = [k for k in prive if not k.startswith("src/geonet/")]
versions = {}


def besoin(nom):
    d = distribution(nom)
    cle = d.metadata["Name"].lower()
    if cle in versions:
        return
    versions[cle]=d.version
    for v in d.requires or ():
        r = Requirement(v)
        if not r.marker or r.marker.evaluate():
            besoin(r.name)


for dep in ("pytest","numpy","pandas","ortools","pulp","highspy"):
    besoin(dep)
lock="".join(f"{k}=={v}\n" for k,v in sorted(versions.items()))
(A/"dependances_demo.txt").write_text(lock,encoding='utf8')
recu = {}
for nom, liste in [("exemple_autonome",public),("demonstration_interne",prive)]:
    archive=A/(nom+".zip")
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for k in liste:
            if k=="tests/test_niveau_a.py":
                source=(R/k).read_text(encoding="utf8").split("def test_arret_borne")[0]
                z.writestr(k,source.replace("from src.geonet import bicritere as bic","").replace("exact, simplex","exact").replace("from ortools.linear_solver import pywraplp",""))
            else:
                z.write(R/k,k)
        if liste is prive:
            z.writestr("requirements.txt",lock)
            notice="Usage local du projet. Exécuter python -m pytest -q tests après installation de requirements.txt sur Python 3.14. Les tests ne dépendent ni de Neo4j ni du dépôt d’origine."
        else:
            notice="Trois oracles arithmétiques sur données synthétiques de niveau A. Python 3.10 ou supérieur. Exécuter python NIVEAU_A/exemple.py. Aucune donnée externe ni bibliothèque tierce incluse."
        z.writestr("LIRE.txt",notice)
    with tempfile.TemporaryDirectory(prefix="ro_demo_") as work, ZipFile(archive) as z:
        z.extractall(work)
        commande = [sys.executable,"-I","-B","NIVEAU_A/exemple.py"]
        if liste is prive:
            commande=["uv","run","--offline","--isolated","--no-project","--python",sys.executable,
                      "--with-requirements","requirements.txt","python","-B","-m","pytest","-q","-p","no:cacheprovider","tests"]
        p=subprocess.run(commande,cwd=work,capture_output=True,encoding="utf8",errors="replace")
        (A/(nom+".log")).write_text(p.stdout+p.stderr,encoding='utf8')
        recu[nom]=dict(fichiers=z.namelist(),sha256=sha(archive),code=p.returncode,
                     controle="répertoire temporaire neuf, hors dépôt",dependances="aucune" if liste is public else "uv isolé, cache local")
        print(nom,p.returncode,p.stdout[-160:],p.stderr[-260:])
(A/"lots.json").write_text(json.dumps(recu,ensure_ascii=False,indent=2),encoding='utf8')
assert all(v['code']==0 for v in recu.values())
