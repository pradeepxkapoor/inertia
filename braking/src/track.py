"""Light plot and dark test strip."""
from workshop import *
import finish as M
from pathlib import Path
assets=Path(__file__).resolve().parents[2]/'shared'/'assets'
def area(name,pos,target,power,width,height,color=(1,1,1),units='RECTANGLE',axis='X'):
    data=bpy.data.lights.new(name,'AREA')
    data.shape=units;data.energy=power;data.color=color
    data.size=width
    if units in ('RECTANGLE','ELLIPSE'):data.size_y=height
    o=obj(name,data,scl('20 • Stage'))
    o.location=pos
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
def track(c):
    stage=scl('20 • Stage')
    m=M.mat('Rubber on tarmac',(.031,.038,.043),.666,0,ior=1.41)
    bs=M.surface(m)
    bs.inputs['Specular IOR Level'].default_value=.235
    ref=M.xyz(m)
    # Two optical scales share one physical belt. The object translates
    # through the shutter, carrying the road and its markings.
    uv=M.vec(m,ref,(.49,.49,.49),(.141,.29,.038))
    def get(key,detail='track',coord=uv):
        n=M.node(m,'TexImage')
        n.image=bpy.data.images.load(str(assets/f'asphalt_{detail}_{key}_2k.jpg'),check_existing=True)
        if key!='diff':n.image.colorspace_settings.name='Non-Color'
        M.wire(m,coord,n,0)
        return n
    coarse=M.vec(m,ref,(.387,.387,.387),(.561,-.11,0))
    diff=get('diff')
    co=get('diff','01',coarse)
    skew=M.noise(m,.25,(.84,3.1,1.),detail=3,src=ref)
    mix=M.node(m,'MixRGB')
    M.inp(m,M.scalar(m,skew,.22,.68,(.32,.74)),mix,0)
    M.wire(m,diff,mix,1); M.wire(m,co,mix,2)
    stain=M.noise(m,8,(.0096,2,1),detail=2,src=ref)
    leak=M.mathnode(m,'MULTIPLY',stain,skew)
    base=M.node(m,'MixRGB')
    base.blend_type='MULTIPLY';base.inputs[0].default_value=1
    M.wire(m,mix,base,1)
    M.wire(m,M.colors(m,leak,[(.12,(.127,.147,.169)),(.26,(.255,.302,.362)),(.53,(.44,.488,.526))]),base,2)
    # A soft falloff along the film gate keeps the trace of the suspension
    # readable while the road falls into darkness at both sides.
    stagecoord=M.vec(m,(M.node(m,'NewGeometry'),'Position'),(.129,.314,.0),(-.173,.046,0))
    dist=M.node(m,'VectorMath');dist.operation='LENGTH'
    M.wire(m,stagecoord,dist)
    fade=M.scalar(m,(dist,'Value'),.975,.241,(.117,.884))
    fade.interpolation_type='SMOOTHERSTEP'
    tint=M.node(m,'MixRGB')
    tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1
    M.wire(m,base,tint,1);M.wire(m,fade,tint,2)
    M.wire(m,tint,bs,'Base Color')
    M.wire(m,M.scalar(m,get('rough'),.282,.692,(.644,.881)),bs,'Roughness')
    bs.inputs['Coat Weight'].default_value=.064
    bs.inputs['Coat Roughness'].default_value=.274
    normal=M.node(m,'NormalMap')
    normal.space='OBJECT';normal.inputs['Strength'].default_value=2.27
    M.wire(m,get('nor_gl'),normal,'Color')
    matrix=M.bump(m,get('disp','01',coarse),.0105,.738,normal)
    seed=M.noise(m,838,detail=2,src=ref)
    M.bump(m,seed,.00081,.71,matrix)
    M.wire(m,matrix,bs,'Coat Normal')
    geom=M.node(m,'NewGeometry')
    sky=M.node(m,'SeparateXYZ')
    M.wire(m,geom,sky,0,'Incoming')
    M.wire(m,M.colors(m,M.scalar(m,(sky,'Z'),0,1,(.0,.134)),[(0,(.008,.0135,.021)),(.19,(.0027,.0037,.0059)),(1,(0.,0.,0.))]),bs,'Emission Color')
    bs.inputs['Emission Strength'].default_value=.98
    p=[(-390,-360,0),(460,-360,0),(460,411,0),(-390,411,0)]
    c.ground=bind('Strip',p,[(0,1,2,3)],[m],smooth=False,col=stage)
    # Worn enamel distance marks in the first section of track.
    line=M.mat('Chalk • distance marks',(.21,.193,.173),.67)
    ln=M.noise(line,65,detail=3)
    M.wire(line,M.colors(line,ln,[(.22,(.013,.013,.013)),(.422,(.037,.036,.031)),(.48,(.14,.132,.114)),(.73,(.245,.214,.185))]),M.surface(line),'Base Color')
    M.bump(line,ln,.002,.4)
    marks=Part('Chalk • instrumented straight',fn=lambda c:around(O,shift=-c.distance*X),col='20 • Stage')
    for i in range(16):
        x=10.3*i-9.5
        for sg in [-1,1]:
            if sg<0 and i%3==1:continue
            marks.box(v(x,sg*1.66,.00012),(3.87,.071,.00042),line)
            marks.box(v(x+1.82,sg*1.926,.00014),(.092,.566,.00048),line)
        if i not in [1,4,7,11,14]:continue
        for dx in [0,.235] if i in [1,7,14] else [0]:
            marks.box((x+dx,0,.000155),(.088,2.832,.0004),line,basis=rot((0,0,-.186)))
