"""Thin glazing, satin-black return and the camera's physical circle of confusion."""
import math
import numpy as np
from numba import njit, prange
from lamps import reflectors, smooth, disc, frac_hash
from projection import KEY, CENTRE

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def glazing(world,tri,rgb,scene_depth,glass_depth,faces,uv,eye,view,focal,jitter):
    h,w=scene_depth.shape
    for j in prange(h):
        for i in range(w):
            d=glass_depth[j,i]
            if d<=scene_depth[j,i] or d<1e-6:continue
            t=faces[j,i]
            a,c,e=tri[t,0],tri[t,1],tri[t,2]
            wc,we=uv[j,i,0],uv[j,i,1]
            wa=1.-wc-we
            nx=wa*world[a,3]+wc*world[c,3]+we*world[e,3]
            ny=wa*world[a,4]+wc*world[c,4]+we*world[e,4]
            nz=wa*world[a,5]+wc*world[c,5]+we*world[e,5]
            scale=1./math.sqrt(max(1.e-8,nx*nx+ny*ny+nz*nz))
            nx*=scale;ny*=scale;nz*=scale
            xv=(i-.5*(w-1)-jitter[0])/focal
            yv=(j-.5*(h-1)-jitter[1])/focal
            dx=xv*view[0,0]+yv*view[1,0]+view[2,0]
            dy=xv*view[0,1]+yv*view[1,1]+view[2,1]
            dz=xv*view[0,2]+yv*view[1,2]+view[2,2]
            x=eye[0]+dx/d
            y=eye[1]+dy/d
            z=eye[2]+dz/d
            s=-1./math.sqrt(1.+xv*xv+yv*yv)
            vx,vy,vz=s*dx,s*dy,s*dz
            cos=nx*vx+ny*vy+nz*vz
            rx,ry,rz=2.*cos*nx-vx,2.*cos*ny-vy,2.*cos*nz-vz
            radiance,warm,cold=reflectors(rx,ry,rz,x,y,z,.084)
            reflect=.052+.921*(1.-min(1.,abs(cos)))**5
            scene_depth[j,i]=d
            rgb[j,i,0]=rgb[j,i,0]*(1.-reflect)*.886+reflect*radiance*.921+.002
            rgb[j,i,1]=rgb[j,i,1]*(1.-reflect)*.946+reflect*radiance*.974+.0023
            rgb[j,i,2]=rgb[j,i,2]*(1.-reflect)*.976+reflect*radiance*1.02+.0027

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def boxrows(src,radius):
    h,w,c=src.shape
    new=np.empty((w,h,c),np.float32)
    norm=1./(2*radius+1.)
    for j in prange(h):
        for k in range(c):
            s=0.
            for i in range(-radius,radius+1):s+=src[j,max(0,i),k]
            for i in range(w):
                new[i,j,k]=norm*s
                s+=src[j,min(w-1,i+radius+1),k]-src[j,max(0,i-radius),k]
    return new

