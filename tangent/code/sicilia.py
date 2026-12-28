"""A closed road above an imagined Sicilian valley.

The negative and the tyre contacts share a common centreline. Local road
coordinates written into the mesh keep the arcing marks independent of
the planar coordinates that sample the grain of the asphalt.
"""
from metal import *
from motion import road,CURVE
from finish import Finish
from photo import sky, image_asset, lamp, aim, scene

def tex(f,name,channel,xyz,box=False):
    im=image_asset(name+'_'+channel+'_2k.jpg')
    if channel!='diff':im.colorspace_settings.name='Non-Color'
    return f.texture(im,xyz,projection='BOX' if box else 'FLAT',crossfade=.35)
def lit(f,col,coords):
    return f.vec('MULTIPLY',col,coords)
def tint(f,c,k):
    return f.vec('MULTIPLY',c,(k,k,k))
def grey(f,c):
    n=f.node('RGBToBW')
    f.link(c,n,0)
    return n.outputs[0]
def mul(f,x,y):return f.math('MULTIPLY',x,y)
def add(f,x,y):return f.math('ADD',x,y)
def sub(f,x,y):return f.math('SUBTRACT',x,y)
def pos(f,x):return f.math('ABSOLUTE',x,0)
def roadfinish():
    f=Finish('Tarmac',(.039,.045,.051),.64)
    xyz=f.coord()
    n=f.node('Attribute')
    n.attribute_name='road'
    sep=f.node('SeparateXYZ')
    f.link(n.outputs['Vector'],sep,0)
    station,across,edge=sep.outputs[:3]
    # The asphalt, fine fines and old, cooler running surface have
    # independent texture scales. Long patches break up the two-metre scan.
    p=f.vec('MULTIPLY',xyz,(.706,.706,.706))
    q=f.vec('MULTIPLY',xyz,(.287,.287,.287))
    coarse=tex(f,'asphalt_01','diff',p)
    fine=tex(f,'asphalt_track','diff',q)
    coarse=lit(f,coarse,(.277,.381,.494))
    fine=lit(f,fine,(1.36,2.09,2.72))
    mass=f.noise(xyz,.576,5,.64,.19)
    flake=f.noise(xyz,18.6,4,.63,.37)
    grit=f.noise(xyz,193.,2,.53)
    damage=f.mix(flake,grit,.31)
    damage=grey(f,damage)
    variation=f.ramp(mass,[(.23,.167),(.61,.56),(.74,.81)])
    roadcol=f.mix(coarse,fine,variation)
    fractured=f.ramp(damage,[(.28,(.63,.67,.76)),(.444,(.83,.86,.92)),(.62,(1.057,1.136,1.211)),(.71,(1.432,1.478,1.533))])
    roadcol=f.vec('MULTIPLY',roadcol,fractured)
    # Two broad areas of compacted grit with narrow, fresher marks travelling
    # under the contact patches. Marks do not preannounce the turn.
    band=pos(f,sub(f,pos(f,across),.629))
    track=f.ramp(band,[(0.,.47),(.37,.38),(.76,.13),(.94,0.)])
    roadcol=f.mix(roadcol,lit(f,roadcol,(.42,.47,.50)),track)
    lateral=add(f,across,mul(f,sub(f,damage,.5),.031))
    distance=pos(f,sub(f,pos(f,lateral),.599))
    stripe=f.ramp(distance,[(0.,.95),(.036,.98),(.044,.69),(.063,.99),(.076,.0)])
    wake=f.node('Value')
    wake.label='Distance of rear tyre contact in metres'
    rear=wake.outputs[0]
    stretch=f.ramp(sub(f,rear,station),[(.002,0.),(.079,1.)])
    pressure=f.ramp(mul(f,station,.166),[(0.,.291),(.217,.67),(.641,.726)])
    d=f.ramp(damage,[(.301,.24),(.458,.79),(.65,1.)])
    d=mul(f,d,grey(f,f.ramp(flake,[(.304,.51),(.64,1.)])))
    track=mul(f,mul(f,stripe,stretch),mul(f,d,pressure))
    roadcol=f.mix(roadcol,lit(f,roadcol,(.049,.063,.092)),track)
    # A broken run of oil on the *straight* made by the cracked sump.
    axes=f.node('SeparateXYZ')
    f.link(xyz,axes,0)
    x,y=axes.outputs[:2]
    threads=f.noise(f.vec('MULTIPLY',xyz,(1.,4.,1.)),6.61,3,.64)
    dist=pos(f,add(f,add(f,y,.077),mul(f,sub(f,threads,.5),.068)))
    wash=f.ramp(dist,[(0.,.93),(.013,.85),(.026,.71),(.086,.45),(.204,0.)])
    patch=grey(f,f.mix(threads,grit,.36))
    oil=f.ramp(mul(f,wash,patch),[(.27,.0),(.36,.87),(.53,1.)])
    spill=f.ramp(sub(f,x,.788),[(.0,0.),(.426,.8),(.95,1.)])
    limit=f.ramp(sub(f,rear,x),[(0.,0.),(.324,1.)])
    line=mul(f,oil,mul(f,spill,limit))
    # Exposed aggregate and a cream-coloured verge trimmed by runoff.
    worn=f.ramp(add(f,edge,sub(f,mul(f,mass,.31),.161)),[(.642,.0),(.76,.16),(.956,.86)])
    loose=f.vec('MULTIPLY',tex(f,'asphalt_01','diff',q),(.79,.701,.591))
    sand=f.mix(loose,lit(f,tex(f,'rock_face','diff',q),(.61,.57,.56)),.28)
    edge0=add(f,edge,mul(f,sub(f,damage,.52),.294))
    shore=f.ramp(edge0,[(.929,.0),(.977,.48),(.986,.93),(1.,1.)])
    edge_col=f.mix(roadcol,lit(f,sand,(.586,.527,.489)),worn)
    final=f.mix(edge_col,sand,shore)
    f.set('Base Color',f.mix(final,(.0044,.0022,.0012,1.),line))
    soil=tex(f,'asphalt_01','rough',p)
    mid=f.ramp(f.mix(mass,soil,.46),[(.285,.533),(.788,.847)])
    rough=f.mix(mid,(.791,.791,.791,1.),shore)
    rough=f.mix(rough,(.741,.741,.741,1.),track)
    f.set('Roughness',f.mix(rough,(.187,.187,.187,1.),line))
    level=f.mix((.146,.146,.146,1.),(.087,.087,.087,1.),track)
    f.set('Specular IOR Level',f.mix(level,(.563,.563,.563,1.),line))
    normal=f.node('NormalMap')
    normal.space='OBJECT'
    f.link(tex(f,'asphalt_01','nor_gl',p),normal,'Color')
    normal.inputs['Strength'].default_value=.94
    f.relief(f.mix(mass,flake,.36),.72,.0068,normal.outputs[0])
    return rear

