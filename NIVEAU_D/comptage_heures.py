"""Compter les propriétés disponibles sur la base d'usage. Aucune mutation."""
from etat_d import CODES,ecrire
from src.graphs.neo4j_client import connect

Q="""
MATCH ()-[r:GEO_STEP]->()
WHERE r.scenario IN $codes
RETURN r.scenario AS scenario, count(r) AS etapes, count(r.hours) AS heures,
       count(r.days) AS jours, count(r.cell) AS mailles, count(r.segments) AS listes
ORDER BY scenario
"""


if __name__=='__main__':
    codes=['GEO-'+k for k in CODES]
    with connect() as g:
        lignes=g.run(Q,codes=codes)
    assert sorted(x['scenario'] for x in lignes)==sorted(codes)
    total={k:sum(x[k] for x in lignes) for k in ('etapes','heures','jours','mailles','listes')}
    ecrire('proprietes_base.json',dict(reseaux=lignes,total=total))
    print(lignes,total)
