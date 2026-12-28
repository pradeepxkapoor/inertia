"""Read-only checks for a full 576-frame bake of The Braking Distance.

Launch with Blender -b <master.blend> --python-exit-code 1 -P braking/src/verify.py
Optional -- <file.json> writes the short report beside your working directory.
The selected clearance tests cover conspicuous visual contacts only.
"""
import json
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SC=bpy.context.scene
CAM=SC.camera
OBJ=SC.objects
START=SC.frame_current
ISSUES=[]
def require(ok,msg):
    if not ok:ISSUES.append(msg)
def geometry(o,triangles=False):
    mesh=o.data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get('co',xyz.ravel())
    if not triangles:return xyz
    tri=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',tri.ravel())
    return xyz,tri.tolist()
def zmin(o,xyz):
    m=np.array(o.matrix_world)[2]
    return float((xyz@m[:3]+m[3]).min())
def materials():
    used={m for o in OBJ if o.type=='MESH' for m in o.data.materials if m}
    pics={n.image for m in used if m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE'}
    for image in pics:
        require(image is not None and bool(image.packed_file),'Missing packed road texture')
    require(len(pics)==5,'Road should have five source maps')
    for name in ['Fine aluminium lacquer','Carbon • piston tops','Vermilion race paint','Thrust bronze','Rubber on tarmac']:
        require(bpy.data.materials.get(name) in used,'Material missing or disconnected: '+name)
    return dict(mesh_materials=len(used),maps=sorted(p.name for p in pics if p))
def timing():
    markers={m.name:m.frame for m in SC.timeline_markers}
    expected={'At speed':0,'Silver':60,'Air brake':132,'Inertia':180,'Piston No. 3':252,'Braking distance':340,'The washer':480}
    for key,value in expected.items():require(markers.get(key)==value,'Missing or moved cut: '+key)
    require((SC.frame_start,SC.frame_end,SC.render.fps)==(0,575,24),'Expected a complete 24s film at 24 fps')
    tyre=[o for o in OBJ if o.name.endswith(' / race tyre')]
    require(len(tyre)==4,'Expected four tyres')
    v={o:geometry(o) for o in tyre}
    ring=OBJ['Thrust washer • No 17']
    xyz=geometry(ring)
    hits=[490,498,503,506,508]
    low={}
    sampled={}
    tyre_z=[]
    for f in sorted(set(hits+[0,38,93,132,141,165,175,212,284,340,390,417,454,480,494,500,505,529,552,575])):
        SC.frame_set(f)
        shutter=float(SC.render.motion_blur_shutter)
        require(.24<shutter<=.28,'Unexpected shutter at '+str(f))
        a=OBJ['01 / Scuttle, sill, rear quarters'].matrix_world.to_quaternion()
        b=OBJ['06 / Air brake blade'].matrix_world.to_quaternion()
        blade=abs(a.rotation_difference(b).angle*180/np.pi)
        sampled[f]=(blade,float(OBJ['Strip'].matrix_world.translation.x),ring.matrix_world.copy())
        if f in (0,141,212,340,454):
            for o in tyre:
                z=zmin(o,v[o])
                tyre_z.append(z)
                require(-.009<z<-.003,'Tyre contact out of range at '+str(f))
        if f>=480:low[f]=1000*zmin(ring,xyz)
    require(sampled[132][0]<.1 and 74<sampled[175][0]<78,'Rear blade did not move through the intended angle')
    require(sampled[0][1]>sampled[132][1]>sampled[340][1] and abs(sampled[390][1]-sampled[575][1])<.0001,'Road did not coast to a stop')
    require(all(abs(low[f])<1.6 for f in hits),'Washer missed an impact')
    require(low[494]>low[500]>low[505]>0,'Washer rebounds should diminish')
    require(abs(low[552])<1 and np.allclose(sampled[552][2],sampled[575][2]),'Washer did not settle')
    return dict(markers=markers,blade_degrees=round(sampled[175][0],3),
                tyre_contact_mm=[round(1000*t,2) for t in (min(tyre_z),max(tyre_z))],
                thrust_washer_contact_mm={f:round(low[f],3) for f in hits+[552]})
def sightlines():
    # Nine sightlines to a 54 mm area on No 3 at each projected film frame.
    dep=bpy.context.evaluated_depsgraph_get()
    p=OBJ['Piston 3']
    center=Vector(np.mean(np.asarray(p.bound_box),axis=0))
    casts=0;misses=[]
    for f in range(252,340):
        SC.frame_set(f)
        eye=CAM.matrix_world.translation
        normal=CAM.matrix_world.to_3x3()
        target=p.matrix_world@center-eye
        for x,y in [(0,0),(-1,0),(1,0),(0,-1),(0,1),(-.72,-.72),(-.72,.72),(.72,-.72),(.72,.72)]:
            ray=(target+normal@Vector((x*.027,y*.027,0))).normalized()
            ok,pt,n,idx,o,m=SC.ray_cast(dep,eye,ray,distance=target.length+.08)
            casts+=1
            if not ok or o!=p:misses.append((f,o.name if o else 'miss'))
    require(not misses,'No 3 obstructed: '+str(misses[:6]))
    return dict(rays=casts,blocked=len(misses))
def clearances():
    # Limit intersections to the external exhaust paths plus the three
    # suspended engine interfaces nearest the camera in the broadside.
    tyre='Front • exhaust / race tyre'
    tests=[
        ('Collector',tyre,210,424,1),
        ('Collector.001',tyre,210,424,1),
        ('Exhaust tip','Oil service flap',224,460,1),
        ('Exhaust tip.001','Oil service flap',224,460,1),
        ('Silumin 1 / four cylinder casting','Centre timing case',417,479,5),
        ('Silumin 2 / four cylinder casting','Eight element injection pump',417,479,5),
        ('Dry sump','Belly pan',417,479,5),
    ]
    frames={}
    for a,b,start,stop,step in tests:
        for f in sorted(set(range(start,stop+1,step))|{stop}):
            frames.setdefault(f,[]).append((a,b))
    static={name:geometry(OBJ[name],True) for name in {n for t in tests for n in t[:2]}}
    count=0;hits=[]
    for f,pairs in sorted(frames.items()):
        SC.frame_set(f)
        poses={}
        def pose(key):
            if key not in poses:
                xyz,tri=static[key]
                m=np.asarray(OBJ[key].matrix_world,dtype=np.float32)
                pts=xyz@m[:3,:3].T+m[:3,3]
                poses[key]=[pts.min(0),pts.max(0),pts,tri,None]
            return poses[key]
        def tree(p):
            if p[4] is None:p[4]=BVHTree.FromPolygons(p[2].tolist(),p[3],all_triangles=True)
            return p[4]
        for a,b in pairs:
            count+=1
            u=pose(a);v=pose(b)
            if np.any(np.minimum(u[1],v[1])-np.maximum(u[0],v[0])<=0):continue
            n=len(tree(u).overlap(tree(v)))
            if n:hits.append((f,a,b,n))
    require(not hits,'Selected overlaps: '+str(hits[:6]))
    return dict(pairs=len(tests),sampled_poses=count,intersections=hits)
def main():
    report={}
    try:
        for check in [materials,timing,sightlines,clearances]:
            result=check()
            report[check.__name__]=result
            print(check.__name__,result,flush=True)
        report['problems']=ISSUES
        if '--' in sys.argv:
            args=sys.argv[sys.argv.index('--')+1:]
            if args:Path(args[0]).write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
        if ISSUES:raise ValueError('\n'.join(ISSUES))
        print('The Braking Distance • selected checks passed',flush=True)
    finally:SC.frame_set(START)
if __name__=='__main__':main()
