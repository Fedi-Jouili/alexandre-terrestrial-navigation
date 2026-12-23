"""Création déterministe des deux lots et essai local de réplication hors dépôt."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_STORED
from commun import C, R, ecrire, lire, sha, verifier

LOTS={
    'C1_codage_aveugle':('lot_codage',('LIRE.md','lecture.csv','segments.csv')),
    'C4_replication':('lot_minimal',('LIRE.md','attendu.json','cas.json','repliquer.py','retour.csv'))
}


def composer(nom):
    dossier,noms=LOTS[nom]
    entree=C/dossier
    assert set(p.name for p in entree.iterdir() if p.is_file())==set(noms)
    fichiers={n:(entree/n).read_bytes() for n in noms}
    fichiers['SHA256SUMS']=''.join(hashlib.sha256(b).hexdigest()+'  '+n+'\n' for n,b in fichiers.items()).encode('ascii')
    archive=C/(nom+'.zip')
    with ZipFile(archive,'w',compression=ZIP_STORED) as z:
        for n,b in fichiers.items():
            info=ZipInfo(n,(2026,12,21,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,b)
    verifier_lot(nom)
    return sha(archive)


def verifier_lot(nom):
    dossier,noms=LOTS[nom]
    with ZipFile(C/(nom+'.zip')) as z:
        assert z.namelist()==list(noms)+['SHA256SUMS'] and z.testzip() is None
        attendu=''
        for n in noms:
            assert z.read(n)==(C/dossier/n).read_bytes()
            attendu+=sha(C/dossier/n)+'  '+n+'\n'
        assert attendu==z.read('SHA256SUMS').decode('ascii')


def repeter():
    verifier_lot('C4_replication')
    base=Path(sys.base_prefix)/'python.exe' if os.name=='nt' else Path(sys.executable).resolve()
    assert base.exists() and not base.is_relative_to(R)
    with TemporaryDirectory(prefix='controle_C4_') as d:
        tmp=Path(d).resolve()
        assert not tmp.is_relative_to(R) and not list(tmp.iterdir())
        with ZipFile(C/'C4_replication.zip') as z:
            z.extractall(tmp)
        def lancer():
            return subprocess.run([str(base),'-I','-S','-B','repliquer.py'],cwd=tmp,
                env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','WINDIR','TEMP','TMP')},
                capture_output=True,timeout=45)
        r=lancer()
        assert r.returncode==0,r.stderr
        r=json.loads(r.stdout)
        assert r==lire(tmp/'attendu.json') and len(list(tmp.iterdir()))==6
        # Contrôle négatif sur un exemplaire temporaire uniquement.
        with (tmp/'cas.json').open('ab') as f:
            f.write(b' ')
        erreur=lancer()
        assert erreur.returncode!=0 and b'Empreinte incorrecte pour cas.json' in erreur.stderr,erreur
    return r


def comparer_projet():
    from src.geonet import modele as M, bicritere as bic
    from tools.run_geo_confirmatoire import BASE
    cas=lire(C/'lot_minimal/cas.json')
    zones=[dict(zone_id=k,lon=i,lat=0,t2m=[15.]*12,neige=[float(i)]+[0.]*11)
           for i,k in enumerate(('vallee','col'))]
    arcs=[]
    fractions={}
    for a in cas['arcs']:
        col=a['ouvert_des']==30
        assert a['ouvert_des'] in (0,30)
        arcs.append(dict(leg_id=a['id'],de=a['de'],vers=a['vers'],jours=a['jours'],
                     alt_max=3000 if col else 0,zone_id='col' if col else 'vallee'))
        fractions[a['id']]=[a['sec_pct']/100]*12
    nodes=sorted({a[k] for a in arcs for k in ('de','vers')})
    et=dict(arcs=arcs,zones=zones,noeuds=[dict(node_id=n,lon=0,lat=0,eau='oui',vivres='oui') for n in nodes])
    net,b=M.vers_modele(et,BASE,cas['origine'],cas['destination'],cas='synthese')
    resultat={}
    for h in cas['horizons']:
        sc=M.scenario(1,horizon=h,s=.5,attente=True)
        pts=bic.front_pd(net,sc,b,fractions)['points']
        front=[[p['T'],p['E']] for p in pts]
        solution=next(({k:p[k] for k in ('T','E','arcs','departs')} for p in pts if p['E']<=cas['budget']),None)
        resultat[str(h)]=dict(front=front,solution=solution)
    return resultat


def produire():
    verifier()
    lots={s:composer(s) for s in LOTS}
    (C/'SHA256_lots.txt').write_bytes(''.join(f'{h}  {s}.zip\n' for s,h in lots.items()).encode('ascii'))
    local=repeter()
    assert local==comparer_projet()
    sortie=dict(empreintes=lots,controle_hors_depot=True,environnement=sys.platform,
        python=sys.version.split()[0],options='-I -S -B',alteration_detectee=True,
        concordance_modele=True,resultat=local,replication_tierce=False)
    ecrire('replication_locale.json',sortie)
    print(sortie)


if __name__=='__main__':
    produire()
