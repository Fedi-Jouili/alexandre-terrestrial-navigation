"""Seconde session sur la base d'usage. Aucun appel à l'import ni écriture Cypher."""
from socle import *
from zipfile import ZipFile
from base_locale import local,connect,etat
from coherence import controle
from tools.reference_geo import verifier_reference

def ligne(texte):
    return next(l.strip() for l in texte.splitlines() if 'days=a["jours"]' in l)

if __name__=='__main__':
    local()
    p='tools/neo4j_civil.py'
    with ZipFile(A/'sources_avant.zip') as z:
        ancien=ligne(z.read(p).decode('utf8'))
    courant=ligne((R/p).read_text(encoding='utf8'))
    assert 'hours=' not in ancien and 'hours=a["heures"]' in courant
    ref=lire(PRE/'profils.json')
    assert ref['gel']==verifier_reference()
    with connect() as g:
        controle_final=controle(g,ref,True,True)
    avant=lire(PRE/'usage_avant.json')
    apres=lire(PRE/'usage_apres.json')
    assert etat()==apres['etat']
    for k in CODES:
        assert controle_final[k]==dict(avant[k],heures=avant[k]['n'])
        assert controle_final[k]==dict(apres['etapes'][k],signatures_integrales=True)
    ecrire('lecture_graphe.json',dict(etapes=controle_final,importeur_ancien=ancien,importeur_actif=courant,
         gel=ref['gel'],profils=sha(PRE/'profils.json'),lecture_seule=True))
