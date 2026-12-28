"""Headless drawing, motion and framing checks. Does not start a renderer."""
from pathlib import Path
import sys, json
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
import scene
import motion, roots, power
from metal import *
from bpy_extras.object_utils import world_to_camera_view

sc=b.context.scene
sc.render.resolution_x=2560
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
report={}
def lobe_test():
    def rot(a):return np.asarray(((cos(a),sin(a)),(-sin(a),cos(a))))
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    def dot(a,b):return np.einsum('...i,...i->...',a,b)
    def gap(p,a,b):
        h=b-a
        t=np.clip(dot(p-a,h)/dot(h,h),0.,1.)
        d=(p-a)-t[...,None]*h
        return np.sqrt(np.min(dot(d,d)))
    pitch=roots.PITCH
    shape=np.asarray([p.yz for p in roots.lobes()],dtype='f8')
    m0=1.e12
    for theta in np.linspace(0.,tau/3.,241):
        a=(shape@rot(theta)+np.array([pitch,0]))[:,None,:]
        b=np.roll(a,-1,axis=0)
        c=(shape@rot(-theta+pi/3)-np.array([pitch,0]))[None,:,:]
        d=np.roll(c,-1,axis=1)
        diff=c-a
        det=cross(b-a,d-c)
        nz=np.abs(det)>1.e-11
        det[~nz]=1.
        s=cross(diff,d-c)/det
        t=cross(diff,b-a)/det
        assert not np.any(nz&(s>=0.)&(s<=1.)&(t>=0.)&(t<=1.)),theta
        m0=min(m0,gap(a,c,d),gap(c,a,b))
    report['minimum_sampled_lobe_gap_mm_excluding_sealing_lands']=float(m0)

def rods():
    training=scene.motor.train
    assert len(training.rods)==8 and len(training.valves)==24
    err=0.
    stroke=[]
    for theta in lin(0,4*pi,721):
        training.set(theta)
        q=training.crank.obj.rotation_quaternion
        lengths=[]
        for k,piece in enumerate(training.rods):
            v=piece.obj.location
            u=piece.obj.rotation_quaternion@(Z*.18)
            x=training.sliders[k].obj.location
            pin=training.crank.obj.location+X*power.XPOS[k]*.001+q@(Q(X,-power.PHASES[k])@Z*.05)
            err=max(err,(x-v-u).length,(pin-v).length)
            lengths.append(x.z)
        stroke.append(lengths)
    strokes=np.ptp(stroke,axis=0)*1000.
    assert err<1.e-5,err
    assert np.max(abs(strokes-100.))<1.e-3
    report['maximum_pin_alignment_error_mm']=err*1000.
    report['stroke_mm']=list(strokes)
    report['displacement_cc']=8*pi*30**2*100/1000
    turns=(motion.crank_angle(motion.COAST)-motion.crank_angle(motion.SEPARATE))/tau
    assert abs(turns-1.)<1.e-11
    report['final_coast_revolutions']=turns
    report['coast_frame_indices']=[motion.SEPARATE,motion.COAST]

def deterministic():
    eyes=sc.camera
    def capture(t):
        scene.update(t)
        extra=[eyes.data.lens,eyes.data.dof.focus_distance,eyes.data.dof.aperture_fstop,scene.stage.d.default_value]+[l.energy for l in b.data.lights]
        values=[x for o in sc.objects for x in (*o.location,*o.rotation_quaternion,*o.scale,o.hide_render,o.hide_viewport)]
        data=np.asarray(values+extra)
        assert np.isfinite(data).all()
        return data
    frames=[-.12,0,71.11,72,120,159.55,227,228,253.44,274.265,319,320.1,411.57,467,468,575.0,575.13]
    values={t:capture(t)for t in frames}
    for t in reversed(frames):assert np.array_equal(values[t],capture(t)),t
    report['random_access_frames_checked']=frames

