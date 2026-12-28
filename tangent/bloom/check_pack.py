"""Validate a re-opened Bloom negative without running scene.py or its callbacks."""
from pathlib import Path
import sys, json
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'code')]
from metal import *
from bend import Path as Car

sc=b.context.scene
assert sc.name=='Inertia • Bloom',sc.name
assert sc.camera.name=='Cooke • gate'
assert sc.frame_start==0 and sc.frame_end==335
r=sc.render
assert r.fps==24 and r.fps_base==1.
assert r.resolution_x==1920 and r.resolution_y==810 and r.resolution_percentage==100
assert r.use_motion_blur and abs(r.motion_blur_shutter-.31)<1.e-6
insert=sc.objects['Insert']
for cam in (insert,sc.camera):
    assert cam.animation_data and cam.data.animation_data
    assert cam.data.dof.use_dof
pics=[]
for im in b.data.images:
    if im.type in {'RENDER_RESULT','COMPOSITING'}:continue
    assert im.packed_file,im.name
    pics.append(im.name)
assert len(pics)>=8
assert not b.data.libraries
car=sc.objects['Type 35 B • 8']
wheels=[]
for letter,front in zip('FR',(True,False)):
    for hand,side in zip('LR',(1,-1)):
        hub=sc.objects[letter+hand+' carrier']
        obj=next(o for o in hub.children if any(s.name=='tread' for s in o.material_slots))
        assert obj.parent==hub and hub.parent==car
        assert max(abs(k) for k in obj.location)<1.e-5
        assert abs(hub.location.z-.3525)<1.e-5
        wheels.append((hub,obj,front,side))

@lru_cache(None)
def curves(obj):
    anim=obj.animation_data
    action=anim.action
    bag=action.layers[0].strips[0].channelbag(anim.action_slot)
    return {(c.data_path,c.array_index):c for c in bag.fcurves}

def channel(obj,name,time):
    v=list(getattr(obj,name))
    C=curves(obj)
    for i in range(len(v)):
        if (name,i) in C:v[i]=C[name,i].evaluate(time)
    return v
def ctrl(obj,name,time):
    f=curves(obj).get((name,0))
    return float(f.evaluate(time)) if f else float(obj.path_resolve(name))
def qdiff(a,c):return 1.-abs(sum(x*y for x,y in zip(a,c)))
def pos(obj,t):return V(channel(obj,'location',t))
def rot(obj,t):return Q(channel(obj,'rotation_quaternion',t))

prev=None
high=0.
min_delta=100.
max_delta=0.
worst=0.
samples=0
prev_wheels=None
for frame in range(336):
    for offset in (-.501*.31,.0,.501*.31):
        t=float(np.float32(max(0.,min(335.,frame+offset))))
        p=Car(t)
        loc=pos(car,t)
        worst=max(worst,(loc-p.car).length)
        assert (loc-p.car).length<.00002
        if prev is not None and t>prev_t:
            step=loc.x-prev
            assert step>0.,(t,loc.x,prev)
            min_delta=min(min_delta,step)
            max_delta=max(max_delta,step)
        prev=loc.x
        prev_t=t
        assert abs(qdiff(rot(car,t),p.rot))<5.e-6
        for cam in (sc.camera,insert):
            assert np.isfinite(pos(cam,t)).all()
            assert abs(rot(cam,t).magnitude-1.)<1.e-5
            assert ctrl(cam.data,'lens',t)>0.
            assert ctrl(cam.data,'dof.focus_distance',t)>.1
            assert ctrl(cam.data,'dof.aperture_fstop',t)>1.
        cur=[]
        for k,(hub,wheel,front,side) in enumerate(wheels):
            q=rot(wheel,t)
            expected=Q(Y,p.roll(side,front))@Q(Z,pi if side>0 else 0.)
            assert abs(qdiff(q,expected))<2.e-6,(t,wheel.name)
            if prev_wheels:
                assert q.dot(prev_wheels[k])>0.,(t,wheel.name)
            cur.append(q)
            if front:
                steer=Q(Z,p.lock(side))@Q(X,-side*rad(2.5))
                assert abs(qdiff(rot(hub,t),steer))<2.e-6
        prev_wheels=cur
        samples+=1
summ=dict(frame_range=[0,335],fps=24,gate=[1920,810],shutter=r.motion_blur_shutter,highlight=sc.frame_current,
          action_count=len(b.data.actions),objects=len(sc.objects),camera=sc.camera.name,
          insert=insert.name,packed_images=pics,max_position_error_m=worst,
          wheel_pose_checks=samples*len(wheels),all_steps_forward=True,
          botanical_instances=len(b.data.meshes['Root system'].vertices))
print(json.dumps(summ,indent=2,ensure_ascii=False),flush=True)
(here/'verified.json').write_text(json.dumps(summ,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
