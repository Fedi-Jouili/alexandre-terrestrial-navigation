"""C1. Examiner la conséquence de lectures concurrentes sans choisir de mesure."""
from commun import C, verifier, sha, lire, tableau, ecrire


def controle():
    verifier()
    pred=lire(C/'prediction.json')
    assert pred['trace_sha256']==sha(C/'trace_c1.json') and pred['source_code']==sha(C/'prediction.py')
    assert pred['cells']+2==len(lire(C/'trace_c1.json')['coordinates'])
    lectures={'deux grandes distances':28+12,'avec les deux indications locales':1+28+1+12,
              'reste du cumul de la première transcription':116-sum([18,10,12,16,15]),
              'reste du cumul de la seconde extraction':116-sum([17,10,12,6,15])}
    alternatives=[]
    for nom,n in lectures.items():
        for facteur in (1.47,1.48,1.49):
            km=n*facteur
            e=abs(pred['km']-km)/km
            alternatives.append(dict(lecture=nom,milles=n,km_par_mille=facteur,km=round(km,3),
                    ecart_absolu_relatif=e,depasse_15_pourcent=e>.15))
    assert {x['depasse_15_pourcent'] for x in alternatives}=={False,True}
    tableau('variantes_lecture.csv',alternatives)
    ecrire('decision_temoin.json',dict(prediction=sha(C/'prediction.json'),temoin=pred['ids'],
            codage_local='non concluant',motif='distance manquante et périmètre des segments ambigu',
            milles_retenus=None,verdict_metrique=None,codage_independant_recu=False,
            autre_trajet_recherche=False))


if __name__=='__main__':
    controle()
