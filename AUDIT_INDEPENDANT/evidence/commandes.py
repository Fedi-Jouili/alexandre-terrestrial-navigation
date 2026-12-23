"""Contrôles Exploration sur la SEULE instance temporaire. Les entrées HTML sont relues après rendu."""
import navigateur as n
from base_audit import *
import asyncio
from tools import dashboard_screenshots as shot
def log():save('commandes.json',{'pages':n.pages,'actions':n.actions})
n.log=log
assert int(lire(E/'isolation_commandes.json')['port_interface'])==n.port!=8501
async def test(c):
    async def stable():
        await asyncio.sleep(.5)
        return await shot.wait_rendered(c,155,settle=.39)
    async def key(k,num):
        for t in ('keyDown','keyUp'):await c.call('Input.dispatchKeyEvent',type=t,key=k,code=k,windowsVirtualKeyCode=num,nativeVirtualKeyCode=num)
    async def read(w):
        await c.js(n.VIEW)
        return await c.js("""(()=>{let w=[...document.querySelectorAll('[data-ro]')].find(e=>e.dataset.ro==="""+json.dumps(w[0])+""");if(!w||!w.offsetWidth)return null;
        return [w.innerText.slice(-135),...[...w.querySelectorAll("input")].map(e=>[e.type,e.value,e.checked,e.getAttribute('aria-valuenow')])]})()""")
    async def exec_widget(w):
        sel={'stMultiSelect':'input[role=combobox],input','stSelectbox':'input[role=combobox],input','stCheckbox':'input','stToggle':'input','stRadio':'input:not(:checked)','stSlider':'input','stSelectSlider':'input','stTextInput':'input','stNumberInput':'input'}.get(w[1],'button')
        el="""[...document.querySelectorAll('[data-ro]')].find(e=>e.dataset.ro==="""+json.dumps(w[0])+""")?.querySelector("""+json.dumps(sel)+""")"""
        result=await c.js("""(()=>{let e="""+el+""";if(!e||e.disabled)return false;e.scrollIntoView({block:'center',behavior:'instant'});e.focus();if(e.tagName=='BUTTON'||['checkbox','radio'].includes(e.type))e.click();return true})()""")
        if not result:return 'absent ou inactif'
        if w[1] in ('stMultiSelect','stMultiselect','stSelectbox'):
            await key('ArrowDown',40);await asyncio.sleep(.28)
            await key('ArrowDown',40);await key('Enter',13);await key('Escape',27)
        elif w[1] in ('stSlider','stSelectSlider'):
            await key('ArrowRight',39)
        elif w[1]=='stNumberInput':
            await key('ArrowUp',38);await key('Enter',13)
        elif w[1]=='stTextInput':
            await c.call('Input.insertText',text='a');await key('Enter',13)
        return 'envoyée'
    await c.call('Emulation.setDeviceMetricsOverride',width=1440,height=1040,deviceScaleFactor=1,mobile=False)
    for slug in ('decision','cartographie','laboratoire','neo4j','contexte','atlas','e1','e2','incertitude','testabilite','armee','episodes','logistique','donnees','modele','couplage','conclusions','accueil'):
        try:
            await c.call('Page.navigate',url=n.url+'/'+('' if slug=='accueil' else slug))
            await asyncio.sleep(1.1);await stable()
            mode=await c.js('('+shot.CLICK_MODE_JS+')("Exploration")')
            await stable()
            v=await c.js(n.VIEW)
            n.pages.append(dict(page=slug,exploration=mode,vue=v));log()
            tabs=v['tabs'] or ['']
            done=set()
            for tab in tabs:
                if tab:
                    await c.js('('+shot.CLICK_TAB_JS+')('+json.dumps(tab)+')')
                    await asyncio.sleep(.55)
                await c.js("""[...document.querySelectorAll('[data-testid=stMain] details:not([open]) summary')].filter(x=>x.offsetWidth).forEach(x=>x.click())""")
                await asyncio.sleep(.4)
                for phase in range(4):
                    v=await c.js(n.VIEW)
                    ws=[w for w in v['widgets'] if w[3] and w[0] not in done and (phase or 'Button' in w[1])]
                    for w in ws:
                        done.add(w[0]);start=time.monotonic()
                        r=dict(page=slug,onglet=tab,widget=w[0]);n.actions.append(r)
                        try:
                            r['avant']=await read(w)
                            if r['avant'] is None:r['etat']='hors vue';continue
                            r['etat']=await exec_widget(w)
                            state=await stable()
                            r.update(exceptions=state['exceptions'],erreurs=state['errors'],apres=await read(w))
                            r['variation']=r['apres']!=r['avant']
                            if not r['variation'] and w[1]=='stSlider':
                                await key('ArrowLeft',37);await stable()
                                r.update(apres=await read(w));r['variation']=r['apres']!=r['avant']
                            if 'Button' in w[1]:
                                r['messages']=(await c.js(n.VIEW))['textes']
                                r['dynamique']=await c.js("""[...document.querySelectorAll('[data-testid=stCaptionContainer]')].map(x=>x.innerText).filter(x=>x.includes("état actuel jour"))""")
                        except Exception as err:r['incident']=str(err)[:170]
                        finally:r['secondes']=round(time.monotonic()-start,2);log()
            print(slug,len(n.actions),flush=True)
        except Exception as err:n.actions.append(dict(page=slug,incident=str(err)[:170]));log()
n.run=test
asyncio.run(n.main())
