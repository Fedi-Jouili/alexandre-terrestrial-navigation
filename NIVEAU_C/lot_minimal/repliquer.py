"""Calcul autonome en bibliothèque standard. Python 3.9 ou plus récent."""
from hashlib import sha256
from pathlib import Path
import json

ICI=Path(__file__).resolve().parent
FICHIERS={'cas.json','repliquer.py','LIRE.md','retour.csv','attendu.json'}


def verifier():
    lignes=(ICI/'SHA256SUMS').read_text('ascii').splitlines()
    hashes={nom:h for h,nom in (s.split('  ',1) for s in lignes)}
    if set(hashes)!=FICHIERS or len(lignes)!=len(FICHIERS):
        raise SystemExit('Manifeste incomplet')
    for nom,h in hashes.items():
        if sha256((ICI/nom).read_bytes()).hexdigest()!=h:
            raise SystemExit('Empreinte incorrecte pour '+nom)


def dynamique(cas,horizon):
    # À chaque (jour, sommet), garder l'exposition minimale et le témoin.
    etats=[{} for j in range(horizon+1)]
    etats[0][cas['origine']]=(0,())
    for j,nodes in enumerate(etats):
        for lieu,(e,histoire) in nodes.items():
            if lieu==cas['destination']:
                continue
            suites=[(j+1,lieu,e,histoire)]
            for a in cas['arcs']:
                if a['de']==lieu and j>=a['ouvert_des']:
                    suites.append((j+a['jours'],a['vers'],e+a['jours']*a['sec_pct'],
                                   histoire+((j,a['id']),)))
            for jour,v,c,h in suites:
                if jour<=horizon and (v not in etats[jour] or (c,h)<etats[jour][v]):
                    etats[jour][v]=(c,h)
    return [(t,*d[cas['destination']]) for t,d in enumerate(etats) if cas['destination'] in d]


def exhaustif(cas,horizon):
    # Toutes les dates de départ sur chaque chemin du petit graphe acyclique.
    def explorer(lieu,t,e,chemin):
        if lieu==cas['destination']:
            yield t,e,chemin
            return
        for a in cas['arcs']:
            if lieu!=a['de']:
                continue
            for j in range(max(a['ouvert_des'],t),horizon-a['jours']+1):
                yield from explorer(a['vers'],j+a['jours'],e+a['sec_pct']*a['jours'],
                                    chemin+((j,a['id']),))
    return list(explorer(cas['origine'],0,0,()))


def resumer(cas,arrivees):
    front=[]
    retenu=None
    for t,e,seq in sorted(arrivees):
        if front and e>=front[-1][1]:
            continue
        front.append([t,e])
        if retenu is None and e<=cas['budget']:
            retenu=dict(T=t,E=e,arcs=[k for j,k in seq],departs=[j for j,k in seq])
    return dict(front=front,solution=retenu)


def calcul(cas):
    resultat={}
    for H in cas['horizons']:
        dp=resumer(cas,dynamique(cas,H))
        enum=resumer(cas,exhaustif(cas,H))
        if dp!=enum:
            raise ValueError('Méthodes en désaccord')
        resultat[str(H)]=dp
    return resultat


if __name__=='__main__':
    verifier()
    r=calcul(json.loads((ICI/'cas.json').read_text('utf8')))
    if r!=json.loads((ICI/'attendu.json').read_text('utf8')):
        raise SystemExit('Écart à la référence')
    print(json.dumps(r,sort_keys=True))
