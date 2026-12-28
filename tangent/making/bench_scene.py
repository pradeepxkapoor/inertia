"""TANGENT · Working train. Blender 5.3 CPU camera and isolated engine."""
from pathlib import Path
import argparse, math, os, sys, time
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'code'))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from metal import V, X, Y, Z, O, Q, joint, link, rad
from finish import Finish
import power
import numpy as np
from math import sin,cos,tau

SC=bpy.context.scene
CENTER=power.C*.001
FPS=24
COUNT=144
SHUTTER=.188
THETA0=.17*tau
TURN=4.*tau/COUNT
def finish():
    # A small number of repeatable finishes keep each mechanism legible
    # when its edge traverses another part at a different speed.
    for name,rgb,r,m in (
            ('shaft',(.43,.435,.46),.23,.94),
            ('gun',(.063,.113,.17),.267,.85),
            ('piano',(.081,.084,.1),.215,.9),
            ('bright',(.726,.708,.682),.194,.964),
            ('rim',(.53,.502,.473),.242,.875),
            ('iron',(.202,.199,.192),.313,.854),
            ('wet',(.11,.061,.035),.178,.784),
            ('brass',(.76,.399,.12),.265,.912),
            ('bronze',(.498,.21,.077),.298,.88),
            ('alu',(.68,.635,.56),.29,.861),
            ('skirt',(.71,.665,.566),.308,.735),
            ('stain',(.397,.253,.129),.326,.808),
            ('carbon',(.084,.066,.055),.36,.566),
            ('void',(.007,.009,.012),.64,.08)):
        f=Finish(name,rgb,r,m)
        if name in ('skirt','iron','carbon','shaft'):
            xyz=f.coord()
            axis={'skirt':(1.,1.,.054),'iron':(.28,1.,1.),'shaft':(.146,1.,1.),'carbon':(1.,1.,1.)}[name]
            speckle=f.noise(f.vec('MULTIPLY',xyz,axis),619.,2,.64)
            f.set('Roughness',f.ramp(speckle,[(.31,r-.065),(.72,r+.067)]))
            if name in ('skirt','carbon'):
                smudge=f.noise(xyz,47.,2,.63)
                c1,c2=(.66,1.071) if name=='skirt' else (.36,1.73)
                f.set('Base Color',f.ramp(f.mix(smudge,speckle,.29),
                    [(.27,tuple(a*c1 for a in rgb)),(.68,tuple(a*c2 for a in rgb))]))

def bank(name,pos,target,w,h,watts,col):
    l=bpy.data.lights.new(name,'AREA')
    l.shape='RECTANGLE'
    l.energy=watts
    l.size=w
    l.size_y=h
    l.color=col
    o=link(name,l,'Banks')
    o.location=CENTER+V(pos)
    o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    return o

def lighting():
    # Reflection banks, in metres relative to the main bearing.
    bank('Muslin',(-.39,-.33,.94),(0.,0.,.16),1.34,.344,15.,(1.,.827,.642))
    bank('Blue edge',(-.58,.45,.43),(0.,0.,.16),.131,.845,17.2,(.216,.476,1.))
    bank('Warm rim',(.431,.49,.41),(0.,0.,.16),1.211,.081,14.,(1.,.616,.316))
    bank('Edge of the bench',(.27,-.29,-.38),(0.,0.,.065),1.13,.11,4.1,(.423,.662,1.))
    bank('Silver return',(.81,-.19,.029),(.09,0.,.21),.104,.636,6.1,(.839,.906,1.))
    bank('Cut',(-.432,-.46,.012),(-.027,.01,.239),.047,.483,2.1,(.557,.745,1.))
    world=bpy.data.worlds.new('Quiet room')
    SC.world=world
    world.use_nodes=True
    bg=world.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.692,.815,1.,1.)
    bg.inputs[1].default_value=.036
    world.cycles.sampling_method='NONE'
    n=world.node_tree.nodes
    connect=world.node_tree.links.new
    light=n.new('ShaderNodeLightPath')
    mix=n.new('ShaderNodeMixShader')
    backdrop=n.new('ShaderNodeBackground')
    co=n.new('ShaderNodeTexCoord')
    gradient=n.new('ShaderNodeVectorMath')
    gradient.operation='DISTANCE'
    gradient.inputs[1].default_value=(.12,.67,0.)
    ramp=n.new('ShaderNodeValToRGB')
    stops=ramp.color_ramp.elements
    stops[0].color=(.0114,.0198,.035,1.)
    stops[1].color=(.002,.0025,.00361,1.)
    stops[1].position=.979
    mid=stops.new(.415)
    mid.color=(.0042,.0062,.0108,1.)
    connect(co.outputs['Window'],gradient.inputs[0])
    connect(gradient.outputs['Value'],ramp.inputs[0])
    connect(ramp.outputs[0],backdrop.inputs[0])
    connect(light.outputs['Is Camera Ray'],mix.inputs[0])
    connect(bg.outputs[0],mix.inputs[1])
    connect(backdrop.outputs[0],mix.inputs[2])
    connect(mix.outputs[0],n['World Output'].inputs['Surface'])

