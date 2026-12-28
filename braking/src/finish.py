"""Period materials. All paint, tarnish, textile and optical patterns are procedural."""
from workshop import *

def mat(name,col,rough=.5,metal=0,coat=0,crough=.13,ior=1.5,aniso=0,emission=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*col,1)
    bs=m.node_tree.nodes.get('Principled BSDF')
    for key,val in [('Base Color',(*col,1)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',crough),('IOR',ior),('Anisotropic IOR Level',aniso),('Emission Color',(*col,1)),('Emission Strength',emission)]:
        if key in bs.inputs:bs.inputs[key].default_value=val
    return m
def surface(m):return m.node_tree.nodes.get('Principled BSDF')
def node(m,ident):return m.node_tree.nodes.new('ShaderNode'+ident)
def wire(m,a,b,key=0,out=0):m.node_tree.links.new(a.outputs[out],b.inputs[key])
def inp(m,src,dst,i):
    if isinstance(src,bpy.types.Node):wire(m,src,dst,i)
    elif isinstance(src,tuple):wire(m,src[0],dst,i,src[1])
    else:dst.inputs[i].default_value=src
def xyz(m,mode='Object'):
    return node(m,'TexCoord'),mode
def mathnode(m,op,x,y=0,z=0):
    n=node(m,'Math');n.operation=op
    inp(m,x,n,0);inp(m,y,n,1);inp(m,z,n,2)
    return n
def scalar(m,src,minimum,maximum,domain=(0,1)):
    n=node(m,'MapRange')
    inp(m,src,n,0)
    for j,x in enumerate([*domain,minimum,maximum],1):n.inputs[j].default_value=x
    return n
def vec(m,src,sc=(1,1,1),delta=(0,0,0)):
    n=node(m,'VectorMath');n.operation='MULTIPLY_ADD'
    inp(m,src,n,0);n.inputs[1].default_value=sc;n.inputs[2].default_value=delta
    return n
def noise(m,hz,scale=None,detail=2,src=None,distortion=0):
    n=node(m,'TexNoise')
    if src is None:src=xyz(m)
    inp(m,vec(m,src,scale) if scale is not None else src,n,0)
    n.inputs['Scale'].default_value=hz
    n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=.66
    n.inputs['Distortion'].default_value=distortion
    return n
def colors(m,src,keys):
    r=node(m,'ValToRGB')
    inp(m,src,r,0)
    for i,(x,c) in enumerate(keys):
        e=r.color_ramp.elements[i] if i<2 else r.color_ramp.elements.new(x)
        e.position=x
        e.color=(*c,1)
    return r
def bump(m,src,h,amt=.25,base=None):
    n=node(m,'Bump')
    n.inputs['Strength'].default_value=amt;n.inputs['Distance'].default_value=h
    inp(m,src,n,'Height')
    if base is not None:inp(m,base,n,'Normal')
    wire(m,n,surface(m),'Normal')
    return n
def metalfinish(name,col,r,metal=1.,scale=(1,1,1),freq=330,pitting=0,aniso=0):
    m=mat(name,col,r,metal,aniso=aniso)
    bs=surface(m)
    n=noise(m,freq,scale)
    wire(m,scalar(m,n,r*.68,min(.92,r*1.35),(.26,.76)),bs,'Roughness')
    if pitting:
        bump(m,n,pitting)
        w=noise(m,26,detail=3)
        c=colors(m,w,[(.25,tuple(A(col)*.63)),(.63,tuple(A(col)*1.07))])
        wire(m,c,bs,'Base Color')
    return m
def enamel(name,col,rough=.245,metal=.63):
    m=mat(name,col,rough,metal,.48,.115)
    bs=surface(m)
    n=noise(m,1900,detail=1)
    wire(m,scalar(m,n,rough-.06,rough+.06,(.21,.78)),bs,'Roughness')
    w=noise(m,10,detail=2)
    # Shallow irregularities break up highlights in hand-formed aluminium.
    micro=mathnode(m,'MULTIPLY',n,.0038)
    bump(m,mathnode(m,'ADD',w,micro),.00125,.52)
    wire(m,colors(m,n,[(.20,tuple(A(col)*.79)),(.83,tuple(A(col)*1.16))]),bs,'Base Color')
    return m
def glazing(name,hue,weight,rough):
    m=mat(name,hue,rough,.0,.13,.09)
    o=m.node_tree.nodes['Material Output']
    bs=surface(m)
    bs.inputs['Transmission Weight'].default_value=1
    bs.inputs['IOR'].default_value=1.49
    # Thin clear sheets. Keep transmission straight through the single face.
    t=node(m,'BsdfTransparent')
    t.inputs[0].default_value=(*hue,1)
    f=node(m,'Fresnel');f.inputs['IOR'].default_value=1.48
    factor=scalar(m,f,weight,.96)
    shader=node(m,'MixShader')
    wire(m,factor,shader,0)
    wire(m,t,shader,1)
    refl=node(m,'BsdfAnisotropic')
    refl.inputs['Roughness'].default_value=rough
    refl.inputs['Color'].default_value=(.92,.96,1.,1)
    wire(m,refl,shader,2)
    wire(m,shader,o,0)
    return m
def chassis_lacquer(m):
    """Layered age in material space. Engine oil and road grit sit lowest
    on the flanks. A small feather of soot lies behind the two pipe outlets.
    """
    bs=surface(m)
    coord=xyz(m)
    parts=node(m,'SeparateXYZ')
    inp(m,coord,parts,0)
    def add(a,b):return mathnode(m,'ADD',a,b)
    def mul(a,b):return mathnode(m,'MULTIPLY',a,b)
    def mask(a,b):return mathnode(m,'MAXIMUM',a,b)
    def product(a,b):
        i=node(m,'MixRGB')
        i.blend_type='MULTIPLY'
        i.inputs[0].default_value=1.
        inp(m,a,i,1);inp(m,b,i,2)
        return i
    def blob(pos,size):
        inv=1./A(size)
        dist=node(m,'VectorMath');dist.operation='LENGTH'
        wire(m,vec(m,coord,tuple(inv),tuple(-A(pos)*inv)),dist)
        weight=scalar(m,(dist,'Value'),1,0,(.22,1.32))
        weight.interpolation_type='SMOOTHERSTEP'
        return weight
    underside=scalar(m,(parts,'Z'),1,0,(.166,.629))
    soot=mask(blob((-.184,-.849,.31),(.229,.044,.054)),blob((-.187,-.849,.505),(.241,.047,.067)))
    forward=blob((1.83,0,.36),(.292,.868,.25))
    wash=noise(m,9.4,(.63,1.,2.71),3,src=coord)
    grain=noise(m,423.,detail=2,src=coord)
    thin=noise(m,452.,(.082,1.,1.91),2,src=coord)
    flakes=noise(m,1841.,detail=1,src=coord)
    grit=mul(underside,add(mul(scalar(m,grain,.015,.77,(.514,.767)),.51),mul(wash,.241)))
    erosion=mul(mask(underside,forward),scalar(m,grain,0,.714,(.702,.77)))
    scars=mul(add(.074,mul(underside,.113)),scalar(m,thin,0,1,(.619,.782)))
    dark=add(mul(soot,add(.27,mul(wash,.37))),add(grit,add(scars,erosion)))
    value=colors(m,dark,[(.0,(1,1,1)),(.225,(.843,.822,.782)),(.614,(.341,.287,.263)),(1,(.15,.13,.117))])
    paint=colors(m,flakes,[(.183,(.374,.401,.414)),(.81,(.572,.611,.638))])
    wire(m,product(value,paint),bs,'Base Color')
    rough=add(scalar(m,flakes,.167,.311,(.253,.739)),mul(.339,dark))
    wire(m,rough,bs,'Roughness')
    wire(m,add(.129,mul(.319,dark)),bs,'Coat Roughness')
    # The long, low-amplitude hammering is visible only in the silk.
    hammer=noise(m,9.18,detail=2,src=coord)
    chip=mul(erosion,.103)
    base=bump(m,add(hammer,chip),.00172,.537)
    finish=bump(m,add(mul(flakes,.267),scars),.000047,.384,base)
    wire(m,base,bs,'Coat Normal')
def mount():
    global silver,paint,bright,chrome,alu,alloy,roughcast,steel,iron,graphite,gunmetal,bronze,brass,copper,solder,lead,magnesium,heat,ebony,rubber,black,red,verm,oxblood,ivory,white,glass,plexi,amber,rubylens,taillamp,moss,wood
    silver=mat('Fine aluminium lacquer',(.51,.538,.55),.239,.728,.432,.129)
    chassis_lacquer(silver)
    paint=mat('Reverse of sheet',(.22,.235,.241),.40,.64)
    bright=metalfinish('Alloy | polished',(.735,.744,.754),.19)
    chrome=mat('Triple chrome',(.845,.846,.851),.095,1,.12,.075)
    alu=metalfinish('Spun aluminium',(.61,.62,.623),.26,.94,(1,4,4),580,0,.21)
    alloy=metalfinish('Silumin casting',(.485,.492,.499),.37,.87,freq=490,pitting=.00023)
    roughcast=metalfinish('Sandcast housing',(.336,.315,.291),.425,.85,freq=530,pitting=.00053)
    steel=metalfinish('Ground steel',(.445,.459,.475),.25)
    iron=metalfinish('Graphite iron',(.133,.138,.146),.4,.85,freq=830,pitting=.0003)
    graphite=metalfinish('Nitrided steel',(.09,.087,.08),.25)
    gunmetal=metalfinish('Parkerized',(.056,.066,.079),.294,.91)
    bronze=metalfinish('Manganese bronze',(.473,.252,.102),.31,.91,pitting=.000132)
    brass=metalfinish('Polished brass',(.729,.492,.161),.23)
    copper=metalfinish('Copper line',(.643,.265,.108),.235)
    solder=metalfinish('Cold solder',(.339,.32,.27),.43)
    lead=mat('Zinc plating',(.258,.265,.273),.337,.754)
    magnesium=metalfinish('Elektron alloy',(.505,.486,.45),.31,.89,pitting=.00008)
    heat=metalfinish('Hot exhaust',(.295,.193,.12),.31,.94,pitting=.00013)
    ebony=mat('Baked black frame',(.012,.014,.016),.26,.26,.31,.19)
    rubber=mat('Natural rubber',(.010,.0095,.0095),.52)
    black=mat('Trapped light',(.0012,.0013,.0014),.8)
    red=mat('Red enamel',(.405,.011,.006),.28,.21,.48)
    verm=mat('Signwriter red',(.615,.017,.008),.32,.13,.35)
    oxblood=mat('Oxblood leather',(.104,.006,.004),.366,.03,.19)
    bump(oxblood,noise(oxblood,1330),.00013,.42)
    ivory=mat('Ivory lacquer',(.63,.592,.47),.29,.12,.4)
    white=mat('Roundel',(.71,.718,.705),.325,.02,.32)
    glass=glazing('Flint glass',(.91,.957,.973),.013,.055)
    plexi=glazing('Cellulose wind deflector',(.88,.927,.928),.022,.10)
    amber=mat('Warm halogen',(.97,.59,.268),.186,.16,.32,emission=3.8)
    rubylens=mat('Ruby glass',(.373,.003,.001),.165,.17,.51,emission=.053)
    taillamp=mat('Brake light',(.98,.008,.001),.165,.17,.51,emission=2.4)
    moss=mat('Shell green',(.012,.044,.039),.24,.35,.28)
    wood=mat('Varnished walnut',(.27,.105,.024),.25,.12,.48)
    wire(wood,colors(wood,noise(wood,285,(.06,1,1),4),[(.25,(.13,.042,.006)),(.75,(.57,.252,.049))]),surface(wood),'Base Color')
mount()
