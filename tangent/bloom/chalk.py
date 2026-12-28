"""Pigmented plaster study. Apply in memory after opening Bloom.blend."""
import sys, os
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'code'),str(here.parents[1]/'shared')]
from metal import *
from finish import Finish,coach_mask
from cape import col,split,mul,add,pos,sub
from meadow import GOLD,RED,IVORY
from runshot import render
import photo
sc=b.context.scene

def ceramic(name,col,rough=.721,grain=None):
    f=Finish('Ceramic • '+name,col,rough)
    f.set('Specular IOR Level',.23)
    if grain is not None:
        grit=f.noise(f.coord(),grain,2,.633)
        f.set('Roughness',f.ramp(grit,[(.34,rough-.04),(.73,rough+.061)]))
        f.relief(grit,.31,.00043)
    return f

def ink(name,col,accent=False):
    f=ceramic(name,col,.421,389.)
    f.set('Emission Color',(*col,1.))
    f.set('Emission Strength',.28 if accent else .17)
    f.m.cycles.emission_sampling='NONE'
    f.set('Specular IOR Level',.15)
    f.set('Coat Weight',.113)
    f.set('Coat Roughness',.34)
    return f

def stamp(f,kind,colour):
    im=next(i for i in b.data.images if i.name.startswith('Race number'))
    coach_mask(f,im,kind)
    mix=f.bs.inputs['Base Color'].links[0].from_node
    mix.inputs[2].default_value=(*colour,1.)
    return f.m

def road():
    f=ceramic('Weighted graphite',(.0217,.0245,.0296),.834)
    f.set('Specular IOR Level',.024)
    edge,main,turn=split(f,col(f,'racing'))
    tracks=f.math('MINIMUM',pos(f,sub(f,main,.6)),pos(f,sub(f,turn,.6)))
    pressed=f.ramp(tracks,[(.018,.89),(.077,.84),(.087,.0)])
    margin=f.ramp(pos(f,add(f,edge,.211)),[(.021,.91),(.029,.86),(.04,.0)])
    shoulder=f.ramp(add(f,edge,.21),[(.163,.0),(.247,.69),(.33,1.)])
    lane=f.mix((.0217,.0245,.0296,1.),(.0034,.0036,.0041,1.),pressed)
    lane=f.mix(lane,(.081,.079,.076,1.),margin)
    f.set('Base Color',f.mix(lane,(.037,.034,.035,1.),shoulder))
    height=add(f,sub(f,margin,pressed),mul(f,.246,f.noise(f.coord(),166.,2,.632)))
    f.relief(height,.52,.0092)
    return f.m

def material_pass():
    dark=ceramic('Carbon',(.022,.023,.027)).m
    slate=ceramic('Slate',(.084,.087,.097)).m
    clay=ceramic('Pumice',(.217,.212,.213)).m
    ash=ceramic('Silver ash',(.39,.377,.372),.572,673.).m
    bone=ceramic('Bisque',(.84,.794,.71),.52,510.).m
    sea=ceramic('Pool',(.012,.014,.022),.59).m
    petal=ceramic('Chalk florets',(.209,.197,.188)).m
    leaf=ceramic('Stone stalks',(.069,.066,.065)).m
    cobalt=ink('Cobalt',(.0053,.136,.982)).m
    deep=ink('Blue glaze',(.0017,.031,.324)).m
    sky=ink('Pale blue',(.031,.481,1.),True).m
    ceramic_blue=ink('Ultramarine',(.0097,.216,1.)).m
    lettering={
       'bonnet':stamp(ink('Bonnet',(.012,.212,1.)),'bonnet',(.866,.917,1.)),
       'grille':stamp(ink('Honeycomb',(.003,.054,.413)),'grille',(.866,.917,1.)),
       'tail':stamp(ceramic('Tail',(.84,.794,.71),.52,510.),'tail',(.057,.056,.061))}
    tarmac=road()

    def pick(obj,key,kind):
        if key=='Coastal road':return tarmac
        if key=='Ionian shelf':return sea
        if kind in ('Flowers','Coastal flora • specimen trays'):
            if key in GOLD+RED+IVORY+('Scarlet silk','Calendula','Cut fibres'):return petal
            if key in ('Pistil','Opium green','Purple-black'):return dark
            if key in ('Ochre','Floret','Pollen','Blue pollen','Gold pollen'):return ash
            return leaf
        if kind in ('Coast','Promontory'):return slate
        if key in lettering:return lettering[key]
        if key in ('void','bakelite','carbon'):return dark
        if key=='glass':return b.data.materials['glass']
        front=kind in ('Eight','Valves','Motor','Roots','Fasteners','Services','Radiator','Bonnet')
        if obj.name.startswith(('Exhaust pipe','Bonnet tie • keeper')):front=False
        if obj.name.startswith(('Fore valance','Apron and louvres')):front=True
        if front:
            if kind in ('Fasteners','Valves'):return sky
            if key in ('nickel','bright','brass','tube','ceramic','shaft','clay'):return sky
            if key in ('gun','patina','iron','piano','boot','strap','bronze','primer'):return deep
            if key in ('alu','rim','block','skirt','blued'):return ceramic_blue
            return cobalt
        if key in ('saddle','saddle.trim','boot','wood','gun','iron','strap'):return clay
        if key in ('tyre','tread','bead'):return slate
        if key in ('wet','cord','blued','shaft','brass','tube','exposed','primer','grease'):return ash
        return bone
    # Use the actual specimen meshes in the instance library. The native
    # point field and all animation data remain untouched for the wipe.
    meshes={}
    for obj in list(b.data.objects):
        if obj.type!='MESH' or obj.data in meshes:continue
        kind=obj.users_collection[0].name if obj.users_collection else ''
        meshes[obj.data]=[pick(obj,m.name,kind) for m in obj.data.materials]
    for data,slots in meshes.items():
        for i,m in enumerate(slots):data.materials[i]=m

def daylight():
    for ob in sc.objects:
        if ob.type=='LIGHT':ob.hide_render=True
    w=b.data.worlds.new('Graphite studio')
    w.use_nodes=True
    sc.world=w
    amb=w.node_tree.nodes['Background']
    amb.inputs['Color'].default_value=(.171,.181,.207,1.)
    amb.inputs['Strength'].default_value=.39
    sc.view_settings.exposure=.16
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    d=b.data.lights.new('Soft sun','SUN')
    d.energy=3.95
    d.color=(1.,.937,.874)
    d.angle=rad(3.4)
    sun=link('Sun',d,'Rig')
    sun.location=(5.2,-3.73,5.78)
    photo.aim(sun,O)
    photo.lamp('High silk',(3.7,7.2,5.1),(2.3,2.8,1.11),1430.,(.729,.832,1.),4.5,.893)
    photo.lamp('Return',(1.,-4.3,4.36),(2.3,2.8,1.11),261.,(.894,.919,1.),5.1,3.43)
    sc.cycles.max_bounces=2
    sc.cycles.diffuse_bounces=1
    sc.cycles.glossy_bounces=1
    sc.cycles.transmission_bounces=2
    sc.cycles.sample_clamp_indirect=2.1

if __name__=='__main__':
    assert sc.name=='Inertia • Bloom'
    assert sc.camera.name=='Cooke • gate'
    os.environ.update(DEVICE='CPU',DENOISE_GPU='0',BAKE='0',SAVE_BLEND='0')
    os.environ.setdefault('FRAME_DIR','../clay_roll')
    os.environ.setdefault('WIDTH','1280')
    os.environ.setdefault('SPP','10')
    material_pass()
    daylight()
    render(lambda f: None,336,here/'master')
