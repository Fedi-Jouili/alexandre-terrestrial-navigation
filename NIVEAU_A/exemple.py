"""Cas de contrôle inventés pour le niveau A. Python standard, aucune donnée de terrain."""
import json


def oracles():
    candidats = []
    for i in range(51):
        # Autonomie 60, plein avant chaque segment.
        parcours = (110-i, i+1, i+1)
        candidats.append((sum(parcours),sum(max(0,d-60) for d in parcours)))
    front = sorted(x for x in candidats if not any(
        y != x and y[0]<=x[0] and y[1]<=x[1] for y in candidats))
    assert len(front)==51 and front[-1]==(162,0)
    visites = list(zip("SABA",(0,3,6,9),(3,3,3,3)))
    livraisons = sum(q for _,_,q in visites)
    cout = sum(d*q for _,d,q in visites)
    assert (livraisons,cout)==(12,54)
    offres = [(1.0001,10,2),(1,0,2)]
    optimum = max(offres, key=lambda v:(v[0],-v[1]-v[2]))
    assert optimum[0]==1.0001
    return dict(points=len(front),extreme=front[-1],visites=len(visites),jours=livraisons,
                cout=cout,profit=optimum[0])


if __name__=="__main__":
    print(json.dumps(oracles(),ensure_ascii=False))
