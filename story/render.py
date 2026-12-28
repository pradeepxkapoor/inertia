"""Render the editorial pages from their original HTML, SVG and photographs.

Install Playwright for Python, then run python -m playwright install chromium.
Run python story/render.py, or pass --channel chrome for a local Chrome.
Use --png --out work/prints for a lossless print run.
"""
import argparse
from pathlib import Path
import json,struct
from playwright.sync_api import sync_playwright

here=Path(__file__).resolve().parent
root=here.parent
def render(args):
    folder=args.out.resolve()
    folder.mkdir(parents=True,exist_ok=True)
    errors=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=args.channel,headless=True)
        pg=browser.new_page(viewport={'width':720,'height':1440},
                            device_scale_factor=args.width/720,offline=True)
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.on('requestfailed',lambda r:errors.append(r.url))
        pg.goto((here/'layout.html').as_uri())
        assert pg.evaluate("window.composed") and not errors,errors
        shots=pg.locator('#book section')
        assert shots.count()==14
        catalogue=[]
        for slide in shots.all():
            meta=slide.evaluate("""node=>{
                const key=node.id, title=node.dataset.chapter, alt=node.dataset.description;
                const children=[...node.children], text=children.filter(c=>c.classList.contains('text'));
                const edges=t=>t.getBoundingClientRect();
                const bounds=edges(node);
                const mistakes=text.filter(t=>{
                  const box=edges(t);
                  return box.top<bounds.top || box.bottom>bounds.bottom || +t.dataset.squeeze<.78;
                }).map(q=>[q.textContent,q.dataset.squeeze]);
                const clean=s=>s.trim().replace(/\\s+/g,' ');
                let details=children.filter(t=>t.matches('.text,.idtag')).map(t=>clean(t.innerText));
                // Keep values with their units and describe the unlabeled SVG dials.
                if(key==='03-engine') details.splice(2,4,'Two turns of the crankshaft for every turn of the camshaft.');
                if(key==='05-wheel') details.splice(2,6,'Before  '+details[3]+' px','After  '+details[6]+' px');
                if(key==='08-crossing') details.splice(2,5,'Three views of the roll. The two roads are '+details[5]+' metres apart.');
                if(key==='09-return') details.splice(2,6,'Frames 1, 10 and 18. Smallest step of '+details[5]+' mm.');
                if(key==='12-sound') details.splice(3,3,'The graph runs from 46.5 to 48.5 seconds. The cut falls halfway through.');
                return {key,title,alt,tool:clean(node.querySelector('.tool').innerText),details,mistakes};
            }""")
            problems=meta.pop('mistakes')
            if problems:print('Type check',meta['key'],problems,flush=True)
            ext='.png' if args.png else '.jpg'
            path=folder/(meta['key']+ext)
            opts={'type':'png'} if args.png else {'type':'jpeg','quality':95}
            frame=slide.screenshot(path=str(path),animations='disabled',**opts)
            if args.png:
                assert struct.unpack('>II',frame[16:24])==(args.width,2*args.width)
            else:
                i=next((frame.find(s) for s in [b'\xff\xc0',b'\xff\xc2'] if frame.find(s)>0),-1)
                assert i>0 and struct.unpack('>HH',frame[i+5:i+9])==(2*args.width,args.width)
            catalogue.append(meta)
        if args.pdf:
            args.pdf.parent.mkdir(parents=True,exist_ok=True)
            pg.evaluate("document.title='INERTIA · The production notebook'")
            pg.pdf(path=str(args.pdf),print_background=True,prefer_css_page_size=True,
                   display_header_footer=False,tagged=True)
        assert not errors,errors
        browser.close()
    if args.index:
        dest=folder.parent/'pages.js'
        listing=json.dumps(catalogue,ensure_ascii=False,indent=2)
        dest.write_text('const pages = '+listing+';\n',encoding='utf8',newline='\n')
    print(len(catalogue),'pages at',args.width,'×',args.width*2,'in',folder)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--channel',default=None)
    p.add_argument('--width',type=int,choices=[720,1080,1440,1800,2160],default=1440)
    p.add_argument('--out',type=Path,default=root/'docs'/'story')
    p.add_argument('--png',action='store_true')
    p.add_argument('--pdf',type=Path,help='Also print the editable layout as a single PDF')
    p.add_argument('--index',action='store_true',help='Rebuild the text of the accessible reader next to the image folder')
    render(p.parse_args())
