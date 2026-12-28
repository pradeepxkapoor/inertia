"""Put all fourteen pages, styles and reader controls inside one offline HTML file."""
from base64 import b64encode
from pathlib import Path
import argparse, json, re

root=Path(__file__).resolve().parents[1]
docs=root/'docs'

def page_data():
    text=(docs/'pages.js').read_text(encoding='utf8').strip()
    data=json.loads(text.removeprefix('const pages = ').removesuffix(';'))
    assert len(data)==14
    for number,entry in enumerate(data,1):
        key=entry['key']
        assert re.fullmatch(r'[0-9]{2}-[a-z]+',key) and number==int(key[:2])
        data_bytes=(docs/'story'/(key+'.jpg')).read_bytes()
        entry['image']='data:image/jpeg;base64,'+b64encode(data_bytes).decode('ascii')
    return data

def make(out):
    pages=page_data()
    html=(docs/'index.html').read_text(encoding='utf8')
    css=(docs/'reader.css').read_text(encoding='utf8')
    script=(docs/'reader.js').read_text(encoding='utf8')
    data=json.dumps(pages,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=html.replace('<link rel="stylesheet" href="reader.css">','<style>\n'+css+'\n</style>')
    html=re.sub(r'\s*<script defer src="(?:pages|reader)\.js"></script>','',html)
    assert '<script defer' not in html
    html=html.replace('src="story/01-inertia.jpg" ','').replace('href="story/01-inertia.jpg"','href="#01-inertia"')
    html=re.sub(r'<noscript>.*?</noscript>','<noscript>Enable JavaScript to read the illustrated pages in this file.</noscript>',html,flags=re.S)
    assert '</script' not in script.lower()
    html=html.replace('</body>','<script>\nconst pages = '+data+';\n'+script+'\n</script>\n</body>')
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(html,encoding='utf8',newline='\n')
    print(out.name,len(pages),'pictures',out.stat().st_size,'bytes')

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,default=root/'work'/'Inertia-Notebook.html')
    make(ap.parse_args().out)