def rockfinish():
    f=Finish('Escarpment',(.041,.034,.027),.794)
    xyz=f.coord()
    vec=f.vec('MULTIPLY',xyz,(1,1,3.4))
    rock=f.noise(vec,.738,4,.68,1.12)
    low=f.noise(xyz,.163,3,.71)
    grain=f.noise(vec,15.,3,.52)
    cr=f.mix(rock,low,.46)
    scan=tex(f,'rock_face','diff',tint(f,xyz,.417),True)
    greyrock=grey(f,scan)
    stone=f.mix(greyrock,scan,.44)
    mult=f.ramp(cr,[(.264,(.069,.085,.124)),(.38,(.143,.182,.216)),(.53,(.246,.297,.354)),(.72,(.44,.441,.398))])
    f.set('Base Color',f.vec('MULTIPLY',stone,mult))
    f.set('Roughness',f.ramp(grain,[(.32,.579),(.687,.889)]))
    f.set('Specular IOR Level',.158)
    detail=tex(f,'rock_face','disp',tint(f,xyz,.417),True)
    f.relief(f.mix(detail,rock,.35),.75,.083)
    g=f.node('NewGeometry')
    sep=f.node('SeparateXYZ')
    f.link(g.outputs['Position'],sep,0)
    deep=mul(f,-.025,sep.outputs[2])
    haze=f.ramp(deep,[(0.,(0.,0.,0.)),(.07,(.0027,.0031,.0041)),(.31,(.009,.013,.019)),(.664,(.021,.029,.041)),(.94,(.036,.046,.063))])
    f.set('Emission Color',haze).set('Emission Strength',.83)
    Finish('Gravel',(.112,.084,.057),.754).breakup(41,.11,.57,None,127,.00045)
    Finish('Flint',(.038,.035,.034),.663).breakup(22,.19,.64,None,95,.00055)
    Finish('Lime',(.208,.168,.125),.846).breakup(38,.08,.51,None,124,.00047)

def side(d,s):
    return 3618+272*ease(d,-1650,6100)+143*sin(d*.00183+s)+81*cos(d*.00391+1.31*s)+62*sin(.0091*d)

def opening(d):
    return ease(d,-45200,-38650)*(1-ease(d,-17200,-11500))

