"""Photographic relief of the registered water geometry.
Run this file against Tide.blend. The source scene is never saved here.
"""
from pathlib import Path
from math import *
import bpy,sys,os,time

HERE=Path(__file__).resolve().parent
SC=bpy.context.scene
M=bpy.data.materials
OUT=HERE/'proofs'/'chalk'

class Graph:
    def __init__(self,m,keep=False):
        if isinstance(m,str):m=M.new(m)
        self.m=m
        self.m.use_nodes=True
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        self.tree=self.m.node_tree
        if not keep:self.tree.nodes.clear()
        self.output=next((node for node in self.tree.nodes if node.type=='OUTPUT_MATERIAL'),None)
        if self.output is None:self.output=self.node('OutputMaterial')
        self.geo=self.node('NewGeometry')
    def node(self,t):return self.tree.nodes.new('ShaderNode'+t)
    def put(self,n,key,x):
        if isinstance(x,bpy.types.NodeSocket):self.tree.links.new(x,n.inputs[key])
        else:n.inputs[key].default_value=x
    def op(self,act,*x):
        n=self.node('Math');n.operation=act
        for i,k in enumerate(x):self.put(n,i,k)
        return n.outputs[0]
    def ramp(self,x,a,b,lo,hi):
        n=self.node('MapRange')
        for j,v in enumerate((x,a,b,lo,hi)):self.put(n,j,v)
        return n.outputs[0]
    def plus(self,a,b,*args):
        s=self.op('ADD',a,b)
        for n in args:s=self.op('ADD',s,n)
        return s
    def prod(self,a,b,*args):
        s=self.op('MULTIPLY',a,b)
        for n in args:s=self.op('MULTIPLY',s,n)
        return s
    def peak(self,a,b):return self.op('MAXIMUM',a,b)
    def minus(self,a,b):return self.op('SUBTRACT',a,b)
    def magnitude(self,a):return self.op('ABSOLUTE',a)
    def power(self,a,b):return self.op('POWER',self.peak(a,0.),b)
    def dot(self,a,b):
        n=self.node('VectorMath');n.operation='DOT_PRODUCT'
        self.put(n,0,a);self.put(n,1,b)
        return n.outputs['Value']
    def attr(self,name,kind='Fac'):
        n=self.node('Attribute');n.attribute_name=name
        return n.outputs[kind]
    def parts(self,v):
        n=self.node('SeparateXYZ');self.put(n,0,v)
        return list(n.outputs)
    def noise(self,x,scale,freq,detail=2):
        v=self.node('VectorMath');v.operation='MULTIPLY'
        self.put(v,0,x);self.put(v,1,scale)
        n=self.node('TexNoise')
        self.put(n,0,v.outputs[0])
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.649
        return n.outputs[0]
    def bump(self,x,amount,strength):
        n=self.node('Bump')
        self.put(n,'Height',x)
        self.put(n,'Distance',amount)
        self.put(n,'Strength',strength)
        return n.outputs[0]
    def edge(self,normal=None):
        if normal is None:normal=self.geo.outputs['Normal']
        d=self.magnitude(self.dot(normal,self.geo.outputs['Incoming']))
        return self.ramp(d,.0,.72,1.,.0)
    def emission(self,amount):
        n=self.node('Emission')
        self.put(n,'Strength',amount)
        return n.outputs[0]
    def show(self,shader):self.put(self.output,'Surface',shader)
    def ink(self,level):self.show(self.emission(level))

def black(name,fill,edge,rim):
    g=Graph(name)
    n=g.geo.outputs['Normal']
    up=g.ramp(g.dot(n,(-.281,-.426,.86)),-.09,.98,.0,1.)
    skim=g.power(g.dot(n,(-.151,-.861,.49)),14.)
    grazing=g.power(g.edge(),2.43)
    g.ink(g.plus(.0037,g.prod(up,fill),g.prod(skim,edge),g.prod(grazing,rim)))
    return g.m

