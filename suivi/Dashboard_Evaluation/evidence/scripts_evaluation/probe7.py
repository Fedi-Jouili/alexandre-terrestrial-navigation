import asyncio, sys, json, base64
sys.path.insert(0, r"C:\Users\MSI\AppData\Local\Temp\claude\s\650386475514\scratchpad")
from drv import Session, click_map_event
async def main():
    async with Session() as s:
        await s.goto("cartographie")
        await s.cdp.js("""(() => { window.__errs = []; window.addEventListener("error", e => window.__errs.push(String(e.message))); window.addEventListener("unhandledrejection", e => window.__errs.push("rej " + String(e.reason))); const ce = console.error; console.error = function() { window.__errs.push([...arguments].map(String).join(" ").slice(0, 400)); return ce.apply(this, arguments); }; const cw = console.warn; console.warn = function() { window.__errs.push("W " + [...arguments].map(String).join(" ").slice(0, 300)); return cw.apply(this, arguments); }; return true; })()""")
        await s.cdp.js("""(() => { window.__sent = []; const W = window.WebSocket; const orig = W.prototype.send; W.prototype.send = function(d) { try { window.__sent.push(typeof d === 'string' ? d.length : (d.byteLength || d.size || 0)); } catch(e) {} return orig.apply(this, arguments); }; return true; })()""")
        await s.cdp.js("""(() => { const p = [...document.querySelectorAll('.js-plotly-plot')].find(p => p._fullLayout && p._fullLayout.map); window.__evts = []; ['plotly_selected','plotly_click'].forEach(n => p.on(n, e => window.__evts.push(n))); return true; })()""")
        pos, st = await click_map_event(s, "E12")
        for k in range(2):
            await asyncio.sleep(1.5)
            print(k, await s.cdp.js("JSON.stringify({errs: window.__errs, sent: window.__sent, evts: window.__evts, fiche: (window.__ev.widget('stSelectbox','fiche')||{querySelector:()=>({value:null})}).querySelector('input').value, script: document.querySelector('[data-testid=stApp]').getAttribute('data-test-script-state')})"))
asyncio.run(main())
