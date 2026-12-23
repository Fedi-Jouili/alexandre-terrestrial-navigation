"""Parcours local via le protocole DevTools d'Edge, compatible avec le serveur jetable de isolation.py."""
from base_niveau import *
import asyncio,tempfile,urllib.request,base64
from tools import dashboard_screenshots as shot
from tornado.websocket import websocket_connect
port=int(sys.argv[1]); assert port!=8501
url='http://127.0.0.1:'+str(port)
dest=E/'captures';dest.mkdir(exist_ok=True)
pages=[];actions=[];export=[]
assert int(os.environ['RO_AUDIT_PORT'])==port

def log():
    save('navigation.json',pages)


async def run(c):
    async def etat(libelle, largeur=1440):
        await asyncio.sleep(.7)
        try:
            state=await shot.wait_rendered(c,130,settle=.4)
        except TimeoutError:
            state=await c.state()
            state['delai']=True
        vue=await c.js("""(()=>{
        let m=document.querySelector('[data-testid="stMain"]');
        let t=m?.innerText||'';
        return {url:location.pathname,largeur:m?.clientWidth,debord:m?m.scrollWidth-m.clientWidth:null,
          calcul:t.includes('PLNE terminée'),sauve:t.includes('enregistrée (NetRoute'),
          detail_horaire:t.includes('nominales · écart'),direct:t.includes('Dernier calcul direct'),
          etat_neo4j:document.body.innerText.includes("en service"),
          erreur:[...document.querySelectorAll('[data-testid=stException]')].map(x=>x.innerText.split('\\n')[0].slice(0,140))}})()""")
        res = dict(etape=libelle,fenetre=largeur,**vue,
                   **{k:state.get(k) for k in ('title','exceptions','page_absente','delai','plots')})
        pages.append(res)
        print(libelle,res['title'],res['exceptions'],res['page_absente'],res['debord'],flush=True)
        log()
        if libelle in ('direct','sauve_2','via_menu_plne','testabilite_420','logistique_420','calcul_civil'):
            png=await c.call("Page.captureScreenshot",format="png",captureBeyondViewport=False)
            (dest/(libelle+".png")).write_bytes(base64.b64decode(png['data']))

    async def ouvrir(slug,nom,largeur=1440):
        await c.call('Emulation.setDeviceMetricsOverride',width=largeur,height=1040,deviceScaleFactor=1,mobile=False)
        await c.call('Page.navigate',url=url+'/'+slug)
        await asyncio.sleep(.65)
        await etat(nom,largeur)

    async def bouton(texte,nom):
        ok=await c.js("""(s=>{let b=[...document.querySelectorAll('button')].find(e=>e.innerText.includes(s));
             if(!b||b.disabled)return false;b.click();return true})("""+json.dumps(texte)+")")
        if not ok:
            pages.append(dict(etape=nom,absent=texte))
            log()
            return
        await etat(nom)

    await ouvrir('decision','direct')
    for voie in ('direct','via_menu'):
        if voie=='via_menu':
            await ouvrir('','accueil')
            assert await c.js("""(()=>{let e=document.querySelector('[data-testid=stSidebar] a[href$="/decision"]');if(!e)return false;e.click();return true})()""")
            await etat('via_menu')
        await c.js('('+shot.CLICK_MODE_JS+')("Exploration")')
        await etat(voie+'_exploration')
        await bouton("Contrôler les deux scénarios par la PLNE",voie+'_plne')
        if voie=='direct':
            for i in (1,2):
                await bouton("Enregistrer l'itinéraire du scénario 1",f'sauve_{i}')
    for slug in ('testabilite','logistique'):
        for largeur in (420,320):
            await ouvrir(slug,slug+'_'+str(largeur),largeur)
    for _,slug in shot.PAGES:
        if slug in ('accueil','decision'):
            continue
        await ouvrir(slug,slug)
        if slug=='cartographie':
            await c.js('('+shot.CLICK_TAB_JS+')("Transport civil")')
            await bouton('Calculer A et B depuis Neo4j','calcul_civil')
    log()
    assert not any(v.get('absent') or v.get('delai') or v['exceptions'] or v['page_absente'] for v in pages)
    index={p['etape']:p for p in pages}
    assert index['direct_plne']['calcul'] and index['via_menu_plne']['calcul']
    assert all(index[f'sauve_{i}']['sauve'] for i in (1,2))
    assert index['calcul_civil']['direct'] and index['calcul_civil']['detail_horaire']
    assert all(not p['debord'] for p in pages if p['fenetre']<=420)


async def main():
    for _ in range(120):
        try:
            if urllib.request.urlopen(url+'/_stcore/health',timeout=2).status==200:break
        except OSError:await asyncio.sleep(1)
    browser=shot.find_browser(None)
    d=shot.free_port()
    with tempfile.TemporaryDirectory(prefix="audit_edge_ro_",ignore_cleanup_errors=True) as profile:
        proc=subprocess.Popen([browser,"--headless=new",f"--remote-debugging-port={d}",f"--user-data-dir={profile}","--no-first-run","--no-default-browser-check","--disable-gpu","--hide-scrollbars","--disable-background-networking","--force-device-scale-factor=1","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(90):
                try:
                    ts=json.load(urllib.request.urlopen(f'http://127.0.0.1:{d}/json/list',timeout=2))
                    target=next(x for x in ts if x['type']=='page' and not x['url'].startswith('edge://'))
                    break
                except (OSError,StopIteration):await asyncio.sleep(.55)
            ws=await websocket_connect(target['webSocketDebuggerUrl'],max_message_size=512*1024*1024)
            c=shot.CDP(ws)
            await c.call("Page.enable");await c.call('Runtime.enable')
            await c.call("Browser.setDownloadBehavior",behavior="deny")
            await run(c)
            try:await c.call("Browser.close")
            except Exception:pass
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait(timeout=15);log()
if __name__=='__main__':asyncio.run(main())
