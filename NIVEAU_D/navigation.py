"""Essai en lecture seule du dashboard local avec un profil navigateur vierge."""
import asyncio
import base64
import json
import subprocess
import tempfile
import urllib.request
from tornado.websocket import websocket_connect
from etat_d import D, ecrire
from tools import dashboard_screenshots as shot


async def essai(c):
    mesures=[]
    async def attendre():
        await asyncio.sleep(1)
        await shot.wait_rendered(c,100,settle=.7)

    async def touche(key,code):
        for mode in ('rawKeyDown','keyUp'):
            await c.call('Input.dispatchKeyEvent',type=mode,key=key,code=key,windowsVirtualKeyCode=code)
        await asyncio.sleep(.3)

    async def relever(nom):
        await attendre()
        etat=await c.js("""(()=>{
          const main=document.querySelector('[data-testid="stMain"]'), t=main.innerText;
          const zones=[...main.querySelectorAll('div[role="region"][tabindex="0"]')];
          const tab=zones.find(e=>e.innerText.includes('Segments dans l’ordre'));
          return {largeur:innerWidth,debord:main.scrollWidth-main.clientWidth,
            erreurs:document.querySelectorAll('[data-testid="stException"], [data-testid="stAlertContentError"]').length,
            source_archive:t.includes('Étapes et climat extraits'),direct:t.includes('Étapes et climat lus dans Neo4j'),
            reconstitue:t.includes('Heures absentes de Neo4j'),duree:t.includes('durée nominale de'),
            defilement:tab?.scrollWidth>tab?.clientWidth, sources:t.includes('Origine et statut des segments'),
            exposition:t.includes('après arrondi au centième'),controle:t.includes('retrouvent l’arrivée'),
            segments:tab?.querySelectorAll('tbody tr').length||0,tableau:tab?.getAttribute('aria-label')||'',
            alerte:t.includes('Détail indisponible'),choix:t.includes('Expliquer le coût')};
        })()""")
        print(nom,etat,flush=True)
        mesures.append(dict(vue=nom,**etat))
        assert etat['erreurs']==0 and etat['debord']<=1 and etat['choix']
        if nom!='avant':
            assert etat['segments'] and etat['duree'] and etat['exposition'] and etat['controle'] and not etat['alerte']
            assert etat['sources'] and (etat['largeur']>420 or etat['defilement'])
            await c.js("""(()=>{const e=document.querySelector('.st-key-preuve_civile');
                if(e)e.scrollIntoView({block:'start'});})()""")
            await asyncio.sleep(.6)
            png=await c.call("Page.captureScreenshot",format="png",captureBeyondViewport=False)
            (D/(nom+'.png')).write_bytes(base64.b64decode(png['data']))

    async def taille(w):
        await c.call('Emulation.setDeviceMetricsOverride',width=w,height=1040,deviceScaleFactor=1,mobile=False)

    await taille(1440)
    await c.call('Page.navigate',url='http://127.0.0.1:8501/cartographie?vue=civil')
    await relever('avant')
    assert not mesures[0]['segments']
    actif=await c.js("""(()=>{const e=document.querySelector('.st-key-preuve_civile input')||
        [...document.querySelectorAll('input[type=checkbox]')].find(x=>x.closest('label')?.innerText.includes('Expliquer'));
        if(!e)return false; e.focus();return document.activeElement===e})()""")
    assert actif
    await touche(' ',32)
    await relever('preuve_archive')
    assert mesures[-1]['source_archive'] and 'Étape 1' in mesures[-1]['tableau']
    ouvert=await c.js("""(()=>{const e=[...document.querySelectorAll('input[role=combobox]')].find(
        e=>e.getAttribute('aria-label')?.includes('Étape du parcours'));
        if(!e)return false;e.focus();return true})()""")
    assert ouvert
    await touche('ArrowDown',40)
    await touche('ArrowDown',40)
    await touche('Enter',13)
    await relever('preuve_choix')
    assert mesures[-1]['tableau']!=mesures[1]['tableau']
    assert await c.js("""(()=>{const b=[...document.querySelectorAll('button')].find(
           x=>x.innerText.includes('Calculer A et B'));if(!b)return false;b.focus();return true})()""")
    await touche(' ',32)
    await relever('preuve_directe')
    assert mesures[-1]['direct'] and mesures[-1]['reconstitue']
    for w in (420,320):
        await taille(w)
        await relever('preuve_mobile_'+str(w))
        assert mesures[-1]['direct']
    ecrire('navigation.json',mesures)


async def principal(test=essai):
    port=shot.free_port()
    with tempfile.TemporaryDirectory(prefix='controle_d_',ignore_cleanup_errors=True) as profil:
        proc=subprocess.Popen([shot.find_browser(None),'--headless=new',f'--remote-debugging-port={port}',
             f'--user-data-dir={profil}','--no-first-run','--no-default-browser-check','--disable-gpu',
             '--disable-background-networking','--disable-sync','--force-device-scale-factor=1','about:blank'],
             stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            for _ in range(90):
                try:
                    tabs=json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json/list',timeout=2))
                    page=next(t for t in tabs if t['type']=='page' and not t['url'].startswith('edge://'))
                    break
                except (OSError,StopIteration):
                    await asyncio.sleep(.4)
            else:
                raise RuntimeError('Navigateur local non disponible')
            ws=await websocket_connect(page['webSocketDebuggerUrl'],max_message_size=128*1024**2)
            c=shot.CDP(ws)
            await c.call('Page.enable')
            await c.call('Runtime.enable')
            await test(c)
            await c.call('Browser.close')
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)


if __name__=='__main__':
    asyncio.run(principal())
