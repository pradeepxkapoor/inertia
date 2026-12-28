"""Project each mechanical surface from the print camera, including occluded faces.

Run by edit/transmission.py in a background Blender process. The packed scenes
and the corresponding Cycles renders are never modified.
"""
import sys
from pathlib import Path
import bpy
import numpy as np

target,frame=sys.argv[-2:]
sc=bpy.context.scene
sc.frame_set(0 if frame=='all' else int(frame))
dg=bpy.context.evaluated_depsgraph_get()
cam=sc.camera.evaluated_get(dg)
proj=np.array(cam.calc_matrix_camera(dg,x=7680,y=3240),dtype='f')
view=cam.matrix_world.normalized().inverted()

# Separate the thin sheet, the load-bearing structure, the power train
# and the ancillary detail to allow different exposures in the darkroom.
def area(name):
    if name in ['Pass'] or name.startswith(('20 ','09 ')):return -1
    if name in ['Bonnet','Coachwork'] or name.startswith(('01 ','04 • Wind')):return 0
    if name in ['Running gear','Frame'] or name.startswith(('02 ','04 ','05 ')):return 1
    if name in ['Motor','Eight','Valves','Roots'] or name.startswith('06 '):return 2
    return 3

# This is a print treatment. The coefficients describe how heavy we want
# a pair of surfaces to read. They are not measured absorption coefficients.
def weight(material):
    m=material.lower()
    if any(v in m for v in ('tyre','tread','rubber','sidewall','boot')):return .28
    if any(v in m for v in ('glass','cellulose','signwriter','enamel','paint','letter','figure')):return .14
    if any(v in m for v in ('plaid','leather','saddle','wood','strap','twine','walnut','cord','carbon','ceramic')):return .35
    if m in ('void','wet','grease','stain','primer'):return .08
    if any(v in m for v in ('alloy','cast','silumin','block','aluminium','bonnet','alu','bleu','tail','skirt')):return .58
    if any(v in m for v in ('brass','copper','bronze','nickel','steel','iron','shaft')):return 1.24
    return .91

def deposit(o,band):
    ob=o.evaluated_get(dg)
    mesh=ob.to_mesh()
    if not mesh:return None
    try:
        mesh.calc_loop_triangles()
        n=len(mesh.loop_triangles)
        if not n:return None
        vs=np.empty((len(mesh.vertices),3),np.float32)
        tri=np.empty((n,3),np.int32)
        mid=np.empty(n,np.int32)
        mesh.vertices.foreach_get('co',vs.ravel())
        mesh.loop_triangles.foreach_get('vertices',tri.ravel())
        mesh.loop_triangles.foreach_get('material_index',mid)
        m=np.array(view @ ob.matrix_world,dtype='f')
        pos=vs@m[:3,:3].T+m[:3,3]
        # Perspective projection is expressed as a fraction of the sensor.
        clip=pos@proj[:,:3].T+proj[:,3]
        if np.max(clip[:,3])<=.01:return None
        xy=(clip[:,:2]/np.maximum(.005,clip[:,3:]))*np.array([.5,-.5],dtype='f')+.5
        chosen=(clip[:,3][tri]>.005).all(axis=1)
        tri=tri[chosen];mid=mid[chosen]
        if not len(tri):return None
        a,b,c=pos[tri[:,0]],pos[tri[:,1]],pos[tri[:,2]]
        normal=np.cross(b-a,c-a)
        ray=a+b+c
        cos2=(np.sum(normal*ray,axis=1)**2/
             np.maximum(np.sum(normal*normal,axis=1)*np.sum(ray*ray,axis=1),1.e-25))
        # Two-sided wall with a finite grazing path. Works for folded sheet
        # metal and wire, as well as watertight castings and rubber.
        mats=np.array([weight(t.name if t else '') for t in mesh.materials] or [1.],dtype='f')
        attenuation=mats[np.minimum(mid,len(mats)-1)]/np.sqrt(cos2+.029)
        # Both upright cars are travelling along X at this point. Print
        # the far side a little thinner to separate the two sets of wheels.
        world_y=np.array(ob.matrix_world[1],dtype='f')
        lateral=vs@world_y[:3]+world_y[3]
        across=lateral[tri].mean(axis=1)
        fade=.92-.53*np.tanh((across-.02)*2.5)
        attenuation*=fade
        return np.column_stack((xy[tri].reshape(-1,6),attenuation,np.full(len(tri),band,dtype='f')))
    finally:ob.to_mesh_clear()

if frame=='all':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from record import export
    export(sc,dg,target,area,weight)
else:
    chunks=[]
    for o in sc.objects:
        if o.type not in {'MESH','FONT','CURVE','SURFACE'} or o.hide_render:continue
        band=area(o.users_collection[0].name)
        if band<0:continue
        block=deposit(o,band)
        if block is not None:chunks.append(block)
    data=np.vstack(chunks)
    assert len(data)>10000 and np.isfinite(data).all()
    print(f'{len(chunks)} pieces • {len(data)} surfaces')
    np.save(str(Path(target)),data)
