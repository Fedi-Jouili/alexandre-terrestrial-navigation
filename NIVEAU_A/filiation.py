"""Provenance locale et recherche de versions sans changer les manifestes signés."""
from etat import A, E, R, sha
from pathlib import Path
import csv
import hashlib
import json
import subprocess
import sys
from zipfile import ZipFile

sys.path.insert(0, str(R))
import pandas as pd
from tools.fetch_climate_terrain import points


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(["git","--no-optional-locks",*args],cwd=R)


def enregistrer(nom, obj):
    (A/nom).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf8")


def recherche():
    with (E/"historique_gel.csv").open(encoding="utf-8-sig") as f:
        ecarts=list(csv.DictReader(f))
    refs={x["gel"]:x["fichier"] for x in ecarts}
    recup={k:[] for k in refs.values()}
    examines=[]
    def chercher(nom,buf):
        lf=buf.replace(b"\r\n",b"\n")
        for fmt,donnees in (("brut",buf),("LF",lf),("CRLF",lf.replace(b"\n",b"\r\n"))):
            cle=digest(donnees)
            if cle in refs:
                recup[refs[cle]].append(dict(source=nom,format=fmt))
                break
        examines.append(nom)

    noms={Path(k).name for k in refs.values()}|{"PROTOCOL_v2.md"}
    for racine in ["src","experiments","suivi","tests","archive","results/archive_v1","tools"]:
        for p in (R/racine).rglob("*"):
            if not p.is_file() or any(t in p.as_posix().lower() for t in ("poster","rapport","reports/")):
                continue
            if p.suffix.lower() in (".md",".py",".txt") and p.stat().st_size<1_000_000:
                chercher(p.relative_to(R).as_posix(),p.read_bytes())
            if p.suffix.lower()=='.zip':
                with ZipFile(p) as z:
                    for k in z.namelist():
                        if Path(k).name in noms:
                            chercher(p.relative_to(R).as_posix()+"!"+k,z.read(k))
    for ligne in git('rev-list','--objects','--all').decode('utf8',errors='replace').splitlines():
        oid,_,k=ligne.partition(" ")
        if Path(k).name in noms and not any(m in k.lower() for m in ('poster','rapport','reports/')):
            chercher(oid+' '+k,git('cat-file','blob',oid))
    for x in ecarts:
        assert sha(R/x["fichier"]) == x['actuel']
        x['candidats']=recup[x['fichier']]
        x['journal']=git('log','--all','--format=%h %as','--',x['fichier']).decode().splitlines()
    with ZipFile(A/"sources_avant.zip") as z:
        ancien=z.read('src/optimization/exact.py')
    attendu=next(l.split()[0] for l in (R/'experiments/PROTOCOL_v2_SHA256.txt').read_text(encoding='utf8').splitlines() if l.endswith('src/optimization/exact.py'))
    assert attendu in (digest(ancien),digest(ancien.replace(b'\r\n',b'\n')),digest(ancien.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')))
    enregistrer("filiation_v2.json",dict(candidats_examines=len(examines),ecarts_initiaux=ecarts,
        evolution_A=dict(fichier='src/optimization/exact.py',avant=attendu,apres=sha(R/'src/optimization/exact.py'),
                         raison='M04 résolution lexicographique',original='sources_avant.zip')))
    print(len(examines),{k:len(v) for k,v in recup.items()})


def donnees():
    originaux=json.loads((E/'donnees.json').read_text(encoding='utf8'))['fichiers']['hors_log']
    out={k:{'sha256':sha(R/k),'taille':(R/k).stat().st_size} for k in originaux}
    p=next(k for k in out if k.endswith("points.csv"))
    avant=pd.read_csv(R/p,keep_default_na=False)
    ref=points().fillna('')
    pd.testing.assert_frame_equal(avant.reset_index(drop=True),ref.reset_index(drop=True),check_dtype=False)
    out[p].update(generateur="tools/fetch_climate_terrain.py, points()",lignes=len(avant),egales=True,
                  parents=["Data/processed/historical_events.csv","Data/processed/places.csv","WAYPOINTS","N_SAMPLES"])
    p=next(k for k in out if k.endswith("documentary.csv"))
    nb=next((R/"notebooks").glob("01_*.ipynb"))
    cellules=json.loads(nb.read_text(encoding="utf8"))["cells"]
    code=[(i,l) for i,c in enumerate(cellules) for l in c['source'] if 'search_results_documentary' in l]
    out[p].update(carnet=nb.name,cellules=code,observations=len(pd.read_csv(R/p)),
                  fournisseurs=pd.read_csv(R/p).api.value_counts().to_dict())
    p=next(k for k in out if k.endswith(".zip"))
    with ZipFile(R/p) as z:
        texte=z.read("data/gis/README.md").decode("utf8")
        out[p].update(crc_ok=z.testzip() is None,dates_zip=sorted(set(str(x.date_time[:3]) for x in z.infolist())),
                      notices=[s[:350] for s in texte.splitlines() if any(m in s.lower() for m in ("license","attribution","copyright","creativecommons","last update"))][:8],
                      utilise="src/graphs/availability_v2.py",version_amont_prouvee=False)
    enregistrer("sources_hors_journal.json",out)
    print(out[p]['notices'][:3])


if __name__=="__main__":
    recherche()
    donnees()
