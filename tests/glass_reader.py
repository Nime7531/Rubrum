"""Slim Liquid Glass interactions in Chromium or WebKit, with synthetic laws only."""
import argparse
import os

from design_qa import ROOT, server, fixture
from playwright.sync_api import sync_playwright


def exercise(browser, url, width):
    context = browser.new_context(viewport={'width': width, 'height': 820}, has_touch=True, is_mobile=True)
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    fixture(page, url)
    assert page.evaluate("document.documentElement.dataset.theme") == 'dunkel'
    assert page.locator('#rb-primary-nav button').all_inner_texts() == ['Gesetze', 'Markierungen']
    assert page.locator('#rb-primary-nav').evaluate(
        '(e) => {const r=e.getBoundingClientRect();return r.left>=0 && r.right<=innerWidth && r.bottom<=innerHeight}'
    )
    for selector in ('.rb3-mode', '.rb-glass-star', '[aria-label="Inhaltsverzeichnis öffnen"]'):
        bounds = page.locator(selector).bounding_box()
        assert bounds and min(bounds['width'], bounds['height']) >= 44, (selector, bounds)
    toggle = page.get_by_role('button', name='Inhaltsverzeichnis öffnen')
    assert not page.locator('#toc').is_visible()
    toggle.click()
    field = page.get_by_label('Im Inhaltsverzeichnis suchen')
    assert field.evaluate('(e) => e===document.activeElement')
    field.press('Escape')
    page.wait_for_function("document.activeElement.getAttribute('aria-label')==='Inhaltsverzeichnis öffnen'")
    toggle.click()
    field.fill('§ 16')
    page.locator('#toc button.tr').filter(has_text='§ 16').click()
    page.wait_for_function("normFocus==='§ 16' && document.activeElement.matches('.rb-law-paper h2')")
    assert not page.locator('dialog[open]').count()
    star = page.get_by_role('button', name='Norm merken')
    star.click()
    assert star.get_attribute('aria-pressed') == 'true'
    assert not page.locator('.rb3-pencil').is_visible()
    page.locator('.rb3-mode').click()
    assert page.locator('.rb3-pencil').is_visible()
    palette = page.get_by_role('button', name='Pencil-Farben ein- oder ausklappen')
    palette.click()
    violet = page.locator('#rb3-palette').get_by_role('button', name='Violett')
    assert violet.is_visible()
    violet.click()
    assert not page.locator('#rb3-palette').is_visible()
    assert page.locator('.rb3-mode').get_attribute('aria-pressed')=='true'
    assert page.locator('.rb-glass-pencil-current').inner_text()=='Violett'
    page.locator('.rb3-mode').click()
    assert not page.locator('.rb3-pencil').is_visible()
    page.evaluate("""() => {
      const t=document.querySelector('#m .txt');
      const w=document.createTreeWalker(t,NodeFilter.SHOW_TEXT);let n;
      while((n=w.nextNode())&&n.length<12){}const r=document.createRange();
      r.setStart(n,2);r.setEnd(n,10);getSelection().removeAllRanges();getSelection().addRange(r);
    }""")
    page.locator('#hb').get_by_role('button', name='Violett').click()
    mark=page.locator('.rb-law-paper mark.h4')
    assert mark.count()==1
    assert mark.evaluate('(e)=>getComputedStyle(e).backgroundColor').startswith('rgba(191, 90, 242,')
    assert page.evaluate("S.marks[S.laws[0].id]['§ 16'].hl[0][2]") == 4
    page.locator('#rb-primary-nav [data-section=sum]').click()
    assert page.locator('.rb2-mark-quote strong').first.inner_text()=='Violett'
    page.locator('.rb2-mark-quote button').first.click()
    page.get_by_role('button',name='Zurück zu Markierungen',exact=True).click()
    page.wait_for_function("document.activeElement.matches('.rb2-mark-quote button')")
    assert not errors, errors
    context.close()
    print(f'PASS: {width}px toc, Escape, bookmark, Pencil state, Violet at slot 4, marked-quote focus')


if __name__ == '__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--webkit',action='store_true')
    options=args.parse_args()
    s,u=server([ROOT])
    with sync_playwright() as pw:
        browser=pw.webkit.launch() if options.webkit else pw.chromium.launch(
          executable_path=os.environ.get('CHROMIUM'),args=['--no-sandbox','--disable-dev-shm-usage'])
        for width in (280,320,810):
            exercise(browser,u,width)
        browser.close()
    s.shutdown()
