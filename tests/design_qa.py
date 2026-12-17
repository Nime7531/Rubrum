"""Rendered Rubrum design QA. Use Python Playwright, test fixtures only.
Run CHROMIUM=/path/to/chromium python tests/design_qa.py [--screens /tmp/screens] [--baseline /tmp/old-build].
"""
import argparse
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from law_focus import ROOT, check_size

LAW = ('§ 15 Einkünfte aus Gewerbebetrieb\n(1) Die Einkünfte aus einem Gewerbebetrieb umfassen '
       'im Test mehrere Fallgruppen. Dieser Beispielsatz wird zur Prüfung des Zeilenumbruchs '
       'und der Markierungsansicht verwendet.\n(2) Der längere Folgeabsatz dient als Platzhalter.\n'
       '§ 16 Veräußerung des Betriebs\n(1) Synthetischer Text für die zweite Vorschrift.')

def server(roots):
    class Handler(SimpleHTTPRequestHandler):
        def translate_path(self, path):
            return str(roots[0] / Path(super().translate_path(path)).relative_to(self.directory))
        def do_GET(self):
            # Two releases are served from one URL. Don't let fixture mtimes act as validators.
            del self.headers['If-Modified-Since']
            return super().do_GET()
        def end_headers(self):
            self.send_header('Cache-Control', 'no-store')
            super().end_headers()
        def log_message(self, *_):
            pass
    out = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(ROOT)))
    Thread(target=out.serve_forever, daemon=True).start()
    return out, f'http://127.0.0.1:{out.server_port}/'

def fixture(page, url):
    page.goto(url + '#start')
    page.locator('#phone-search').click()
    page.locator('dialog[open]').get_by_role('button', name='Gesetz importieren', exact=True).click()
    page.locator('#mn').fill('EStG')
    page.locator('#mx').fill(LAW)
    page.locator('#mo').click()
    page.locator('.rb-law-paper').wait_for()
    page.evaluate('scrollTo(0,0)')
    page.wait_for_function('scrollY===0')

def theme(page, name):
    page.locator('#gear').click()
    page.get_by_role('radio', name={'hell':'Hell','dunkel':'Dunkel'}[name],exact=True).check()
    page.locator('#stx').click()
    page.wait_for_function("(theme) => document.documentElement.dataset.theme === theme", arg=name)

def contrast(page):
    return page.evaluate("""() => {
      const rgb = c => c.match(/[\\d.]+/g).map(Number);
      const rgba = c => { let a=rgb(c); return [a.slice(0,3),a[3]??1] };
      const lum = a => a.map(i=>{const x=i/255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
      const ratio = (a,b) => {const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
      const over = (a,b) => a[0].map((v,i)=>v*a[1]+b[i]*(1-a[1]));
      const actual = (node, base) => {
        if(!node || node===document.documentElement)return base;
        return over(rgba(getComputedStyle(node).backgroundColor),actual(node.parentElement,base));
      };
      const measure = (sel,property='color',background=null) => {
        const node=document.querySelector(sel), c=getComputedStyle(node)[property], target=background||node;
        return Math.min(...[[0,0,0],[255,255,255]].map(p=>ratio(rgb(c).slice(0,3),actual(target,p))));
      };
      const field=document.querySelector('input[type=search][role=combobox]');
      const out = {text:measure('.rb-law-paper .txt'),meta:measure('.rb2-law-caption'),nav:measure('[aria-current=page]'),
        headerIcon:measure('#phone-search'),Pencil:measure('.rb3-mode')};
      if(field) {
        out.input=measure('input[type=search][role=combobox]');
        out.fieldBorder=measure('input[type=search][role=combobox]','borderTopColor',field.parentElement);
      }
      return out;
    }""")

