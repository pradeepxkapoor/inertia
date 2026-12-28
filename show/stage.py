"""Shoot the two sculptures together by posing the packed cars on one set.

    python show/photograph.py 0 95 96 140 215 --small
"""
import bpy, os, sys, math
from mathutils import Matrix,Vector
from math import sin,cos,pi,radians,exp
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'shared'))
from runshot import render
bpy.ops.wm.read_factory_settings(use_empty=True)
stage=bpy.context.scene
stage.name='INERTIA / Soundstage'
small=os.environ.get('PROOF')=='1'
V=Vector
def load(slug,poses):
    with bpy.data.libraries.load(str(ROOT/'deliverables'/'Scenes'/(slug+'.blend')),link=False) as (source,target):
        target.scenes=source.scenes
    original=target.scenes[0]
    bpy.context.window.scene=original
    use=[]
    for o in original.objects:
        if o.type!='MESH':continue
        col=o.users_collection[0].name
        if col in ('Pass','Valley','Verge','Edge') or col.startswith(('20 ','21 ','22 ')):continue
        if o.dimensions.length>12:continue
        use.append(o)
    variants=[]
    for f in poses:
        original.frame_set(f)
        bpy.context.view_layer.update()
        objs=[o for o in use if not o.hide_render]
        matrices={o:o.matrix_world.copy() for o in objs}
        bounds=np.array([tuple(matrices[o]@V(corner)) for o in objs for corner in o.bound_box])
        ax=V((bounds.min(axis=0)+bounds.max(axis=0))*.5);ax.z=0
        ctr=[]
        for o in objs:
            if ' / race tyre' in o.name or '710 / 19 tyre' in o.name or '35B • wheel' in o.name:
                ctr.append(matrices[o]@(sum(map(V,o.bound_box),V((0.,0.,0.)))*.125))
        wheels=sum(ctr,V((0.,0.,0.)))/len(ctr) if ctr else ax
        print('HOLD',slug,f,len(objs),'bounds',np.round(bounds.min(axis=0),3),np.round(bounds.max(axis=0),3),'centre',ax,'wheels',wheels,flush=True)
        variants.append((matrices,ax,wheels))
    bpy.context.window.scene=stage
    units={}
    for o in use:
        if not any(o in m for m,_,_ in variants):continue
        copy=o.copy()
        copy.animation_data_clear();copy.parent=None
        copy.constraints.clear()
        copy.hide_viewport=False;copy.hide_render=False
        stage.collection.objects.link(copy)
        units[o]=copy
    return units,variants

cars=[load('Tangent',[91,357]),load('The-Braking-Distance',[84,425,552])]

stage.render.engine='CYCLES'
stage.cycles.max_bounces=6
stage.cycles.diffuse_bounces=2
stage.cycles.glossy_bounces=4
stage.cycles.transparent_max_bounces=8
stage.cycles.transmission_bounces=5
stage.cycles.sample_clamp_indirect=6.
stage.render.use_motion_blur=False
stage.world=bpy.data.worlds.new('Deep black room')
stage.world.use_nodes=True
bg=stage.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.047,.055,.077,1.)
bg.inputs['Strength'].default_value=.12
stage.view_settings.view_transform='AgX'
stage.view_settings.look='AgX - Medium High Contrast'
stage.view_settings.exposure=-2.52
def add(name,data):
    obj=bpy.data.objects.new(name,data)
    stage.collection.objects.link(obj)
    return obj
def aim(o,pos,point):
    o.location=V(pos)
    o.rotation_euler=(V(point)-o.location).to_track_quat('-Z','Y').to_euler()
def panel(name,p,t,w,h,watts,color,spin=0):
    a=bpy.data.lights.new(name,'AREA')
    a.shape='RECTANGLE';a.size=w;a.size_y=h;a.energy=watts;a.color=color
    ob=add(name,a);aim(ob,p,t)
    if spin:ob.rotation_euler.rotate_axis('Z',radians(spin))
    ob.visible_camera=False
    return ob
