"""Exercer les filtres du catalogue local avec un profil vierge."""
import asyncio
import base64
from etat_d import D, lire, ecrire
from navigation import principal


async def catalogue(c):
    await c.call('Emulation.setDeviceMetricsOverride',width=1320,height=900,deviceScaleFactor=1,mobile=False)
    await c.call('Page.navigate',url=(D/'index_archives.html').as_uri())
    for _ in range(30):
        if await c.js("!!document.querySelector('#compteur')?.textContent"):
            break
        await asyncio.sleep(.25)
    async def compteur():
        return await c.js("document.querySelectorAll('li:not([hidden])').length")
    b=lire(D/'inventaire.json')
    resultats={'affichage':await compteur()}
    assert resultats['affichage']==b['pieces']
    await c.js("document.querySelector('#mot').focus()")
    await c.call('Input.insertText',text='Defense_Demonstration')
    resultats['demonstrations']=await compteur()
    assert resultats['demonstrations']>=2
    await c.js("""(()=>{let s=document.querySelector('#fam');s.value='Démonstration initiale';
        s.dispatchEvent(new Event('input',{bubbles:true}));})()""")
    resultats['selection']=await compteur()
    assert resultats['selection']==1
    await c.js("document.querySelector('button[type=reset]').click()")
    await asyncio.sleep(.3)
    assert await compteur()==b['pieces']
    png=await c.call("Page.captureScreenshot",format="png",captureBeyondViewport=False)
    (D/'catalogue.png').write_bytes(base64.b64decode(png['data']))
    await c.js("document.querySelector('#copie').click()")
    resultats['copies']=await compteur()
    assert resultats['copies']==b['pieces_identiques']
    await c.call('Emulation.setDeviceMetricsOverride',width=320,height=920,deviceScaleFactor=1,mobile=False)
    await asyncio.sleep(.3)
    resultats['debord_320']=await c.js("document.documentElement.scrollWidth-innerWidth")
    print(resultats)
    assert resultats['debord_320']<=1
    ecrire('navigation_index.json',resultats)


if __name__=='__main__':
    asyncio.run(principal(catalogue))
