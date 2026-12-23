"""Comparer champ par champ les données utiles à D2, sans enregistrer d'accès privés."""
from collections import Counter
from etat_d import CODES, lire, ecrire
from dashboard.services import provenance_civile as P
from src.graphs.neo4j_client import connect


def comparer(g):
    controle={}
    for code,index in lire(P.INDEX).items():
        ref=index['etapes']
        if not ref:
            continue
        vue=dict(param=index,code=code,choix=dict(arcs=list(ref),segments=[]))
        lu=P.etapes_du_choix(vue,index,g)
        ecarts=Counter()
        maxima={}
        exemples={}
        for k,r in ref.items():
            for nom,a in r.items():
                b=lu[k][nom]
                if a==b:
                    continue
                ecarts[nom]+=1
                if nom in ('snow','dry'):
                    maxima[nom]=max(maxima.get(nom,0),max(abs(x-y) for x,y in zip(a,b,strict=True)))
                exemples.setdefault(nom,[k,str(a)[:105],str(b)[:105]])
        controle[code]=dict(etapes=len(ref),ecarts=dict(ecarts),maxima=maxima,exemples=exemples)
        print(code,controle[code])
    return controle


if __name__=='__main__':
    with connect() as g:
        ecrire('comparaison_base.json',comparer(g))
