"""Ne lire que les types d'exception et lignes Python du conteneur temporaire. Aucun journal brut exporté."""
from base_audit import *
import re
port=lire(E/'isolation_commandes.json')['port_interface']
db=paquet(['docker','ps','--filter','label=ro.audit=isolated','--format','{{.Names}}']).splitlines()
names=[s for s in db if re.fullmatch(r'ro-audit-[0-9a-f]{10}',s) and paquet(['docker','port',s,'8501/tcp']).endswith(':'+port)]
if len(names)!=1:raise RuntimeError('Instance isolée non disponible')
p=subprocess.run(['docker','logs',names[0]+'-dash'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
s=re.sub(r'\x1b\[[0-9;]*m','',p.stdout.decode('utf-8','replace'))
out=[]
for l in s.splitlines():
    why=re.search(r'([A-Za-z][a-zA-Z0-9_]+(?:Error|Exception))\b',l)
    path=re.search(r'(?:/app/)?((?:dashboard|src)/[a-zA-Z0-9_/]+\.py)(?:", line |:)(\d+)',l)
    if why:out.append(why[1])
    elif path:out.append([path[1],int(path[2])])
save('incidents.json',dict(code=p.returncode,indices=out[:80],nombre=len(out)));print(out[:16])
