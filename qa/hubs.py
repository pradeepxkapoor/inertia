"""Measure the axle during each exposure, then fit the photographed rim.

Run with Python after building the silver car. The first pass uses Blender.
The optional second pass works on a rendered MP4 or a folder of image files.
    python qa/hubs.py
    python qa/hubs.py --movie deliverables/The-Braking-Distance.mp4
"""
import sys,json,math
import numpy as np
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent
groups=((0,60,0),(60,132,0),(60,132,1),(132,180,1),(180,252,0),(340,480,0),(340,480,1))

def trace(path):
    import bpy
    from mathutils import Quaternion
    sc=bpy.context.scene
    def curves(o):
        a=o.animation_data.action
        bag=a.layers[0].strips[0].channelbag(o.animation_data.action_slot)
        return {(f.data_path,f.array_index):f for f in bag.fcurves}
    def samples(o):
        c=curves(o)
        def field(key,n):
            cols=[]
            for i in range(n):
                k=c.get((key,i))
                cols.append(np.fromiter((k.evaluate(t) for t in times),float) if k else np.full(len(times),getattr(o,key)[i]))
            return np.asarray(cols).T
        q=field('rotation_quaternion',4)
        q/=np.linalg.norm(q,axis=-1,keepdims=True)
        return field('location',3),np.array([np.array(Quaternion(x).to_matrix()) for x in q])
    shutter=curves(sc)['render.motion_blur_shutter',0]
    width=np.array([shutter.evaluate(f) for f in range(576)])
    fraction=np.array([-.5,-.36,-.25,-.125,0.,.125,.25,.36,.5])
    times=(np.arange(576)[:,None]+width[:,None]*fraction).ravel()
    lens=curves(sc.camera.data)['lens',0]
    K=np.array([lens.evaluate(t) for t in times])*2560./sc.camera.data.sensor_width
    eye,R=samples(sc.camera)
    def project(p):
        a=np.einsum('ni,nij->nj',p-eye,R)
        return K[:,None]*a[:,:2]/(-a[:,2:])*(1,-1)+(1280,540)
    objects=sorted((o for o in sc.objects if o.name.endswith((' / race tyre',' / wire wheel'))),
                   key=lambda o:('driver' in o.name,not o.name.startswith('Front'),'wheel' in o.name))
    assert len(objects)==8
    errors=[];angles=[];centres=[];pupil=[];apparent=[]
    for o in objects:
        front=o.name.startswith('Front')
        sign=1 if 'driver' in o.name else -1
        nominal=np.array([1.185,sign*.665,.346] if front else [-1.185,sign*.69,.368])
        # The first profile in each mesh is a lathe. Fit the true centre
        # directly to the local metal or tyre, independently of its origin.
        n,k=(96,38) if 'wheel' in o.name else (144,31)
        local=np.array([tuple(o.data.vertices[i*k].co) for i in range(n)]).mean(axis=0)
        local[1]+=sign*.078 if k==38 else .73*(.086 if front else .0955)
        p,r=samples(o)
        c=p+r@local
        delta=np.linalg.norm(c-nominal,axis=-1)*1000.
        errors.append(delta)
        angles.append(np.arctan2(r[:,0,2],r[:,0,0]))
        centres.append(np.einsum('ni,nij->nj',nominal-eye,R))
        apparent.append(project(c)-project(nominal))
        pupil.append(project(nominal+np.array([0,sign*.094,0])))
    err=np.stack(errors,-1).reshape(576,9,8)
    angles=np.stack(angles,-1).reshape(576,9,8)
    sub=np.stack(apparent,1).reshape(576,9,8,2)
    c=np.stack(centres,1).reshape(576,9,8,3)[:,4]
    cam=R.reshape(576,9,3,3)[:,4]
    length=K.reshape(576,9)[:,4]
    pupil=np.stack(pupil,1).reshape(576,9,8,2)[:,4]
    np.savez_compressed(path,err=err,angle=angles,offset=sub,cc=c,cam=cam,K=length,pupil=pupil)
    maximum=np.max(err)
    print('Maximum error at nine exposure times per frame = %.7f mm'%maximum)
    for a,b,j in groups:
        e=err[a:b,:,2*j:2*j+2].max()
        p=np.linalg.norm(sub[a:b,:,2*j:2*j+2],axis=-1).max()
        print('Frames %3d-%3d %s  %.6f mm   %.5f px at 1920'%(a,b-1,['front','rear'][j],e,.75*p))
    motion=np.unwrap(angles[:60,4,0])
    print('Opening rotation per frame',np.degrees(np.diff(motion))[[0,-1]])
    if '--inspect-only' not in sys.argv:
        assert np.allclose(np.sin(.5*(angles[:,:,0::2]-angles[:,:,1::2])),0,atol=.0001)
        assert .04<np.diff(motion).min() and np.diff(motion).max()<.25
        assert maximum<.001,'Axle movement exceeds one micrometre'
        print('All 41,472 wheel poses within 1 micrometre of the axle')

