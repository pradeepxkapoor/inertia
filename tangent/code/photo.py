"""Low alpine sun and reflected light."""
from metal import *
from finish import Finish
from pathlib import Path

shared=Path(__file__).resolve().parents[2]/'shared'
assets=shared/'assets'
scene=b.context.scene
def image_asset(key):
    return b.data.images.load(str(assets/key),check_existing=True)
def sky():
    sc=scene
    world=b.data.worlds.new('Morning • Monte Serra')
    world.use_nodes=True
    sc.world=world
    nodes=world.node_tree.nodes
    links=world.node_tree.links
    bg=nodes.get('Background')
    coords=nodes.new('ShaderNodeTexCoord')
    rotate=nodes.new('ShaderNodeVectorRotate')
    rotate.rotation_type='Z_AXIS'
    rotate.inputs['Angle'].default_value=rad(-26)
    links.new(coords.outputs['Generated'],rotate.inputs['Vector'])
    env=nodes.new('ShaderNodeTexEnvironment')
    env.image=image_asset('rolling_hills_4k.hdr')
    env.interpolation='Linear'
    links.new(rotate.outputs['Vector'],env.inputs['Vector'])
    links.new(env.outputs['Color'],bg.inputs['Color'])
    bg.inputs['Strength'].default_value=.39
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=.0
    sc.cycles.max_bounces=5
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=4
    sc.cycles.transmission_bounces=5
    sc.cycles.sample_clamp_indirect=5
    sc.cycles.caustics_reflective=False
    sc.cycles.caustics_refractive=False
    return bg,rotate
def aim(o,target):
    o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,pos,target,power,color,w,h,shadow=True):
    d=b.data.lights.new(name,'AREA')
    d.shape='RECTANGLE'
    d.energy=power
    d.color=color
    d.size=w
    d.size_y=h
    d.use_shadow=shadow
    o=link(name,d,'Rig')
    o.location=pos
    aim(o,target)
    return o
def lens():
    cam=link('Cooke • gate',b.data.cameras.new('Cooke Panchro'),'Rig')
    scene.camera=cam
    cam.data.clip_start=.015
    cam.data.clip_end=5000
    return cam
def simple():
    f=Finish('studio',(.028,.031,.033),.64).breakup(13,.11,.67,None,171,.004)
    p=Part('Studio • slate','Rig')
    p.grid([[(-150000,-150000,0),(150000,-150000,0)],[(-150000,150000,0),(150000,150000,0)]],'studio')
    p.finish()
    sky()
    lamp('Long bank',(-.9,-1,4.2),(0,0,.52),283,(.86,.926,1),5.2,1.9)
    lamp('Warm edge',(-1.9,2.9,2.7),(0,0,.53),640,(1,.78,.50),5,.43)
    lamp('Front',(4,-.5,1.65),(0,0,.61),147,(1,.90,.72),3,.73)
    return lens()