# Time, aim X and Z in metres relative to crank centre, nominal field width,
# azimuth from the inlet side, elevation, roll and aperture.
TRACK=np.array([
    (-28,.367,-.061,.209,64.,24.,-6.,10.3),
    (-14,.323,-.036,.227,59.,23.,-5.,10.),
    (0,.272,.009,.249,53.,22.,-4.,9.6),
    (24,.147,.126,.321,36.,19.,-3.,9.2),
    (44,.034,.213,.352,17.,13.,-1.,9.1),
    (61,-.046,.306,.336,-5.,10.,1.3,8.6),
    (75,-.085,.359,.328,-23.,13.,2.2,8.3),
    (86,-.108,.348,.409,-32.,14.,2.1,8.2),
    (98,-.089,.292,.701,-35.,13.,1.8,8.9),
    (117,-.037,.207,1.11,-29.,12.,1.,10.5),
    (133,-.015,.181,1.236,-21.,10.,.34,12.),
    (144,-.008,.178,1.247,-16.,8.,0.,13.),
    (159,.006,.171,1.231,-10.,5.,-.4,14.)])
def spl(t):
    # Nonuniform Catmull–Rom interpolation in camera parameter space.
    i=int(np.searchsorted(TRACK[:,0],t))
    a,b,c,d=TRACK[i-2:i+2]
    w=c[0]-b[0]
    s=(t-b[0])/w
    u=(c-a)*w/(c[0]-a[0])
    v=(d-b)*w/(d[0]-b[0])
    return (b+(c-b)*s*s*(3.-2.*s)+s*(1.-s)*((1.-s)*u-s*v))[1:]

def camera(t,cam):
    x,z,width,az,el,roll,fstop=map(float,spl(t))
    a,e=rad(az),rad(el)
    target=CENTER+V((x,0.,z))
    distance=width*cam.data.lens/36.
    cam.location=target+distance*V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')@Q(Z,rad(roll))
    cam.data.dof.focus_distance=distance-.020-.019*math.exp(-((t-10.)/17.)**2)
    cam.data.dof.aperture_fstop=fstop

