"""Read every photographic study. Compare preloads and check camera continuity.

    python qa/studies.py tangent
    python qa/studies.py braking --arc
"""
from pathlib import Path
import sys, argparse, json
import cv2 as cv
import numpy as np
qa=Path(__file__).resolve().parent
sys.path.insert(0,str(qa.parent))
from production import ART, scenes

def check_views(d):
    files=sorted((ART/'Angles'/d['title']).glob('*.jpg'))
    assert [p.name for p in files]==[f'{j:04d}.jpg' for j in range(d['turns'])]
    diffs=[]
    last=None
    first=None
    for path in files:
        photo=cv.imread(str(path))
        assert photo is not None and photo.shape==(1080,2560,3),path
        grey=cv.cvtColor(photo,cv.COLOR_BGR2GRAY)
        assert np.max(grey)>135 and np.std(grey)>9,path
        if last is not None:diffs.append(float(cv.absdiff(grey,last).mean()))
        else:first=grey
        last=grey
    assert min(diffs)>.15,('static camera',int(np.argmin(diffs)))
    assert float(cv.absdiff(first,last).mean())>np.median(diffs)*1.5
    # Flag a sudden cable-like jump in the viewing movement.
    local=[np.median(diffs[max(i-5,0):i+6]) for i in range(len(diffs))]
    notes=[(i,round(v,2)) for i,v in enumerate(diffs) if v>1.7*local[i] or v<.45*local[i]]
    return dict(count=len(files),adjacent_min=round(min(diffs),3),adjacent_max=round(max(diffs),3),review=notes)

def check_prints(d):
    photos=sorted((ART/'Prints').glob(d['title']+'-????.png'))
    assert [p.name for p in photos]==[f"{d['title']}-{i:04d}.png" for i in sorted(d['prints'])]
    photos.append(ART/'Prints'/f"{d['title']}-{d['prints'][0]:04d}-inside.png")
    report={}
    for path in photos:
        photo=cv.imread(str(path),cv.IMREAD_UNCHANGED)
        assert photo is not None and photo.dtype==np.uint16 and photo.shape==(3240,7680,3),path
        proxy=cv.imread(str(path.with_suffix('.jpg')))
        assert proxy is not None and proxy.shape==(608,1440,3),path
        aim=cv.resize(photo,(1440,608),interpolation=cv.INTER_AREA).astype('f')/257
        delta=float(np.mean(np.abs(proxy-aim)))
        assert delta<5.,('thumbnail mismatch',path,delta)
        # Verify that the finished negatives retained more than eight bits.
        unique=len(np.unique(photo[::4,::4,1]))
        assert unique>900 and photo.max()>32768 and photo.std()>1000,path
        report[path.name]=dict(unique_levels=unique,thumb_error=round(delta,3))
        del photo
    return report
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film',choices=list(scenes))
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--arc',action='store_true')
    mode.add_argument('--prints',action='store_true')
    args=parser.parse_args()
    d=scenes[args.film]
    results={}
    if not args.prints:results['views']=check_views(d)
    if not args.arc:results['prints']=check_prints(d)
    print(json.dumps(results,indent=2))
    if 'views' in results and 'prints' in results:
        (qa/(d['title']+'-studies.json')).write_text(json.dumps(results,indent=2),encoding='utf8')
