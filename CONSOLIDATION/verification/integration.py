"""Validation sur une nouvelle restauration. Le serveur d'usage n'est pas sollicité."""
from socle import *
from base_locale import restauration,connect,etat
from coherence import reference,synchroniser
from src.logistics import networks,coupling


def contraintes(g):
    a=[coupling.charger(n['net_id'],'C',g.driver)[2] for n in networks.manifeste()]
    return hashlib.sha256(json.dumps(a,sort_keys=True,default=str).encode()).hexdigest()


if __name__=='__main__':
    ref=reference()
    with restauration():
        with connect() as g:
            n=synchroniser(g,ref)
            avant=contraintes(g)
            inventaire=etat()
            print('Avant suite',n,inventaire,flush=True)
        with (PRE/'pytest.log').open('wb') as out:
            p=subprocess.run([sys.executable,'-B','-X','utf8','-u',str(F/'verification/suite.py')],
                  stdout=out,stderr=subprocess.STDOUT)
        with connect() as g:
            apres=contraintes(g)
            fin=etat()
        ecrire('integration.json',dict(avant=inventaire,apres=fin,restauration=True,
            contraintes_avant=avant,contraintes_apres=apres,pytest=p.returncode,
            alerte_native='Windows fatal exception' in (PRE/'pytest.log').read_text(encoding='utf8')))
        assert avant==apres and p.returncode==0
        print('Après suite',fin,flush=True)
