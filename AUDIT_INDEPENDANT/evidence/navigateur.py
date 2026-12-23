"""Parcours local via le protocole DevTools d'Edge, compatible avec le serveur jetable de isolation.py."""
from base_audit import *
import asyncio,tempfile,urllib.request,base64
from tools import dashboard_screenshots as shot
from tornado.websocket import websocket_connect
port=int(sys.argv[1]); assert port!=8501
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
    save('navigation.json',{'url':url,'navigateur':'Edge sans interface, émulation CDP','pages':pages,'actions':actions})
async def run(c):
    async def stable(s=.55,t=125):
        await asyncio.sleep(.4)
        return await shot.wait_rendered(c,t,settle=s)
    async def size(w,h):
        await c.call('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=1,mobile=False)
    async def clic(pos):
        if not pos:return False
        x,y=pos
        for tp in ('mousePressed','mouseReleased'):await c.call("Input.dispatchMouseEvent",type=tp,x=x,y=y,button="left",clickCount=1)
        return True
    async def key(k,n):
        for tp in ('keyDown','keyUp'):await c.call('Input.dispatchKeyEvent',type=tp,key=k,code=k,windowsVirtualKeyCode=n,nativeVirtualKeyCode=n)
    async def interact(w):
        wid,kind,lab,visible,disabled=w
        if not visible or disabled:return 'masqué ou désactivé'
        x='[...document.querySelectorAll("[data-ro]")].find(e=>e.dataset.ro==='+json.dumps(wid)+')'
        if kind in ('stSelectbox','stMultiSelect','stMultiselect'):
            sel='[data-baseweb=select] div'
        elif kind=='stNumberInput':sel='button:last-child'
        elif kind in ('stSlider','stSelectSlider'):sel='[role=slider]'
        elif kind=='stTextInput':sel='input'
        elif kind in ('stRadio',):sel='[role=radiogroup] label'
        elif kind in ('stCheckbox','stToggle'):sel='label'
        else:sel='button'
        pos=await c.js("""(()=>{let w="""+x+"""; if(!w)return null;
          let a=[...w.querySelectorAll("""+json.dumps(sel)+""")],e=a[0];
          if(w.dataset.testid==='stRadio')e=a.find(l=>!l.querySelector(':checked'))||e;
          if(!e||e.disabled)return null;
          e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});let b=e.getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2]})()""")
        if not await clic(pos):return 'cible absente'
        if kind in ('stSelectbox','stMultiSelect','stMultiselect'):
            await asyncio.sleep(.32)
            p=await c.js("""(()=>{let v=[...document.querySelectorAll('[role=option]')],e=v.find(x=>x.getAttribute('aria-selected')!=='true'&&x.getAttribute('aria-disabled')!=='true');if(!e)return null;
              e.scrollIntoView({block:'nearest'});let b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()""")
            if not await clic(p):
                await key('Escape',27);return 'menu sans cible'
            await key('Escape',27)
        elif kind in ('stSlider','stSelectSlider'):await key('ArrowRight',39)
        elif kind=='stTextInput':
            await c.call('Input.insertText',text='a');await key('Enter',13)
        return 'action envoyée'
    async def act(slug,w,tab):
        start=time.monotonic()
        r=dict(page=slug,onglet=tab,widget=w[0])
        try:
            r['etat']=await interact(w)
            if r['etat']=='action envoyée':
                state=await stable(.45)
                r.update(erreurs=state['errors'],exceptions=state['exceptions'])
                if 'Button' in w[1]:
                    view=await c.js(VIEW);r['lecture']=view['textes']
        except Exception as exc:r['incident']=str(exc)[:240]
        r['secondes']=round(time.monotonic()-start,2)
        actions.append(r);log()
    async def explore(slug):
        view=await c.js(VIEW)
        tabs=view['tabs'] or [''];done=set()
        for tab in tabs:
            if tab:
                await c.js('('+shot.CLICK_TAB_JS+')('+json.dumps(tab)+')')
                await asyncio.sleep(.45)
                actions.append(dict(page=slug,onglet=tab,etat='onglet',actif=await c.js("""[...document.querySelectorAll('[role=tab][aria-selected=true]')].map(x=>x.innerText)""")))
            await c.js("""[...document.querySelectorAll('[data-testid=stMain] details:not([open]) summary')].filter(x=>x.offsetWidth).forEach(x=>x.click())""")
            await asyncio.sleep(.35)
            # Les commandes d'écriture ne sont exercées que sur l'instance jetable.
            for phase in range(3):
                v=await c.js(VIEW)
                ws=[w for w in v['widgets'] if w[3] and not w[4] and w[0] not in done]
                if phase==0:ws=[w for w in ws if 'Button' in w[1]]
                if phase>0:ws=[w for w in ws if 'Button' not in w[1]]
                for w in ws:
                    done.add(w[0])
                    await act(slug,w,tab)
            log()
    await size(1480,990)
    await c.call('Page.navigate',url=url+'/');await asyncio.sleep(1.2)
    await stable()
    for num,slug in shot.PAGES:
        try:
            t=time.monotonic()
            info=await shot.capture(c,url+'/'+('' if num=='01' else slug),dest/(num+'_'+slug+'.png'),1440,'Présentation',170,12500)
            info['secondes_avec_stabilisation']=round(time.monotonic()-t,2)
            await size(1440,1000);await asyncio.sleep(.4)
            info['bureau']=await c.js(VIEW)
            await size(420,920);await asyncio.sleep(.55)
            info['mobile']=await c.js(VIEW)
            await size(1440,1000);await asyncio.sleep(.45)
            pages.append(dict(page=slug,**info));log()
            print(slug,info["drawn"],info["exceptions"],len(info["bureau"]["widgets"]),flush=True)
        except Exception as exc:
            pages.append(dict(page=slug,incident=str(exc)[:220]));log()
    for w,n in ((1440,'civil'),(420,'mobile')):
        try:
            st=await shot.capture(c,url+'/cartographie',dest/('18_'+n+'.png'),w,'Présentation',185,11500,'Transport civil')
            pages.append(dict(page=n,**st,detail=await c.js(VIEW)));log()
        except Exception as exc:pages.append(dict(page=n,incident=str(exc)[:230]));log()
    for num,slug in sorted(shot.PAGES,key=lambda p:p[0] not in ('16','17','18','04','06')):
        try:
            await size(1440,1010)
            await c.call('Page.navigate',url=url+'/'+('' if num=='01' else slug))
            await asyncio.sleep(1)
            await stable()
            if num=='01':
                for mode in ('Exploration','Présentation'):
                    ok=await c.js('('+shot.CLICK_MODE_JS+')('+json.dumps(mode)+')')
                    info=await stable()
                    actions.append(dict(page=slug,etat='mode',mode=mode,clic=ok,exceptions=info['exceptions']))
            await explore(slug)
            print("Interactions",slug,len(actions),flush=True)
        except Exception as exc:actions.append(dict(page=slug,incident=str(exc)[:200]));log()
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