def floor():
    me=bpy.data.meshes.new('Black glass screed')
    me.from_pydata([(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[],[(0,1,2,3)])
    slab=add('Graphite',me)
    mat=bpy.data.materials.new('Burnished graphite')
    mat.use_nodes=True
    tree=mat.node_tree
    p=tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.013,.017,.023,1)
    p.inputs['Roughness'].default_value=.208;p.inputs['Metallic'].default_value=.48
    n=tree.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=6;n.inputs['Detail'].default_value=5.
    c=tree.nodes.new('ShaderNodeTexCoord')
    tree.links.new(c.outputs['Object'],n.inputs['Vector'])
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.0026
    tree.links.new(n.outputs['Fac'],bump.inputs['Height']);tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
    m=tree.nodes.new('ShaderNodeMath');m.operation='MULTIPLY_ADD'
    m.inputs[1].default_value=.115;m.inputs[2].default_value=.136
    tree.links.new(n.outputs['Fac'],m.inputs[0]);tree.links.new(m.outputs[0],p.inputs['Roughness'])
    mix=tree.nodes.new('ShaderNodeMixShader')
    flat=tree.nodes.new('ShaderNodeBsdfDiffuse')
    flat.inputs['Color'].default_value=(.006,.007,.008,1)
    mix.inputs[0].default_value=.18
    tree.links.new(flat.outputs[0],mix.inputs[1]);tree.links.new(p.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
    me.materials.append(mat)
floor()
warm=(1.,.835,.666)
cool=(.68,.805,1.)
neutral=(1.,.98,.94)
back=panel('Silver edge',(0,4.9,4.2),(0,0,.85),13,.38,720,cool)
left=panel('Port',(-8,1,2.5),(-2,0,.85),5,2.2,1100,cool)
right=panel('Starboard',(8,1,3),(2,0,.75),5,2,1400,warm)
sky=panel('Moving white silk',(0,0,5.3),(0,0,0),11,2.6,2000,neutral)
near=panel('Soft screen',(0,-6.5,2.35),(0,0,.6),10,3.4,560,(.79,.9,1.))
glint=panel('Late sun',(-3.5,-3,3.5),(0,0,.55),2.,.34,400,warm,-36)
stripe=panel('Upper strip',(0,1.95,3.),(0,0,1.),9,.13,260,neutral)
camera=stage.camera=add('Aperture',bpy.data.cameras.new('Aperture'))
camera.data.clip_start=.008;camera.data.clip_end=400.
camera.data.sensor_width=36
camera.data.dof.use_dof=True;camera.data.dof.aperture_blades=8
def lens(pos,t,focal,stop,focus=0.):
    aim(camera,pos,t)
    camera.data.lens=focal;camera.data.dof.aperture_fstop=stop
    camera.data.dof.focus_distance=focus if focus>0 else (V(pos)-V(t)).length
def ease(t):return (1.-cos(pi*min(1,max(0,t))))*.5

def position(car,index,line,angle):
    units,variants=car
    mats,centre,hub=variants[index]
    m=Matrix.Translation(V(line))@Matrix.Rotation(radians(angle),4,'Z')@Matrix.Translation(-centre)
    for orig,obj in units.items():
        obj.hide_render=orig not in mats
        if not obj.hide_render:obj.matrix_world=m@mats[orig]

def macro_shot():
    # Start inside the engraved face, then pull over five metres in a
    # second. A separate keyed lens records real shutter blur on that move.
    src=next(o for o in cars[1][0] if o.name.startswith('Thrust washer'))
    stamp=cars[1][1][2][0][src].to_3x3().to_4x4()@Matrix.Rotation(-.31,4,'Z')
    master=cars[1][0][src]
    master.hide_render=True
    ring=master.copy()
    stage.collection.objects.link(ring)
    ring.hide_render=False
    ring.name='The last moving part'
    macro=add('To the floor',camera.data.copy())
    focus=macro.data.dof
    macro.rotation_mode=ring.rotation_mode='QUATERNION'
    macro.data.lens=50.
    P=V((-1.20,-1.77,1.499))
    face=V((-.326,-.914,.256)).normalized()
    orient=(-face).to_track_quat('-Z','Y').to_matrix().to_4x4()
    def radius(n):
        keys=[(-2,.082,.026),(2,.092,.04),(16,.421,.145),
              (33,4.055,.103),(51,12.28,.036),(75,18.31,.0082),
              (119,20.252,.00001),(121,20.252,.0)]
        for (lo,a,da),(hi,b,db) in zip(keys,keys[1:]):
            if n<=hi:
                u=(n-lo)/(hi-lo)
                slope=(hi-lo)*u*(1-u)*((1-u)*da-u*db)
                return exp(math.log(a)+(math.log(b)-math.log(a))*u*u*(3-2*u)+slope)
    last_q=None
    for n in range(-1,121):
        f=n+360
        t=n/119
        w=radius(n)
        # The mark faces the lens for ten frames. The washer then turns
        # almost edge-on just as focus crosses the gap between the cars.
        y=radians(-19+2.13*n-38*ease((n-54)/60))
        x=radians(-9+24*sin(n*.076))
        z=radians(-19+2.30*n)
        r=orient@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(x,4,'X')@Matrix.Rotation(z,4,'Z')
        ring.matrix_world=Matrix.Translation(P)@r@stamp
        if last_q and ring.rotation_quaternion.dot(last_q)<0:
            ring.rotation_quaternion.negate()
        last_q=ring.rotation_quaternion.copy()
        ring.keyframe_insert('rotation_quaternion',frame=f)
        q=ease((n-17)/78)
        ct=P.lerp(V((0,.06,1.16)),q)
        ct+=r.to_3x3()@V((0,.0215,.002))*(1-ease(n/19))
        axis=face.lerp(V((2.20,-20.16,1.03)).normalized(),ease((n-10)/109))
        axis.z+=.025*sin(pi*t)
        pos=ct+axis.normalized()*w
        macro.location=pos
        macro.rotation_quaternion=(ct-pos).to_track_quat('-Z','Y')
        macro.keyframe_insert('location',frame=f)
        macro.keyframe_insert('rotation_quaternion',frame=f)
        pt=P+r.to_3x3()@V((0,.02591,.00225))
        small=max(.012,(pt-pos).dot(-axis.normalized()))
        far=(V((-.27,.11,1.14))-pos).dot(-axis.normalized())
        q=ease((n-19)/13)
        focus.focus_distance=1./((1-q)/small+q/max(.02,far))
        focus.aperture_fstop=16.-11.*ease(n/23)+2.*ease((n-27)/28)
        focus.keyframe_insert('focus_distance',frame=f)
        focus.keyframe_insert('aperture_fstop',frame=f)
    return macro,ring,master

scene_id=None
trio=None
def frame(f):
    global scene_id,trio
    if f>=480:
        if trio is not None:trio[1].hide_render=True
        stage.render.use_motion_blur=False
        stage.camera=camera
        scene_id=5
        stage.view_settings.exposure=-1.63
        sky.data.energy=1730;near.data.energy=686;left.data.energy=1430;right.data.energy=1550
        back.data.energy=1580;stripe.data.energy=370;glint.data.energy=690
        aim(sky,(0,-.64,5.65),(0,0,.22))
        aim(glint,(-5,-2,3),(-2,0,1))
        # Camera and placement studies for the landscape poster.
        if f<485:
            position(cars[0],0,(-2.085,-.64,0),-34)
            position(cars[1],0,(2.125,.21,0),207)
            lens((-2.+(f-480),-13.4,.75+.16*(f-480)),(.12,0,1.01),53,9.)
        else:
            j=f-485
            position(cars[0],1,(-4.05,-1.43,0),-32)
            position(cars[1],1,(1.79,.53,0),192)
            lens(([-2.7,0,2.7,-3.4,.2,3.45,-2.4,0,3.2][j],-18.05,[.72,2.35,5.8][j//3]),(-.26,0,1.24),50,9.)
        return
    shot=0 if f<96 else 1 if f<216 else 2 if f<288 else 3 if f<360 else 4
    if scene_id!=shot:
        if trio is not None:trio[1].hide_render=True
        stage.render.use_motion_blur=False
        stage.camera=camera
        if shot==0:
            position(cars[0],0,(-2.085,.18,0),-33)
            position(cars[1],0,(2.125,-.13,0),210)
        elif shot in (1,4):
            position(cars[0],1,(-4.03,-.76,0),-38)
            position(cars[1],1,(1.82,.52,0),190)
            if shot==4:
                if trio is None:trio=macro_shot()
                stage.camera=trio[0]
                trio[1].hide_render=False
                trio[2].hide_render=True
                stage.render.use_motion_blur=True
                stage.render.motion_blur_shutter=.33
                stage.frame_set(f)
        else:
            position(cars[0],0,(0,0,0),0)
            position(cars[1],0,(0,0,0),0)
            for o in cars[3-shot][0].values():o.hide_render=True
        scene_id=shot
    if shot==0:
        t=f/95
        r=ease(t)
        stage.view_settings.exposure=-2.21
        lens((-2.1+3.2*t,-16.9+3.2*t,1.74-1.05*r),(.21,0,.82),54,6.4)
        s=ease((t-.07)/.71)
        sky.data.energy=1+1360*s;near.data.energy=2+330*s
        left.data.energy=84+1040*r;right.data.energy=96+1280*r
        back.data.energy=96+704*r;stripe.data.energy=16+277*s;glint.data.energy=10+420*s
        aim(sky,(0,3.8-5*s,4.65),(0,0,0))
        aim(glint,(-6.1+10*t,-2.5,2.65),(0,0,.7))
    elif shot in (1,4):
        t=(f-(96 if shot==1 else 360))/119
        r=1-(1-t)**2.2
        stage.view_settings.exposure=-1.84
        sky.data.energy=1550;near.data.energy=358;left.data.energy=1330;right.data.energy=1480
        back.data.energy=1420;stripe.data.energy=370;glint.data.energy=620
        aim(sky,(0,-.3,5.95),(0,0,0))
        aim(glint,(-6,-2,3),(-2,0,1))
        if shot==1:
            lens((-2.8+5.0*t,-4.3-15.8*r,2.45+1.6*sin(pi*t)-.26*t),(-1.14+1.14*r,.06,1.16),50,6.5)
        else:
            near.data.energy+=285
            sky.data.energy+=198
    elif shot==2:
        t=(f-216)/71
        stage.view_settings.exposure=-2.39
        sky.data.energy=220+640*t;near.data.energy=72+157*t;left.data.energy=691;right.data.energy=465
        back.data.energy=1390;stripe.data.energy=340;glint.data.energy=510
        aim(sky,(0,2.-3.6*t,3.15),(0,0,0))
        aim(glint,(-4+8*t,-2,1.9),(1,0,.6))
        lens((3.35-.6*t,-.05-1.45*t,.57+.36*t),(1.655-.16*t,-.33*t,.645),63,3.5)
    else:
        t=(f-288)/71
        stage.view_settings.exposure=-2.67
        sky.data.energy=430;near.data.energy=68;left.data.energy=800;right.data.energy=388
        back.data.energy=1170;stripe.data.energy=550;glint.data.energy=478
        aim(sky,(0,1.9-3.7*t,3.3),(0,0,0))
        aim(glint,(3.5,-4+4*t,1.35),(.8,0,.6))
        lens((3.36+.38*t,-1.93+1.54*t,.52+.61*t),(1.8,-.63+.38*t,.542),70,4.3)
if os.environ.get('EXPORT_DUET')=='1':
    sys.path.insert(0,str(ROOT/'show'))
    from studio_file import export
    frame(360)
    export(stage,cars,trio,*sys.argv[-2:])
else:
    render(frame,494,ROOT)
