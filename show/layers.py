"""Aligned camera passes for the two breakdowns and type behind the cars.

Software z-buffer. Part IDs, a neutral clay view, contours and coverage are
packed into the four channels of a PNG. The physical source of the shapes
is shared with the transmission study, including all the hardware in flight.
"""
from pathlib import Path
import numpy as np
import sys, os, math, time, argparse
import cv2 as cv
from numba import njit
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'edit'))
from radiograph import setup

@njit(cache=True)
def zbuffer(parts,verts,faces,tf,proj,lens,solo,width,height):
    depth=np.zeros((height,width),'f')
    normal=np.zeros((height,width,3),'f')
    code=np.zeros((height,width),np.uint8)
    pts=np.empty((len(verts),6),'f')
    for ob in range(len(parts)):
        first,nv,start,nf,mat=parts[ob]
        if solo and mat!=4:continue
        m=tf[ob]
        if m[3,0]==0 and m[3,1]==0 and m[3,2]==0:continue
        minx,miny,maxx,maxy=width,height,0.,0.
        for j in range(first,first+nv):
            x,y,z=verts[j]
            for k in range(3):pts[j,k]=m[k,0]*x+m[k,1]*y+m[k,2]*z+m[k,3]
            inv=1./max(lens[1],-pts[j,2])
            u=(.5+.5*(proj[0,0]*pts[j,0]*inv-proj[0,2]))*width
            v=(.5-.5*(proj[1,1]*pts[j,1]*inv-proj[1,2]))*height
            pts[j,3]=u;pts[j,4]=v;pts[j,5]=inv
            minx=min(u,minx);miny=min(v,miny);maxx=max(u,maxx);maxy=max(v,maxy)
        if maxx<=0 or maxy<=0 or minx>=width or miny>=height:continue
        for i in range(start,start+nf):
            a,b,c=faces[i]
            if max(pts[a,2],pts[b,2],pts[c,2])>=-lens[1]:continue
            x1,y1,z1=pts[a,3],pts[a,4],pts[a,5]
            x2,y2,z2=pts[b,3],pts[b,4],pts[b,5]
            x3,y3,z3=pts[c,3],pts[c,4],pts[c,5]
            lo=max(0,int(math.ceil(min(x1,x2,x3)-.5)))
            hi=min(width,int(math.floor(max(x1,x2,x3)-.5))+1)
            if hi<=lo:continue
            firstY=max(0,int(math.ceil(min(y1,y2,y3)-.5)))
            endY=min(height,int(math.floor(max(y1,y2,y3)-.5))+1)
            if endY<=firstY:continue
            ax=pts[b,0]-pts[a,0];ay=pts[b,1]-pts[a,1];az=pts[b,2]-pts[a,2]
            bx=pts[c,0]-pts[a,0];by=pts[c,1]-pts[a,1];bz=pts[c,2]-pts[a,2]
            nx=ay*bz-az*by;ny=az*bx-ax*bz;nz=ax*by-ay*bx
            sq=nx*nx+ny*ny+nz*nz
            if sq<1e-26:continue
            unit=(1. if nx*pts[a,0]+ny*pts[a,1]+nz*pts[a,2]<=0 else -1.)/math.sqrt(sq)
            nx*=unit;ny*=unit;nz*=unit
            det=(x2-x1)*(y3-y1)-(x3-x1)*(y2-y1)
            if abs(det)<1.e-9:continue
            # Rasterise spans using barycentric reciprocal depth.
            if y2<y1:x1,y1,z1,x2,y2,z2=x2,y2,z2,x1,y1,z1
            if y3<y1:x1,y1,z1,x3,y3,z3=x3,y3,z3,x1,y1,z1
            if y3<y2:x2,y2,z2,x3,y3,z3=x3,y3,z3,x2,y2,z2
            if y3<=y1:continue
            for y in range(firstY,endY):
                yy=y+.5
                along=(yy-y1)/(y3-y1)
                p=x1+along*(x3-x1);r=z1+along*(z3-z1)
                if yy<y2:
                    if y2-y1<1.e-8:continue
                    t=(yy-y1)/(y2-y1)
                    q=x1+t*(x2-x1);s=z1+t*(z2-z1)
                else:
                    if y3-y2<1.e-8:continue
                    t=(yy-y2)/(y3-y2)
                    q=x2+t*(x3-x2);s=z2+t*(z3-z2)
                if p>q:p,q,r,s=q,p,s,r
                x0=max(lo,int(math.ceil(p-.5)));xend=min(hi,int(math.ceil(q-.5)))
                if x0>=xend or q-p<1.e-10:continue
                dx=(s-r)/(q-p)
                for x in range(x0,xend):
                    z=r+(x+.5-p)*dx
                    if z>depth[y,x]:
                        depth[y,x]=z
                        normal[y,x,0]=nx;normal[y,x,1]=ny;normal[y,x,2]=nz
                        # Disjoint ranges by assembly with internal differences.
                        code[y,x]=1+mat*48+(ob*13+7)%47
    return depth,normal,code

