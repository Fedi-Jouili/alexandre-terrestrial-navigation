from pathlib import Path
import os,sys,hashlib,json,csv,time,subprocess
E=Path(__file__).resolve().parent
A=E.parent
R=A.parent
sys.path.insert(0,str(R))
sys.dont_write_bytecode=True
os.chdir(R)
def save(n,d):
    (E/n).write_text(json.dumps(d,ensure_ascii=False,indent=1,default=str),encoding="utf-8")
def lire(p):
    return json.loads((R/p).read_text(encoding='utf-8-sig'))
def tab(n,rows):
    if rows:
        with (E/n).open('w',encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def paquet(cmd,**kw):
    return subprocess.check_output(cmd,**kw).decode('utf-8',errors="replace").strip()
def readonly(event,args):
    if event=='open':
        p,m,fl=args
        if not isinstance(p,(str,bytes)) or not fl & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC):return
    elif event in ('os.remove','os.rename','os.rmdir'):
        p=args[0]
    else:return
    if os.fsdecode(p)==os.devnull:return
    path=Path(os.fsdecode(p)).absolute()
    if path.is_relative_to(R) and not path.is_relative_to(A):
        raise PermissionError("Audit en lecture seule "+str(path.relative_to(R)))
sys.addaudithook(readonly)
