"""Low sun across the lagoon. The camera and fill track the stunt."""
from workshop import *
import finish as M, surf, track
from mathutils import Vector

def sky(c):
    w=SC.world=bpy.data.worlds.new('Water light')
    w.use_nodes=True
    b=w.node_tree.nodes.get('Background')
    tex=M.node(w,'TexEnvironment')
    tex.image=bpy.data.images.load(str(surf.ASSETS/'industrial_sunset_puresky_2k.hdr'),check_existing=True)
    direction=(M.node(w,'TexCoord'),'Generated')
    M.wire(w,M.vec(w,direction,(-1.,-1.,1.)),tex,0)
    tint=surf.mix(w,.53,tex,(.69,.961,1.11,1.),'MULTIPLY')
    # Reserve colour in the grazing shoulder of the enamel at the approach.
    rays=M.node(w,'LightPath')
    gloss=surf.mix(w,(rays,'Is Glossy Ray'),tint,surf.mix(w,.43,tint,(.204,.29,.335,1.),'MULTIPLY'))
    M.wire(w,gloss,b,'Color')
    b.inputs['Strength'].default_value=.638
    light=bpy.data.lights.new('The low sun','SUN')
    light.energy=4.99
    light.angle=radians(1.28)
    light.color=(1.,.793,.553)
    sun=obj('The low sun',light,scl(surf.STAGE))
    sun.rotation_euler=Vector((-.925,.274,.313)).to_track_quat('Z','Y').to_euler()

def set_lights(c):
    sky(c)
    lights=[
        track.area('Bow • reflected sky',(2.4,-3.65,4.16),(.677,0,.61),624,5.98,1.67,(1.,.926,.816)),
        track.area('Top edge',(-1.,3.13,3.113),(-.334,0,.72),591,7.39,.77,(.564,.867,1.)),
        track.area('Air brake • glint',(-4.72,-3.069,1.8),(-.867,0,.62),212,3.142,.418,(.679,.883,1.)),
        track.area('Radiator • grazing edge',(5.283,.868,1.661),(1.517,0,.515),338,2.38,.595,(1.,.801,.618)),
        track.area('Tyre • white sand',(2.68,-3.086,.693),(.324,0,.402),63,3.284,.411,(1.,.886,.695))]
    reflectors=bpy.data.collections.new('Reflections • car only')
    for part in c.parts:
        for ob in part.meshes:reflectors.objects.link(ob)
    for ob in lights:
        ob.data.energy*=.708
        ob.parent=c.car
        ob.light_linking.receiver_collection=reflectors
    c.lights=lights

def stage(c):
    SC.render.engine='CYCLES'
    SC.cycles.device='CPU'
    SC.render.film_transparent=False
    SC.cycles.max_bounces=7
    SC.cycles.diffuse_bounces=1
    SC.cycles.glossy_bounces=4
    SC.cycles.transmission_bounces=6
    SC.cycles.transparent_max_bounces=12
    SC.cycles.sample_clamp_indirect=8.
    SC.cycles.caustics_reflective=False;SC.cycles.caustics_refractive=False
    SC.view_settings.view_transform='AgX'
    SC.view_settings.look='AgX - Medium High Contrast'
    SC.view_settings.exposure=-.594
    SC.render.fps=24
    SC.render.fps_base=1.
    SC.frame_start=0;SC.frame_end=335
    SC.render.resolution_x=1920;SC.render.resolution_y=810;SC.render.resolution_percentage=100
    SC.render.motion_blur_shutter=.231
    SC.render.motion_blur_position='CENTER'
    SC.render.use_motion_blur=True
    c.camera=SC.camera=obj('The pursuit',bpy.data.cameras.new('Salt lens'),scl(surf.STAGE))
    c.camera.data.clip_start=.019;c.camera.data.clip_end=860.
    c.camera.data.sensor_width=36.
    c.camera.data.dof.aperture_blades=9
    set_lights(c)
    surf.shallows(c)
    surf.swell(c)
