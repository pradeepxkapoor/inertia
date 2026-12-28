"""Offline overlap probe for the central airborne assembly.

Search one common displacement per moving part at five poses. Write the
suggestions under proofs. The production animation uses reviewed values.
"""
from workshop import *
from clearance import Mesh,BVHTree
import drive
from pathlib import Path

TARGETS=[
    'Front right / torsion tube','Front left / torsion tube',
    'Front / drive yoke','Front / drive yoke.001','Upper crankcase 1','Upper crankcase 2',
    'Desmodromic shaft.001','Desmodromic shaft','Raised wing carrier.001','Raised wing carrier',
    'Individual exhaust header.007','Dzus outrigger.001','Poppet intake 7','Breather',
    'High tension lead.014','High tension lead.008','High tension lead.011',
    'High tension lead.005','High tension lead','Connecting rod 4','Front left / damper rod',
    'Main race 04','Main race 05','Main race 10','Positive drive gear.003']

def directions():
    base=A([[1.,0.,0.],[-1.,0.,0.],[0.,1.,0.],[0.,-1.,0.],[0.,0.,1.],[0.,0.,-1.]])
    axis=unit(v(.538,-.819,.07));u=unit(np.cross(Z,axis));w=unit(np.cross(axis,u))
    ring=np.array([cos(a)*axis+sin(a)*u for a in np.arange(8)*tau/8])
    g=np.random.default_rng(4752)
    aims=[]
    for r in (.021,.043,.074,.112,.175,.241,.327):
        for a in np.vstack([base,ring,unit(g.normal(size=(16,3)))]):aims.append(a*r)
    return sorted(aims,key=lambda d:np.linalg.norm([d@axis*.69,d@u,d@w]))

def snapshot(c,t):
    drive.update(c,t)
    group=[]
    for part in c.parts:
        for ob in part.meshes:
            if len(ob.data.vertices)<174:continue
            p=Mesh(ob)
            if p.radius<.066:continue
            p.update();p.source=p.p.copy();p.tree0=None
            group.append(p)
    return group

def relocate(group,target,d):
    p=group[target]
    p.p=p.source+d
    p.lo=p.p.min(0);p.hi=p.p.max(0);p.bvh=None

def query(group,target):
    p=group[target]
    lo=np.asarray([q.lo for q in group])
    hi=np.asarray([q.hi for q in group])
    other=np.arange(len(group))!=target
    def score(d,cutoff=np.inf):
        if p.lo[2]+d[2]<.047:return 1.e8
        cost=0.
        ids=np.flatnonzero((np.minimum(hi,p.hi+d)-np.maximum(lo,p.lo+d)>.00055).all(1)&other)
        if not len(ids):return 0.
        shift=BVHTree.FromPolygons((p.source+d).tolist(),p.tri.tolist(),all_triangles=True)
        for j in ids:
            q=group[j]
            pairs=shift.overlap(q.tree())
            if len(pairs)<12:continue
            x,y=A(pairs).T
            u=p.source[p.tri[x]]+d
            r=q.p[q.tri[y]]
            w=np.maximum(u.min(axis=1),r.min(axis=1)).min(axis=0)
            e=np.minimum(u.max(axis=1),r.max(axis=1)).max(axis=0)
            extent=np.linalg.norm(e-w)
            if extent>.012:cost+=len(pairs)**.63+258.*extent
            if cost>=cutoff:break
        return cost
    return score

def solve(c,here):
    c.seats=[]
    poses=[snapshot(c,t) for t in (243.,263.,225.,233.,216.)]
    name={p.name:k for k,p in enumerate(poses[0])}
    output=here/'proofs'/'suggest.py'
    directions_=directions()
    with output.open('w',encoding='utf-8')as f:
        f.write('OFFSETS={\n')
        for title in TARGETS:
            if title not in name:continue
            j=name[title]
            tests=[query(shot,j) for shot in poses]
            original=sum(fn(O) for fn in tests)
            if original<1.:continue
            best=original;move=O
            for d in directions_:
                if np.linalg.norm(d)>.245 and best<73.:continue
                cost=0.
                for test in tests:
                    cost+=test(d,best-cost)
                    if cost>=best:break
                if cost<best:best=cost;move=d
                if best<=.01:break
            shift=tuple(int(k) for k in np.round(move*1000))
            tick(title,round(original,1),'to',round(best,1),shift)
            if move is not O:
                f.write('    '+repr(title)+':'+repr(shift)+',\n')
                f.flush()
                for shot in poses:relocate(shot,j,A(shift)/1000.)
        f.write('}\n')
