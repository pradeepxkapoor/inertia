"""Period finishes: nickel, copper lines, spun alloy and enamel.

Every texture here is sampled in part coordinates, so a chip on a bonnet
retains its place as the bonnet crosses the frame. Distances in metres.
"""
from metal import *

class Finish:
    def __init__(self,key,color,rough,metal=0):
        m=b.data.materials.new(key)
        m.use_nodes=True
        self.m=m
        self.nodes=m.node_tree.nodes
        self.links=m.node_tree.links
        self.bs=self.nodes.get('Principled BSDF')
        m.diffuse_color=(*color,1.)
        self.col=color
        self.rough=rough
        self.set('Base Color',(*color,1.))
        self.set('Metallic',metal)
        self.set('Roughness',rough)
        materials[key]=m
    def link(self,source,destination,port):
        if isinstance(source,b.types.NodeSocket):self.links.new(source,destination.inputs[port])
        else:destination.inputs[port].default_value=source
        return self
    def set(self,key,value):
        return self.link(value,self.bs,key)
    def node(self,t):return self.nodes.new('ShaderNode'+t)
    def coord(self,output='Object'):
        return self.node('TexCoord').outputs[output]
    def math(self,op,a,b):
        n=self.node('Math');n.operation=op
        self.link(a,n,0);self.link(b,n,1)
        return n.outputs[0]
    def vec(self,op,a,b):
        n=self.node('VectorMath');n.operation=op
        self.link(a,n,0);self.link(b,n,1)
        return n.outputs[0]
    def mix(self,a,b,x,mode='MIX'):
        n=self.node('MixRGB')
        n.blend_type=mode
        self.link(x,n,0);self.link(a,n,1);self.link(b,n,2)
        return n.outputs[0]
    def ramp(self,val,stops):
        n=self.node('ValToRGB')
        self.link(val,n,0)
        ramp=n.color_ramp
        for i,(x,col) in enumerate(stops):
            if i<2:e=ramp.elements[i]
            else:e=ramp.elements.new(x)
            e.position=x
            if isinstance(col,(float,int)):col=(col,col,col)
            e.color=(*col,1.)
        return n.outputs[0]
    def noise(self,vector,scale,octaves=2,rough=.63,distortion=0):
        n=self.node('TexNoise')
        self.link(vector,n,0)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=octaves
        n.inputs['Roughness'].default_value=rough
        n.inputs['Distortion'].default_value=distortion
        return n.outputs[0]
    def relief(self,sig,strength,depth,normal=None):
        n=self.node('Bump')
        self.link(sig,n,'Height')
        n.inputs['Strength'].default_value=strength
        n.inputs['Distance'].default_value=depth
        if normal is not None:self.link(normal,n,'Normal')
        self.set('Normal',n.outputs[0])
        return n.outputs[0]
    def texture(self,image,coord,wrap='REPEAT',projection='FLAT',crossfade=.15):
        n=self.node('TexImage')
        n.image=image;n.extension=wrap;n.projection=projection;n.projection_blend=crossfade
        self.link(coord,n,0)
        return n.outputs[0]
    def breakup(self,freq=32,strength=.1,patina=.20,brush=None,micro=1250,drop=.000075):
        xyz=self.coord()
        low=self.noise(xyz,freq,2)
        fine=xyz if brush is None else self.vec('MULTIPLY',xyz,brush)
        small=self.noise(fine,micro,1)
        combined=self.mix(low,small,.36)
        self.set('Roughness',self.ramp(combined,[(.27,max(.02,self.rough-strength)),(.7,self.rough+strength)]))
        least=tuple(v*(1-patina)for v in self.col)
        most=tuple(v*(1+patina*.60) for v in self.col)
        self.set('Base Color',self.ramp(low,[(.26,least),(.69,most)]))
        self.relief(small,.5,drop)
        return self

def numeral():
    """Paint mask for a hand cut, double-countered Grand Prix numeral."""
    side=768
    y,x=np.mgrid[:side,:side].astype(np.float32)/side
    # uneven oval lobes and a slanted waist
    x=x-.066*(y-.5)-.5
    lo=((x/.431)**2+((y-.274)/.269)**2)
    hi=((x/.390)**2+((y-.733)/.262)**2)
    inside_low=((x/.231)**2+((y-.274)/.156)**2)
    inside_hi=((x/.196)**2+((y-.735)/.145)**2)
    val=np.minimum(np.minimum(inside_low,inside_hi)-1,1-np.minimum(lo,hi))
    val=np.clip(.52+val*52,0,1)
    grain=np.random.default_rng(142)
    # scattered hand-applied enamel pinholes
    for _ in range(233):
        i,j=grain.integers(3,side-3,2)
        a=1+int(grain.random()**6*2)
        val[i:i+a,j:j+a]*=grain.random()*.72
    im=b.data.images.new('Race number · enamel stencil',side,side)
    im.colorspace_settings.name='Non-Color'
    pix=np.ones((side,side,4),np.float32)
    pix[:,:,:3]=val[:,:,None]
    im.pixels.foreach_set(pix.ravel())
    im.update()
    return im

