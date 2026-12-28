"""Procedural fabrication library for INERTIA • The Braking Distance.
All dimensions in metres. X is forward. -Y is the exhaust flank.
Each rigid piece stores cells in common design coordinates. Motion is absolute.
"""
from math import pi, tau, sin, cos, tan, atan2, acos, radians, sqrt
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
from functools import lru_cache
import random, time, os, sys
A=np.asarray
v=lambda *x:np.array(x,float)
X,Y,Z=np.eye(3)
O=np.zeros(3)
I=np.eye(3)
CUBE=np.eye(4)
SC=bpy.context.scene
CLOCK=time.perf_counter()
def tick(*a):
    print('At %.2f s'%(time.perf_counter()-CLOCK),*a,flush=True)
def unit(a):
    a=A(a,dtype=float)
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def frame(w,u=None):
    """Right handed frame with local z = w. Use u to set the x direction."""
    w=unit(w)
    if u is None:u=X if abs(w[0])<.87 else Y
    y=unit(np.cross(w,u))
    return np.stack([np.cross(y,w),y,w],axis=1)
def rot(a=(0,0,0)):return A(Euler(tuple(a),'XYZ').to_matrix())
def deg(a=(0,0,0)):return rot(np.radians(a))
def spin(a,axis):return A(Matrix.Rotation(a,3,Vector(axis)))
def around(p,R=I,shift=O):
    T=np.eye(4)
    T[:3,:3]=R
    T[:3,3]=p+shift-R@p
    return T
def clamp(x):return min(1.,max(0.,x))
def smooth(x):return x*x*(3-2*x)
def ease(a,b,x):return smooth(clamp((x-a)/(b-a)))
def blend(a,b,t):return (1-t)*a+t*b
def samples(a,b,n):return np.linspace(a,b,n)
def hermite(u,tab,flat=False):
    """Local interpolating cubic through unequally spaced vector keys."""
    tab=A(tab,float)
    t,y=tab[:,0],tab[:,1:]
    z=np.clip(A(u,float),t[0],t[-1])
    sec=np.diff(y,axis=0)/np.diff(t)[:,None]
    tangent=np.row_stack([sec[0],.5*(sec[1:]+sec[:-1]),sec[-1]])
    if flat:tangent[0]=tangent[-1]=0
    i=np.clip(np.searchsorted(t,z,side='right')-1,0,len(t)-2)
    h=t[i+1]-t[i]
    f=((z-t[i])/h)[...,None]
    h=h[...,None]
    return blend(y[i],y[i+1],smooth(f)) + h*f*(1-f)*((1-f)*tangent[i]-f*tangent[i+1])
def cat(chain,s=8,closed=False):
    q=A(chain,dtype=float)
    if len(q)<3 or not s:return q
    if closed:q=np.concatenate([q[-1:],q,q[:2]])
    else:q=np.concatenate([2*q[0:1]-q[1:2],q,2*q[-1:]-q[-2:-1]])
    n=len(q)-3
    u=np.linspace(0,n,n*s+int(not closed),endpoint=not closed)
    i=np.minimum(u.astype(int),n-1)
    t=(u-i)[:,None]
    a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]
    return .5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
@lru_cache(None)
def quadgrid(n,m,wrap,loop,rev):
    ix=np.arange(n*m,dtype=np.int32).reshape(n,m)
    if wrap:ix=np.concatenate([ix,ix[:1]],axis=0)
    if loop:ix=np.concatenate([ix,ix[:,:1]],axis=1)
    quads=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],axis=-1).reshape(-1,4)
    return quads[:,::-1] if rev else quads
@lru_cache(None)
def cs(n):
    t=np.arange(n)*(tau/n)
    return np.column_stack([np.cos(t),np.sin(t)])
def frompts(points,center,basis):
    return A(points)@A(basis).T+A(center)
def rounded_xy(rx,ry,r,n=6):
    r=min(r,rx*.999,ry*.999)
    uv=np.linspace(0,pi/2,n)
    q=np.column_stack([rx-r+r*np.cos(uv),ry-r+r*np.sin(uv)])
    return np.concatenate([q,q[::-1]*(-1,1),-q,q[::-1]*(1,-1)])
def superround(u,ex):
    return np.sign(u)*np.power(np.abs(u),ex)
def ellipse(rx,ry,n=80,e=1.):
    return superround(cs(n),e)*(rx,ry)
def beam(s,e):
    d=A(e)-A(s)
    return (A(s)+A(e))*.5,np.linalg.norm(d),frame(d)
def obj(name,data,col=None):
    o=bpy.data.objects.new(name,data)
    (col or SC.collection).objects.link(o)
    return o
def scl(name):
    c=bpy.data.collections.get(name)
    if not c:
        c=bpy.data.collections.new(name)
        SC.collection.children.link(c)
    return c
def bind(name,verts,fac,materials,mids=None,smooth=True,normals=None,col=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],fac)
    for m in materials:data.materials.append(m)
    poly=data.polygons
    if mids is not None:poly.foreach_set('material_index',A(mids,np.int32))
    if isinstance(smooth,bool):
        if smooth:data.shade_smooth()
    else:poly.foreach_set('use_smooth',A(smooth,bool))
    if normals is not None:
        data.normals_split_custom_set_from_vertices(A(normals,dtype=np.float32).tolist())
    return obj(name,data,col)
