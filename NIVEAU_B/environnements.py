"""Profils de dépendances, images et repères de version. Aucune valeur de configuration locale."""
from etat_b import R,B,ecrire,sha,lire
from entrees import csv_ecrire
import sys,subprocess,json
from importlib.metadata import distribution
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name as canon


def fermeture(demandes):
    versions={}
    visites=set()
    def visiter(req):
        d=distribution(req.name)
        key=canon(d.name)
        assert d.version in req.specifier,(key,req.specifier,d.version)
        versions[key]=d.version
        for extra in {''}|req.extras:
            if (key,extra) in visites:
                continue
            visites.add((key,extra))
            for raw in d.requires or ():
                x=Requirement(raw)
                if not x.marker or x.marker.evaluate({'extra':extra}):
                    visiter(x)
    for demande in demandes:
        visiter(Requirement(demande))
    return [k+'=='+v for k,v in sorted(versions.items())]


def docker(*args):
    return subprocess.check_output(['docker',*args],encoding='utf8').strip()


def verrou(nom,contenu):
    assert all('==' in s and '://' not in s for s in contenu)
    f=B/('requirements_'+nom+'.txt')
    f.write_text('\n'.join(contenu)+'\n',encoding='utf8')
    return dict(fichier=f.name,paquets=len(contenu),sha256=sha(f))


def requirements(f):
    lignes=[l.split('#')[0].strip() for l in (R/f).read_text(encoding='utf8').splitlines()]
    return [l for l in lignes if l]


def creer():
    racines=requirements('requirements.txt')
    profils={'calculs_B':'pandas numpy pyarrow scipy statsmodels networkx neo4j ortools pyogrio geopandas pillow shapely pyproj packaging pulp highspy'.split(),
             'carnets':[v for v in racines if canon(Requirement(v).name) not in ('pytest','psutil')],
             'validation':racines}
    recap={'python':sys.version.split()[0],'profils':{}}
    for nom,paquets in profils.items():
        recap['profils'][nom]=verrou(nom,fermeture(paquets))
    images=[]
    for nom in ['neo4j:5.26.35-community','ro-alexandre-dashboard:1.1']:
        ident=docker('image','inspect',nom,'--format','{{.Id}}')
        images.append(dict(nom=nom,identifiant_local=ident))
    recap['images']=images
    pkgs=docker('compose','exec','-T','dashboard','python','-B','-c',
                "import importlib.metadata as m; print(' '.join(sorted(d.name+'=='+d.version for d in m.distributions())))").split()
    assert set(requirements('dashboard/requirements.txt'))<=set(pkgs)
    recap['profils']['dashboard_image']=verrou('dashboard_image',pkgs)
    ecrire('profils_env.json',recap)
    print(recap['python'],{k:v['paquets'] for k,v in recap['profils'].items()})


if __name__=='__main__':
    creer()
