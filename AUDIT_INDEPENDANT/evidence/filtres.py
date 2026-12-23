"""Parcours local via le protocole DevTools d'Edge, compatible avec le serveur jetable de isolation.py."""
from base_audit import *
import asyncio,tempfile,urllib.request,base64
from tools import dashboard_screenshots as shot
from tornado.websocket import websocket_connect
port=int(sys.argv[1]); assert port==int(os.environ['RO_AUDIT_PORT']) and port>1024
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
    save('filtres_verifies.json',{'url':url,'mode':'Streamlit local hors connexion Neo4j, après interruption','navigateur':'Edge sans interface, émulation CDP','pages':pages,'actions':actions})
async def run(c):
    async def stop():
        await asyncio.sleep(.75)
        return await shot.wait_rendered(c,95,settle=.55)
    async def key(k,num):
        for t in ('keyDown','keyUp'):await c.call('Input.dispatchKeyEvent',type=t,key=k,code=k,windowsVirtualKeyCode=num,nativeVirtualKeyCode=num)
    await c.call('Emulation.setDeviceMetricsOverride',width=1440,height=1030,deviceScaleFactor=1,mobile=False)
    wanted={}
    for a in lire(E/'commandes.json')['actions']:
        if a.get('variation') or 'Button' in a.get('widget',''):continue
        if a.get('widget','').split('|')[0] not in ('stCheckbox','stMultiSelect','stSelectbox','stSlider','stRadio','stNumberInput'):continue
        wanted.setdefault(a['page'],[]).append((a.get('onglet'),a['widget']))
    for slug,targets in wanted.items():
        await c.call('Page.navigate',url=url+'/'+slug);await asyncio.sleep(1.6);await stop()
        if slug=='decision':
            await c.js(r"""(()=>{window.incidentsRO=[];new MutationObserver(()=>{for(const e of document.querySelectorAll('[data-testid=stException]')){
            let kind=e.innerText.match(/\b[A-Za-z_]+(?:Error|Exception)\b/);let name=kind?kind[0]:"type indéterminé";
            if(!window.incidentsRO.includes(name))window.incidentsRO.push(name)}}).observe(document.body,{subtree:true,childList:true})})()""")
        await c.js('('+shot.CLICK_MODE_JS+')("Exploration")');await stop()
        if slug=='decision':
            for i in range(2):
                clic=await c.js("""(()=>{let b=[...document.querySelectorAll('button')].find(x=>x.innerText.includes("Contrôler les deux scénarios par la PLNE"));if(!b||b.disabled)return false;b.click();return true})()""")
                z=await stop();await asyncio.sleep(1.4)
                pages.append(dict(page=slug,essai=i+1,clic=clic,exceptions=z['exceptions'],incidents=await c.js('window.incidentsRO'),controle=await c.js("""[...document.querySelectorAll('[data-testid=stMain] [data-testid=stAlert]')].map(x=>x.innerText.slice(0,110))""")))
                log()
        for t,w in targets:
            row=dict(page=slug,onglet=t,widget=w);actions.append(row)
            try:
                if t:await c.js('('+shot.CLICK_TAB_JS+')('+json.dumps(t)+')');await asyncio.sleep(.45)
                await c.js("""[...document.querySelectorAll('[data-testid=stMain] details:not([open]) summary')].filter(x=>x.offsetWidth).forEach(x=>x.click())""")
                await asyncio.sleep(.35);await c.js(VIEW)
                if slug=='decision' and w.startswith("stSelectbox|Réseau expérimental"):
                    visible=await c.js(VIEW)
                    w=next((k[0] for k in visible['widgets'] if k[0].startswith("stSelectbox|Réseau expérimental")),w)
                    row['libelle_effectif']=w
                expr="""[...document.querySelectorAll('[data-ro]')].find(e=>e.dataset.ro==="""+json.dumps(w)+""")"""
                state="""(()=>{let w="""+expr+""";return w?[w.innerText.slice(-135),[...w.querySelectorAll('input')].map(e=>[e.type,e.value,e.checked]),w.querySelectorAll("button").length]:null})()"""
                row['avant']=await c.js(state)
                if row['avant'] is None:row['absent']=True;continue
                found=await c.js("""(()=>{let w="""+expr+""";let e=w.querySelector('input');if(!e||e.disabled)return false;e.scrollIntoView({block:'center',behavior:'instant'});e.focus();if(e.type=='checkbox')e.click();return true})()""")
                if not found:row['desactive']=True;continue
                if w.startswith('stMultiSelect'):
                    await key('Backspace',8);await key('Escape',27)
                elif w.startswith('stSelectbox'):
                    await key('ArrowDown',40);await asyncio.sleep(.25);await key('End',35);await key('Enter',13);await key('Escape',27)
                elif w.startswith('stSlider'):await key('ArrowRight',39)
                elif w.startswith('stRadio'):await key('ArrowRight',39)
                elif w.startswith('stNumberInput'):await key('ArrowDown',40);await key('Enter',13)
                r=await stop();await c.js(VIEW)
                row.update(apres=await c.js(state),exceptions=r['exceptions'],erreurs=r['errors'])
                row['variation']=row['avant']!=row['apres']
            except Exception as err:row['incident']=str(err)[:140]
            finally:log()
        print(slug,len(actions),flush=True)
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
