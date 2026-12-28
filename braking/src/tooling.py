"""Machining operations used for exposed components.
Positive coordinate systems. Cut-outs, ports and oil holes are actual geometry.
"""
from workshop import *
import finish as M
from mathutils.geometry import delaunay_2d_cdt

def drilled(p,c,contour,holes,height,m,bs=I,wall=None,edge=None,smooth=True):
    """Extrude a face with closed interior openings. All paths are CCW pins."""
    shapes=[A(contour,float)]+[A(r,float) for r in holes]
    pts=[]; fs=[]
    for loop in shapes:
        if ((np.roll(loop[:,0],-1)-loop[:,0])*(loop[:,1]+np.roll(loop[:,1],-1))).sum()>0:loop=loop[::-1]
        fs.append(list(range(len(pts),len(pts)+len(loop))))
        pts.extend(loop.tolist())
    vv,_,ff,_,_,ids=delaunay_2d_cdt([Vector(q) for q in pts],[],fs,0,.0000002,True)
    ff=[f for f,i in zip(ff,ids) if i==[0]]
    if ff:
        xyz=np.column_stack([A(vv),np.zeros(len(vv))])@bs.T+c
        n=bs[:,2]*height*.5
        p.add(xyz+n,ff,m,False)
        p.add(xyz-n,np.array(ff)[:,::-1],m,False)
    for k,path in enumerate(shapes):
        mid=path@bs[:,:2].T+c
        w=bs[:,2]*height*.5
        p.grid(np.stack([mid-w,mid+w],axis=1),wall or m,True,rev=k>0,shade=smooth)
        if edge:
            for sign in [-1,1]:p.tube(mid+w*sign,edge,M.alu,n=5,closed=True)

class Piece(Part):
    """Rigid component fabricated on a local workbench, installed in global coordinates."""
    def __init__(self,name,parent=None,pivot=None,origin=O,basis=I,**kwargs):
        self.origin=A(origin,float);self.basis=A(basis)
        if pivot is not None:pivot=self.at(pivot)
        super().__init__(name,parent,pivot=pivot,**kwargs)
    def at(self,xyz):
        return frompts(xyz,self.origin,self.basis)
    def add(self,xyz,faces,mat,shade=True,normals=None):
        super().add(self.at(xyz),faces,mat,shade,normals if normals is None else normals@self.basis.T)

def bearing(p,c,r,h,axis=X,count=17):
    u=unit(axis)
    p.ring(c,r,r*.84,h,M.steel,axis,40,.001)
    p.ring(c,r*.58,r*.47,h,M.alu,axis,36,.0007)
    p.ring(c,r*.824,r*.61,h*.54,M.bronze,axis,40,.00025)
    for pt in cs(count):
        pos=c+frame(axis)[:,:2]@pt*r*.711
        p.cyl(pos,.095*r,h*.841,M.bright,axis,9,min(.00045,.04*r))
    p.torus(c+.391*h*u,.635*r,.029*r,M.brass,axis,30,5)
def cog(p,c,r,h,n,axis=X,teeth=31,metal=M.steel,depth=.084):
    b=frame(axis);q=unit(axis)
    ratios=A([1-depth,1-depth*.28,1,1,1-depth*.28,1-depth])
    turn=(np.arange(teeth)[:,None]+np.array([.11,.27,.34,.66,.73,.89]))*tau/teeth
    outline=np.stack([np.cos(turn)*ratios,np.sin(turn)*ratios],axis=-1).reshape(-1,2)*r
    pin=ellipse(r*.217,r*.217,20)
    holes=[pin]
    if n:
        hr=r*(.132 if n>=8 else .167)
        holes+=[ellipse(hr,hr,14)+a*(r*.599) for a in cs(n)]
    drilled(p,c,outline,holes,h,metal,b,M.iron,None,False)
    p.ring(c,r*.351,r*.219,h*1.297,M.graphite,axis,30,.0004)
    for s in [-1,1]:
        p.torus(c+q*.494*s*h,.812*r,.011*r,M.bright,q,42,5)
        p.torus(c+q*.485*s*h,.371*r,.012*r,M.steel,q,30,5)
def caphead(p,c,r,a=Z,h=0,m=M.steel,n=12):
    if h:p.cyl(c-a*h*.5,r*.61,h,m,a,10)
    p.lathe(c,[(0,r),(.94*r,r),(1.08*r,.89*r)],m,a,n)
    p.cyl(c+1.08*r*a,r*.52,.04*r,M.graphite,a,6,shade=False)
def lock(p,c,r,axis=Z,shaft=0,ma=M.steel,washer=M.alu):
    a=unit(axis)
    p.stud(c,r,ma,a,washer,shaft=shaft,faced=True)
    if shaft:
        p.torus(c-shaft*.94*a,r*.502,r*.029,ma,a,14,5)
        p.torus(c-shaft*.86*a,r*.502,r*.029,ma,a,14,5)
def elbow(p,pts,r,mat,n=10,s=5,cuff=M.alu):
    p.tube(pts,r,mat,n,s)
    if not cuff:return
    for c,d in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
        axis=unit(A(d)-c)
        p.cyl(c+axis*r*.62,r*1.303,r*1.25,cuff,axis,max(n,8))
        p.cyl(c+axis*r*.09,r*1.525,r*.83,cuff,axis,6,shade=False)
def braid(p,pts,r,m=M.ebony,n=2,s=6):
    line=cat(pts,s)
    p.tube(line,r,m,8)
    tang=unit(np.gradient(line,axis=0))
    ax=unit(np.cross(tang,Z))
    sec=np.cross(tang,ax)
    t=np.arange(len(line))*.525
    for i in range(n):
        ang=t+i*tau/n
        rope=line+.83*r*(np.cos(ang)[:,None]*ax+np.sin(ang)[:,None]*sec)
        p.tube(rope,r*.209,M.gunmetal,5)
def boot(p,c,d,r,m=M.ebony,n=8):
    h=np.linalg.norm(A(d)-c)
    profile=[]
    for j in range(n):
        t=j*h/n
        profile.extend([(t,r*.714),(t+h*.31/n,r),(t+h*.625/n,r)])
    p.lathe(c,profile,m,A(d)-c,14)
def tongues(p,c,r,ir,depth,m,axis=Z,count=16):
    b=frame(axis)
    p.ring(c,r*.91,ir,depth,m,axis,36,.00042)
    for an in np.arange(count)*tau/count:
        bs=b@rot((0,0,an))
        p.box(c+bs[:,0]*r*.915,(r*.175,r*3.1/count,depth*.94),m,basis=bs)
def spring(p,c,axis,r,h,wire,ma,n=7,k=17):
    t=np.linspace(0,tau*n,n*k)
    pts=np.stack([r*np.cos(t),r*np.sin(t),t*h/(tau*n)],axis=1)
    p.tube(pts@frame(axis).T+c,wire,ma,6,cap=True)
def finned_can(p,c,axis,r,h,ma=M.alu,k=6):
    ax=unit(axis)
    p.cyl(c,r*.86,h,ma,ax,24,.002)
    for d in np.linspace(-.43,.43,k):
        p.cyl(c+ax*h*d,r,h*.58/k,M.magnesium,ax,24)
    for sg in [-1,1]:
        p.cyl(c+ax*sg*h*.48,r*.91,.12*h,M.roughcast,ax,28,.00092)
        p.torus(c+ax*sg*h*.534,r*.75,.002,M.alu,ax,26,6)
