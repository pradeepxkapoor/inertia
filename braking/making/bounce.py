"""World-space ambient visibility, sampled on both sides of each split vertex.

The three bakes correspond to the open chassis, the fitted car and the raised
brake. Interpolation follows the same plane that rolls the sheet into place.
The two direct light depths are still evaluated for every exposure.
"""
import math
import time
import numpy as np
from numba import njit, prange
import projection as P
import blocking

@njit(cache=True,fastmath=True,parallel=True,nogil=True)
def accumulate(world,pp,M,depth,totals):
    n=depth.shape[0]
    scale=5.25/n
    for i in prange(len(world)):
        if world[i,6]<0.:continue
        mu=world[i,3]*M[2,0]+world[i,4]*M[2,1]+world[i,5]*M[2,2]
        side=1 if mu<0. else 0
        c=abs(mu)
        if c<.04:continue
        x,y=round(pp[i,0]),round(pp[i,1])
        if x<0 or x>=n or y<0 or y>=n:continue
        delta=depth[y,x]-pp[i,2]-scale*(.59+.81*(1.-c))
        seen=1.-min(1.,max(0.,delta*344.))
        if M[2,2]<0.:
            seen*=.36+.51*min(1.,world[i,2]*2.62)
        totals[i,side]+=seen*c
        totals[i,side+2]+=c

def bake(study,samples,width):
    n=len(study.pos)
    result=np.zeros((n,3,2),np.uint8)
    if not samples:return np.full_like(result,255)
    start=time.perf_counter()
    for stage,timecode in enumerate((0,103,143)):
        tick=time.perf_counter()
        index=study.family<=(0 if stage==0 else 2)
        tri=study.tri[index]
        family=study.family[index]
        world=P.pose(study.pos,study.normal,study.joint,study.motion[timecode],study.families,*blocking.exposure(timecode))
        totals=np.zeros((len(world),4),'f')
        for k in range(samples):
            z=2.*(k+.5)/samples-1.
            r=math.sqrt(1.-z*z)
            theta=2.399963229728653*(k+1)
            M=P.light((r*math.cos(theta),r*math.sin(theta),z))
            pp=P.place(world,P.CENTRE,M,width/5.25,width,width,False)
            depth=P.raster(pp,tri,family,width,width,True)[0]
            accumulate(world,pp,M,depth,totals)
        data=totals[:,:2]/np.maximum(totals[:,2:],1.e-6)
        result[:,stage,:]=np.clip(np.rint(255*data),0,255).astype(np.uint8)
        print('Visibility',stage,'in %.1fs'%(time.perf_counter()-tick),flush=True)
    print('Total ambient bake %.1fs'%(time.perf_counter()-start),flush=True)
    return result