def coach_mask(f,num,kind):
    # normals and local offsets expressed in chassis-rest coordinates
    coord=f.node('Attribute')
    coord.attribute_name='coach'
    sep=f.node('SeparateXYZ')
    f.link(coord.outputs['Vector'],sep,0)
    x,y,z=sep.outputs[:3]
    add=lambda x,y:f.math('ADD',x,y)
    scale=lambda x,y:f.math('MULTIPLY',x,y)
    if kind=='bonnet':
        # streak the paint over the shoulder and through the bank of vents
        yy=f.math('ABSOLUTE',y,0.)
        u=add(scale(x,1/.203),.5-.274/.203)
        v=add(scale(add(z,scale(yy,-.40)),1/.305),.5-.683/.305)
    elif kind=='tail':
        u=add(scale(x,1/.195),.5+1.402/.195)
        v=add(scale(y,1/.277),.5)
    elif kind=='grille':
        u=add(scale(y,1/.195),.5)
        v=add(scale(z,1/.308),.5-.649/.308)
    c=f.node('CombineXYZ');f.link(u,c,0);f.link(v,c,1)
    mask=f.texture(num,c.outputs[0],"CLIP")
    base=f.bs.inputs['Base Color']
    col=base.links[0].from_socket if base.links else (*f.col,1.)
    f.set('Base Color',f.mix(col,(.88,.82,.655,1.),mask))
    f.set('Roughness',f.mix(f.bs.inputs['Roughness'].links[0].from_socket,(.42,.42,.42,1.),mask))
    if kind=='grille':f.set('Metallic',f.math('SUBTRACT',.65,scale(mask,.61)))

def label(obj):
    data=obj.obj.data
    a=np.empty(len(data.vertices)*3,dtype=np.float32)
    data.vertices.foreach_get('co',a)
    a=a.reshape(-1,3)
    a+=np.asarray(obj.pivot,dtype=np.float32)*.001
    attr=data.attributes.new('coach','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',a.ravel())

