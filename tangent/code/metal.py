"""Tangent / drawing tools. Fabrication units are mm, Blender distances are m.

+X front, +Y left, +Z up. The chassis origin is at ground midway between axles.
A Part batches any number of details that keep a common local transform.
"""
import bpy as b
import math as m
import numpy as np
import random
from math import sin, cos, pi, tau, atan2, acos, exp, sqrt, radians as rad
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from functools import lru_cache

X=V((1,0,0)); Y=V((0,1,0)); Z=V((0,0,1)); O=V((0,0,0))
ID=Q((1,0,0,0))
MX=M.Identity(3)
def sat(u):return min(1.,max(0.,u))
def ease(t,a=0,b=1):
    u=sat((t-a)/(b-a))
    return u*u*(3-2*u)
def blend(a,b,t):return a+(b-a)*t
def v3(x,y,z):return V((x,y,z))
def R(theta,axis=Z):return M.Rotation(theta,3,axis)
def rotxyz(x,y,z):return Euler((x,y,z)).to_quaternion()
def angle(a,n):return a*tau/n
def circle(n):return [i*tau/n for i in range(n)]
def plane(axis,u=None):
    z=V(axis).normalized()
    if u is None:
        u=X if abs(z.x)<.86 else Y
    y=z.cross(V(u)).normalized()
    x=y.cross(z)
    return x,y,z
def ortho(axis,u=None):
    return M(plane(axis,u)).transposed()
def lin(a,b,n):return [a+(b-a)*i/(n-1) for i in range(n)]
def curve(pts,steps=6):
    # centripetal Catmull-Rom spline. Includes both endpoints.
    pts=list(map(V,pts))
    p=[pts[0]*2-pts[1],*pts,pts[-1]*2-pts[-2]]
    out=[]
    for i in range(len(p)-3):
        a,x,y,d=p[i:i+4]
        l=max(.001,(x-a).length**.5)
        w=max(.001,(y-x).length**.5)
        r=max(.001,(d-y).length**.5)
        v=(x-a)*(w*w/(l*(w+l)))+(y-x)*(l/(w+l))
        q=(d-y)*(w*w/(r*(w+r)))+(y-x)*(r/(w+r))
        for h in range(steps):
            t=h/steps
            out.append(x.lerp(y,t*t*(3-2*t))+v*(t*(1-t)**2)-q*(t*t*(1-t)))
    return out+[pts[-1]]
def bicubic(a,b,c,d,t):
    u=1.-t
    return a*u**3+b*(3*u*u*t)+c*(3*u*t*t)+d*t**3
def between(points,x):
    if x<=points[0][0]:return points[0][1]
    if x>=points[-1][0]:return points[-1][1]
    for i in range(1,len(points)):
        b,y=points[i]
        if b>=x:
            a,v=points[i-1]
            return blend(v,y,(x-a)/(b-a))

@lru_cache(None)
def trig(n):
    return [(cos(a),sin(a))for a in circle(n)]
@lru_cache(None)
def cross_section(w,h,r,k):
    a,b=w*.5,h*.5
    r=min(r,min(a,b)*.999)
    if r<1e-5:return [(-a,-b),(a,-b),(a,b),(-a,b)]
    return [((a-r)*x+r*cos(t),(b-r)*y+r*sin(t))for j,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for t in lin(j*pi/2,(j+1)*pi/2,k+1)]
def rounded_poly(points,dist=7,n=5):
    pts=[V(p) for p in points]
    out=[]
    for i,x in enumerate(pts):
        prev=pts[i-1];nxt=pts[(i+1)%len(pts)]
        a=x+(prev-x).normalized()*min((prev-x).length*.48,dist)
        c=x+(nxt-x).normalized()*min((nxt-x).length*.48,dist)
        for t in lin(0,1,n+1):
            out.append(a*(1-t)**2+x*(2*t*(1-t))+c*t*t)
    return out

materials={}
collections={}
stats=dict(verts=0,faces=0,items=0,objects=0)
def getcoll(label):
    if label not in collections:
        d=b.data.collections.new(label)
        collections[label]=d
        b.context.scene.collection.children.link(d)
    return collections[label]
def link(name,data=None,coll='Coachwork'):
    o=b.data.objects.new(name,data)
    getcoll(coll).objects.link(o)
    return o
def set_pose(obj,loc,rot=ID):
    obj.location=V(loc)*.001
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=rot
parts=[]
class Built:
    def __init__(self,obj,pivot,rig=None,action=None):
        self.obj=obj;self.pivot=V(pivot);self.rig=rig
        obj.rotation_mode='QUATERNION'
        if rig:
            obj.parent=rig.obj
            obj.location=(self.pivot-rig.pivot)*.001
        else:obj.location=self.pivot*.001
        self.action=action
        parts.append(self)
    def pose(self,offset=O,rotation=ID):
        self.obj.location=(self.pivot+V(offset)-(self.rig.pivot if self.rig else O))*.001
        self.obj.rotation_quaternion=rotation
    def bind(self,movement):
        self.action=movement
        return self
    def clone(self,name=None,pivot=None,rig=None,action=None):
        new=self.obj.copy()
        new.name=name or self.obj.name
        self.obj.users_collection[0].objects.link(new)
        return Built(new,pivot if pivot is not None else self.pivot,rig if rig is not None else self.rig,action)
