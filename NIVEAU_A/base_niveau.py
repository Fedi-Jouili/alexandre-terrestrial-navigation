from pathlib import Path
import os,sys,hashlib,json,csv,time,subprocess
E=Path(__file__).resolve().parent
A=E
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
