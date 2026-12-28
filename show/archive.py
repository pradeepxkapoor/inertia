"""Keep lossless copies of the exact working frames used in the breakdowns.

The source edition includes the early renders listed in the two take books.
Run this after extracting to prepare the editorial copies and their index.
"""
from lab import *
import json,hashlib,os
def save(film):
    folder=HERE/'plates'/film
    folder.mkdir(parents=True,exist_ok=True)
    images={}
    p=Plates(ROOT/'work')
    text=(ROOT/film/'making/takes.md').read_text(encoding='utf8')
    originals={int(num):ROOT/v for num,v in re.findall(r'^\|\s*(\d+)\s*\|[^\n]*?((?:braking/test|tangent)/[^\x60\]\)\n]+\.(?:png|jpg))',text,re.M)}
    for k in ids(film):
        q=originals[k]
        x=read(q)
        dest=folder/f'{k:02}.png'
        if q.suffix=='.png':dest.write_bytes(q.read_bytes())
        else:assert cv.imwrite(str(dest),x,[cv.IMWRITE_PNG_COMPRESSION,8])
        assert np.array_equal(x,read(dest))
        images[k]=dict(plate=dest.name,original=q.relative_to(ROOT).as_posix(),w=x.shape[1],h=x.shape[0],
          sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    (folder/'index.json').write_text(json.dumps(images,indent=2),encoding='utf8')
    print(film,len(images),'original plates checked')
if __name__=='__main__':
    for film in (T,B):save(film)