def joint(name,pivot=O,rig=None,action=None,coll='Motion'):
    return Built(link(name,None,coll),pivot,rig,action)

class Part:
    def __init__(self,name,coll='Coachwork'):
        self.name=name;self.coll=coll
        self.v=[];self.f=[];self.m=[];self.s=[];self.names={}
        self.items=0
    def geometry(self,v,f,mat,sm=True):
        if not v:return self
        start=len(self.v)
        self.v.extend(v)
        self.f.extend(tuple(k+start for k in face) for face in f)
        count=len(f)
        self.m.extend([self.names.setdefault(mat,len(self.names))]*count)
        self.s.extend([sm]*count)
        self.items+=1
        return self
    def grid(self,rows,mat,closed=False,loop=False,flip=False,sm=True,caps=False):
        """Width of a row is U. Successive rows advance V. Normal is U cross V."""
        if not len(rows) or not len(rows[0]):return self
        w=len(rows[0]);h=len(rows)
        start=len(self.v)
        for row in rows:
            assert len(row)==w, self.name
            self.v.extend(row)
        f=self.f;s=self.s;ms=self.m
        stripe=isinstance(mat,(tuple,list))
        if not stripe:mi=self.names.setdefault(mat,len(self.names))
        for i in range(h if loop else h-1):
            if stripe:
                key=mat[i%len(mat)]
                if key is None:continue
                mi=self.names.setdefault(key,len(self.names))
            a=start+i*w
            b=start+((i+1)%h)*w
            if flip:f.extend((a+j,b+j,b+j+1,a+j+1) for j in range(w-1))
            else:f.extend((a+j,a+j+1,b+j+1,b+j) for j in range(w-1))
            if closed:
                f.append((a+w-1,b+w-1,b,a) if flip else (a+w-1,a,b,b+w-1))
            q=w if closed else w-1
            ms.extend([mi]*q)
            s.extend([sm]*q)
        if caps:
            end=start+(h-1)*w
            f.append(tuple(range(start,start+w))[::1 if flip else -1])
            f.append(tuple(range(end,end+w))[::-1 if flip else 1])
            ms.extend([mi,mi]);s.extend([False,False])
        self.items+=1
        return self
    def lathe(self,c,axis,profile,mat,n=32,closed=False,sm=True,orient=None,caps=False):
        # Cylindrical surface made from (signed axial position, radius).
        x,y,z=plane(axis,orient)
        radial=[x*cs+y*sn for cs,sn in trig(n)]
        c=V(c)
        rows=[]
        for a,r in profile:
            p=c+a*z
            rows.append([p+r*d for d in radial])
        return self.grid(rows,mat,True,closed,sm=sm,caps=caps)
    def cyl(self,c,axis,r,h,mat,n=24,bev=0,sm=True,orient=None):
        z=h/2
        if bev:
            d=min(bev,r*.92,z*.97)
            profile=[(-z,r-d),(-z+d*.25,r-d*.25),(-z+d,r),(z-d,r),(z-d*.25,r-d*.25),(z,r-d)]
        else:profile=[(-z,r),(z,r)]
        return self.lathe(c,axis,profile,mat,n,sm=sm,orient=orient,caps=True)
    def rod(self,a,b,r,mat,n=20,bev=0,sm=True):
        a,b=V(a),V(b)
        return self.cyl((a+b)*.5,b-a,r,(b-a).length,mat,n,bev,sm=sm)
    def sleeve(self,c,axis,r,inside,h,mat,n=32,bev=0,orient=None):
        a=h*.5
        if bev:
            d=min(bev,(r-inside)*.43,a*.93)
            profile=[(-a,inside+d),(-a,r-d),(-a+d,r),(a-d,r),(a,r-d),(a,inside+d),(a-d,inside),(-a+d,inside)]
        else:profile=[(-a,inside),(-a,r),(a,r),(a,inside)]
        return self.lathe(c,axis,profile,mat,n,True,sm=n>8,orient=orient)
    def ring(self,c,axis,r,t,mat,n=36,k=8):
        return self.lathe(c,axis,[(sn*t,r+cs*t) for cs,sn in trig(k)],mat,n,True)
    def sphere(self,c,r,mat,n=16,k=8,axes=None):
        # Ellipsoids use a radius triplet (x,y,z).
        c=V(c)
        if isinstance(r,(int,float)):r=(r,r,r)
        x,y,z=(X,Y,Z) if axes is None else axes
        ring=[x*(r[0]*cs)+y*(r[1]*sn) for cs,sn in trig(n)]
        return self.grid([[c+z*(r[2]*sin(a))+d*cos(a) for d in ring] for a in lin(-pi/2+.022,pi/2-.022,k+1)],mat,True,caps=True)
    def tube(self,pts,r,mat,n=10,steps=1,caps=True,closed=False):
        points=curve(pts,steps) if steps>1 else list(map(V,pts))
        rows=[]
        u=None
        for i,p in enumerate(points):
            d=points[(i+1)%len(points) if closed else min(i+1,len(points)-1)]-points[i-1 if closed else max(0,i-1)]
            u,w,_=plane(d,u)
            rad=r if isinstance(r,(float,int)) else r[i]
            rows.append([p+u*(rad*x)+w*(rad*y) for x,y in trig(n)])
        return self.grid(rows,mat,True,closed,caps=caps and not closed)
    def plate(self,c,u,w,poly,h,mat,rounding=0,k=4,sm=False):
        c=V(c);u=V(u);w=V(w)
        if rounding:poly=rounded_poly(poly,rounding,k)
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,list(poly[1:])+[poly[0]]))<0:
            poly=poly[::-1]
        n=u.cross(w).normalized()
        return self.grid([[c+u*x+w*y+n*z for x,y in poly] for z in (-h/2,h/2)],mat,True,caps=True,sm=sm)
    def box(self,c,d,mat,bev=0,rot=MX,k=3,fillet=None):
        c=V(c)
        x,y,z=rot.col
        a,w,h=d
        r=min(bev,min(d)*.47)
        corner=fillet if fillet is not None else r
        if r:
            dd=[(r,-h/2),(.293*r,-h/2+.293*r),(0,-h/2+r),(0,h/2-r),(.293*r,h/2-.293*r),(r,h/2)]
        else:dd=[(0,-h/2),(0,h/2)]
        rows=[]
        for offs,depth in dd:
            cp=c+z*depth
            rows.append([cp+x*i+y*j for i,j in cross_section(a-2*offs,w-2*offs,max(.005,corner-offs) if corner else 0,k)])
        return self.grid(rows,mat,True,sm=bool(corner),caps=True)
    def beam(self,a,b,w,h,mat,bev=0,up=Z):
        a,b=V(a),V(b)
        axis=(b-a).normalized()
        lateral=V(up).cross(axis).normalized()
        if lateral.length<.9:lateral=Y
        u=axis.cross(lateral)
        return self.box((a+b)/2,((b-a).length,w,h),mat,bev,M((axis,lateral,u)).transposed())
    def bolt(self,c,axis,r,mat='bright',washer='gun',length=0,orient=None,thread=False):
        c=V(c);d=V(axis).normalized()
        if length:
            self.cyl(c-d*length*.5,d,r*.54,length,mat,10)
            if thread:
                for j in range(min(9,int(length/(r*.235)))):
                    self.ring(c-d*(length-(j+.7)*r*.235),d,r*.54,r*.053,mat,n=10,k=4)
        if washer:self.cyl(c+d*r*.11,d,r*1.15,r*.23,washer,14)
        self.lathe(c,d,[(.175*r,r*.87),(.25*r,r),(.76*r,r),(.86*r,r*.81)],mat,6,sm=False,orient=orient,caps=True)
        return self
    def nut(self,c,axis,r,mat='bright',h=None,orient=None):
        return self.sleeve(c,axis,r,r*.48,h if h is not None else r*.83,mat,6,r*.13,orient)
    def screw(self,c,axis,r,mat='bright',orient=None):
        c=V(c)
        u,w,d=plane(axis,orient)
        self.lathe(c,d,[(0,r),(.31*r,r),(.53*r,.86*r),(.6*r,.61*r)],mat,12,caps=True)
        self.box(c+.61*r*d,(r*1.44,r*.2,r*.035),'void',rot=M((u,w,d)).transposed())
        return self
    def spring(self,a,b,r,wire,loops,mat='piano',n=7,pitch=14,phase=0):
        a,b=V(a),V(b)
        u,v,d=plane(b-a)
        pts=[a.lerp(b,t)+r*(u*cos(t*tau*loops+phase)+v*sin(t*tau*loops+phase)) for t in lin(0,1,int(pitch*loops)+1)]
        return self.tube(pts,wire,mat,n=n)
    def finish(self,pivot=None,rig=None,action=None,sharp=35):
        if not self.v:return None
        xyz=np.array(self.v,dtype=np.float32)
        if pivot is None:pivot=V((xyz.min(axis=0)+xyz.max(axis=0))*.5)
        else:pivot=V(pivot)
        xyz-=np.asarray(pivot,dtype=np.float32)
        xyz*=.001
        data=b.data.meshes.new(self.name)
        data.from_pydata(xyz.tolist(),[],self.f)
        for name in self.names:
            data.materials.append(materials[name])
        data.polygons.foreach_set('material_index',np.asarray(self.m,dtype=np.int32))
        data.polygons.foreach_set('use_smooth',np.asarray(self.s,dtype=np.bool_))
        if sharp:
            data.set_sharp_from_angle(angle=rad(sharp))
        data.update()
        obj=link(self.name,data,self.coll)
        stats['verts']+=len(xyz);stats['faces']+=len(self.f)
        stats['items']+=self.items;stats['objects']+=1
        return Built(obj,pivot,rig,action)
