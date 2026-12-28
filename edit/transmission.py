"""Make an imagined radiograph of the intact car from the same lens as the print.

    python edit/transmission.py tangent
    python edit/transmission.py braking

Each surface contributes its weight to a ray even when hidden by closer
parts. A finite grazing path suggests wall thickness. The exposures are
chosen for detail and are not a diagnostic or calibrated X-ray simulation.
"""
from pathlib import Path
import os, sys, subprocess, time, argparse
import cv2 as cv
import numpy as np
from numba import njit
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from production import ROOT,ART,BLENDER,scenes

cv.setNumThreads(3)
@njit
def scan(tri,w,h,start,stop):
    # Scan convert both face orientations. A half-open span at each edge
    # gives exactly one hit where two triangles share a side.
    out=np.zeros((stop-start,w,4),np.float32)
    for i in range(len(tri)):
        ax,ay,bx,by,cx,cy,d,ch=tri[i]
        k=int(ch)
        ay*=h;by*=h;cy*=h
        if min(ay,by,cy)>=stop or max(ay,by,cy)<start:continue
        ax*=w;bx*=w;cx*=w
        if by<ay:ax,ay,bx,by=bx,by,ax,ay
        if cy<ay:ax,ay,cx,cy=cx,cy,ax,ay
        if cy<by:bx,by,cx,cy=cx,cy,bx,by
        first=max(start,int(np.ceil(ay-.5)))
        last=min(stop,int(np.ceil(cy-.5)))
        if first>=last:continue
        edge=(cx-ax)/(cy-ay)
        for y in range(first,last):
            j=y+.5
            p=ax+edge*(j-ay)
            q=ax+(bx-ax)*(j-ay)/(by-ay) if j<by else bx+(cx-bx)*(j-by)/(cy-by)
            lo=max(0,int(np.ceil(min(p,q)-.5)))
            hi=min(w,int(np.ceil(max(p,q)-.5)))
            for x in range(lo,hi):out[y-start,x,k]+=d
    return out

def expose(tri,w,h,factor):
    density=np.empty((h,w,4),'f')
    # Banding the accumulator keeps the 8K negative within ordinary RAM.
    band=max(64,min(h,30000000//(factor*factor*w*4)))
    for a in range(0,h,band):
        b=min(h,a+band)
        part=scan(tri,w*factor,h*factor,a*factor,b*factor)
        density[a:b]=cv.resize(part,(w,b-a),interpolation=cv.INTER_AREA)
        del part
    return density

def stock(density,film,w):
    # A low contrast blue-black base, with the densest metal near ivory.
    gain=(.45,.58,.45,.53) if film=='tangent' else (.56,.58,.47,.42)
    grey=np.zeros(density.shape[:2],'f')
    for j,g in enumerate(gain):
        grey+=np.log1p(density[:,:,j]*.095)*g
    grey[:]=np.log1p(grey*.96)
    # Local dodging reveals small changes in dense assemblies.
    broad=cv.resize(grey,(960,405),interpolation=cv.INTER_AREA)
    broad=cv.GaussianBlur(broad,(0,0),12)
    fine=cv.GaussianBlur(grey,(0,0),max(.65,.00130*w))
    grey=grey+.52*(grey-fine)+.52*(grey-cv.resize(broad,(w,len(grey))))
    grey[:]=np.tanh(np.maximum(grey,0.)**1.23*.97)
    result=np.empty((*grey.shape,3),np.uint16)
    for j,(a,b,c) in enumerate([(.049,.964,.354),(.034,.99,.253),(.019,1.,-.119)]):
        t=a+(b-a)*grey+c*grey*(1.-grey)
        result[:,:,j]=(np.clip(t,0,1)*65535+.5).astype(np.uint16)
    return result

def render(film,width,factor,reuse,path):
    started=time.time()
    name=scenes[film]['title']
    frame=scenes[film]['prints'][0]
    file=ROOT/'work'/film/f'transmission-{frame}.npy'
    file.parent.mkdir(parents=True,exist_ok=True)
    if not reuse or not file.is_file():
        subprocess.run([str(BLENDER),'-b','--factory-startup',str(ART/'Scenes'/(name+'.blend')),
                        '-t','3','--python-exit-code','1','-P',str(ROOT/'shared'/'transmit.py'),
                        '--',str(file),str(frame)],cwd=ROOT,check=True)
    tri=np.load(file,mmap_mode='r')
    h=round(width*27/64)
    den=expose(tri,width,h,factor)
    print('Projected',len(tri),'triangles at',width,'x',h,'in',round(time.time()-started,2),'seconds',flush=True)
    y=stock(den,film,width)
    del den
    name=f'{name}-{frame:04}-inside'
    path.mkdir(exist_ok=True,parents=True)
    assert cv.imwrite(str(path/(name+'.png')),y,[cv.IMWRITE_PNG_COMPRESSION,4])
    thumb=cv.resize(y,(1440,608),interpolation=cv.INTER_AREA)
    assert cv.imwrite(str(path/(name+'.jpg')),(thumb/257+.5).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,96])
    print(name,round(time.time()-started,2),'seconds total',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('film',choices=list(scenes))
    p.add_argument('--width',type=int,default=7680)
    p.add_argument('--oversample',type=int,default=3,choices=[1,2,3,4])
    p.add_argument('--reuse',action='store_true')
    p.add_argument('--out',type=Path,default=ART/'Prints')
    a=p.parse_args()
    render(a.film,a.width,a.oversample,a.reuse,a.out)