def sky(world):
    # Light a black set with a blue near-horizon reflection. The camera
    # sees only its last glancing light over the bitumen.
    world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    direction=M.node(world,'SeparateXYZ')
    M.wire(world,M.node(world,'TexCoord'),direction,0,'Generated')
    value=M.mathnode(world,'ABSOLUTE',(direction,'Z'))
    grad=M.colors(world,M.scalar(world,value,0,1,(0,.18)),[(0,(.008,.0135,.021)),(.19,(.005,.008,.013)),(.58,(.002,.0035,.006)),(1,(.00056,.00078,.0012))])
    grad.color_ramp.interpolation='EASE'
    light=M.node(world,'LightPath')
    mix=M.node(world,'MixRGB')
    mix.inputs[1].default_value=(.013,.017,.024,1)
    M.wire(world,light,mix,0,'Is Camera Ray');M.wire(world,grad,mix,2)
    M.wire(world,mix,bg,'Color')
    bg.inputs['Strength'].default_value=1
def stage(c):
    SC.render.engine='CYCLES'
    SC.render.film_transparent=False
    SC.cycles.max_bounces=5
    SC.cycles.diffuse_bounces=1
    SC.cycles.glossy_bounces=4
    SC.cycles.transmission_bounces=5
    SC.cycles.transparent_max_bounces=12
    SC.cycles.sample_clamp_indirect=6.
    SC.cycles.caustics_reflective=False;SC.cycles.caustics_refractive=False
    SC.view_settings.view_transform='AgX'
    SC.view_settings.look='AgX - Medium High Contrast'
    SC.view_settings.exposure=-.2
    SC.world=world=bpy.data.worlds.new('Eight minutes after sunset')
    sky(world)
    track(c)
    c.camera=SC.camera=obj('Long lens',bpy.data.cameras.new('Vista'),scl('20 • Stage'))
    SC.camera.data.clip_start=.012;SC.camera.data.clip_end=280
    SC.camera.data.sensor_width=36.
    SC.camera.data.dof.aperture_blades=9
    area('Silk / top',(-.55,1.45,5.75),(.78,0,.6),828,8.6,1.031,(.922,.953,1.))
    area('Silk / front',(5.4,-4.95,4.79),(1.,0,.46),454,5.3,1.081,(1,.965,.907))
    area('Silver bounce',(-3.,-3.95,1.58),(0.,0,.42),92,4.3,.507,(.72,.83,1.0))
    area('Rubber light',(3.31,-3.42,.806),(1.191,-.564,.331),29,1.77,.54,(1,.834,.661))
    area('Warm edge',(5.34,1.735,1.021),(2.1,-.14,1.33),43,2.9,.204,(1,.615,.379))
    area('Blade',(1.7,3.14,2.99),(1.,0,.58),783,8.6,.23,(.715,.832,1.0))
    c.tailkey=area('Tail',(-4.4,.15,2.73),(-.9,0,.61),301,2.7,.406,(1.,.78,.619))
    area('Accent',(5.42,.44,1.94),(.8,0,.61),271,2.15,.224,(1.,.852,.686))
def look(c,focus,eye,lens=65,aperture=0,roll=0,spot=None):
    camera=c.camera
    camera.location=eye
    q=(Vector(focus)-camera.location).to_track_quat('-Z','Y')
    camera.rotation_euler=(q@Euler((0,0,roll)).to_quaternion()).to_euler()
    camera.data.lens=lens
    camera.data.dof.use_dof=bool(aperture>0.)
    if aperture:
        camera.data.dof.aperture_fstop=aperture
        camera.data.dof.focus_distance=((Vector(focus) if spot is None else Vector(spot))-camera.location).length
