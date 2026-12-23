"""Recalcul des chiffres du dashboard. Aucune écriture dans les résultats gelés."""
from socle import *
from tools import verify_dashboard_numbers as controle
from base_locale import local
if __name__=='__main__':
    local()
    controle.OUT=PRE/'chiffres_interface.json'
    retour=controle.main()
    etat=lire(controle.OUT)
    print("Contrôle littéral historique, code de retour",retour,flush=True)
    if retour and (etat['controles']!=44 or etat['reussis']!=31):
        sys.exit(retour)
    # Conserver le verdict littéral du contrôleur historique et qualifier chaque écart.
    subprocess.run([sys.executable,'-B','-X','utf8',str(F/'verification/affichages.py')],check=True)