def pavement():
    p=Part('La curva • basalt and macadam','Pass')
    coords=[]
    rows=[]
    distances=lin(-96700,-7910,322)[:-1]+lin(-7910,25724,314)[:-1]+lin(25724,38800,68)
    across=[-9600,-7410,-6911,-6210,-5905,-5610,-5220,-5010,-4770,-4661,-4560,-4521,-4456,-4395,-4330,-4220,-4176,-4055]+lin(-3980,5300,61)+[5720,6510,7880]
    rng=random.Random(241)
    for j,d in enumerate(distances):
        row=[]
        for g in across:
            s=1 if g>=0 else -1
            boundary=side(d,s)
            t=g+(boundary-3750)*s*ease(abs(g),2300,3680)
            edge=(abs(t)-boundary)
            gravel=ease(edge,-294,692)
            slope=ease(-t,4030,5550)
            lip=sin(.0049*d)+.3*cos(.0191*d)
            z=gravel*(9+21*sin(d*.009+g*.017)+16*rng.uniform(-1,1))
            z-=14*ease(edge,-307,91)
            if s<0:
                lip*=.8
                far=-g+lip*83
                z-=121*ease(far,3850,4160)+1720*ease(far,4180,4620)+7240*ease(far,4410,5390)+70233*ease(far,5010,9350)
                z+=slope*(194*rng.uniform(-1,1)+197*sin(.0034*d))
                t+=slope*(92*rng.uniform(-1,1)+281*sin(.0034*d)+127*cos(.0091*d))
                overhang=ease(-z,200,9811)
                t+=920*overhang+max(-g-5180,0)*1.29
                t+=overhang*(317*sin(d*.0019)+201*sin(d*.0051-z*.00071))
            if s>0:
                z+=102*ease(edge,210,600)-opening(d)*543*ease(edge,552,2561)
            q=road(d,t)
            row.append(q+Z*z)
            coords.append((d*.001,t*.001,abs(t)/boundary))
        rows.append(row)
    p.grid(rows,'Tarmac',flip=True)
    obj=p.finish(O,sharp=38).obj
    mesh=obj.data
    a=mesh.attributes.new('road','FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',np.asarray(coords,dtype=np.float32).ravel())
    # Assign exposed rock material to the near-vertical outer drop.
    mesh.materials.append(materials['Escarpment'])
    mi=np.zeros((len(rows)-1,len(across)-1),np.int32)
    mi[:,:14]=1
    mesh.polygons.foreach_set('material_index',mi.ravel())
    return obj,across

def cut():
    # Stacked strata with unequal overhangs, strata tilt and erosion flutes.
    rng=random.Random(556)
    p=Part('Uphill cut • eroded strata','Pass')
    zbase=[-350,-43,68,133,191,258,321,373,412,450,499,579,671,851,912,942,1010,1100,1200,1332,1482,1570,1611,1690,1739,1776,1830,1910,2080,2240,2320,2535,2660,2820,2950,3150,3355,3492,3741,3810,3872,4000,4210,4491,4711,4873,5383,5873,6325,7111,7482,7951,8651,9645,11120]
    rows=[]
    for d in lin(-89111,39900,1109):
        row=[]
        xx=d*.001
        height0=1+.18*sin(.23*xx)-.1*cos(.49*xx)
        ledge=4810+852*cos(xx*.34)+286*sin(xx*1.41+.38)+113*cos(xx*4.32)
        for z in zbase:
            zz=z*.001
            slope=13*sin(1.37*zz+.8*xx)+83*sin(zz*.9+.77*xx)+17*rng.uniform(-1,1)
            h=z*height0+slope-opening(d)*15200
            t=ledge+min(960,abs(z)*.27)+118*cos(.88*xx+1.12*zz)+137*sin(2.37*zz+.7*xx)
            t+=160*sin(.8*zz+4.3*xx)+53*cos(6.2*zz+3.74*xx)+58*rng.uniform(-1,1)
            t+=197*sin(zz*1.72+2.8*abs(sin(xx)))+100*abs(sin(zz*11.32))
            t+=378*sin(.55*xx-.2*zz)+.053*z
            t=max(side(d,1)+264,t)
            row.append(road(d+rng.uniform(-17,17),t)+Z*h)
        rows.append(row)
    p.grid(rows,'Escarpment',flip=True)
    # Beyond the near cliff the hairpin wraps around a stony summit.
    rows=[]
    for x in lin(-12600.,6800.,52):
        row=[]
        for y in lin(5900.,19100.,35):
            d=m.hypot(max(x+1200,0.),y-12500.)
            h=7700+1160*cos(x*.000741)+604*sin(y*.00163)+451*rng.uniform(-1,1)
            h-=17500*ease(d,5460.,7140.)
            row.append(v3(x,y,h))
        rows.append(row)
    p.grid(rows,'Escarpment')
    p.finish(O,sharp=51)

