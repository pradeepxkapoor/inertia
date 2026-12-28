"""Render the interior motion from the baked geometry, camera and shutter.

python edit/radiograph.py braking 18 81 254 351 534 --width 1280 --out qa/inside
python edit/radiograph.py tangent --resume
"""
from pathlib import Path
import argparse, os, sys, subprocess, time, struct, shutil
import numpy as np
from numba import njit
import cv2 as cv
from transmission import stock,expose,ART,ROOT,BLENDER,scenes

@njit(cache=True)
def project(parts,vert,faces,coef,poses,lens,focus,side,depth,solo,hero,bias):
    # Keep the dimensions of every overlap. Culling backfaces would discard
    # far walls, which are important in the resulting radiograph.
    rays=np.empty((len(vert),6),'f')
    out=np.empty((len(faces),8),'f')
    n=0
    for q in range(len(parts)):
        first,vertices,base,count,band=parts[q]
        if solo and band!=4:continue
        if band==4:band=3
        m=poses[q]
        if m[3,0]==0 and m[3,1]==0 and m[3,2]==0:continue
        left,right,top,bottom=1.e8,-1.e8,1.e8,-1.e8
        for i in range(first,first+vertices):
            x,y,z=vert[i]
            for a in range(4):
                rays[i,a]=m[a,0]*x+m[a,1]*y+m[a,2]*z+m[a,3]
            dist=max(focus[1],-rays[i,2])
            u=.5+.5*(lens[0,0]*rays[i,0]/dist-lens[0,2])
            v=.5-.5*(lens[1,1]*rays[i,1]/dist-lens[1,2])
            left=min(left,u);right=max(right,u);top=min(top,v);bottom=max(bottom,v)
            rays[i,4]=u;rays[i,5]=v
        if right<0 or left>=1 or bottom<0 or top>=1:continue
        for i in range(base,base+count):
            a,b,c=faces[i]
            if max(rays[a,2],rays[b,2],rays[c,2])>-focus[1]:continue
            u1=rays[a,4];v1=rays[a,5];u2=rays[b,4];v2=rays[b,5];u3=rays[c,4];v3=rays[c,5]
            if min(u1,u2,u3)>1 or max(u1,u2,u3)<0 or min(v1,v2,v3)>1 or max(v1,v2,v3)<0:continue
            x,y,z=rays[a,0],rays[a,1],rays[a,2]
            ax,ay,az=rays[b,0]-x,rays[b,1]-y,rays[b,2]-z
            bx,by,bz=rays[c,0]-x,rays[c,1]-y,rays[c,2]-z
            nx,ny,nz=ay*bz-by*az,az*bx-bz*ax,ax*by-bx*ay
            xx,yy,zz=x+(ax+bx)/3,y+(ay+by)/3,z+(az+bz)/3
            c2=(nx*xx+ny*yy+nz*zz)**2/max((nx*nx+ny*ny+nz*nz)*(xx*xx+yy*yy+zz*zz),1.e-25)
            strength=coef[i]*bias[q]/np.sqrt(.029+c2)
            if side>0:
                yy=(rays[a,3]+rays[b,3]+rays[c,3])/3
                strength*=1.-side*(.08+.53*np.tanh((yy-.02)*2.5))
            if depth>0:
                # Let the designated area of focus contribute most in macro
                # shots. This is a focal section of the moving mechanism.
                strength/=1.+((zz+focus[0])/depth)**2
            out[n,0]=u1;out[n,1]=v1;out[n,2]=u2;out[n,3]=v2;out[n,4]=u3;out[n,5]=v3
            out[n,6]=strength*hero;out[n,7]=band;n+=1
    return out[:n]

def setup(film,reuse=False):
    path=ROOT/'work'/film/'poses.npz'
    path.parent.mkdir(parents=True,exist_ok=True)
    master=ART/'Scenes'/(scenes[film]['title']+'.blend')
    if not reuse or not path.is_file() or path.stat().st_mtime<master.stat().st_mtime:
        subprocess.run([str(BLENDER),'-b','--factory-startup',str(master),'-t','3','--python-exit-code','1',
                        '-P',str(ROOT/'shared'/'transmit.py'),'--',str(path),'all'],cwd=ROOT,check=True)
    with np.load(path) as fp:d={k:fp[k] for k in fp.files}
    return d

