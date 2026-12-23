from base_audit import *
import navigateur as n, asyncio
from tools import dashboard_screenshots as shot
assert int(lire(E/'isolation_commandes.json')['port_interface'])==n.port!=8501
def log():save('exception_ui.json',n.pages)
n.log=log
async def run(c):
    await c.call('Emulation.setDeviceMetricsOverride',width=1440,height=1020,deviceScaleFactor=1,mobile=False)
    for k in ['decision','cartographie','laboratoire']:
        await c.call('Page.navigate',url=n.url+'/'+k)
        await asyncio.sleep(2)
        await shot.wait_rendered(c,60)
        for et in (['Présentation','Exploration','PLNE'] if k=='decision' else ['Exploration']):
            if et=='PLNE':
                await c.js("""[...document.querySelectorAll('button')].find(x=>x.innerText.includes('Contrôler les deux'))?.click()""")
            else:await c.js('('+shot.CLICK_MODE_JS+')('+json.dumps(et)+')')
            await asyncio.sleep(2)
            await shot.wait_rendered(c,90)
            await asyncio.sleep(1)
            ex=await c.js("""[...document.querySelectorAll('[data-testid=stException]')].map(x=>x.innerText.slice(0,1800))""")
            n.pages.append(dict(page=k,mode=et,exceptions=ex));log();print(k,et,[x[:100] for x in ex],flush=True)
n.run=run
asyncio.run(n.main())