def instrument(frames):
    finish()
    rig=joint('Working train')
    train=power.Train(rig,{})
    # Radius the exposed rocker and cam edges for this scale of inspection.
    # The actual mechanical meshes and poses all come from the running train.
    for obj in SC.objects:
        if obj.name.startswith(('SOHC','Rocker','Long rocker')):
            bevel=obj.modifiers.new('Fine tool radius','BEVEL')
            bevel.width=.00019
            bevel.segments=2
            bevel.use_clamp_overlap=False
            bevel.angle_limit=rad(56.)
            bevel.harden_normals=True
        if obj.name.startswith('Valve spring'):
            polish=obj.modifiers.new('Round spring wire','SUBSURF')
            polish.levels=1
            polish.render_levels=1
    cam=link('Rail',bpy.data.cameras.new('70 mm'), 'Camera')
    SC.camera=cam
    cam.rotation_mode='QUATERNION'
    cam.data.lens=70.
    cam.data.clip_start=.025
    cam.data.clip_end=12.
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_blades=7
    cam.data.dof.aperture_ratio=1.
    lighting()
    items=[o for o in SC.objects if o.type in ('MESH','CAMERA')]
    times=np.array([i+q for i in frames for q in (-SHUTTER*.51,0,SHUTTER*.51)],'f')
    transforms=np.empty((len(times),len(items),10),'f')
    depth=np.empty((len(times),2),'f')
    for i,t in enumerate(times):
        t=float(t)
        train.set(THETA0+t*TURN)
        camera(t,cam)
        for j,o in enumerate(items):
            transforms[i,j]=(*o.location,*o.rotation_quaternion,*o.scale)
        depth[i]=(cam.data.dof.focus_distance,cam.data.dof.aperture_fstop)
    enum=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
    interp=np.full(len(times),enum,'i')
    def keys(o,field,data):
        for index,v in enumerate(data.T):
            if not np.ptp(v): continue
            a=o.animation_data_create()
            if not a.action:a.action=bpy.data.actions.new(o.name+' • Bench')
            f=a.action.fcurve_ensure_for_datablock(o,field,index=index)
            f.keyframe_points.add(len(times))
            f.keyframe_points.foreach_set('co',np.column_stack([times,v]).ravel())
            f.keyframe_points.foreach_set('interpolation',interp)
            f.update()
    for j,o in enumerate(items):
        d=transforms[:,j]
        q=d[:,3:7]
        signs=np.sum(q[1:]*q[:-1],axis=1)<0.
        q[1:]*=np.cumprod(np.where(signs,-1.,1.))[:,None]
        keys(o,'location',d[:,:3])
        keys(o,'rotation_quaternion',q)
        keys(o,'scale',d[:,7:])
    keys(cam.data,'dof.focus_distance',depth[:,:1])
    keys(cam.data,'dof.aperture_fstop',depth[:,1:])
    print(f'In phase • {len(train.rods)} rods • {len(train.valves)} valves • {len(items)} mesh and lens transforms',flush=True)

def settings(width,samples,bits):
    r=SC.render
    r.engine='CYCLES'
    r.threads_mode='FIXED'
    r.threads=3
    r.use_persistent_data=True
    r.fps=FPS
    r.resolution_x=width
    r.resolution_y=width*9//16
    r.resolution_percentage=100
    r.film_transparent=False
    r.use_motion_blur=True
    r.motion_blur_shutter=SHUTTER
    r.motion_blur_position='CENTER'
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth=str(bits)
    r.image_settings.compression=21
    SC.view_settings.view_transform='AgX'
    SC.view_settings.look='AgX - Medium High Contrast'
    SC.view_settings.exposure=.0
    SC.frame_start=0
    SC.frame_end=COUNT-1
    c=SC.cycles
    c.device='CPU'
    c.samples=samples
    c.use_adaptive_sampling=samples>=12
    c.adaptive_min_samples=4
    c.adaptive_threshold=.069
    c.max_bounces=2
    c.glossy_bounces=2
    c.diffuse_bounces=1
    c.sample_clamp_indirect=3.
    c.caustics_reflective=False
    c.caustics_refractive=False
    c.use_denoising=True
    c.denoising_use_gpu=False
    c.denoiser='OPENIMAGEDENOISE'
    c.use_animated_seed=False

def main():
    p=argparse.ArgumentParser()
    p.add_argument('folder')
    p.add_argument('frames',type=int,nargs='*')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=12)
    p.add_argument('--bits',type=int,default=16)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    root=(HERE/a.folder).resolve()
    assert root.is_relative_to(HERE)
    root.mkdir(parents=True,exist_ok=True)
    frames=sorted(set(a.frames or range(COUNT)))
    settings(a.width,a.samples,a.bits)
    instrument(frames)
    print('CPU',SC.render.threads,'threads',a.width,'pixels',a.samples,'samples',flush=True)
    for i in frames:
        start=time.perf_counter()
        SC.frame_set(i)
        out=root/f'{i:03}.png'
        SC.render.filepath=str(out)
        bpy.ops.render.render(write_still=True)
        print('FRAME',i,round(time.perf_counter()-start,3),out.stat().st_size,flush=True)
if __name__=='__main__':main()
