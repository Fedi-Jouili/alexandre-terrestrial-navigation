"""Lecture des bulletins publics par version. N'envoie que les noms publics et versions de paquets PyPI."""
from base_audit import *
import concurrent.futures as cf,urllib.request,urllib.error, re
versions=set(lire(E/"environnement.json")["paquets"])
def check(v):
    name,num=v.split("==")
    assert re.fullmatch(r"[\w.+-]+",name) and re.fullmatch(r"[\w.+-]+",num)
    r=dict(nom=name,version=num,etat='',avis='',retires='')
    try:
        with urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{num}/json',timeout=8) as req:
            o=json.load(req)
        r.update(etat='OK' if 'vulnerabilities' in o else 'inconnu',avis=' '.join(x['id'] for x in o.get('vulnerabilities',[]) if not x.get('withdrawn')),retires=sum(1 for x in o.get('urls',[]) if x.get('yanked')))
    except urllib.error.HTTPError as err:r.update(etat=err.code)
    except Exception as err:r.update(etat=type(err).__name__)
    return r
if __name__=='__main__':
    with cf.ThreadPoolExecutor(5) as pool:
        rs=list(pool.map(check,sorted(versions)))
    tab("dependances.csv",rs)
    print(len(rs),sum(x['etat']=='OK' for x in rs),[x for x in rs if x['avis']])