def fragments():
    rng=random.Random(132)
    p=Part('Road grit • chips','Pass')
    def gravel(c,r,mat):
        if r>20:
            aspect=rng.uniform(.49,1.21)
            tall=rng.uniform(.38,1.01)
            theta=rng.uniform(-1.,1.)
            poly=[(cs*rng.uniform(.85,1.25),sn*rng.uniform(.76,1.23))for cs,sn in trig(9)]
            slope=R(theta)@R(rng.uniform(-.49,.39),Y)
            rows=[]
            for z,k in ((-.53,.84),(.16,.988),(.47,.76),(.71,.55),(.79,.354)):
                rows.append([c+slope@v3(r*k*cs,r*aspect*k*sn,r*tall*(z+rng.uniform(-.088,.079)))for cs,sn in poly])
            p.grid(rows,mat,True,caps=True)
            return
        x,y,z=r*rng.uniform(.82,1.45),r*rng.uniform(.61,1.23),r*rng.uniform(.38,.92)
        pts=[c+v3(x*rng.uniform(.78,1.16)*cs,y*rng.uniform(.78,1.16)*sn,z*rng.uniform(-.56,.34))for cs,sn in trig(5)]
        pts.extend((c-Z*z,c+Z*z+X*x*rng.uniform(-.47,.39)))
        p.geometry(pts,[(5,(i+1)%5,i)for i in range(5)]+[(6,i,(i+1)%5)for i in range(5)],mat,False)
    for _ in range(6750):
        d=rng.uniform(-56900,16340)
        t=(1 if rng.random()<.5 else -1)*(1940+rng.random()**.41*2040)
        r=2.+rng.random()**3.5*(7.5+27*ease(abs(t),2900,4000))
        gravel(road(d,t),r,rng.choice(('Flint','Flint','Gravel','Lime')))
    for _ in range(6900):
        d=rng.uniform(-53400,13900)
        r=1.+rng.random()**2.8*4.3
        gravel(road(d,rng.uniform(-2480,2480)),r,rng.choice(('Flint','Flint','Gravel')))
    for _ in range(1320):
        d=rng.uniform(-61300,14100)
        t=side(d,1)+rng.uniform(-46,1000)
        r=28+rng.random()**2.5*203
        gravel(road(d,t),r,rng.choice(('Escarpment','Escarpment','Flint','Gravel')))
    for _ in range(869):
        d=rng.uniform(-5900,19100)
        t=-side(d,-1)-rng.uniform(-363.,251.)
        # Worn-down stone along the broken outer shoulder.
        r=5+rng.random()**2.4*61
        gravel(road(d,t)-Z*min(19.,r*.24),r,rng.choice(('Escarpment','Flint','Gravel','Lime')))
    p.finish(O,sharp=39)

class Pass:
    def __init__(self):
        self.d=roadfinish()
        rockfinish()
        roadbed,across=pavement()
        cut()
        fragments()
        import valley,verge,escarpment
        terraces=valley.build()
        verge.grasses()
        bg,rotation=sky()
        bg.inputs['Strength'].default_value=.218
        rotation.inputs['Angle'].default_value=rad(143.)
        nt=scene.world.node_tree
        src=bg.inputs['Color'].links[0].from_socket
        light=nt.nodes.new('ShaderNodeLightPath')
        mist=nt.nodes.new('ShaderNodeMixRGB')
        mist.blend_type='ADD'
        nt.links.new(light.outputs['Is Camera Ray'],mist.inputs[0])
        nt.links.new(src,mist.inputs[1])
        mist.inputs[2].default_value=(.145,.174,.206,1.)
        nt.links.new(mist.outputs[0],bg.inputs['Color'])
        scene.view_settings.exposure=.06
        self.banks=[]
        for a,w in (
            (('Skylight',(-.82,-1.84,5.06),(0,0,.52),221,(.652,.802,1.),5.74,2.27),.31),
            (('First light',(-2.21,2.93,3.25),(0,0,.68),514,(1,.732,.506),5.48,.46),.06),
            (('Valley',(3.89,-1.79,1.73),(0,0,.68),135,(.968,.88,.759),3.04,.7),.48),
            (('Sunlit gap',(-1.18,-3.67,3.16),(.16,0,.71),198,(1,.821,.581),5.77,.251),.37),
            (('Open air',(.48,-2.38,3.85),(.0,0,.69),357,(.634,.799,1.),3.11,1.07),.99),
            (('Sun on nickel',(-2.09,1.82,1.94),(.16,0,.89),165,(1,.738,.493),1.67,.215),1.0)):
            light=lamp(*a)
            self.banks.append((light,light.location.copy(),w,a[3]))
        self.rim=escarpment.install(roadbed,across,terraces,valley.GRID)
    def set(self,path):
        self.rim(path.f)
        self.d.default_value=path.d*.001
        for obj,loc,w,power in self.banks:
            obj.location=loc+path.car.lerp(path.tangent,w)*.001
            if w==1.:
                obj.data.energy=power*(1.+2.1*ease(path.f,390,549))
            if w==.37:
                obj.data.energy=power*ease(path.d,-41900,-26910)*(1-ease(path.d,-15700,-9510))
            if w==.99:
                obj.data.energy=power*ease(path.f,422,535)