def sea():
    g=Graph(M['Salt water • an overhead fold'])
    h=g.attr('Translucence')
    foam=g.attr('Crown')
    flow=g.attr('Flow','Vector')
    soft=g.noise(flow,(1.,.264,1.),2.18,3)
    hard=g.noise(flow,(1.,.77,1.),15.,2)
    wind=g.plus(g.prod(soft,.89),g.prod(hard,.36))
    n=g.bump(wind,.084,.573)
    key=g.ramp(g.dot(n,(-.40,-.43,.811)),-.518,.978,.02,1.)
    side=g.ramp(g.dot(n,(.94,-.215,.278)),-.21,.873,0.,1.)
    edge=g.power(g.edge(n),2.81)
    white=g.ramp(g.plus(foam,g.prod(g.minus(hard,.5),.663)),.106,.79,0.,1.04)
    silver=g.prod(g.plus(.132,g.prod(key,.849),g.prod(side,.279)),g.ramp(h,.215,.966,.033,.704))
    brush=g.prod(g.ramp(h,.1,.81,.277,.614),edge)
    g.ink(g.plus(.0081,silver,brush,white,g.prod(g.power(key,11.),.274)))

def pressure():
    g=Graph(M['Broken silk • bow and aerated edge'])
    air=g.attr('Air');edge=g.attr('Edge')
    noise=g.noise(g.geo.outputs['Position'],(.84,1.122,1.),41.,3)
    n=g.bump(noise,.017,.611)
    lit=g.ramp(g.dot(n,(-.57,-.38,.73)),-.186,.956,.01,.966)
    wave=g.plus(g.prod(air,.407),g.prod(lit,.538),g.prod(g.edge(n),.868))
    holes=g.ramp(g.plus(edge,g.prod(noise,.63)),.65,.948,.0,1.)
    mixed=g.node('MixShader')
    g.put(mixed,0,holes)
    g.put(mixed,1,g.emission(wave))
    g.put(mixed,2,g.node('BsdfTransparent').outputs[0])
    g.show(mixed.outputs[0])

def salt():
    for name,strength in (('Clear salt spray',1.654),('Torn water • foam',1.537)):
        g=Graph(M[name])
        n=g.geo.outputs['Normal']
        side=g.ramp(g.dot(n,(.221,-.77,.594)),-.409,.928,.067,.998)
        g.ink(g.prod(strength,g.plus(.229,g.prod(side,.537),g.prod(g.edge(),.417))))

def trails():
    g=Graph(M['Flooded hard sand'],keep=True)
    distance=next(n.outputs[0] for n in g.tree.nodes if n.label=='Distance in metres')
    world=g.geo.outputs['Position']
    _,y,_=g.parts(world)
    chop=g.noise(world,(.51,2.3,1.),5.,3)
    grain=g.noise(world,(.745,2.93,1.),27.,2)
    spot=g.noise(world,(.669,1.411,1.),68.,2)
    gravel=g.noise(world,(.23,1.91,1.),1.13,2)
    disturbance=g.plus(g.prod(g.minus(chop,.5),.216),g.prod(g.minus(grain,.5),.117))
    height=light=0.
    for j in range(4):
        station,axis,carry=g.parts(g.attr('Wheel '+str(j+1),'Vector'))
        age=g.minus(distance,station)
        fade=g.prod(g.ramp(age,-.093,.18,0.,1.),g.ramp(age,1.46,19.,1.,0.))
        r=g.plus(g.magnitude(g.minus(y,axis)),disturbance)
        width=g.prod(carry,g.plus(.092,g.prod(age,.128 if j<2 else .161)))
        flank=g.minus(r,width)
        crest=g.ramp(g.magnitude(flank),.004,.172,1.,0.)
        bubbles=g.ramp(flank,-.167,.148,1.,.0)
        rings=g.plus(.5,g.prod(.5,g.op('COSINE',g.prod(flank,43.61))))
        cap=g.ramp(g.magnitude(flank),.133,.567,1.,.0)
        air=g.prod(bubbles,g.ramp(g.plus(spot,g.prod(chop,.58)),.799,1.127,.0,.736))
        sheet=g.prod(g.plus(.103,g.prod(crest,.587)),g.ramp(grain,.279,.72,.28,.996))
        lane=g.ramp(g.magnitude(g.plus(g.minus(y,axis),g.prod(disturbance,.127))),.019,.11,1.,.0)
        sand=g.ramp(g.plus(chop,g.prod(grain,.57)),.509,.968,.204,1.19)
        track=g.prod(lane,sand)
        line=g.prod(fade,g.plus(track,g.prod(air,.244),g.prod(crest,sheet,.39),g.prod(rings,cap,.039)))
        light=g.peak(line,light)
        height=g.peak(height,g.prod(fade,g.plus(crest,g.prod(rings,cap,.48),g.prod(bubbles,grain))))
    baseline=g.plus(.0014,g.prod(gravel,.008),g.prod(grain,.0038))
    surface=g.plus(height,g.prod(chop,.154),g.prod(gravel,.339))
    n=g.bump(surface,.0087,.577)
    reflect=g.node('BsdfAnisotropic')
    g.put(reflect,'Color',(.153,.153,.153,1.))
    g.put(reflect,'Roughness',g.plus(.021,g.prod(grain,.044),g.prod(height,.04)))
    g.put(reflect,'Normal',n)
    total=g.node('AddShader')
    g.put(total,0,g.emission(g.plus(baseline,light)))
    g.put(total,1,reflect.outputs[0])
    g.show(total.outputs[0])

