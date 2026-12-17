"""Law-focus browser regression checks. Run with Python Playwright, Chromium and reportlab.
Set CHROMIUM to a system Chromium path if the Playwright browser is unavailable."""
import argparse
import base64
import hashlib
import io
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
LAW = '§ 1 Steuerpflicht\n(1) ' + 'Ein wichtiger Beispielsatz zur Steuerpflicht. ' * 135 + '\n§ 2 Umfang\n(1) Der Umfang der Einkünfte wird bestimmt.'
OLD_HASH = '6495fd6d40799330e9cc3f837f7c2aa94a97c8ab42eca79574cb2ed20bf5e730'


def check_size(page, width):
    assert page.evaluate('document.documentElement.scrollWidth') == width
    for selector in ('#rb-primary-nav [data-section=read]', '#rb-primary-nav [data-section=sum]', '#phone-search', '#gear'):
        size = page.locator(selector).bounding_box()
        assert size and min(size['width'], size['height']) >= 44, (selector, size)
    assert not page.locator('#timer-nav').is_visible()
    assert not page.locator('#q').is_visible()
    assert page.locator('#rb-primary-nav button').all_inner_texts() == ['Gesetze', 'Markierungen']
    assert page.locator('#rb-primary-nav').evaluate("(e)=>getComputedStyle(e).position") == ('fixed' if width <= 600 else 'static')
    nav=page.locator('#rb-primary-nav').bounding_box()
    assert nav['x']>=0 and nav['x']+nav['width']<=width+1, nav
    if page.locator('.rb3-mode').count():
        active=page.locator('.rb3-mode').get_attribute('aria-pressed') == 'true'
        for selector in ('.rb3-mode', '.rb3-choose', '.rb3-undo') if active else ('.rb3-mode',):
            box = page.locator(selector).bounding_box()
            assert box and min(box['width'],box['height'])>=44,(selector,box)



def layout_and_marks(browser, url, width, dark, unavailable=None):
    context = browser.new_context(viewport={'width': width, 'height': 820}, has_touch=True, is_mobile=width<500, color_scheme='dark' if dark else 'light')
    context.add_init_script("if(window.Touch)Object.defineProperty(Touch.prototype,'touchType',{get(){return 'direct'},configurable:true})")
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url + '#start')
    page.locator('#phone-search').click()
    assert page.locator('dialog[open] [role=status]').inner_text()=='Noch kein Gesetz importiert.'
    page.locator('dialog[open]').get_by_role('button', name='Gesetz importieren', exact=True).click()
    page.get_by_role('link', name='Gesetzestexte bei Gesetze im Internet').wait_for()
    page.locator('#mn').fill('EStG')
    page.locator('#mx').fill(LAW)
    page.locator('#mo').click()
    page.locator('#m .rb-law-paper').wait_for()
    check_size(page, width)
    page.evaluate('scrollTo(0,0)')
    assert page.get_by_role('button', name='Gesetzesbibliothek', exact=True).first.is_visible()
    if width < 720:
        assert not page.get_by_role('button', name='Zwei Vorschriften vergleichen', exact=True).is_visible()
    else:
        page.get_by_role('button', name='Zwei Vorschriften vergleichen', exact=True).click()
        page.locator('dialog[open] input[type=search]').fill('§ 2')
        page.locator('dialog[open] [role=option]').filter(has_text='EStG · § 2').first.click()
        page.locator('#rb2-secondary-scroll').wait_for()
        page.set_viewport_size({'width': 320, 'height': 820})
        page.locator('#rb2-secondary-scroll').wait_for(state='detached')
        check_size(page, 320)
        page.set_viewport_size({'width': width, 'height': 820})
        page.locator('#rb2-secondary-scroll').wait_for()
        page.get_by_role('button', name='Zweite Ansicht einklappen').click()
    page.locator('#phone-search').click()
    page.locator('dialog[open] input[type=search]').fill('EStG § 2')
    page.locator('dialog[open] [role=option]').filter(has_text='EStG · § 2').first.click()
    page.wait_for_function("normFocus==='§ 2' && document.activeElement.matches('.rb-law-paper h2')")
    assert page.locator('.rb-law-paper').first.get_attribute('data-k') == '§ 2'
    # Native dialog dismissal returns to the opener; Enter hands off to the norm.
    page.locator('#phone-search').click()
    page.locator('dialog[open] input[type=search]').press('Escape')
    page.wait_for_function("!document.querySelector('dialog[open]') && document.activeElement.id==='phone-search'")
    page.locator('#phone-search').click()
    page.locator('dialog[open] input[type=search]').fill('EStG § 1')
    page.locator('dialog[open] input[type=search]').press('Enter')
    page.wait_for_function("normFocus==='§ 1' && document.activeElement.matches('.rb-law-paper h2')")
    page.locator('#phone-search').click()
    page.locator('dialog[open] input[type=search]').fill('EStG § 2')
    page.locator('dialog[open] input[type=search]').press('Enter')
    page.wait_for_function("normFocus==='§ 2' && document.activeElement.matches('.rb-law-paper h2')")
    page.locator('#m .txt').first.scroll_into_view_if_needed()
    page.evaluate("""() => {const w=document.createTreeWalker(document.querySelector('#m .txt'),NodeFilter.SHOW_TEXT);let t;while((t=w.nextNode())&&t.length<=10){}if(!t)throw Error('Kein markierbarer Text');const r=document.createRange();r.setStart(t,1);r.setEnd(t,9);getSelection().removeAllRanges();getSelection().addRange(r)}""")
    page.locator('#hb button[aria-label="Gelb"]').click()
    page.locator('.rb-law-paper mark').first.wait_for()
    page.locator('#rb-primary-nav [data-section=sum]').click()
    page.locator('.rb-focus-mark-options > summary').click()
    page.locator('.rb-focus-mark-options select[aria-label="Markierungskategorie filtern"]').select_option('0')
    page.locator('.rb2-mark-quote [data-mark-ref]').first.click()
    page.locator('.rb-law-paper mark').first.wait_for()
    assert 'stelle=' in page.url
    page.get_by_role('button', name='Zurück zu Markierungen', exact=True).click()
    assert page.locator('.rb-focus-mark-options').evaluate('(e)=>e.open')
    assert page.locator('.rb-focus-mark-options select[aria-label="Markierungskategorie filtern"]').input_value() == '0'
    assert page.locator('.rb2-mark-quote [data-mark-ref]').first.count() == 1
    page.locator('.rb2-mark-quote [data-mark-ref]').first.click()
    deep = page.url
    page.evaluate("""async() => {await navigator.serviceWorker.ready;await new Promise(r=> navigator.serviceWorker.controller?r():navigator.serviceWorker.addEventListener('controllerchange',r,{once:true}))}""")
    if unavailable is None:
        context.set_offline(True)
    else:
        unavailable[0]=True
    try:
        page.reload()
    finally:
        if unavailable is not None:
            unavailable[0]=False
    assert page.locator('.rb-law-paper mark').first.count() == 1
    assert 'stelle=' in deep
    assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--rd-hit').trim()")== '44px'
    page.goto(url+'#start')
    page.wait_for_function("normFocus==='§ 2'")
    assert page.locator('.rb-law-paper').first.get_attribute('data-k') == '§ 2'
    check_size(page, width)
    assert not errors, errors
    context.close()


