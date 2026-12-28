"""Common geometry and native shutter samples for the two opposing roads."""
import sys,os,math,random,time,json
from pathlib import Path
from math import pi,sin,cos,exp,tau,radians,sqrt,atan2
from mathutils import Vector as V,Quaternion as Q,Matrix as M
import bpy,numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path[:0]=[str(ROOT/'shared'),str(ROOT/'braking'/'tide')]
from negative import store_action
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='INERTIA   /   The crossing'
SCORE=ROOT/'work/show/confluence.wav'
DECK=4.88
CUTS={0:'Blue • running',60:'Red • running',108:'No. 8',180:'Between reels',516:'No. 17',564:'Between reels II',900:'The two roads',1140:'Inside the washer',1260:'The passing',1356:'End'}
# The car inserts occupy the gaps between these ranges in the final cut.
RANGES=((0,180),(516,564),(900,1356))
def live(f):return any(lo<=f<hi for lo,hi in RANGES)
def domain(a,b,skip=False):
    frames=[]
    for i in range(a,b):
        if skip and not live(i):continue
        # Never interpolate a shutter sample through the next lens or
        # between reels. Bracket every frame, including the cuts.
        frames.extend((i-.181,i,i+.181))
    return np.array(frames)
T=domain(0,1356,True)
F=np.array([*range(180),*range(516,564),*range(900,1356)])
if os.environ.get('TEST_POSES'):
    F=np.array(sorted({int(x) for x in os.environ['TEST_POSES'].split(',')}))
    T=np.array([x for x in T if round(x) in set(F)])
    assert len(F)>0 and all(live(i) for i in F)
X=(1,0,0);Y=(0,1,0);Z=(0,0,1)
def clamp(v):return max(0.,min(1.,v))
def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)
def ease(a,b,x):return smooth((x-a)/(b-a))
def interp(f,knots):
    """Cubic interpolation on unequal shot lengths."""
    if f<=knots[0][0]:return np.array(knots[0][1:])
    if f>=knots[-1][0]:return np.array(knots[-1][1:])
    i=next(k for k,pt in enumerate(knots) if pt[0]>f)-1
    j=i+1
    before=max(i-1,0);after=min(j+1,len(knots)-1)
    t,a=knots[i][0],np.asarray(knots[i][1:])
    t1,b=knots[j][0],np.asarray(knots[j][1:])
    u=(f-t)/(t1-t);s=smooth(u)
    la=(b-np.array(knots[before][1:]))*(t1-t)/(t1-knots[before][0])
    lb=(np.array(knots[after][1:])-a)*(t1-t)/(knots[after][0]-t)
    return a*(1-s)+b*s+u*(1-u)*((1-u)*la-u*lb)

def collection(name):
    c=bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c
RIG=collection('01   /   Camera and light')
def add(name,mesh=None,col=None,parent=None):
    o=bpy.data.objects.new(name,mesh)
    (col or RIG).objects.link(o)
    if parent:o.parent=parent
    return o
def geometry(name,co,polys,mats=(),index=None,smooth=False,tex=None):
    m=bpy.data.meshes.new(name)
    a=np.asarray(co,dtype='f').reshape(-1,3)
    p=np.asarray(polys,dtype=np.int32)
    k=p.shape[1]
    m.vertices.add(len(a));m.vertices.foreach_set('co',a.ravel())
    m.loops.add(p.size);m.loops.foreach_set('vertex_index',p.ravel())
    m.polygons.add(len(p));m.polygons.foreach_set('loop_start',np.arange(0,p.size,k,dtype='i'))
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(p),dtype=bool))
    for mat in mats:m.materials.append(mat)
    if index is not None:m.polygons.foreach_set('material_index',np.asarray(index,'i').ravel())
    m.update(calc_edges=True)
    if tex is not None:
        uv=m.uv_layers.new(name='Sun and rain')
        uv.data.foreach_set('uv',np.asarray(tex,'f').reshape((-1,2))[p.ravel()].ravel())
    return m
def faces(nx,ny):
    q=(np.arange(nx*ny).reshape(nx,ny)[:-1,:-1]).ravel()
    return np.stack([q,q+ny,q+ny+1,q+1],axis=-1)
def animate(o,field,times,array,step=False):
    a=np.asarray(array,'f')
    if a.ndim==1:
        # Handles RNA paths such as dof.focus_distance and motion blur.
        target=o
        for k in field.split('.')[:-1]:target=getattr(target,k)
        ident=field.split('.')[-1]
        setattr(target,ident,bool(a[0]) if step else float(a[0]))
    else:setattr(o,field,a[0].tolist())
    if step or np.max(np.abs(a-a[0]))>1.e-8:
        store_action(o,field,a,np.asarray(times,'f'),discrete=step)
def orient(o,times,q):
    a=np.array(q,'f')
    flip=(a[:-1]*a[1:]).sum(1)<0
    a[1:]*=np.cumprod(np.where(flip,-1.,1.))[:,None]
    o.rotation_mode='QUATERNION'
    animate(o,'rotation_quaternion',times,a)
def motion(o,times,loc,q):
    animate(o,'location',times,loc)
    orient(o,times,q)
def visible(o,when):
    nums=np.array([0,59,60,107,108,179,180,515,516,563,564,899,900,1139,1140,1259,1260,1355])
    hide=[not when(f) for f in nums]
    animate(o,'hide_render',nums-.5,hide,True)
    animate(o,'hide_viewport',nums-.5,hide,True)
def downward(f):return 59.5<=f<107.5 or 515.5<=f<563.5
def separation(f):
    """Distance remaining per car until the noses pass each other.
    Constant travel, then a ramp to high speed photography and out again.
    """
    if f<899.5:return 0.
    p=min(1.,(f-900)/110.)
    a=5.26+.0047*(1010-f)+.215*110*(1.-p)**3
    # Reserve the path under each roof for the suspended metalwork.
    return a-1.14*ease(953,1040,f)-.24*ease(1064,1144,f)-.32*ease(1158,1258,f)-1.03*(max(0.,f-1276.)**3/5184. if f<1300. else (8./3.+(f-1300.)/3.+.024*min(12.,f-1300.)**2+.576*max(0.,f-1312.)))
def race(f,red):
    if f<899.5:
        start,speed=(60.,.81) if f<107.5 and red else (516.,.73) if red else (0.,.83) if f<59.5 else (108.,.752)
        origin=-23. if f<59.5 else -12. if f<107.5 else -34. if f<179.5 else -11.
        return origin+speed*(f-start)
    return -separation(f)
def base(f,red):
    x=race(f,red)
    return V((-x,.16,DECK)) if red else V((x,-.16,0))
def world(p,red=False):return V((-p[0],p[1],DECK-p[2])) if red else V(p)
def tick(*m):print('Crossing',*m,flush=True)
