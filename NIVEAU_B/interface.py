"""Parcours local via le protocole DevTools d'Edge, sur le serveur isolé du niveau B."""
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
    async def touche(key,code):
        for typ in ('keyDown','keyUp'):
            await c.call('Input.dispatchKeyEvent',type=typ,key=key,code=key,windowsVirtualKeyCode=code)
        await asyncio.sleep(.1)

    async def attendre():
        await asyncio.sleep(1.)
        await shot.wait_rendered(c,145,settle=.7)

    async def ouvrir(route,width):
        await c.call('Emulation.setDeviceMetricsOverride',width=width,height=1050,deviceScaleFactor=1,mobile=False)
        await c.call('Page.navigate',url=url+route)
        await attendre()

    async def focus(script):
        return await c.js('(()=>{let e='+script+';if(!e)return false;e.focus();return e===document.activeElement})()')

    async def relever(nom):
        await asyncio.sleep(.5)
        v=await c.js("""(()=>{
        const m=document.querySelector('[data-testid="stMain"]'),txt=m?.innerText||'';
        const q=s=>[...document.querySelectorAll(s)];
        return {url:location.pathname+location.search,largeur:innerWidth,debord:m?m.scrollWidth-m.clientWidth:null,
          erreurs:q('[data-testid="stException"],[data-testid="stAlertContainer"] [data-testid="stAlertContentError"]').map(e=>e.innerText.slice(0,150)),
          exceptions:q('[data-testid="stException"]').length,absente:document.body.innerText.includes('Page not found'),
          preuve:txt.includes('Choix et vérification'),calcul:txt.includes('Dernier calcul direct'),
          tableaux:q('table caption').map(e=>e.innerText||e.textContent),titres:q('.js-plotly-plot').map(e=>e.getAttribute('aria-label')),
          focus:document.activeElement.getAttribute('aria-label')||document.activeElement.tagName,
          selection:txt.includes('S3 · Éphèse')||txt.includes('Éphèse → Sardes'),
          accessible:q('div[role="region"][tabindex="0"] table').length,
          texte:txt.slice(0,140)};})()""")
        pages.append(dict(etape=nom,**v))
        print(nom,v['debord'],v['preuves'] if 'preuves' in v else v['preuve'],v['calcul'],v['titres'],v['erreurs'],flush=True)
        log()
        png=await c.call("Page.captureScreenshot",format="png",captureBeyondViewport=False)
        (dest/(nom+'.png')).write_bytes(base64.b64decode(png["data"]))

    await ouvrir('/',1440)
    assert await focus("""document.querySelector('a[href*="vue=civil"]')""")
    await touche('Enter',13)
    await attendre()
    await relever('accueil_clavier')
    assert pages[-1]['preuve']
    assert await focus("""document.querySelector('form input, [data-testid="stForm"] input')""")
    await touche('Tab',9)
    suivant=await c.js("document.activeElement.tagName")
    assert suivant!='BODY'
    assert await focus("""[...document.querySelectorAll('button')].find(b=>b.innerText.includes('Calculer A et B'))""")
    await c.js("""(()=>{window._clicsRO=0;document.activeElement.addEventListener('click',()=>window._clicsRO++);return true})()""")
    for typ in ('rawKeyDown','keyUp'):
        await c.call('Input.dispatchKeyEvent',type=typ,key=" ",code="Space",windowsVirtualKeyCode=32)
        await asyncio.sleep(.15)
    await attendre()
    for _ in range(55):
        if await c.js("document.body.innerText.includes('Dernier calcul direct')"):break
        await asyncio.sleep(.5)
    print("Soumission",await c.js("""[window._clicsRO,document.querySelector('[data-testid=stMain]').innerText.split('Calculer A et B depuis Neo4j').at(-1).slice(0,420)]"""),flush=True)
    await relever('calcul_clavier')
    assert await focus("""[...document.querySelectorAll('summary')].find(e=>e.innerText.includes('sans la carte'))""")
    for typ in ('rawKeyDown','keyUp'):
        await c.call('Input.dispatchKeyEvent',type=typ,key=" ",code="Space",windowsVirtualKeyCode=32)
        await asyncio.sleep(.15)
    await asyncio.sleep(1)
    await touche('Tab',9)
    print('Navigation au tableau',await c.js("""[document.activeElement.outerHTML.slice(0,160),[...document.querySelectorAll('summary')].map(e=>[e.innerText,e.parentNode.open])]"""),flush=True)
    await relever('tableaux_clavier')
    for w in (320,420,1440):
        await ouvrir('/cartographie?vue=civil',w)
        await relever('direct_'+str(w))
    assert all(not v['erreurs'] and not v['absente'] and not v['debord'] and v['preuve'] for v in pages)
    assert pages[1]['calcul'] and pages[2]['accessible']>=5
    assert 'Composition' in pages[2]['focus']
    assert all(len(v['titres'])==2 and all(v['titres']) for v in pages)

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