def pencil_and_archive(browser, url):
    context = browser.new_context(viewport={'width':320,'height':820},has_touch=True,is_mobile=True)
    context.add_init_script("if(window.Touch)Object.defineProperty(Touch.prototype,'touchType',{get(){return 'direct'},configurable:true})")
    page = context.new_page()
    page.goto(url+'archiv.html#lesen')
    buf=io.BytesIO()
    pdf=Canvas(buf);pdf.drawString(55,700,'Archiv-Testskript');pdf.showPage();pdf.save()
    page.evaluate("""async ([text,encoded])=>{ini();S.laws.push({id:'estg',name:'EStG',paras:parse(text)});cur='estg';normFocus='§ 1';S.marks.estg={'§ 1':{star:false,hl:[],note:'Bestehende Gesetzesnotiz'}};save();await skAdd([new File([Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))],'Alt.pdf',{type:'application/pdf'})]);const id=S.scripts[0].id;await sdb('put',inkKey(id),{pages:{1:[{id:'p1',kind:'pen',color:'#003030',width:2,points:[[1,1],[5,5]]}]},sheets:{},links:{},ocr:{}});flushSave();await stateWrites}""",[LAW,base64.b64encode(buf.getvalue()).decode()])
    page.goto(url+'#start')
    page.locator('.rb-law-paper').first.wait_for()
    assert page.evaluate("S.marks.estg['§ 1'].note")=='Bestehende Gesetzesnotiz'
    assert page.locator('.rb3-mode').get_attribute('aria-pressed') == 'false'
    assert not page.locator('.rb3-pencil').is_visible()
    page.locator('.rb3-mode').click()
    assert page.locator('.rb3-pencil').is_visible()
    page.get_by_role('button',name='Pencil-Farben ein- oder ausklappen').click()
    page.locator('.law-pencil button[aria-label="Grün"]').click()
    assert page.locator('.rb3-mode').get_attribute('aria-pressed') == 'true'
    assert page.locator('.rb3-mode').inner_text() == 'Pencil markieren · Grün'
    assert not page.locator('#rb3-palette').is_visible()

    page.evaluate('scrollTo(0,480)')
    page.wait_for_timeout(200)
    point=page.evaluate("""() => {for(let y=230;y<innerHeight-100;y+=6){for(const x of [38,55,72]){if(document.elementFromPoint(x,y)?.closest('#m .txt'))return [x,y]}}}""")
    assert point
    x,y=point
    cdp=context.new_cdp_session(page)
    def pen(kind, xx):
        cdp.send('Input.dispatchMouseEvent',{'type':kind,'pointerType':'pen','x':xx,'y':y,'button':'left','buttons':int(kind!='mouseReleased'),'force':0.5})
    pen('mousePressed',x)
    for dx in range(10,110,10):pen('mouseMoved',x+dx)
    pen('mouseReleased', x+110)
    page.wait_for_timeout(300)
    assert page.evaluate("S.marks.estg['§ 1'].hl.length")==1
    assert page.locator('#rb3-mark-feedback').text_content() == 'Markierung gesetzt: Grün'
    assert page.locator('.rb3-undo').is_enabled()
    page.locator('.rb3-undo').click()
    assert page.evaluate("S.marks.estg['§ 1'].hl.length")==0
    page.evaluate('scrollTo(0,480)')
    page.wait_for_timeout(160)
    point=page.evaluate("() => {for(let y=230;y<innerHeight-100;y+=6)if(document.elementFromPoint(55,y)?.closest('#m .txt'))return [55,y]}")
    x,y=point
    pen('mousePressed',x)
    for dx in range(10,110,10):pen('mouseMoved',x+dx)
    pen('mouseReleased', x+110)
    assert page.evaluate("S.marks.estg['§ 1'].hl.length")==1
    y_before=page.evaluate('scrollY')
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':140,'y':620,'id':1}]})
    for i in range(1,14):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':140,'y':620-16*i,'id':1}]})
        page.wait_for_timeout(14)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    page.wait_for_timeout(400)
    assert page.evaluate('scrollY')>y_before+120
    assert page.evaluate("S.marks.estg['§ 1'].hl.length")==1
    result=page.evaluate("""async()=>{flushSave();await stateWrites;const backup=await mkAll(),check=await verifyFullExport(backup);const parsed=await readBackup(backup);setDataBusy(true);const before=JSON.parse(JSON.stringify(S));let ok;try{ok=await replaceData(parsed)}catch(e){const changed=Object.keys(S).filter(k=>JSON.stringify(S[k])!==JSON.stringify(before[k]));throw Error(e.message+' Geändert: '+changed.map(k=>[k,JSON.stringify(before[k]).slice(0,200),JSON.stringify(S[k]).slice(0,200)]).join(';'))}finally{setDataBusy(false)}const id=S.scripts[0].id;return {ok,check,pdf:(await sdb('get',id)).blob.size,ink:(await sdb('get',inkKey(id))).pages[1].length,note:S.marks.estg['§ 1'].note,marks:S.marks.estg['§ 1'].hl.length}}""")
    assert result['ok'] and result['check']['ok'] and result['pdf']>100 and result['ink']==1 and result['marks']==1 and result['note']=='Bestehende Gesetzesnotiz', result
    page.locator('#gear').click()
    page.get_by_role('link',name='Alte Arbeitsbereiche öffnen').click()
    page.wait_for_url('**/archiv.html#skripte')
    assert page.get_by_role('heading',name='Skripte',exact=True).is_visible()
    assert 'Alt.pdf' in page.locator('#m').inner_text() or 'Alt' in page.locator('#m').inner_text()
    context.set_offline(True)
    page.reload()
    assert page.get_by_role('heading',name='Skripte',exact=True).is_visible()
    context.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--url')
    parser.add_argument('--webkit', action='store_true')
    args=parser.parse_args()
    assert hashlib.sha256((ROOT/'archiv.html').read_bytes()).hexdigest()==OLD_HASH
    unavailable=[False]
    class TestServer(SimpleHTTPRequestHandler):
        def do_GET(self):
            if unavailable[0]:
                self.send_error(503, 'Simulated network outage')
            else:
                super().do_GET()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(TestServer,directory=ROOT))
    Thread(target=server.serve_forever,daemon=True).start()
    url=args.url or f'http://127.0.0.1:{server.server_port}/'
    with sync_playwright() as pw:
        browser=pw.webkit.launch() if args.webkit else pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage'])
        for width,dark in [(280,False),(320,False),(375,True),(810,False)]:
            layout_and_marks(browser,url,width,dark,unavailable if args.webkit and not args.url else None)
            print(f'PASS: {width}px, search, tracking, mark filter, offline')
        if not args.webkit:
            pencil_and_archive(browser,url)
            print('PASS: narrow Pencil and finger scroll, archive, full export and restore with legacy PDF + ink')
        browser.close()
    server.shutdown()


if __name__=='__main__':
    main()
