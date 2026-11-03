#!/usr/bin/env python3
"""390×844 smoke test for the *actual* self-contained HTML file.

Requires: pip install playwright; playwright install chromium.
From this directory: python3 browser_smoke.py
The HTML itself requires no packages, browser extensions, or network.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

page_path=Path(__file__).with_name('index.html')
assert page_path.exists(), page_path
html=page_path.read_text(encoding='utf-8')
assert not any(x in html for x in ('src="https:', 'href="https:', 'fetch("https:')), "External runtime reference"
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':390,'height':844}, device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda e: errors.append('pageerror: '+str(e)))
    page.on('console',lambda m: errors.append('console: '+m.text) if m.type=='error' else None)
    page.set_content(html, wait_until='load')
    assert page.locator('.qcard').count()==44, "Missing question cards"
    assert page.locator('.visual svg').count()>=15, "Too few visuals"
    assert page.locator('#jump option').count()==45, "Question navigation absent"
    assert page.locator('#sourceData').count()==1 and page.locator('#solutionData').count()==1
    widths=page.evaluate('''() => ({w:innerWidth,scroll:document.documentElement.scrollWidth,
      body:document.body.scrollWidth})''')
    assert widths['w']==390 and widths['scroll']<=390 and widths['body']<=390, widths
    # No individual visible block should extend beyond the phone viewport.
    overflowing=page.evaluate('''() => [...document.querySelectorAll('article,figure,svg,.topinner,.options,.eq')]
      .filter(el=>{const r=el.getBoundingClientRect();return r.width>390.5 ||
      r.left<-.5 || r.right>390.5}).map(el=>el.tagName+'.'+el.className).slice(0,8)''')
    assert not overflowing, overflowing
    page.locator('#theme').click()
    assert page.locator('html').get_attribute('data-theme')=='dark'
    page.locator('#search').fill('2.44')
    assert page.locator('.qcard:visible').count()==1
    page.locator('#search').fill('')
    page.locator('#jump').select_option('43')
    assert page.locator('#q-2.44').is_visible()
    assert page.locator('.qcard:visible').count()==44
    assert not errors, errors
    print('PASS: 44 cards, 390×844, SVGs, no console/page errors, no overflow, dark theme, search and jump')
    browser.close()