def check(data,source,output,expected,groups=groups,first=0):
    import cv2 as cv
    cv.setNumThreads(2)
    cc,cam,K=[data[k] for k in ('cc','cam','K')]
    def fit(pic,f,j):
        h,w=pic.shape[:2]
        def project(xz):
            p=np.stack((xz[...,0],np.full(xz.shape[:2],-.074),xz[...,1]),axis=2)
            # On the sandbar the front tyres steer independently.
            xyz=cc[f,2*j]+p@(cam[f,j] if cam.ndim==4 else cam[f])
            return xyz[...,:2]*K[f]*(w/2560.)/(-xyz[...,2:])*(1,-1)+(w/2,h/2)
        a=np.arange(224)*2*np.pi/224
        r=np.linspace(.167,.254,121)
        normals=np.stack((np.cos(a),np.sin(a)),axis=1)
        q=project(normals[:,None,:]*r[None,:,None])
        margin=(h-w*27/64.)*.5
        valid=(q[:,:,0]>1.)&(q[:,:,0]<w-2.)&(q[:,:,1]>1.+margin)&(q[:,:,1]<h-margin-2.)
        gray=cv.cvtColor(cv.remap(pic,np.asarray(q,'f'),None,cv.INTER_LINEAR),cv.COLOR_BGR2GRAY).astype('f')
        smooth=cv.GaussianBlur(gray,(0,0),2.7,.71)
        wt=-np.gradient(smooth,axis=1)*valid
        peak=np.argmax(wt*np.exp(-((r-.219)/.028)**2),axis=1)
        edge=r[peak]
        conf=np.clip(wt[np.arange(len(a)),peak]/4.,0,1)*valid.all(1)
        B=np.column_stack((normals,np.ones(len(a))))
        sol=np.array([0.,0.,.217])
        for s in (.029,.018,.009,.005,.003,.0025):
            loss=conf/(1.+((B@sol-edge)/s)**2)
            sol=np.linalg.lstsq(B*loss[:,None],edge*loss,rcond=None)[0]
        p=project(np.array([[[0.,0.],sol[:2]]]))[0]
        return np.r_[(p[1]-p[0])*1920./w,sol[2],np.mean(conf)]
    if source.is_file():
        cap=cv.VideoCapture(str(source),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
        assert cap.isOpened()
        if first:assert cap.set(cv.CAP_PROP_POS_FRAMES,first)
    frames=[];report=[]
    for f in range(max(end for _,end,_ in groups)):
        active=[j for a,b,j in groups if a<=f<b]
        if source.is_dir():
            file=source/f'{f:04}.png'
            if not active or not file.is_file():continue
            im=cv.imread(str(file))
        else:
            if not active:cap.grab();continue
            ok,im=cap.read()
            if not ok:break
        for j in active:frames.append([f,j,*fit(im,f,j)])
    if source.is_file():cap.release()
    if not frames:raise RuntimeError('No frames in the requested intervals')
    rows=np.array(frames)
    for a,b,j in groups:
        q=rows[(rows[:,0]>=a)&(rows[:,0]<b)&(rows[:,1]==j)]
        if len(q)<4:continue
        dif=np.linalg.norm(np.diff(q[:,2:4],axis=0),axis=-1)[np.diff(q[:,0])==1]
        if len(dif)<2:continue
        result=dict(first=a,last=b-1,axle=['front','rear'][j],frames=len(q),radius_mm=round(float(np.median(q[:,4]))*1000,2),
                    median_px=round(float(np.median(dif)),4),p90_px=round(float(np.percentile(dif,90)),4))
        report.append(result)
        print(result)
    output.write_text(json.dumps(dict(name=source.name,width=1920,groups=report,measurements=frames),indent=1),encoding='utf8')
    if expected:
        assert len(report)==len(groups)
        assert all(item['frames']==item['last']-item['first']+1 for item in report),report
        assert all(item['median_px']<1.0 for item in report),report

if __name__=='__main__':
    if '--' in sys.argv:trace(Path(sys.argv[sys.argv.index('--')+1]))
    else:
        import argparse,subprocess
        sys.path.insert(0,str(root))
        from production import BLENDER,ART
        parser=argparse.ArgumentParser(description=__doc__)
        parser.add_argument('--blend',type=Path,default=ART/'Scenes/The-Braking-Distance.blend')
        parser.add_argument('--movie',type=Path)
        parser.add_argument('--out',type=Path,default=here/'axles')
        parser.add_argument('--inspect-only',action='store_true')
        parser.add_argument('--reuse',action='store_true')
        a=parser.parse_args()
        a.out.mkdir(parents=True,exist_ok=True)
        path=a.out/'motion.npz'
        if not (a.reuse and path.is_file()):
            subprocess.run([str(BLENDER),'-b','--factory-startup',str(a.blend),'-t','3','--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',str(path)]+(['--inspect-only'] if a.inspect_only else []),check=True)
        if a.movie:check(np.load(path),a.movie,a.out/(a.movie.stem+'.json'),not a.inspect_only)
