"""Sampling checks for tyre travel, gate coverage and critical rigid bodies."""
import sys,os,json,time
from itertools import combinations
from collections import defaultdict
from pathlib import Path
sys.dont_write_bytecode=True
os.environ['CHECK_COMPOSITION']='1'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene import *
from mathutils.bvhtree import BVHTree
from bend import blend01,middle
from cape import relief

def geometry(mesh):
    xyz=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    t=np.empty((len(mesh.loop_triangles),3),'i')
    mesh.loop_triangles.foreach_get('vertices',t.ravel())
    return xyz,t
refs={p.obj:n for n,p in motor.groups.items()}
for i,p in enumerate([chassis.apron,*skin.hoods.values(),*skin.wings.values(),grille.screen,grille.casing,grille.core,grille.cap]+[q[0]for q in services.loose]):
    refs[p.obj]=['apron','bonnet R','bonnet L','wing R','wing L','screen','horseshoe','fin pack','thermometer'][i] if i<9 else p.obj.name
for p in [top for s,x,top,bot in skin.ties]:refs[p.obj]=p.obj.name
def family(o):
    while o:
        if o in refs:return refs[o]
        o=o.parent
    return 'body'

def distance(xyz):
    x,y,z=xyz.T
    hinge=3.47+1.52*blend01(x,-1.2,3.7)+1.3*blend01(-x,17.,33.)
    angle=(.071+1.462*(1.-blend01(x,2.3,8.1)))*blend01(x,-44.,-20.)
    radius=3.96/np.maximum(angle,.0002)
    local=y-middle(x)
    dy=local-hinge
    t=np.where(dy>0.,np.clip(np.arctan2(dy,radius-z),0.,angle),0.)
    h=-dy*np.sin(t)+z*np.cos(t)+radius*(1.-np.cos(t))
    out=np.where(t>=angle,np.maximum(0.,dy*np.cos(angle)+(z-radius)*np.sin(angle)),0.)
    v=hinge+np.minimum(dy,0.)+t*radius+out
    return h-relief(x,v,bend.route(x,v)[0])

class Piece:
    def __init__(self,obj):
        self.name=obj.name;self.who=family(obj)
        self.obj=obj
        self.local,self.tri=geometry(obj.data)
        self.bvh=None
    def update(self):
        s=np.array(self.obj.matrix_world,'f')
        self.xyz=self.local@s[:3,:3].T+s[:3,3]
        self.lo=self.xyz.min(0);self.hi=self.xyz.max(0)
        self.bvh=None
    def get(self):
        if self.bvh is None:self.bvh=BVHTree.FromPolygons(self.xyz.tolist(),self.tri.tolist(),all_triangles=True)
        return self.bvh
    def span(self,other):
        if np.any((np.minimum(self.hi,other.hi)-np.maximum(self.lo,other.lo))<.003):return 0.
        if self.who==other.who:return 0.
        pairs=np.array(self.get().overlap(other.get()),'i')
        if len(pairs)<12:return 0.
        x=self.xyz[self.tri[pairs[:,0]]];y=other.xyz[other.tri[pairs[:,1]]]
        hi=np.minimum(x.max(1),y.max(1))
        lo=np.maximum(x.min(1),y.min(1))
        return int(1000*np.linalg.norm(hi.max(0)-lo.min(0)))
def measure():
    pieces=[Piece(o) for o in b.context.scene.objects if o.type=='MESH' and o.parent and len(o.data.polygons)>128 and o.users_collection[0].name!='Fasteners']
    moving=[p for p in pieces if p.who!='body']
    pins=[o for o in b.context.scene.objects if o.type=='MESH' and o.users_collection[0].name=='Fasteners']
    near=defaultdict(list)
    pairs=defaultdict(list)
    minpin=[]
    scans=list(map(int,sys.argv[sys.argv.index('--')+1:])) if '--' in sys.argv else list(range(114,211,4))+[225,244,264,*range(267,281,2)]
    for f in scans:
        t=time.time()
        update(f)
        b.context.view_layer.update()
        for p in pieces:p.update()
        for p in moving:
            if p.hi[1]<3. or p.lo[0]>6.:clear=p.lo[2]
            else:clear=float(distance(p.xyz).min())
            if clear<.08:near[p.who].append([int(f),int(clear*1000)])
        points=np.array([tuple(o.matrix_world.translation) for o in pins])
        dep=distance(points)
        for i in np.flatnonzero(dep<.057):
            minpin.append([f,pins[i].name,family(pins[i]),int(dep[i]*1000.)])
        for p,q in combinations(pieces,2):
            if p.who==q.who:continue
            span=p.span(q)
            if span<27:continue
            a=p.who if p.who!='body' else p.name
            c=q.who if q.who!='body' else q.name
            pairs[' ↔ '.join(sorted((a,c)))].append([int(f),span])
        print(f,'seconds',round(time.time()-t,2),flush=True)
    (base/'clearance.json').write_text(json.dumps({'assemblies':near,'pins':minpin,'interference':pairs},ensure_ascii=False,indent=1),encoding='utf-8')
    print('Bodies at clearance limit',len(near),'pins',len(minpin),'pairs',len(pairs))

if __name__=='__main__':measure()
