"""Audit des preuves pour tous les parcours enregistrés et les données de la base active."""
from etat_d import R, CONF, CODES, ecrire, lire, tableau
import sys
from dashboard.services import provenance_civile as P
from src.graphs import civil


def verifier(g=None):
    index=lire(P.INDEX)
    lignes=[]
    for code in CODES:
        ref=lire(CONF/code/'resultats.json')
        sous=index[code]
        reseau=P.charger_reseau(code,sous)
        ids=sorted(sous['etapes'])
        if g is not None and ids:
            vue=dict(param=ref,code=code,choix=dict(arcs=ids,segments=[]))
            rows=P.etapes_du_choix(vue,sous,g)
            for k,arc in rows.items():
                assert all(arc[c]==v or (c=='heures' and arc[c] is None)
                           for c,v in sous['etapes'][k].items())
            geometries=civil.geometries(g,code,ids)
        for sm,profil in ref['base']['mois'].items():
            for rang,x in enumerate(profil['points']):
                vue=dict(param=ref,code=code,mois=int(sm),col=2200,seuil=1,facteur=.5,choix=x)
                archivage=P.etapes_du_choix(vue,sous)
                d=P.expliquer(vue,archivage,reseau)
                if g is not None:
                    direct=dict(vue,choix=dict(x,segments=[s for k in x['arcs'] for s in geometries[k]]))
                    live=P.expliquer(direct,rows,reseau)
                    for x1,x2 in zip(live,d,strict=True):
                        assert x1==dict(x2,heures_absentes=rows[x2['leg']]['heures'] is None)
                        assert round(x1['heures'],2)==archivage[x2['leg']]['heures']
                lignes.append(dict(code=code,mois=int(sm),rang=rang,etapes=len(d),
                    segments=sum(len(a['segments']) for a in d),T=d[-1]['arrivee'],
                    E=sum(a['exposition'] for a in d),attente=sum(a['attente'] for a in d)))
        print(code,len(ids),'étapes distinctes validées')
    assert len(lignes)==87 and sum(x['etapes'] for x in lignes)==1712
    return lignes


if __name__=='__main__':
    if sys.argv[1:]==['neo4j']:
        from src.graphs.neo4j_client import connect
        g=connect()
        try:
            infos=g.status()
            lignes=verifier(g)
            variantes=[]
            for code,mois,col,facteur in [('S3',1,2200,.5),('S2',7,2200,.5),('X1',7,1800,.3)]:
                vue=civil.resoudre(g,code,mois,col=col,facteur=facteur)
                d=P.provenance(vue,g) if vue['choix'] else []
                variantes.append(dict(code=code,mois=mois,col=col,facteur=facteur,
                    statut=vue['statut'],etapes=len(d),arrivee=d[-1]['arrivee'] if d else None))
            assert variantes[0]['etapes']==2 and variantes[1]['etapes']==0 and variantes[2]['etapes']>0
            ecrire('cypher.json',dict(lecture_seule=True,version=infos.get('version'),temoins=len(lignes),
                   concordance_profils_jours_climat=True,ecarts_bruts=lire(R/'NIVEAU_D/comparaison_base.json'),
                   variantes=variantes))
            print(variantes)
        finally:
            g.close()
    else:
        mesures=verifier()
        tableau('controle_parcours.csv',mesures)
        print(len(mesures),'parcours concordants')