def emulsion(pic,f):
    """Fine photosensitive grain and a little scattering in the emulsion."""
    h,w=pic.shape[:2]
    y=cv.cvtColor(pic,cv.COLOR_BGR2GRAY).astype('f')/65535.
    low=cv.resize(np.maximum(y-.12,0),(768,324),interpolation=cv.INTER_AREA)
    near=cv.resize(cv.GaussianBlur(low,(0,0),1.48),(w,h),interpolation=cv.INTER_LINEAR)
    far=cv.resize(cv.GaussianBlur(low,(0,0),8.2),(w,h),interpolation=cv.INTER_LINEAR)
    noise=np.random.default_rng(10400+f).standard_normal((h,w),dtype='f')
    diff=(.114*near+.13*far)*(1.-y)+noise*(.0011+.0048*y*(1.-y)*4.)
    diff+=(.104*np.maximum(y-.035,0.)*(1.-y)-.0048)
    for j in range(3):
        pic[:,:,j]=np.clip(pic[:,:,j]+diff*65535.,0,65535).astype('uint16')
    return pic

def negative(film,d,f,w,factor,sharp):
    brake=film=='braking'
    solo=brake and f>=480
    side=min(1.,max(0.,(260-f)/76.))
    depth=0.
    gain=1.
    bias=np.ones(len(d['parts']),'f')
    if brake:
        if f<60:
            depth=.32;side=0.;gain=1.21
            for i,name in enumerate(d['name']):
                if 'wire wheel' in name or 'race tyre' in name:bias[i]=1.47
                elif d['parts'][i,-1]==2:bias[i]=.5
        elif 132<=f<180:
            for i,name in enumerate(d['name']):
                if 'Wind brake' in name:bias[i]=2.45
                elif d['parts'][i,-1]==2:bias[i]=.58
        elif 252<=f<340:
            depth=.115+.21*(f-252)/88
            gain=1.35
            for i,name in enumerate(d['name']):
                bias[i]=3.3 if name in ['Piston 3','Floating pin 3'] else .55
        elif 340<=f<480:
            gain=1.7
            for i,b in enumerate(d['parts']):
                if b[4]==0:bias[i]=1.67
        elif solo:gain=7.2
    else:
        if f<72:depth=.75;side=.25;gain=1.24
        elif 228<=f<320:
            depth=.325;side=0.;gain=1.34+.38*min(1,(f-228)/45.)
            for i,name in enumerate(d['name']):
                if 'piston' in name.lower() or 'rod' in name:bias[i]=1.64
        elif f>=320:
            gain=1.6 if f<468 else 1.78
            for i,b in enumerate(d['parts']):
                if b[4]==0:bias[i]=1.82
                elif b[4]==2:bias[i]=1.65 if f<468 else 2.6
    idx=np.where(d['ticks'][:,0]==f)[0]
    if sharp:idx=idx[:1]
    h=round(27*w/64)
    picture=None
    for i in idx:
        tri=project(d['parts'],d['v'],d['tri'],d['coef'],d['transform'][i],d['lens'][i],
                    d['focus'][i],side,depth,solo,gain,bias)
        if len(tri)<2:raise ValueError(f'Empty view at {f}')
        den=expose(tri,w,h,factor)
        del tri
        image=stock(den,film,w)
        del den
        if len(idx)==1:picture=image
        elif picture is None:picture=image.astype('f')*.4
        else:picture+=image*.30
    return emulsion(picture.astype(np.uint16,copy=False),f)

def render(args):
    film=args.film
    out=args.out or ROOT/'work'/film/'transmission'
    out.mkdir(parents=True,exist_ok=True)
    frames=[]
    for s in args.frames or ['0:576']:
        if ':' in s:
            a=slice(*(int(x) if x else None for x in s.split(':')))
            frames.extend(range(*a.indices(576)))
        else:frames.append(int(s))
    assert frames and min(frames)>=0 and max(frames)<576
    d=setup(film,args.reuse)
    cv.setNumThreads(3)
    prev=time.time()
    for f in frames:
        dest=out/f'{f:04d}.png'
        if args.resume and dest.exists():
            with dest.open('rb') as fp:
                head=fp.read(25)
                fp.seek(-8,2)
                if fp.read(4)==b'IEND' and struct.unpack('>IIB',head[16:])==(args.width,round(args.width*27/64),16):continue
        if shutil.disk_usage(out).free<7.2e9:raise OSError('Minimum free space reached')
        if (out/'pause.after.frame').exists():break
        result=negative(film,d,f,args.width,args.oversample,args.sharp)
        name=out/f'part-{os.getpid()}.png'
        assert cv.imwrite(str(name),result,[cv.IMWRITE_PNG_COMPRESSION,2])
        os.replace(name,dest)
        if f%12==11 or len(frames)<50:
            print(film,f,'in',round(time.time()-prev,2),'sec',flush=True)
            prev=time.time()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('film',choices=list(scenes))
    p.add_argument('frames',nargs='*')
    p.add_argument('--width',type=int,default=2560)
    p.add_argument('--out',type=Path)
    p.add_argument('--oversample',type=int,default=2)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--reuse',action='store_true')
    p.add_argument('--sharp',action='store_true')
    render(p.parse_intermixed_args())
