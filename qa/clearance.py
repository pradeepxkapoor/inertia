"""Spot check intersections of selected large moving assemblies.

This report is for artistic review. Fasteners through holes, interference fits,
hidden seams and shafts with their bearings can all produce mesh intersections.
Only consider appreciable intrusions visible in one of the hero views.
"""
import sys,bpy,numpy as np, re,json,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
from itertools import combinations

sc=bpy.context.scene
name=Path(bpy.data.filepath).stem
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args.pop(0)); samples=list(map(int,args))
mesh_cache={}
def mesh_data(mesh):
    if mesh not in mesh_cache:
        xyz=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',xyz.ravel())
        tri=np.empty((len(mesh.loop_triangles),3),'i')
        mesh.loop_triangles.foreach_get('vertices',tri.ravel())
        mesh_cache[mesh]=(xyz,tri)
    return mesh_cache[mesh]
class Piece:
    def __init__(self,o):
        self.o=o
        m=np.array(o.matrix_world,'f')
        v,t=mesh_data(o.data)
        self.v=v@m[:3,:3].T+m[:3,3]
        self.t=t
        self.lo=self.v.min(0)
        self.hi=self.v.max(0)
        self.bvh=None
    def get(self):
        if self.bvh is None:
            self.bvh=BVHTree.FromPolygons(self.v.tolist(),self.t.tolist(),all_triangles=True)
        return self.bvh
    def test(self,p):
        c=np.array(self.get().overlap(p.get()),'i')
        if len(c)<=16:return
        x=self.v[self.t[c[:,0]]]; y=p.v[p.t[c[:,1]]]
        lo=np.maximum(x.min(1),y.min(1))
        hi=np.minimum(x.max(1),y.max(1))
        mids=(lo+hi)*.5
        span=float(np.linalg.norm(hi.max(0)-lo.min(0)))
        if span<.018:return
        screen=np.array([world_to_camera_view(sc,sc.camera,Vector(v)) for v in mids[::max(1,len(c)//30)]])
        valid=screen[(screen[:,0]>=0)&(screen[:,0]<=1)&(screen[:,1]>=0)&(screen[:,1]<=1)&(screen[:,2]>0)]
        if not len(valid):return
        x,y,z=valid.mean(0)
        return dict(a=self.o.name,b=p.o.name,triangles=len(c),span_mm=int(1000*span),percent_x=int(x*100),percent_y=int((1-y)*100))
def select(o):
    if o.type!='MESH' or o.hide_render or len(o.data.polygons)<450:return False
    if re.search('basalt|strata|chips|verge|esc[arp]|road|track|tarmac|rocks|marking|grass|tree|sky|dust|hedge|hill|valley',o.name,re.I):return False
    return max(o.dimensions)>.095
def gate(a,b):
    if np.any((np.minimum(a.hi,b.hi)-np.maximum(a.lo,b.lo))<.001): return False
    an=a.o.name; bn=b.o.name
    if name.startswith('Tangent'):
        return any(re.search('folded bonnet|Crank •|Cycloidal rotor|Type 35B • wheel|Cast alloy|finned sump|crankcase|Monobloc|manifold|timing chest|SOHC|exhaust pipe|Long rocker|bolt-on',s,re.I) for s in (an,bn))
    return True
data={}
for index in samples:
    t=time.time()
    sc.frame_set(index)
    pieces=[Piece(o) for o in sc.objects if select(o)]
    collisions=[r for a,b in combinations(pieces,2) if gate(a,b) if (r:=a.test(b))]
    data[index]=sorted(collisions,key=lambda r:r['span_mm'],reverse=True)
    print('Frame',index,'objects',len(pieces),'pairs',len(collisions),'elapsed',round(time.time()-t,2),flush=True)
out.write_text(json.dumps(data,indent=1,ensure_ascii=False),encoding='utf8')
