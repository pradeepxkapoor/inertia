"""Read the packed camera, visibility, lamp and running gear at exposure time.
Print measurements for the final workshop films without importing the rig.
Use this inside Blender after opening the crossing file.
"""
from pathlib import Path
from math import atan2,pi,hypot
from mathutils import Vector,Quaternion
import bpy,numpy as np,json,sys,os
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
cam=sc.camera
report={}
print('Linked blocks',[(lib.name,lib.users,len(lib.users_id)) for lib in bpy.data.libraries],flush=True)
linked=[b for lst in (bpy.data.meshes,bpy.data.objects,bpy.data.images,bpy.data.materials) for b in lst if b.library]
assert not linked,linked[:4]
missing=[o for o in bpy.data.images if o.source=='FILE' and not o.packed_file and o.type!='RENDER_RESULT']
assert not missing,missing
assert len(bpy.data.sounds)==1 and all(s.packed_file for s in bpy.data.sounds)
assert sc.camera.name=='The other horizon'
opposite=sc.objects['Seventeen']
assert opposite.type=='CAMERA' and opposite is not sc.camera
assert all(key in bpy.data.texts for key in ('Credits.txt','Notes.md'))
tyres=[];wires=[];red=[];blue=[];drums=[]
radii=[]
for o in sc.objects:
    if o.type!='MESH':continue
    if ' / wire wheel' in o.name:wires.append(o)
    if ' / race tyre' in o.name:tyres.append(o);red.append(o)
    if ' / Alfin brake drum' in o.name:drums.append(o)
    if ('710 / 19 tyre' in o.name or '35B • wheel' in o.name):blue.append(o)
assert len(wires)==len(tyres)==len(red)==len(blue)==len(drums)==4
for o in tyres:
    b=min(wires,key=lambda q:(q.location-o.location).length)
    radii.append((o,b))
def transform(o):
    return o.matrix_world.translation
def sample(o):
    q=o.matrix_world.to_quaternion()
    return tuple(q.to_matrix().col[2])
def roll(c):
    rot=c.matrix_world.to_quaternion()
    d=rot@Vector((0,0,-1))
    up=Vector((0,0,1))
    side=d.cross(up).normalized()
    right=rot@Vector((1,0,0))
    return atan2(right.dot(side.cross(d)),right.dot(side))*180/pi
def aim(o):
    return o.matrix_world.to_quaternion()@Vector((0,0,-1))
def frame(t):
    k=int(np.floor(t))
    sc.frame_set(k,subframe=float(t-k))
def info():
    return [round(q,6) for q in (roll(cam),cam.data.dof.focus_distance,cam.data.lens,cam.data.dof.aperture_fstop,*transform(cam),*aim(cam))]
frames=[*range(180),*range(516,564),*range(900,1356)]
reverse=[];travel={};max_hub=0.;height_errors=[];phase_err=[];bad=[]
start=0
for i in frames:
    frame(i)
    exposure=sc.render.motion_blur_shutter
    open_close=(i-exposure*.5,i,i+exposure*.5)
    for t in open_close:
        frame(t)
        # World coordinate hub residuals include the suspended road's inversion.
        for a,b in radii:
            max_hub=max(max_hub,(transform(a)-transform(b)).length)
            phase_err.append(abs(a.rotation_quaternion.dot(b.rotation_quaternion))-1.)
        for o in red+blue:
            is_red=o in red
            see=i>=900 or (60<=i<108 or 516<=i<564)==is_red
            if see==bool(o.hide_render):bad.append((i,t,o.name))
            pos=transform(o)
            h=4.88-pos.z if is_red else pos.z
            if see:height_errors.append((o.name,h))
        if i>=1256:
            assert 13.<opposite.data.lens<65. and .01<opposite.data.dof.focus_distance<22.
            assert .01<transform(opposite).z<4.88
            if t==i:reverse.append(tuple(transform(opposite)))
        if t==i:travel[i]=info()
    if i%96==0:print('Check',i,flush=True)
assert len(reverse)==len(set(reverse))==100
assert max_hub<.0001 and not bad,(max_hub,bad[:7])
h={k:[h for name,h in height_errors if name==k] for k in set(n for n,v in height_errors)}
drift={k:round(max(v)-min(v),9) for k,v in h.items()}
assert max(drift.values())<.0001,drift
w=0.
for i,v in travel.items():
    if i-1 in travel and i not in (60,108,1140):
        a=np.array(travel[i-1][-3:]);b=np.array(v[-3:])
        w=max(w,float(np.degrees(np.arccos(np.clip(a@b,-1.,1.)))))
report.update(reverse_lens_frames=len(reverse),hub_residual_m=max_hub,height_drift_m=drift,orientation_steps_degrees=w,
              visible_exposures=len(travel),shutter_checks=len(phase_err),red_brake_drums=len(drums),
              meshes=sum(o.type=='MESH' for o in sc.objects),faces=sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),
              packed_images=len([o for o in bpy.data.images if o.packed_file]),sounds=len(bpy.data.sounds))
print(json.dumps(report),flush=True)
outdir=root/'show'/'plates'
outdir.mkdir(exist_ok=True,parents=True)
(outdir/'camera.json').write_text(json.dumps({k:v[:4] for k,v in travel.items() if k>=900},indent=1),encoding='utf8')
if (root/'qa/horizon').exists():(root/'qa/horizon/verified.json').write_text(json.dumps(report,indent=2),encoding='utf8')
