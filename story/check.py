"""Check the illustrated story without Blender or any downloads."""
from base64 import b64decode
from pathlib import Path
import argparse
import re
import tempfile
from PIL import Image
from book import docs, make, page_data

def check(browser=False,channel=None):
    pages=page_data()
    keys=[p['key'] for p in pages]
    assert keys==[p.stem for p in sorted((docs/'story').glob('*.jpg'))]
    gallery=(docs/'README.md').read_text(encoding='utf8')
    widths=set()
    for page in pages:
        name='story/'+page['key']+'.jpg'
        assert page['alt'] and page['title'] and page['details'] and name in gallery,name
        with Image.open(docs/name) as im:
            assert im.format=='JPEG' and im.mode=='RGB' and im.height==im.width*2,name
            widths.add(im.width)
            im.verify()
    assert len(widths)==1
    with tempfile.TemporaryDirectory() as tmp:
        packed=Path(tmp)/'Notebook.html'
        make(packed)
        content=packed.read_text(encoding='utf8')
        copies=re.findall('data:image/jpeg;base64,([A-Za-z0-9+/=]+)',content)
        assert len(copies)==len(pages)
        for key,image in zip(keys,copies):
            assert b64decode(image,validate=True)==(docs/'story'/(key+'.jpg')).read_bytes()
        if browser or channel:
            browse([docs/'index.html',packed],keys,channel)
    print(len(keys),'illustrated pages checked, width',widths.pop(),'px, height twice the width.')

def browse(files,keys,channel):
    from playwright.sync_api import sync_playwright
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel=channel,headless=True)
        for path in files:
            for w,h in [(390,844),(1366,840)]:
                pg=b.new_page(offline=True,viewport={'width':w,'height':h})
                pg.on('pageerror',lambda e:errors.append(str(e)))
                pg.on('requestfailed',lambda r:errors.append(r.url[:100]))
                pg.goto(path.as_uri())
                for i,key in enumerate(keys):
                    if i:pg.keyboard.press('ArrowRight')
                    pg.wait_for_function('i=>Number(document.getElementById("number").textContent)===i',arg=i+1)
                    image=pg.locator('#print')
                    image.evaluate('im=>im.decode()')
                    assert image.evaluate('im=>im.alt.length>0 && im.naturalHeight===im.naturalWidth*2')
                    assert pg.evaluate('document.documentElement.scrollWidth')<=w
                    assert pg.locator('#next').is_disabled()==(i==len(keys)-1)
                    assert pg.locator('#prev').is_disabled()==(i==0)
                    assert pg.locator('#progress .read').count()==i+1
                pg.locator('#contents').click()
                assert pg.locator('#inner a').count()==len(keys)
                pg.locator('#inner a').first.click()
                pg.wait_for_function('document.getElementById("number").textContent==="01"')
                pg.locator('#transcript').click()
                assert len(pg.locator('#inner').inner_text())>100
                pg.keyboard.press('Escape')
                pg.locator('#zoom').click()
                assert pg.locator('#inner img').is_visible()
                pg.locator('#close').click()
                assert not pg.locator('dialog').is_visible()
                pg.close()
                print(path.name,w,h,'passed')
        b.close()
    assert not errors,errors

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--browser',action='store_true',help='Also exercise both readers with Playwright')
    ap.add_argument('--channel',help='Use an installed browser such as chrome')
    args=ap.parse_args()
    check(args.browser,args.channel)
