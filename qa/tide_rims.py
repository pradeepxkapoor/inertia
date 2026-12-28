"""Measure the two near rims during the slide in the main colour film.

    python qa/tide_rims.py deliverables/Inertia.mp4
    python qa/tide_rims.py work/tide --partial

Use the analytic camera, chassis heading and steering angle to remove the
intentional motion. Fit the rim independently in each projected picture.
The wheel meshes themselves are not used in the prediction.
"""
import argparse,sys
import numpy as np
from math import cos,sin
from pathlib import Path
from hubs import check
qa=Path(__file__).resolve().parent
sys.path.insert(0,str(qa.parent/'braking'/'tide'))
import chase

def turn(a):
    c,s=cos(a),sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def unit(p):return p/np.linalg.norm(p)
def path():
    cams=[];centres=[];focals=[]
    for n in range(chase.COUNT):
        x,y,_,_,_,_,heading,*wheels=chase.position(n)
        eye,target,lens,_,roll,_=chase.optics(n)
        forward=unit(target-eye)
        side=unit(np.cross(forward,[0,0,1]))
        up=np.cross(side,forward)
        camera=np.column_stack((side,up,-forward))@turn(roll)
        front,rear=[turn(heading+wheels[4+axle]).T@camera for axle in (0,2)]
        cams.append([front,rear])
        row=[]
        for point in [(1.185,-.665,.346),(-1.185,-.69,.368)]:
            p=turn(heading)@point+[x,y,0]
            row.extend([(p-eye)@camera]*2)
        centres.append(row)
        focals.append(lens*2560/36)
    return dict(cam=np.array(cams),cc=np.array(centres),K=np.array(focals))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--partial',action='store_true')
    parser.add_argument('--start',type=int,default=564)
    opt=parser.parse_args()
    # Omit the head-on approach and spray-obscured exit. The rear rim
    # becomes visible as the camera settles on the exhaust side.
    groups=[(a,b,j) for a,b in [(68,112),(112,165),(165,265),(265,296)] for j in (0,1)]
    name=opt.source.stem+'-sandbar.json'
    check(path(),opt.source,qa/name,not opt.partial,groups,opt.start)
