"""Open Tide.blend in Blender, then run this file. Use check or a frame list.
Prefix an insert frame with i, for example i188. All verification uses CPU.
"""
from pathlib import Path
import os,sys,json,time
from math import atan2,sin,cos,floor
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy,numpy as np,mathutils
import chase
SC=bpy.context.scene
SC.render.threads_mode='FIXED'
SC.render.threads=5
SC.cycles.device='CPU'
SC.cycles.denoising_use_gpu=False
SC.render.use_persistent_data=True
OBJ=bpy.data.objects
OUT=HERE/'proofs'
OUT.mkdir(exist_ok=True)
A=np.asarray
hero=SC.camera
insert=OBJ['Insert']

def check():
    assert (SC.frame_start,SC.frame_end)==(0,335)
    assert SC.render.fps==24 and SC.render.fps_base==1.
    assert (SC.render.resolution_x,SC.render.resolution_y)==(1920,810)
    assert not bpy.data.libraries
    assert SC.camera.name=='The pursuit' and insert.type=='CAMERA'
    assert SC.render.use_motion_blur
    images=[im for im in bpy.data.images if im.type in {'UV_TEST','IMAGE'}]
    for m in images:assert m.packed_file,m.name
    assert any('ivory disc' in m.name for m in images)
    root=OBJ['Chassis datum • advance and heading']
    motion=bpy.data.node_groups.get('Gravity • contact to surface')
    distance=next(node.outputs[0] for node in motion.nodes if node.label=='Distance in metres')
    ground=bpy.data.materials['Flooded hard sand'].node_tree
    ripples=next(node.outputs[0] for node in ground.nodes if node.label=='Distance in metres')
    tyres=[];hubs=[];points=[];geo=[]
    for j in range(4):
        label=('Front' if j<2 else 'Rear')+' • '+('driver' if j&1 else 'exhaust')
        tyre=OBJ[label+' / race tyre']
        hub=OBJ[label+' / wire wheel']
        assert tyre.parent==root and hub.parent==root
        tyres.append(tyre);hubs.append(hub)
        point=(1.185 if j<2 else -1.185,(-1,1)[j&1]*(.665 if j<2 else .69),.346 if j<2 else .368)
        points.append(A(point))
        vv=np.empty((len(tyre.data.vertices),3),'f')
        tyre.data.vertices.foreach_get('co',vv.ravel())
        geo.append(vv)
    span=SC.render.motion_blur_shutter*.5
    worst={'route_m':0.,'bearing_m':0.,'rim_relative':0.,'steering_matrix':0.,'camera_m':0.,'spray_m':0.,'wake_m':0.}
    def note(key,value):worst[key]=max(worst[key],float(value))
    contact=[]
    speed=[]
    travel=[]
    calm=0
    samples=list(range(chase.COUNT))
    for f in (0,26,51,68,83,97,112,140,168,188,215,224,246,263,269,272,275,279,285,301,325,335):
        samples.extend(f+span*k for k in (-1.,-.5,.5,1.))
    t0=time.perf_counter()
    for i,t in enumerate(sorted(samples)):
        SC.frame_set(floor(t),subframe=t-floor(t))
        x,y,s,v,course,slip,heading,*wheels=chase.position(t)
        note('route_m',np.linalg.norm(A(root.location)-A([x,y,0.])))
        note('spray_m',abs(distance.default_value-s))
        note('wake_m',abs(ripples.default_value-s))
        note('camera_m',np.linalg.norm(A(hero.location)-chase.optics(t)[0]))
        if float(t).is_integer():
            speed.append(v);travel.append(s)
        for j,ob in enumerate(tyres):
            b=A(ob.matrix_local);h=A(hubs[j].matrix_local)
            note('bearing_m',np.linalg.norm(b[:3,3]-points[j]))
            note('rim_relative',np.max(np.abs(b-h)))
            note('steering_matrix',np.linalg.norm(b[:3,1]-A([-sin(wheels[4+j]),cos(wheels[4+j]),0.])))
            if float(t).is_integer():
                expected=A([cos(wheels[j])*cos(wheels[4+j]),cos(wheels[j])*sin(wheels[4+j]),-sin(wheels[j])])
                note('steering_matrix',np.linalg.norm(b[:3,0]-expected))
            contact.append(float((geo[j]@b[2,:3]+b[2,3]).min()))
        if 168<=t<=263:
            assert .34<insert.data.dof.focus_distance<4.8 and insert.data.dof.use_dof
            assert np.isfinite(A(insert.matrix_world)).all()
        if not i%80:print('Checked',i,'of',len(samples),'at',round(time.perf_counter()-t0,1),'s',flush=True)
    report={'samples':len(samples),'worst':worst,'contact_m':[min(contact),max(contact)],
            'travel_m':travel[-1]-travel[0],'minimum_advance_m':min(np.diff(travel)),
            'textures':[m.name for m in images],'camera':'The pursuit','insert':[168,263]}
    (OUT/'playback.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,default=float),encoding='utf-8')
    print(report,flush=True)
    assert worst['bearing_m']<.00002 and worst['rim_relative']<.000002
    assert worst['steering_matrix']<.0001
    assert max(contact)<0. and min(contact)>-.011
    assert max(worst[x] for x in ['route_m','camera_m','spray_m','wake_m'])<.0015
    assert min(np.diff(travel))>0.

def render(items):
    width=min(1000,int(os.getenv('PROOF_WIDTH','880')))
    SC.render.resolution_x=width
    SC.render.resolution_y=round(width*27/128.)*2
    SC.render.resolution_percentage=100
    SC.render.image_settings.file_format='PNG'
    SC.render.image_settings.color_mode='RGB'
    SC.render.image_settings.color_depth='8'
    SC.cycles.use_adaptive_sampling=False
    SC.cycles.use_denoising=True
    SC.cycles.samples=int(os.getenv('PROOF_SPP','4'))
    stem=os.getenv('PROOF_LABEL','print')
    for arg in items:
        alt=arg.startswith('i')
        f=int(arg[1:] if alt else arg)
        SC.camera=insert if alt else hero
        SC.frame_set(f)
        label=stem+('i' if alt else '')
        SC.render.filepath=str(OUT/f'{label}{f:03}.png')
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['check']
    if 'check' in args:
        check()
        args.remove('check')
    if args:render(args)
