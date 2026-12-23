"""Lance uniquement le tableau du projet, en mode fichiers. N'ouvre pas la base."""
from base_audit import *
import socket,secrets,urllib.request
detail='detail' in sys.argv
pilote='detail_decision.py' if detail else 'filtres.py'
with socket.socket() as absent, socket.socket() as web:
    absent.bind(('127.0.0.1',0))
    web.bind(('127.0.0.1',0))
    pt=str(web.getsockname()[1]);web.close()
    env={**os.environ,'RO_AUDIT_PORT':pt,'NEO4J_URI':'bolt://127.0.0.1:'+str(absent.getsockname()[1]),'NEO4J_USER':'neo4j','NEO4J_PASSWORD':secrets.token_hex(16),'PYTHONDONTWRITEBYTECODE':'1','STREAMLIT_BROWSER_GATHER_USAGE_STATS':'false','RO_INSTANCE':'Audit local, fichiers'}
    args=[sys.executable,'-B','-m','streamlit','run','dashboard/app.py','--server.address=127.0.0.1','--server.port='+pt,'--server.headless=true','--server.fileWatcherType=none']
    proc=subprocess.Popen(args,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    info=dict(mode='fichiers',port=pt,base_accessible=False)
    try:
        for _ in range(50):
            if proc.poll() is not None:raise RuntimeError("Serveur Streamlit non démarré")
            try:
                if urllib.request.urlopen('http://127.0.0.1:'+pt+'/_stcore/health',timeout=1).status==200:break
            except OSError:time.sleep(.7)
        else:raise RuntimeError("Aucune réponse locale")
        info['pilote']=subprocess.run([sys.executable,'-B','-u',str(E/pilote),pt],env=env).returncode
    finally:
        if proc.poll() is None:proc.terminate()
        proc.wait(timeout=15); info['serveur_arrete']=proc.poll() is not None
        save("session_detail.json" if detail else "session_locale.json",info);print(info)
