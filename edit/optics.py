"""A restrained display-referred finishing pass on the AgX sequence.

Separate the backgrounds from polished metal and apply subtle multi-scale
diffusion. 16-bit BGR input and output. No temporal interpolation.
"""
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
import time,sys
cv.setNumThreads(5)
def load(path):
    x=cv.imread(str(path),cv.IMREAD_UNCHANGED)
    if x is None:raise FileNotFoundError(path)
    if x.ndim!=3 or x.shape[2]!=3:raise ValueError(path)
    return x
def small(img,w):
    h=round(img.shape[0]*w/img.shape[1])
    return cv.resize(img,(w,h),interpolation=cv.INTER_AREA)
@lru_cache(maxsize=3)
def lens(w,h):
    y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
    return np.array((x*x*.78+y*y*.42)**1.65,np.float32)
def blur(im,sigma):
    return cv.GaussianBlur(im,(0,0),sigma)
def grade(img,film,frame=0,grain=True):
    b=film=='braking'
    h,w=img.shape[:2]
    rad=lens(w,h)
    x=img.astype('f')*(1/(65535 if img.dtype==np.uint16 else 255))
    l=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
    # Small off-axis loss and medium frequency microcontrast. Limit the
    # overshoot to retain thin spokes and separated fasteners on black.
    soft=small(l,min(840,w))
    broad=cv.resize(blur(soft,4.6),(w,h),interpolation=cv.INTER_LINEAR)
    relief=np.clip(l-broad,-.28,.28)*(.082 if b else .092)
    detail=np.clip(l-blur(l,max(.67,.0003*w)),-.133,.133)*.205
    shade=detail+relief-l*rad*(.107 if b else .121)
    # Wide lens diffusion and a tiny hint of halation around specular sources.
    source=small(np.maximum(l-.663,0),min(1280,w))
    fringe=cv.resize(blur(source,1.9),(w,h),interpolation=cv.INTER_LINEAR)
    wide=small(source,min(440,w))
    streak=cv.resize(blur(wide,5.88),(w,h),interpolation=cv.INTER_LINEAR)
    shade+=(fringe*.083+streak*.089)*(1-l)
    # Grain is added in the toe and midtones, then diminishes on bright metal.
    if grain:
        rnd=np.random.default_rng(71710+frame+(800 if b else 0))
        g=rnd.standard_normal(l.shape,dtype='f')
        shade+=g*(.0011+.0037*(4.*l*(1.-l)))
    shade+=.0045-l*.007
    # Soft split tone. Preserve hue of paint and highlight paper-white.
    dark=l*(1.-l)**3
    sat=1.028 if b else 1.015
    face=(l-.48)*l*(1-l)
    shade=shade+face*(.32 if b else .34)
    channels=cv.split(x)
    scales=(.067,.031,-.015) if b else (.044,.023,-.027)
    warmth=(-.049,-.009,.078) if b else (-.147,-.025,.12)
    col=[]
    for i,q in enumerate(channels):
        v=l+(q-l)*sat+shade+dark*scales[i]+warmth[i]*np.maximum(face,0.)
        if i==2:v+=fringe*.024*(1-l)
        col.append((np.clip(v,0.,1.)*65535+.5).astype('uint16'))
    return cv.merge(col)
if __name__=='__main__':
    start=time.time()
    out=Path(sys.argv[3])
    image=grade(load(sys.argv[2]),sys.argv[1])
    if out.suffix=='.jpg':image=(small(image,min(1536,image.shape[1]))/257).astype(np.uint8)
    cv.imwrite(str(out),image,[cv.IMWRITE_JPEG_QUALITY,97])
    print(out,round(time.time()-start,2))