def inspect(browser, url, screens):
    context = browser.new_context(viewport={'width':320,'height':820}, has_touch=True, is_mobile=True, reduced_motion='reduce')
    page = context.new_page()
    fixture(page, url)
    if screens:
        page.screenshot(path=screens/'01-Rubrum-320-Hell.png', animations='disabled')
    for w in [280,320,390,430,719,720,831,832,1024,1180,1440]:
        page.set_viewport_size({'width':w,'height':820})
        check_size(page,w)
        assert not page.locator('#sb').is_visible(), w
    if screens:
        page.screenshot(path=screens/'04-Rubrum-1440-Hell.png', animations='disabled')
    page.set_viewport_size({'width':320,'height':820})
    for name in ['hell','dunkel']:
        theme(page, name)
        colors = contrast(page)
        if screens and name=='dunkel':
            page.screenshot(path=screens/'02-Rubrum-320-Dunkel.png', animations='disabled')
        page.locator('#phone-search').click()
        page.get_by_role('combobox', name='Gesetze durchsuchen').fill('EStG § 16')
        page.get_by_role('option', name='Norm EStG · § 16',exact=False).first.wait_for()
        colors.update({k:v for k,v in contrast(page).items() if k in ['input','fieldBorder']})
        if screens and name=='hell':
            page.screenshot(path=screens/'03-Rubrum-320-Suche.png', animations='disabled')
        assert all(v >= (3 if k=='fieldBorder' else 4.5) for k,v in colors.items()), (name,colors)
        print(name, {k:round(v,2) for k,v in colors.items()})
        page.keyboard.press('Escape')
        page.wait_for_function("document.activeElement.id==='phone-search'")
    page.locator('#gear').click()
    page.get_by_role('switch', name='Kopfleiste deckend anzeigen').check()
    page.wait_for_function("document.documentElement.dataset.rb22Material==='solid'")
    page.get_by_role('button',name='Leseeinstellungen',exact=True).click()
    page.get_by_label('Textvergrößerung').select_option('2')
    page.get_by_role('button',name='Schließen',exact=True).click()
    for w in (280,320,1024):
        page.set_viewport_size({'width':w,'height':820})
        check_size(page,w)
        assert not page.locator('#sb').is_visible(), w
    page.reload()
    page.wait_for_function("document.documentElement.dataset.rb22Material==='solid'")
    assert page.evaluate("parseFloat(getComputedStyle(document.querySelector('.rb-law-paper>.txt')).fontSize)") >= 35
    assert page.evaluate("getComputedStyle(document.querySelector('#rb23-app-header')).backdropFilter") == 'none'
    assert page.evaluate("getComputedStyle(document.querySelector('.rb3-mode')).transitionDuration")=='0s'
    context.close()

def upgrade(browser, base):
    roots = [base]
    s,url = server(roots)
    context = browser.new_context(viewport={'width':320,'height':820}, has_touch=True, is_mobile=True)
    page=context.new_page()
    fixture(page, url)
    page.evaluate("""async() => {S.marks[S.laws[0].id]={'§ 15':{star:true,hl:[[5,17,4]],note:'Test vor Upgrade'}};save();flushSave();await stateWrites;await navigator.serviceWorker.ready}""")
    page.wait_for_function("navigator.serviceWorker.controller")
    page.goto(url+'archiv.html#skripte')
    page.wait_for_function("navigator.serviceWorker.controller")
    page.wait_for_function("async()=>Boolean(await caches.match('archiv.html'))")
    roots[0] = ROOT
    page.goto(url+'#start')
    page.evaluate("async()=>{const registration=await navigator.serviceWorker.ready;await registration.update()}")
    page.wait_for_function("async()=>(await caches.keys()).some(k=>k.endsWith(':25')) && !(await caches.keys()).some(k=>k.endsWith(':24'))")
    # Cache cleanup may finish before the new worker claims the page.
    page.wait_for_function("async()=>{const r=await navigator.serviceWorker.ready;return r.active===navigator.serviceWorker.controller && r.active.state==='activated'}")
    page.reload()
    page.wait_for_function("getComputedStyle(document.documentElement).getPropertyValue('--rd-hit').trim()==='44px'")
    context.set_offline(True)
    page.reload()
    page.wait_for_function("document.querySelector('.rb-law-paper')")
    assert page.evaluate("S.marks[S.laws[0].id]['§ 15'].note")=='Test vor Upgrade'
    assert page.evaluate("S.marks[S.laws[0].id]['§ 15'].hl[0].slice(0,3)") == [5,17,4]
    mark = page.locator('.rb-law-paper mark.h4').first
    mark.wait_for()
    assert mark.evaluate('(e)=>getComputedStyle(e).backgroundColor').startswith('rgba(191, 90, 242,')
    page.wait_for_function("getComputedStyle(document.documentElement).getPropertyValue('--rd-hit').trim()==='44px'")
    page.goto(url+'archiv.html#skripte')
    page.get_by_role('heading',name='Skripte',exact=True).wait_for()
    context.close()
    s.shutdown()
    print('PASS: offline law data, CSS and previously cached archive survive 24 → 25')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--screens', type=Path)
    parser.add_argument('--baseline', type=Path)
    args=parser.parse_args()
    if args.screens: args.screens.mkdir(parents=True,exist_ok=True)
    s,url = server([ROOT])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage'])
        inspect(browser,url,args.screens)
        if args.baseline: upgrade(browser,args.baseline)
        browser.close()
    s.shutdown()
