"""Parcours local via le protocole DevTools d'Edge, compatible avec le serveur jetable de isolation.py."""
from base_audit import *
import asyncio,tempfile,urllib.request,base64
from tools import dashboard_screenshots as shot
from tornado.websocket import websocket_connect
port=int(sys.argv[1]); assert port==8501
url='http://127.0.0.1:'+str(port)
dest=E/'captures';dest.mkdir(exist_ok=True)
pages=[];actions=[];export=[]
VIEW=r"""(() => {
const m=document.querySelector('[data-testid="stMain"]'), q=s=>[...m.querySelectorAll(s)];
const vis=e=>!!(e.offsetWidth||e.offsetHeight||e.getClientRects().length);
let ws=q('[data-testid]').filter(x=>/^st(Checkbox|Selectbox|Multi[Ss]elect|Radio|Slider|Button|NumberInput|TextInput|FormSubmitButton|Toggle|DownloadButton|SegmentedControl|Pills|DateInput|SelectSlider)$/.test(x.dataset.testid));
let counts={},res=[];
for(let w of ws){
 let k=w.dataset.testid,l=(w.querySelector('label')?.innerText ||w.innerText||w.textContent).trim().split('\n')[0].trim();
 let key=k+'|'+l, i=counts[key]||0;counts[key]=i+1;
 let id=key+'|'+i; w.setAttribute('data-ro',id);
 res.push([id,k,l,vis(w),!!w.querySelector(':disabled')]);}
let ps=q('.js-plotly-plot'), tabs=q('[role=tab]');
return {widgets:res,tabs:tabs.map(t=>t.innerText),largeur:m.clientWidth,debord:Math.max(0,m.scrollWidth-m.clientWidth),
 champs:q('input').length,sansNom:q('input').filter(e=>!e.labels?.length&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).length,
 graphiques:ps.length,graphiquesNommes:ps.filter(e=>e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')).length,
 h1:q('h1').length,boutonsSansNom:q('button').filter(e=>vis(e)&&!e.innerText.trim()&&!e.title&&!e.getAttribute('aria-label')).length,
 textes:q('[data-testid=stAlert], [data-testid=stMetric]').filter(vis).map(x=>x.innerText.trim().slice(0,130)).slice(-12)};
})()"""
def log():
    save('mobile.json',{'url':url,'navigateur':'Edge sans interface, émulation CDP','pages':pages,'actions':actions})
async def run(c):
    await c.call("Emulation.setDeviceMetricsOverride",width=420,height=920,deviceScaleFactor=1,mobile=False)
    await c.call('Page.navigate',url=url+'/cartographie')
    await asyncio.sleep(2)
    await shot.wait_rendered(c,90)
    await c.js('('+shot.CLICK_TAB_JS+')("Transport civil")')
    await asyncio.sleep(.55)
    q="""(()=>{const bar=document.querySelector('[data-testid=stSidebar]');if(!bar)return 0;let r=bar.getBoundingClientRect();return r.right;})()"""
    b=await c.js(q)
    if b>50:
        await c.js("""(()=>{let c=document.querySelector('[data-testid=stSidebarCollapseButton] button,button[aria-label="Close sidebar"],[data-testid=stSidebar] button');if(c)c.click()})()""")
        await asyncio.sleep(1.3)
    after=await c.js(q)
    await c.js("""(()=>{let m=document.querySelector('[data-testid="stMain"]');m.scrollTop=0})()""")
    ht=await c.js("""document.querySelector('[data-testid=stMain]').scrollHeight""")
    await c.call("Emulation.setDeviceMetricsOverride",width=420,height=min(11000,int(ht)+140),deviceScaleFactor=1,mobile=False)
    await asyncio.sleep(1.5)
    res=await c.call('Page.captureScreenshot',format="png",fromSurface=True)
    (dest/'18_mobile_replie.png').write_bytes(base64.b64decode(res['data']))
    pages.append(dict(avant=b,apres=after,view=await c.js(VIEW)));print(b,after)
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
asyncio.run(main())