def blur(image,rx,ry,repetitions=2):
    for k in range(repetitions):
        image=boxrows(boxrows(image,max(1,round(rx))),max(1,round(ry)))
    return image

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def return_map(rgb,inv):
    h,w=inv.shape
    layer=np.empty((h,w,4),np.float32)
    for j in prange(h):
        for i in range(w):
            for k in range(3):
                a=rgb[j,i,k]
                layer[j,i,k]=a/(1.+a*.77)
            layer[j,i,3]=1. if inv[j,i]>0. else .0
    return layer

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def projected_key(key):
    h,w=key.shape
    step=max(1,w//400)
    out=np.zeros((h//step,w//step,1),np.float32)
    for j in prange(h//step):
        for i in range(w//step):
            n=0
            for y in range(j*step,(j+1)*step):
                for x in range(i*step,(i+1)*step):
                    if key[y,x]>0.:n+=1
            out[j,i,0]=n/(step*step)
    return out

def ground_shadow(key):
    small=projected_key(key)
    r=.035*small.shape[1]
    return blur(small,r,r,3)

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def add_floor(rgb,dep,lacquer,shadow,eye,view,focal):
    h,w=dep.shape
    h1,w1,c=lacquer.shape
    for j in prange(h):
        for i in range(w):
            if dep[j,i]>0.000001:continue
            fx=max(0.,min(w1-1.001,(i+.5)*w1/w-.5))
            fy=max(0.,min(h1-1.001,(j+.5)*h1/h-.5))
            a=int(fx)
            b=int(fy)
            fx-=a
            fy-=b
            zv=((i+.5-w*.5)*view[0,2]+(j+.5-h*.5)*view[1,2])/focal+view[2,2]
            z=eye[2]/max(.0001,-zv)
            x=eye[0]+z*(((i+.5-w*.5)*view[0,0]+(j+.5-h*.5)*view[1,0])/focal+view[2,0])
            y=eye[1]+z*(((i+.5-w*.5)*view[0,1]+(j+.5-h*.5)*view[1,1])/focal+view[2,1])
            # An unpolished floor returns a narrow, soft image only under the car.
            mask=1.-smooth((-y-.87)/1.79)
            alpha=mask*(.079+.186*(1.-min(1.,abs(zv)))**3)
            sh,sw,_=shadow.shape
            scale=sw/5.16
            sx=(x-CENTRE[0])*KEY[0,0]+(y-CENTRE[1])*KEY[0,1]-CENTRE[2]*KEY[0,2]
            sy=(x-CENTRE[0])*KEY[1,0]+(y-CENTRE[1])*KEY[1,1]-CENTRE[2]*KEY[1,2]
            iu=.5*(sw-1)+scale*sx
            iv=.5*(sh-1)+scale*sy
            s=1.
            if 0.<iu<sw-1. and 0.<iv<sh-1.:
                trim=smooth(min(iu,sw-1.-iu,iv,sh-1.-iv)/(.113*sw))
                s-=.767*trim*shadow[round(iv),round(iu),0]
            for k in range(3):
                m0=(1.-fx)*lacquer[b,a,k]+fx*lacquer[b,a+1,k]
                m1=(1.-fx)*lacquer[b+1,a,k]+fx*lacquer[b+1,a+1,k]
                tint=(1.-fy)*m0+fy*m1
                rgb[j,i,k]=max(.0,rgb[j,i,k]*s*(1.-.43*lacquer[b,a,3])+alpha*tint)

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def resolve(rgb,dep,aa,focus,scale):
    """Integrate sub-pixels in linear light. Store signed CoC in output pixels."""
    h,w=rgb.shape[0]//aa,rgb.shape[1]//aa
    image=np.empty((h,w,4),np.float32)
    for j in prange(h):
        for i in range(w):
            inv=0.
            r=0.;g=0.;b=0.
            for v in range(aa):
                for u in range(aa):
                    y=j*aa+v;x=i*aa+u
                    inv=max(inv,dep[y,x])
                    r+=rgb[y,x,0]
                    g+=rgb[y,x,1]
                    b+=rgb[y,x,2]
            image[j,i,0]=r/(aa*aa)
            image[j,i,1]=g/(aa*aa)
            image[j,i,2]=b/(aa*aa)
            coc=scale*(inv-1./focus)
            if inv<1.e-6:coc=-.00075*w
            image[j,i,3]=max(-.007*w,min(.007*w,coc))
    return image

PUPIL=disc(54,.5)
@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def lens(image):
    """Gather through a circular entrance pupil, weighting the foreground edge."""
    h,w,c=image.shape
    out=np.empty((h,w,3),np.float32)
    for j in prange(h):
        for i in range(w):
            radius=abs(image[j,i,3])
            if radius<.45:
                out[j,i,0]=image[j,i,0]
                out[j,i,1]=image[j,i,1]
                out[j,i,2]=image[j,i,2]
                continue
            total=1.
            r=image[j,i,0];g=image[j,i,1];b=image[j,i,2]
            for k in range(len(PUPIL)):
                ix=min(w-1,max(0,i+round(radius*PUPIL[k,0])))
                iy=min(h-1,max(0,j+round(radius*PUPIL[k,1])))
                # Nearer objects can obscure more distant pencil lines.
                v=image[iy,ix,3]
                dw=max(0.,v-image[j,i,3])
                weight=1./(1.+dw*dw*.209)
                r+=image[iy,ix,0]*weight
                g+=image[iy,ix,1]*weight
                b+=image[iy,ix,2]*weight
                total+=weight
            out[j,i,0]=r/total
            out[j,i,1]=g/total
            out[j,i,2]=b/total
    return out

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def halation(image):
    """Subtle veiling scatter around brighter source reflections."""
    h,w,c=image.shape
    bright=np.empty((h//2,w//2,3),np.float32)
    for j in prange(h//2):
        for i in range(w//2):
            for k in range(3):
                s=0.
                for y in range(j*2,j*2+2):
                    for x in range(i*2,i*2+2):
                        s+=max(0.,image[y,x,k]-.226)
                bright[j,i,k]=s*.25
    return bright

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def photograph(image,halo,time):
    h,w,c=image.shape
    h1,w1,_=halo.shape
    out=np.empty((h,w,3),np.uint8)
    for j in prange(h):
        for i in range(w):
            x=((i+.5)/w-.5)
            y=((j+.5)/h-.5)
            vig=1.-.91*y*y-1.08*x*x
            exposure=1.26*vig
            noise=(frac_hash(i,j,time+177)+frac_hash(i,j,time+341))*1.83
            for k in range(3):
                a=image[j,i,k]+.054*halo[min(j//2,h1-1),min(i//2,w1-1),k]
                q=max(.0,a*exposure)
                q=math.sqrt(q*(1.314*q+.079)/(q*(1.25*q+.451)+.094))
                q=258.*q+noise+.76
                out[j,i,k]=round(min(255.,max(0.,q)))
    return out

def print_frame(image,t):
    radius=image.shape[1]*.004
    halo=blur(halation(image),radius,radius,2)
    return photograph(image,halo,t)