def coverage():
    eye=sc.camera
    important=[(name,p.obj)for name,p,*_ in scene.flights.parts]
    important.extend([('hood '+str(s),o.obj)for s,o in scene.skin.hoods.items()])
    important.extend([('wheel '+str(k),unit[2].obj)for k,unit in enumerate(scene.roadwheels.units)])
    low=1.e6
    far=[]
    hidden=set()
    item=scene.motor.stock.all+scene.services.stock.all
    for i in range(320,576):
        scene.update(i)
        b.context.view_layer.update()
        for name,o in important:
            p=o.matrix_world.translation
            if not all(m.isfinite(v)for v in p):raise ValueError((i,name))
            uvz=world_to_camera_view(sc,eye,p)
            margin=min(uvz.x,uvz.y,1-uvz.x,1-uvz.y)
            if margin<0.:far.append((i,name,round(margin,4)))
        for bolt in item:
            o=bolt.part.obj
            p=o.matrix_world.translation
            if p.z<0: hidden.add(bolt.name)
            low=min(low,float(p.z))
    report['principal_centres_outside_last_two_shots']=far[:15]
    report['centre_excursions']=len(far)
    report['minimum_fastener_z_mm']=low*1e3
    report['any_fastener_below_zero_reference_plane']=list(sorted(hidden))
def rim_test():
    """The two road drawings must agree at the cut and never render together."""
    originals=[sc.objects[n]for n in ('La curva • basalt and macadam','Olive terraces • ravine')]
    final=[sc.objects[n]for n in ('La curva • shoulder','Hanging rock • valley side','Olive terraces • sun filtered by distance')]
    for frame in range(576):
        for t in (frame-.135,float(frame),frame+.135):
            scene.stage.rim(t)
            for o in originals+final:
                hidden=(o in originals)==(frame>=468)
                assert o.hide_viewport==hidden and o.hide_render==hidden,(o.name,t)
    def points(obj,field=None):
        m=obj.data
        a=np.empty((len(m.vertices),3),'f')
        if field:m.attributes[field].data.foreach_get('vector',a.ravel())
        else:m.vertices.foreach_get('co',a.ravel())
        assert np.isfinite(a).all()
        return a
    # Keep the entire original deck, including the local coordinates that
    # determine the tracks, crown and fine grit at the shoulder.
    deck,wall=final[:2]
    road=originals[0]
    old=points(road,'road')
    w=np.flatnonzero(old[:,0]!=old[0,0])[0]
    rows=len(old)//w
    n=len(deck.data.vertices)//rows
    assert 0<n<w and deck.data.materials[0]==road.data.materials[0]
    for field in (None,'road'):
        a=points(road,field).reshape(rows,w,3)[:,-n:,:]
        b=points(deck,field).reshape(rows,n,3)
        assert np.array_equal(a,b),field
    # Each original road-edge station is also present in the denser wall.
    rim=points(wall)[points(wall,'stone')[:,0]==0]
    line=points(deck).reshape(rows,n,3)[:,0,:]
    assert set(map(tuple,line)).issubset(set(map(tuple,rim)))
    report['escarpment']=dict(first_frame=468,shutter_positions_checked=576*3,
        matched_deck_points=int(rows*n),matched_rim_stations=int(rows),
        faces_in_final_view=sum(len(o.data.polygons)for o in sc.objects if o.type=='MESH' and not o.hide_render))
    scene.stage.rim(0.)
def stats():
    meshes=[o for o in sc.objects if o.type=='MESH']
    subset=[o for o in meshes if o.users_collection[0].name!='Pass']
    tests=[obs for obs in (meshes,subset)]
    for label,obs in zip(('with_environment','car_and_loose_parts'),tests):
        report[label]=dict(mesh_objects=len(obs),mesh_sources=len(set(o.data for o in obs)),unique_vertices=sum(len(mesh.vertices)for mesh in set(o.data for o in obs)),visible_faces=sum(len(o.data.polygons)for o in obs if not o.hide_render))
    report['fasteners_in_release']=len(scene.motor.stock.all)+len(scene.services.stock.all)
    report['release_assemblies']=len(scene.flights.parts)
    report['total_scene_objects']=len(sc.objects)
if __name__=='__main__':
    for check in (stats,rim_test,rods,lobe_test,deterministic,coverage):
        print('Checking',check.__name__,flush=True)
        check()
    print(json.dumps(report,indent=2),flush=True)
    (base/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
