"""Piloter le navigateur D sur la base synchronisée, puis tester les accès directs."""
from socle import *
import asyncio
sys.path.insert(0,str(D))
from navigation import principal,shot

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
    assert mesures[-1]['direct'] and not mesures[-1]['reconstitue']
    for w in (420,320):
        await taille(w)
        await relever('preuve_mobile_'+str(w))
        assert mesures[-1]['direct'] and not mesures[-1]['reconstitue']
    ecrire('navigation.json',mesures)


    await taille(1440)
    pages=[]
    for num,slug in shot.PAGES:
        path='/' if num=='01' else '/'+slug
        await c.call('Page.navigate',url='http://127.0.0.1:8501'+path)
        await attendre()
        p=await c.js("""(()=>{
          const main=document.querySelector('[data-testid="stMain"]');
          return {path:location.pathname,titre:document.title,texte:main.innerText.length,
            debord:main.scrollWidth-main.clientWidth,
            erreurs:document.querySelectorAll('[data-testid="stException"],[data-testid="stAlertContentError"]').length,
            introuvable:/page not found|page introuvable/i.test(document.body.innerText)};
        })()""")
        print(slug,p,flush=True)
        pages.append(dict(page=slug,**p))
        ecrire('pages.json',pages)
    assert len(pages)==18 and len({p['path'] for p in pages})==18
    assert all(p['texte']>80 and not p['erreurs'] and not p['introuvable'] and p['path']==('/' if p['page']=='accueil' else '/'+p['page']) for p in pages)

async def etroit(c):
    vues=[]
    for largeur in (420,320):
        await c.call('Emulation.setDeviceMetricsOverride',width=largeur,height=960,deviceScaleFactor=1,mobile=False)
        for slug in ('testabilite','logistique','decision'):
            await c.call('Page.navigate',url='http://127.0.0.1:8501/'+slug)
            await asyncio.sleep(1)
            await shot.wait_rendered(c,100,settle=.8)
            v=await c.js("""(()=>{
              const main=document.querySelector('[data-testid="stMain"]');
              return {largeur:innerWidth,route:location.pathname,texte:main.innerText.length,
                debord:main.scrollWidth-main.clientWidth,
                erreurs:document.querySelectorAll('[data-testid="stException"],[data-testid="stAlertContentError"]').length,
                introuvable:/page not found|page introuvable/i.test(document.body.innerText)};
            })()""")
            print(v)
            assert v['route']=='/'+slug and v['texte']>80 and not v['erreurs'] and not v['introuvable']
            vues.append(v)
    ecrire('navigation_etroite.json',vues)

if __name__=='__main__':
    assert (PRE/'usage_apres.json').exists()
    if '--etroit' not in sys.argv:
        asyncio.run(principal(essai))
    asyncio.run(principal(etroit))