def expose():
    car=bpy.data.objects['Chassis datum • advance and heading']
    shell=black('Dark body',.0268,.071,.186)
    metal=black('Recessed mechanism',.0415,.119,.295)
    rubber=black('Ink • tyres',.0101,.0187,.049)
    for ob in SC.objects:
        if ob.type=='LIGHT':ob.hide_render=True
        if ob.parent!=car or ob.type!='MESH':continue
        for j,m in enumerate(ob.data.materials):
            ob.data.materials[j]=rubber if 'Rubber' in m.name else shell if any(k in m.name for k in ('lacquer','sheet','Ruby','Flint','Lamp covers')) else metal
    sea();pressure();salt();trails()
    SC.world=bpy.data.worlds.new('Darkroom')
    SC.world.color=(.0037,.0037,.0037)
    SC.world.use_nodes=True
    background=SC.world.node_tree.nodes.get('Background')
    background.inputs['Color'].default_value=(.008,.008,.008,1.)
    background.inputs['Strength'].default_value=.584
    SC.view_settings.view_transform='AgX'
    SC.view_settings.look='AgX - Medium High Contrast'
    SC.view_settings.exposure=-.128

def photograph(args):
    SC.render.threads_mode='FIXED'
    SC.render.threads=5
    SC.cycles.device='CPU'
    SC.cycles.denoising_use_gpu=False
    SC.render.use_persistent_data=True
    SC.render.use_motion_blur=True
    SC.cycles.max_bounces=1
    SC.cycles.diffuse_bounces=0
    SC.cycles.glossy_bounces=1
    SC.cycles.transmission_bounces=0
    SC.cycles.transparent_max_bounces=8
    SC.cycles.samples=int(os.getenv('CHALK_SAMPLES','6'))
    SC.cycles.use_adaptive_sampling=False
    SC.cycles.use_denoising=os.getenv('CHALK_DENOISE','1')=='1'
    SC.render.resolution_x=int(os.getenv('CHALK_WIDTH','1280'))
    SC.render.resolution_y=round(SC.render.resolution_x*27/128.)*2
    SC.render.resolution_percentage=100
    SC.render.image_settings.file_format='PNG'
    SC.render.image_settings.color_depth='8'
    SC.render.image_settings.color_mode='RGB'
    OUT.mkdir(exist_ok=True)
    frames=list(map(int,args)) if args else range(140,260)
    stem=os.getenv('CHALK_LABEL','water')
    expose()
    for f in frames:
        path=OUT/f'{stem}{f:03}.png'
        if path.is_file() and os.getenv('RESUME')=='1':continue
        start=time.perf_counter()
        SC.frame_set(f)
        SC.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        print('Water',f,'in',round(time.perf_counter()-start,2),'seconds',flush=True)

if __name__=='__main__':
    photograph(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
