"""Print the warm and cool location films in a common display space.
The 16-bit RGB plates have an AgX view already. Work in floating point
until delivery. One exposure per location, independent of picture content.
"""
from functools import lru_cache
import cv2 as cv
import numpy as np

@lru_cache(maxsize=3)
def field(h,w):
    y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
    return np.asarray((.775*x*x+.491*y*y)**1.526,'f')
def shrink(a,w):
    return cv.resize(a,(w,max(1,round(w*a.shape[0]/a.shape[1]))),interpolation=cv.INTER_AREA)
def broad(a,w,h,sx,sy=None):
    return cv.resize(cv.GaussianBlur(a,(0,0),sx,sigmaY=sy or sx),(w,h),interpolation=cv.INTER_LINEAR)

def develop(pic,kind,f,grain=True,scale=1.):
    # Color values and the response of the stocks are B G R throughout.
    tide=kind.startswith('tide')
    flower=kind.startswith('bloom')
    h,w=pic.shape[:2]
    v=pic.astype('f')*(1./(65535 if pic.dtype==np.uint16 else 255))
    l=cv.cvtColor(v,cv.COLOR_BGR2GRAY)
    amber=np.maximum(0.,v[:,:,2]-v[:,:,0])
    sky=np.maximum(0.,v[:,:,0]-v[:,:,2])
    red=np.maximum(0.,v[:,:,2]-np.maximum(v[:,:,1],v[:,:,0]))
    core=np.clip(4.*l*(1.-l),0.,1.)
    # Print contrast and local contrast are independent. Hold the finest
    # wires around the edge of a wheel, even against the backlight.
    sav=shrink(l,min(690,w))
    low=broad(sav,w,h,8.9)
    med=shrink(l,min(1140,w))
    sharp=l-cv.GaussianBlur(l,(0,0),max(.621,.00037*w))
    body=(l-.486)*core*(.103 if flower else .087 if tide else .137)
    shape=np.clip(l-low,-.27,.27)*(.098 if tide else .147)
    edge=np.clip(l-broad(med,w,h,2.035),-.172,.172)*.095+np.clip(sharp,-.132,.132)*.27
    # The spatially constant halation and vignetting stay behind on a pan.
    p=shrink(np.maximum(l-.691,0.),min(682,w))
    halo=broad(p,w,h,2.337)
    inner=shrink(p,min(w,368))
    flare=broad(inner,w,h,7.27)
    long=broad(inner,w,h,18.21,1.821)
    sheen=(.178*halo+.267*flare+.087*long)*(1.-l)
    # Density falloff at the gate is strongest on plain blue sky.
    roll=-field(h,w)*(.116*low+.028*sky)*(.41+.59*core)
    lift=body+shape+edge+sheen+roll+.006-l*.009
    shade=core*np.maximum(0.,.659-l)
    sun=core*np.maximum(0.,l-.531)
    if grain:
        normal=np.random.default_rng(7919318+f).standard_normal(l.shape,dtype='f')
        lift+=normal*(.0012+.0033*core)
    sat=(1.036 if tide else 1.064 if flower else 1.072)-.114*red-.064*sky
    d=(.041,.022,-.013) if tide else (.056,.026,-.022)
    b=(.002,.003,.014) if tide else (-.041,.006,.055)
    result=[]
    for j,x in enumerate(cv.split(v)):
        y=l+(x-l)*sat+lift+shade*d[j]+sun*b[j]
        if j==2:
            y+=halo*(1.-l)*.044
        if j==1:
            # Separate the backlit sky, teal water and the blue enamel.
            y+=sky*(.029 if flower else .045 if tide else .042)*core
        if j==0 and not tide:
            y-=amber*core*.021
        # Keep a soft shoulder on high-gloss peaks.
        y-=np.maximum(y-.935,0.)**2*1.34
        if scale!=1.:y=y*scale+(1.-scale)*x
        result.append(np.clip(65535.*y+.5,0.,65535.).astype('uint16'))
    return cv.merge(result)