def make_finishes():
    num=numeral()
    for key in ('bleu','bonnet','tail'):
        f=Finish(key,(.016,.183,.486),.281,.065)
        f.set('Coat Weight',.46).set('Coat Roughness',.175).set('Coat IOR',1.49)
        xyz=f.coord()
        wave=f.noise(xyz,9.8,2,.6)
        scuff=f.noise(xyz,80.,3,.7)
        peel=f.noise(xyz,920.,1,.52)
        f.set('Base Color',f.ramp(wave,[(.19,(.013,.150,.416)),(.71,(.020,.207,.519))]))
        f.set('Roughness',f.ramp(scuff,[(.31,.213),(.68,.353)]))
        f.set('Coat Roughness',f.ramp(wave,[(.26,.124),(.66,.216)]))
        n=f.relief(wave,.39,.0016)
        n=f.relief(peel,.21,.000041,n)
        f.set('Coat Normal',n)
        if key!='bleu':coach_mask(f,num,key)
    f=Finish('grille',(.048,.039,.031),.4,.74).breakup()
    coach_mask(f,num,'grille')
    Finish('blued',(.008,.063,.157),.356,.46).breakup(37,.09,.27)
    Finish('rim',(.58,.56,.51),.27,.91).breakup(27,.093,.204,(.21,1,.97))
    Finish('bright',(.74,.717,.672),.20,.94).breakup(28,.093,.14,(.32,1,1),1580,.000026)
    Finish('nickel',(.80,.79,.76),.135,.97).breakup(14,.066,.12,(.09,1,1),1810,.000021)
    Finish('brass',(.73,.405,.109),.26,.90).breakup(22,.135,.32,(.23,1,1),1480,.000031)
    Finish('tube',(.715,.305,.121),.26,.92).breakup(26,.125,.37,(.74,1,.92),1320,.000035)
    Finish('bronze',(.281,.145,.058),.36,.79).breakup(39,.158,.38)
    Finish('patina',(.158,.093,.065),.44,.67).breakup(30,.175,.68)
    Finish('iron',(.236,.225,.196),.389,.82).breakup(40,.152,.27,None,998,.000136)
    Finish('gun',(.115,.115,.119),.318,.845).breakup(33,.104,.28)
    Finish('piano',(.068,.056,.052),.239,.87).breakup(35,.097,.37)
    Finish('block',(.305,.305,.295),.367,.81).breakup(68,.110,.42,None,1142,.000122)
    Finish('alu',(.60,.565,.506),.285,.888).breakup(19,.109,.29,(.11,1,1),1220,.000062)
    Finish('shaft',(.39,.38,.365),.195,.95).breakup(32,.115,.23,(.36,1,1),995,.000036)
    Finish('clay',(.87,.795,.615),.485,.09).breakup(50,.125,.20)
    Finish('ceramic',(.854,.787,.660),.235,.015)
    Finish('void',(.0047,.005,.0053),.685,.09)
    Finish('bakelite',(.015,.008,.006),.25,.05).breakup(32,.11,.32)
    Finish('boot',(.017,.015,.014),.52,.07).breakup(52,.119,.32)
    Finish('tyre',(.024,.023,.023),.581).breakup(20,.07,.41,None,762,.000127)
    Finish('tread',(.033,.031,.029),.650).breakup(16,.08,.51,None,804,.00018)
    Finish('bead',(.015,.014,.013),.433).breakup(56,.07,.28)
    Finish('cord',(.37,.259,.136),.81).breakup(38,.13,.43)
    Finish('strap',(.214,.070,.020),.513).breakup(33,.165,.61,None,774,.00022)
    Finish('saddle',(.132,.031,.009),.429).breakup(27,.178,.63,None,667,.00026).set('Coat Weight',.141).set('Coat Roughness',.361)
    Finish('saddle.trim',(.229,.083,.026),.357).breakup(35,.139,.45,None,607,.00014)
    Finish('red',(.586,.022,.014),.296,.2).set('Coat Weight',.52)
    Finish('twine',(.61,.028,.010),.517).breakup(53,.153,.48,None,1345,.000092)
    Finish('exposed',(.345,.321,.255),.412,.79).breakup(520,.18,.61)
    Finish('primer',(.044,.027,.011),.392,.31).breakup(480,.16,.43)
    Finish('grease',(.008,.048,.118),.337,.09).breakup(173,.126,.35)
    Finish('stain',(.223,.154,.078),.33,.68).breakup(73,.171,.83,(1,.97,.04))
    f=Finish('wet',(.114,.073,.044),.238,.73).breakup(103,.135,.79,(.13,.98,1))
    f.set('Coat Weight',.48).set('Coat Roughness',.099).set('Coat Tint',(.964,.738,.427,1.))
    f=Finish('skirt',(.47,.432,.381),.298,.842)
    xy=f.coord()
    g=f.noise(f.vec('MULTIPLY',xy,(1,1,.054)),654.,2,.6)
    smear=f.noise(f.vec('MULTIPLY',xy,(1,1,.53)),102.,3,.51)
    grit=f.mix(g,smear,.72)
    f.set('Base Color',f.ramp(grit,[(.245,(.084,.035,.011)),(.332,(.273,.175,.085)),(.417,(.456,.395,.299)),(.51,(.53,.49,.443)),(.712,(.621,.578,.521))]))
    f.set('Roughness',f.ramp(g,[(.284,.216),(.673,.367)]))
    f.relief(g,.28,.000061)
    f=Finish('carbon',(.048,.031,.023),.521,.286)
    xy=f.coord()
    smear=f.noise(xy,62.,3,.63,1.04)
    grit=f.noise(xy,1098.,3,.68)
    cloud=f.mix(smear,grit,.36)
    f.set('Base Color',f.ramp(cloud,[(.36,(.013,.009,.007)),(.55,(.072,.048,.023)),(.63,(.24,.146,.083)),(.752,(.389,.344,.245))]))
    f.set('Roughness',f.ramp(grit,[(.258,.278),(.51,.45),(.733,.684)]))
    f.relief(cloud,.73,.000186)
    Finish('glass',(.849,.905,.932),.039).set('Transmission Weight',.98).set('IOR',1.511)
    f=Finish('wood',(.242,.085,.013),.336).set('Coat Weight',.37)
    xyz=f.vec('MULTIPLY',f.coord(),(1.,.14,.28))
    grain=f.noise(xyz,571,3,.729,.48)
    f.set('Base Color',f.ramp(grain,[(.238,(.109,.029,.004)),(.48,(.306,.104,.02)),(.693,(.56,.224,.055))]))
    f.relief(grain,.25,.000063)