class Assembly:
    def __init__(self):
        self.all=[]
        self.t=0
        self.nvert=self.nfaces=0
        self.fragments=0
        self.by_name={}
    def bake(self):
        for p in self.all:p.bake()
        tick('Moving groups',len(self.all),'subparts',self.fragments,'vertices',self.nvert,'faces',self.nfaces)
    def apply(self,context):
        for p in self.all:p.update(context)
rig=Assembly()
class Part:
    """All cells grouped into one rigid body. An optional function overrides the scatter transform."""
    def __init__(self,name,parent=None,pivot=None,shift=O,turn=O,start=.0,end=1,lift=0,wind=0,fn=None,col=None,delay=0):
        self.name=name
        self.parent=parent
        self.collection=col or (parent.collection if parent else 'Shell')
        self.pivot=A(pivot,float) if pivot is not None else None
        self.shift=A(shift,float)
        self.turn=np.radians(turn)
        self.start=start
        self.end=end
        self.lift=lift
        self.wind=wind
        self.delay=delay
        self.fn=fn
        self.meshes=[]
        self.T=CUBE
        self.cells=[]
        rig.all.append(self)
        rig.by_name[name]=self
    def action(self,c):
        if self.fn:return self.fn(c)
        t=clamp((c.release-self.start)/(self.end-self.start))
        u=t*t*(2.35-1.35*t)
        u=.65*smooth(t)+.35*u
        if t==0:return CUBE
        d=self.shift*u
        h=4*u*(1-u)
        d[2]+=self.lift*h
        d[1]+=self.wind*h
        return around(self.pivot,rot(self.turn*(.27*t+.73*u)),d)
    def update(self,c):
        T=self.action(c)
        if self.parent:T=self.parent.T@T
        self.T=T
        for o in self.meshes:o.matrix_world=Matrix(T)
    def add(self,xyz,faces,mat,shade=True,normals=None):
        xyz=A(xyz,dtype=np.float32).reshape((-1,3))
        if len(xyz)==0:return
        self.cells.append((xyz,faces,mat,shade,normals))
    def bake(self):
        if self.cells:
            verts=[]; polys=[]; mids=[]; norms=[]; smooths=[]
            materials={}
            n=0
            attr=any(c[4] is not None for c in self.cells)
            for xyz,faces,ma,shade,norm in self.cells:
                verts.append(xyz)
                if isinstance(faces,np.ndarray):polys.extend((faces+n).tolist())
                else:polys.extend([tuple(i+n for i in f) for f in faces])
                k=materials.setdefault(ma,len(materials))
                mids.extend([k]*len(faces))
                if isinstance(shade,bool):smooths.extend([shade]*len(faces))
                else:smooths.extend(shade)
                if attr:norms.append(np.zeros_like(xyz) if norm is None else A(norm).reshape(-1,3))
                n+=len(xyz)
            verts=np.concatenate(verts)
            if self.pivot is None:self.pivot=(verts.min(axis=0)+verts.max(axis=0))*.5
            rig.nvert+=n;rig.nfaces+=len(polys);rig.fragments+=len(self.cells)
            self.meshes.append(bind(self.name,verts.tolist(),polys,list(materials.keys()),mids,smooths,np.concatenate(norms) if attr else None,scl(self.collection)))
            self.cells.clear()
        if self.pivot is None:self.pivot=O
    def grid(self,xyz,m,wrap=False,loop=False,rev=False,shade=True,normals=None):
        xyz=A(xyz)
        self.add(xyz,quadgrid(*xyz.shape[:2],wrap,loop,rev),m,shade,normals)
    def lathe(self,c,profile,m,axis=Z,n=32,closed=False,cap=True,shade=True,basis=None,phase=0):
        """Lathe profile tuples (axial, radial), from bottom to top."""
        b=frame(axis) if basis is None else basis
        if phase:b=b@rot((0,0,phase))
        p=A(profile)
        xy=cs(n)
        xyz=(xy@b[:,:2].T)[:,None,:]*p[None,:,1,None]+p[None,:,0,None]*b[:,2]+A(c)
        if closed or not cap:self.grid(xyz,m,True,closed,shade=shade);return
        l=len(p)
        faces=quadgrid(n,l,True,False,False).tolist()
        faces += [list(range((n-1)*l,-1,-l)),list(range(l-1,n*l,l))]
        self.add(xyz,faces,m,[shade]*(len(faces)-2)+[False]*2)
    def cyl(self,c,r,h,m,axis=Z,n=24,bevel=0,shade=True,phase=0):
        a=h*.5; b=min(a*.88,r*.9,bevel)
        p=[(-a,r),(a,r)] if not b else [(-a,r-b),(-a+.28*b,r-.28*b),(-a+b,r),(a-b,r),(a-.28*b,r-.28*b),(a,r-b)]
        self.lathe(c,p,m,axis,n,shade=shade,phase=phase)
    def ring(self,c,r,ir,h,m,axis=Z,n=32,bevel=0,shade=True):
        a=h*.5; b=min(a*.88,(r-ir)*.42,bevel)
        if b:p=[(-a,r-b),(-a+b,r), (a-b,r),(a,r-b),(a,ir+b),(a-b,ir),(-a+b,ir),(-a,ir+b)]
        else:p=[(-a,r),(a,r),(a,ir),(-a,ir)]
        self.lathe(c,p,m,axis,n,True,shade=shade)
    def torus(self,c,r,b,m,axis=Z,n=40,k=8):
        self.lathe(c,[(z*b,r+y*b) for y,z in cs(k)],m,axis,n,True)
    def ball(self,c,r,m,basis=I,n=24,k=12):
        u=np.linspace(-pi/2+.002,pi/2-.002,k)
        xy=cs(n)[:,None,:]*np.cos(u)[None,:,None]
        xyz=np.concatenate([xy,np.broadcast_to(np.sin(u)[None,:,None],(n,k,1))],axis=2)
        self.grid(frompts(xyz*r,c,basis),m,True)
    def bar(self,a,b,r,m,n=12,cap=True):
        c,l,q=beam(a,b)
        self.lathe(c,[(-l/2,r),(l/2,r)],m,n=n,basis=q,cap=cap)
    def tube(self,pts,r,m,n=10,s=0,closed=False,cap=False):
        pts=A(pts,dtype=float)
        if s:pts=cat(pts,s,closed)
        tangent=np.roll(pts,-1,axis=0)-np.roll(pts,1,axis=0)
        if not closed:tangent[0]=pts[1]-pts[0];tangent[-1]=pts[-1]-pts[-2]
        tangent=unit(tangent)
        basis=frame(tangent[0])
        u=basis[:,0]
        av=[]
        for w in tangent:
            u=u-(u@w)*w
            norm=sqrt(u@u)
            if norm<1e-7:u=frame(w)[:,0]
            else:u/=norm
            av.append(u)
        av=A(av);bv=np.cross(tangent,av)
        xy=cs(n)
        xyz=pts[None,:,:]+(av[None,:,:]*xy[:,0,None,None]+bv[None,:,:]*xy[:,1,None,None])*A(r).reshape((1,-1,1))
        self.grid(xyz,m,True,closed)
        if cap:
            self.add(xyz[:,0],[tuple(range(n-1,-1,-1))],m,False)
            self.add(xyz[:,-1],[tuple(range(n))],m,False)
    def prism(self,c,path,h,m,basis=I,bevel=0,shade=True):
        """Extruded CCW contour in XY with optional bevels. Local origin at centre."""
        path=A(path,dtype=float)
        a=h*.5; b=min(a*.94,bevel)
        n=len(path)
        if b:
            d=unit(path-np.roll(path,1,axis=0))
            d1=np.roll(d,-1,axis=0)
            w=(d+d1)[:,::-1]*(-1,1)
            w=w/np.maximum((1+(d*d1).sum(axis=1))[:,None],.12)
            sections=[(-a,b),(-a+.3*b,.3*b),(-a+b,0),(a-b,0),(a-.3*b,.3*b),(a,b)]
        else:sections=[(-a,0),(a,0)];w=0
        xyz=np.stack([np.column_stack([path+w*off,np.full(n,z)]) for z,off in sections],axis=1)
        xyz=frompts(xyz,c,basis)
        l=len(sections)
        f=quadgrid(n,l,True,False,False).tolist()
        f+=[list(range((n-1)*l,-1,-l)),list(range(l-1,n*l,l))]
        self.add(xyz,f,m,[shade]*(len(f)-2)+[False,False])
    def box(self,c,d,m,b=0,basis=I,n=4):
        dx,dy,dz=A(d)*.5
        b=min(dx*.96,dy*.96,b)
        path=rounded_xy(dx,dy,b,n) if b>0 else [(-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy)]
        self.prism(c,path,dz*2,m,basis,b,shade=bool(b))
    def stud(self,c,r,ma,axis=Z,washer=None,shaft=0,phase=0,faced=False):
        """Hex bolt with stamped cap and flat washer. c is the bearing face."""
        a=unit(axis)
        c=A(c)
        if shaft:self.cyl(c-a*shaft*.5,.51*r,shaft,ma,a,12)
        if washer:
            self.cyl(c+.074*r*a,r*1.17,.15*r,washer,a,16)
            c=c+.15*r*a
        self.lathe(c,[(0,r),(.58*r,r),(.75*r,.80*r)],ma,a,6,shade=False,phase=phase)
        if faced:self.cyl(c+a*.752*r,.52*r,.018*r,ma,a,12)
    def screw(self,c,r,ma,mark,axis=Z,phase=0):
        a=unit(axis)
        c=A(c)
        self.lathe(c,[(-.15*r,r),(.04*r,r),(.29*r,.81*r),(.36*r,.64*r)],ma,a,18)
        self.box(c+.367*r*a,(1.52*r,.14*r,.058*r),mark,basis=frame(a)@rot((0,0,phase)))
