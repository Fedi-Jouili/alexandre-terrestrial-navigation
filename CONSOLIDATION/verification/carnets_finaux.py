"""Rejouer le contrôle B dans une copie renommée, avec le graphe d'usage en lecture."""
from socle import *
from base_locale import local,load_settings
from contextlib import nullcontext
sys.path.insert(0,str(B))
import carnets,clone

if __name__=='__main__':
    local()
    # Le carnet 17 interroge la base sans import. Les cellules s'exécutent dans une copie temporaire.
    os.environ.update({k:v for k,v in load_settings().items() if k in ('NEO4J_USER','NEO4J_URI','NEO4J_PASSWORD')})
    clone.clone=lambda nom:nullcontext()
    carnets.csv_ecrire=tableau
    carnets.ecrire=ecrire
    carnets.executer()
    assert len(lire(PRE/'copie_renommee.json')['executions'])==2
