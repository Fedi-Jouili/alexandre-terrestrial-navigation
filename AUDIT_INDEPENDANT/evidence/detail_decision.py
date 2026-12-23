"""Dissocier les deux composantes de la mesure exceptions du pilote initial."""
from base_audit import *
import asyncio
import navigateur as n
from tools import dashboard_screenshots as shot
assert int(os.environ["RO_AUDIT_PORT"])==n.port
def log(): save("detail_decision.json",n.pages)
n.log=log
diag=r"""(()=>{
const exc=Array.from(document.querySelectorAll('[data-testid="stException"]'));
const dlg=Array.from(document.querySelectorAll('[role="dialog"]'));
const body=document.querySelector('[data-testid=stMain]')?.innerText||'';
return {exc:exc.map(e=>({visible:!!e.offsetWidth,genre:e.innerText.match(/\b[A-Za-z]+(?:Error|Exception)\b/)?.[0]||'indéterminé',
module:e.innerText.match(/[\w]+\.py(?:", line |:)\d+/g)||[],cause:e.innerText.split('\n')[0].replace(/[A-Z]:\\[^\n]+/gi,'chemin masqué').replace(/(password|secret|token|uri|clé|mot de passe).*/gi,'détail masqué').slice(0,160)})),
dialogues:dlg.map(x=>({vu:!!x.offsetWidth,page_absente:x.innerText.includes('Page not found')})),url:location.pathname,
titre:document.querySelector('[data-testid=stMain] h1')?.innerText,plne_terminee:body.includes('PLNE terminée'),tableaux:document.querySelectorAll('[data-testid=stDataFrame]').length}
})()"""
async def run(c):
    await c.call('Emulation.setDeviceMetricsOverride',width=1440,height=1040,deviceScaleFactor=1,mobile=False)
    async def etat(etape):
        await asyncio.sleep(.6)
        state=await shot.wait_rendered(c,95,settle=.45)
        d=await c.js(diag)
        n.pages.append(dict(etape=etape,total_pilote=state['exceptions'],**d));log()
        print(etape,state['exceptions'],len(d['exc']),len(d['dialogues']),d['plne_terminee'],flush=True)
    for mode in ('direct','via_accueil'):
        await c.call('Page.navigate',url=n.url+('/decision' if mode=='direct' else '/'))
        await asyncio.sleep(1.4)
        await etat(mode)
        if mode=='via_accueil':
            ok=await c.js("""(()=>{let e=document.querySelector('[data-testid=stSidebar] a[href$="/decision"]');if(!e)return false;e.click();return true})()""")
            if not ok:break
            await etat(mode+'_decision')
        await c.js('('+shot.CLICK_MODE_JS+')("Exploration")')
        await etat(mode+'_exploration')
        ok=await c.js("""(()=>{let b=[...document.querySelectorAll('button')].find(x=>x.innerText.includes('Contrôler les deux scénarios par la PLNE'));if(!b||b.disabled)return false;b.click();return true})()""")
        if ok:
            await etat(mode+'_plne')
            await asyncio.sleep(2)
            await etat(mode+'_stabilise')
n.run=run
asyncio.run(n.main())