@njit(cache=True)
def lighting(depth,normal,code,samples):
    h,w=depth.shape
    result=np.zeros((h,w,4),np.uint8)
    for y in range(h):
        for x in range(w):
            z=depth[y,x]
            if z<=0:continue
            nx,ny,nz=normal[y,x]
            diffuse=max(.0,-nx*.47+ny*.71+nz*.49)
            reflected=max(.0,nx*.72+ny*.56-nz*.43)
            polish=max(.0,-nx*.33+ny*.44+nz*.83)
            clay=62+117*diffuse+34*(1-abs(nz))**3+124*reflected**4+43*polish**19+22*(ny*.5+.5)
            line=0.;shade=0.
            for j in range(len(samples)):
                xx=x+samples[j,0];yy=y+samples[j,1]
                if not (0<=xx<w and 0<=yy<h):continue
                test=depth[yy,xx]
                delta=(test-z)/z
                if j<4:
                    dot=nx*normal[yy,xx,0]+ny*normal[yy,xx,1]+nz*normal[yy,xx,2]
                    curve=max(0.,min(1.,(1.-dot-.009)*7.))
                    line=max(line,curve,min(1.,abs(delta)*153))
                    if code[y,x]!=code[yy,xx]:line=1.
                if .00035<delta<.11:
                    shade+=min(1.,delta*350)*max(0.,1.-delta*9.)
            clay*=max(.18,1.-shade/len(samples)*1.48)
            result[y,x,0]=code[y,x]
            result[y,x,1]=int(min(255.,clay))
            result[y,x,2]=int(255.*line)
            result[y,x,3]=255
    return result

def draw(d,film,f,w=1920,s=2):
    i=np.where(d['ticks'][:,0]==f)[0][0]
    h=int(w*27/64)
    dep,nr,codes=zbuffer(d['parts'],d['v'],d['tri'],d['transform'][i],d['lens'][i],d['focus'][i],
                         film=='braking' and f>=480,w*s,h*s)
    samples=[[1,0],[-1,0],[0,1],[0,-1]]
    for i in range(24):
        a=i*2.399963;r=(1.+i**1.42*.16)*s
        samples.append([round(r*math.cos(a)),round(r*math.sin(a))])
    full=lighting(dep,nr,codes,np.array(samples,np.int32))
    return cv.resize(full,(w,h),interpolation=cv.INTER_AREA)

def inspect(p):
    code,light,edge,a=cv.split(p)
    pos=np.tile(np.linspace(0,1,len(a))[:,None],(1,a.shape[1]))
    clay=np.clip(light*.96+(1.-a/255.)*(13+pos*22),0.,255.).astype('uint8')
    line=np.clip(239-edge*.94-light*.24,0.,255.).astype('uint8')
    return cv.resize(np.vstack((clay,line)),(1120,945),interpolation=cv.INTER_AREA)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('film',choices=['braking','tangent'])
    p.add_argument('frames',nargs='*')
    p.add_argument('--out',type=Path)
    p.add_argument('--proof',action='store_true')
    p.add_argument('--resume',action='store_true')
    a=p.parse_intermixed_args()
    out=a.out or HERE.parent/'work'/a.film/'layers'
    out.mkdir(parents=True,exist_ok=True)
    clips=[]
    for k in a.frames or ['0:576']:
        if ':' in k:clips+=list(range(*slice(*(int(i) if i else None for i in k.split(':'))).indices(576)))
        else:clips.append(int(k))
    d=setup(a.film,True)
    t=time.time()
    cv.setNumThreads(2)
    for j,f in enumerate(clips):
        dest=out/f'{f:04d}.png'
        if dest.exists() and a.resume:continue
        if (out/'pause.after.frame').exists():break
        x=draw(d,a.film,f)
        scratch=dest.with_suffix('.part.png')
        assert cv.imwrite(str(scratch),x,[cv.IMWRITE_PNG_COMPRESSION,1])
        os.replace(scratch,dest)
        if a.proof:assert cv.imwrite(str(dest.with_suffix('.jpg')),inspect(x),[cv.IMWRITE_JPEG_QUALITY,97])
        if (j+1)%20==0 or j+1==len(clips):print(f,round(time.time()-t,2),'s total',flush=True)
