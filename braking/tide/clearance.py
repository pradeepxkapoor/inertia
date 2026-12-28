"""Probe triangle overlaps among large assemblies during the flight.
Designed joints and stamped seams can intersect. Review the largest pairs
in camera before deciding whether to move a part.
"""
import csv
import mathutils
import numpy as np
from mathutils.bvhtree import BVHTree
import drive,audit

class Mesh:
    def __init__(self,ob):
        self.ob=ob
        self.pts=audit.vertices(ob)
        self.tri=np.empty((len(ob.data.loop_triangles),3),'i')
        ob.data.loop_triangles.foreach_get('vertices',self.tri.ravel())
        self.name=ob.name
        self.radius=np.ptp(self.pts,axis=0).max()
        self.bvh=None
    def update(self):
        mat=np.asarray(self.ob.matrix_basis,'f')
        self.p=self.pts@mat[:3,:3].T+mat[:3,3]
        self.lo=self.p.min(axis=0)
        self.hi=self.p.max(axis=0)
        self.bvh=None
    def tree(self):
        if self.bvh is None:
            self.bvh=BVHTree.FromPolygons(self.p.tolist(),self.tri.tolist(),all_triangles=True)
        return self.bvh
    def overlap(self,other):
        where=self.tree().overlap(other.tree())
        if len(where)<11:return None
        m,n=np.asarray(where).T
        a=self.p[self.tri[m]]
        b=other.p[other.tri[n]]
        lo=np.maximum(a.min(1),b.min(1)).min(0)
        hi=np.minimum(a.max(1),b.max(1)).max(0)
        span=np.linalg.norm(hi-lo)
        if span<.012:return None
        return len(where),span,(lo+hi)*.5
def measure(c,here,args):
    parts=[Mesh(o) for p in c.parts for o in p.meshes if len(o.data.vertices)>185]
    parts=[p for p in parts if p.radius>.069]
    frames=[int(a) for a in args] if args else [0,97,113,127,135,149,162,179,191,209,225,238,249,264,268,270,272,274,276,278,280,282]
    path=here/'proofs'/'contacts.csv'
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f)
        writer.writerow(['frame','first','second','span_mm','count','film_x','film_y','from_lens'])
        for t in frames:
            drive.update(c,float(t))
            P,Q=audit.camera_matrix(c)
            for ob in parts:ob.update()
            lo=np.array([ob.lo for ob in parts])
            hi=np.array([ob.hi for ob in parts])
            pairs=np.stack(np.nonzero(np.triu(np.all(np.minimum(hi[:,None,:],hi[None,:,:])-np.maximum(lo[:,None,:],lo[None,:,:])>.0005,axis=-1),k=1)),axis=-1)
            rows=[]
            for i,j in pairs:
                a,b=parts[i],parts[j]
                test=a.overlap(b)
                if test is None:continue
                count,span,pos=test
                cam=pos@P.T+Q
                x,y=.5+cam[:2]/(-cam[2])*(c.camera.data.lens/36.)*np.array([1.,64/27])
                rows.append((t,a.name,b.name,round(span*1000),count,round(x,3),round(y,3),round(-cam[2],3)))
            for row in sorted(rows,key=lambda r:-r[3]):writer.writerow(row)
            for ob in parts:ob.bvh=None
            f.flush()
            print('Overlap probes at',t,len(pairs),'candidates',len(rows),'intersections',flush=True)
