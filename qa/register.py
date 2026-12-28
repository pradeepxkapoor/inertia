"""Compare every full-size frame with its separately rendered motion proof."""
from pathlib import Path
import cv2 as cv, numpy as np, sys, os, json
cv.setNumThreads(3)
qa=Path(__file__).resolve().parent
name=sys.argv[1]
roll=Path(sys.argv[2])/name/('hd' if '--hd' in sys.argv else 'roll')
pre=qa.parent/'work'/name/'rushes'
start,end=[int(i) for i in sys.argv[3:5]] if len(sys.argv)>4 else [0,576]
def sample(folder,i):
    p=folder/f'{i:04d}.png'
    if not p.exists():raise FileNotFoundError(str(p))
    x=cv.imread(str(p))
    if x is None:raise RuntimeError('Unreadable PNG '+str(p))
    return cv.resize(x,(320,135),interpolation=cv.INTER_AREA)
check={}
for n in range(start,end):
    full=sample(roll,n)
    prev=sample(pre,n)
    delta=cv.absdiff(full,prev)
    mean=float(np.mean(delta))
    patch=cv.resize(delta,(32,15),interpolation=cv.INTER_AREA)
    near=[float(np.mean(cv.absdiff(full,sample(pre,i)))) for i in [n-1,n+1] if 0<=i<576]
    check[n]=[round(mean,3),round(float(patch.max()),3),round(min(near),3)]
    if n%120==119:print('Compared through',n,flush=True)
rows=np.array(list(check.values()))
print('Frames',len(rows),'Mean absolute difference', np.round(np.median(rows,axis=0),3),'Maximum',np.round(np.max(rows,axis=0),3))
print('Highest deviations',sorted(check.items(),key=lambda pair:-pair[1][0])[:3])
flags=[(n,q) for n,q in check.items() if q[0]>5 or q[1]>25 or q[0]>(q[2]+.08)]
print('For review',len(flags),flags[:10])
(qa/(name+'-'+roll.name+f'-compare-{start}-{end}.json')).write_text(json.dumps(dict(flags=flags,frames=check),indent=1),encoding='utf8')
