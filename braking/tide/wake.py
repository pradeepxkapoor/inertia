"""Water at the contact patch.

The apparent frame rate changes in the middle of the take. Emit water as a
function of distance, including quarter turns of the car. At each evaluation
a particle has the position of its own original contact point, its own launch
velocity and a gravitational fall in real elapsed time.
"""
from workshop import *
import chase, surf, finish as M
from surf import add,mul,mix,attr

BANK='23 • Wake'
ROAD_SPEED=23.1

def footprints(j,d):
    """Contact point and unit vectors at a set of distances down the route."""
    axis=chase.MOTION[:,2]
    x,y,course,slip,h,s=[np.interp(d,axis,chase.MOTION[:,k]) for k in (0,1,4,5,6,11+j)]
    sign=1 if j&1 else -1
    fore,lateral=(1.185,sign*.665) if j<2 else (-1.185,sign*.69)
    x=x+fore*np.cos(h)-lateral*np.sin(h)
    y=y+fore*np.sin(h)+lateral*np.cos(h)
    return x,y,course,slip,h,s

def droplets(j,rng):
    fwd=j<2
    side=1 if j&1 else -1
    a=.094 if fwd else .091
    count=round((chase.MOTION[-1,2]+1.91)/a)
    root=np.arange(count)*a-1.83
    x,y,course,slip,h,s=footprints(j,root)
    # The water leaves in small correlated packets. Patches of deeper
    # water throw several jets simultaneously at different elevations.
    spring=surf.values(x*1.84,y*2.8,j+17)*.54+surf.values(x*6.1,y*.87,j+4)*.36
    angles=rng.uniform(-1.,1.,count)
    strength=rng.uniform(.68,1.22,count)
    n=count*(76 if fwd else 96)
    parent=rng.integers(0,count,n)
    station=root[parent]+rng.uniform(-.047,.047,n)
    mass=strength[parent]*(1.+spring[parent]*.328)
    impulse=angles[parent]
    x,y,course,slip,h,s=footprints(j,station)
    theta=h+s
    # Most water leaves the outer shoulder of the tread. A small spray
    # travels under the chassis in the opposite direction.
    bank=side*np.where(rng.random(n)<.82,1.,-1.)
    skid=np.clip(-bank*slip*2.79,-.72,1.)
    margin=.068 if fwd else .076
    forward=rng.normal(.043,.078,n)
    width=bank*rng.normal(margin,.018,n)
    along=np.stack([np.cos(theta),np.sin(theta)],axis=-1)
    across=np.stack([-np.sin(theta),np.cos(theta)],axis=-1)
    xy=np.column_stack((x,y))+forward[:,None]*along+width[:,None]*across
    p=np.c_[xy,rng.uniform(-.004,.013,n)]
    peeled=rng.random(n)>.631
    gust=.73+.36*impulse+rng.normal(0,.161,n)
    vx=rng.normal(-.237,1.16,n)+np.where(peeled,rng.uniform(9.6,19.95,n),0.)
    vy=bank*mass*(4.38 if fwd else 4.72)*(1.+(.133 if fwd else .484)*skid)*gust
    vz=(1.31 if fwd else 1.83)*mass*(1.+(.14 if fwd else .431)*skid)
    vz*=np.clip(1.-.282*impulse+rng.normal(0,.247,n),.234,1.8)
    vz=np.clip(vz+peeled*.34,.53,5.36)
    vxy=vx[:,None]*along+vy[:,None]*across
    speed=np.column_stack((vxy,vz))
    radius=np.clip(.00071+rng.exponential(.00158,n)*(.43+.68*mass),.00066,.0086)
    radius/=np.sqrt(np.maximum(.75,vz*.66))
    dims=radius[:,None]*np.column_stack((rng.uniform(.86,1.43,n),rng.uniform(.84,1.2,n),rng.uniform(.94,2.1,n)))
    return p,station,speed,dims

def slide(rng):
    # The outside rear shoulder carries a thin, higher sheet as lateral
    # slip peaks. Groups of drops inherit correlated ejection directions.
    D=np.arange(66.,114.,.073)
    n=len(D)*31
    pulse=rng.normal(.0,.94,len(D))
    lens=rng.uniform(.78,1.23,len(D))
    packet=rng.integers(0,len(D),n)
    station=D[packet]+.036*rng.uniform(-1.,1.,n)
    x,y,course,slip,h,s=footprints(2,station)
    skid=np.clip(slip*2.71,.0,1.)
    e=skid*skid*(3.-2.*skid)
    q=pulse[packet]
    weight=lens[packet]
    # Sheet originates low on the trailing shoulder, then gravity separates
    # the larger drops and the individual paths become legible.
    angle=course+.093*q
    dx=rng.normal(-.073,.031,n)
    dy=rng.normal(-.092,.016,n)
    p=np.column_stack((x+dx*np.cos(h)-dy*np.sin(h),y+dx*np.sin(h)+dy*np.cos(h),rng.uniform(.001,.015,n)))
    forward=np.clip(16.47+1.8*q+rng.normal(0.,.83,n),10.81,20.24)
    lateral=-weight*(2.89+2.66*e+rng.normal(0.,.96,n))
    vertical=weight*(1.441+1.579*e+rng.normal(0.,.573,n))
    vxy=np.column_stack((np.cos(angle)*forward-np.sin(angle)*lateral,np.sin(angle)*forward+np.cos(angle)*lateral))
    speed=np.c_[vxy,vertical]
    size=np.clip(.000587+rng.exponential(.001325,n),.0005,.00528)*e
    dims=size[:,None]*np.column_stack((rng.uniform(1.17,1.59,n),rng.uniform(.86,1.2,n),rng.uniform(1.,1.81,n)))
    return p,station,speed,dims

def drop_material():
    m=M.mat('Clear salt spray',(.343,.61,.64),.124,.079,.61,.06,1.333,emission=.21)
    b=M.surface(m)
    b.inputs['Transmission Weight'].default_value=.34
    b.inputs['Coat IOR'].default_value=1.333
    layer=M.node(m,'LayerWeight')
    tint=M.colors(m,(layer,'Facing'),[(.00,(.41,.557,.593)),(.63,(.688,.878,.842)),(1.,(1.,.968,.83))])
    M.wire(m,tint,b,'Base Color')
    M.wire(m,tint,b,'Emission Color')
    M.wire(m,M.scalar(m,(layer,'Facing'),.263,1.88),b,'Emission Strength')
    return m

def particle_graph(c):
    """Generate only currently flying mesh particles, from a single distance input."""
    rng=np.random.default_rng(12233)
    pieces=[droplets(j,rng) for j in range(4)]
    pieces.append(slide(rng))
    p,station,speed,dims=map(np.concatenate,zip(*pieces))
    data=bpy.data.meshes.new('Tread water • source contacts')
    data.vertices.add(len(p))
    data.vertices.foreach_set('co',np.ascontiguousarray(p,'f').ravel())
    data.update()
    ob=obj('In flight • displacement under gravity',data,scl(BANK))
    surf.assign(ob,'Station',station)
    surf.assign(ob,'Velocity',speed)
    surf.assign(ob,'Radii',dims)
    # Select the exposure's live particles using the midpoint of the
    # shutter. Their actual flight below remains fully continuous.
    ob.cycles.use_deform_motion=True
    ng=bpy.data.node_groups.new('Gravity • contact to surface','GeometryNodeTree')
    ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    # The distance is keyed on a value node in this portable node tree.
    ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def put(a,b,i):
        if isinstance(a,bpy.types.NodeSocket):ng.links.new(a,b.inputs[i])
        else:b.inputs[i].default_value=a
    def node(kind,pos,title=''):
        n=ng.nodes.new(kind);n.location=pos;n.label=title
        return n
    def lookup(name,pos,type='FLOAT'):
        n=node('GeometryNodeInputNamedAttribute',pos,name)
        n.data_type=type
        n.inputs['Name'].default_value=name
        return n.outputs['Attribute']
    def math(op,a,b,pos):
        n=node('ShaderNodeMath',pos)
        n.operation=op
        put(a,n,0);put(b,n,1)
        return n.outputs[0]
    def scale(a,b,pos):
        n=node('ShaderNodeVectorMath',pos)
        n.operation='SCALE'
        put(a,n,0);put(b,n,'Scale')
        return n.outputs[0]
    start=node('NodeGroupInput',(-1310,160))
    end=node('NodeGroupOutput',(1220,150))
    c.station=node('ShaderNodeValue',(-1305,12),'Distance in metres').outputs[0]
    c.exposed=node('ShaderNodeValue',(-1690,705),'Midpoint of shutter').outputs[0]
    travel=math('SUBTRACT',c.station,lookup('Station',(-1290,-137)),(-1070,-152))
    t=math('DIVIDE',travel,ROAD_SPEED,(-882,-152))
    # The live packet IDs do not change during the exposure. This avoids
    # interpolation between unrelated droplet meshes on either shutter edge.
    stamp=math('SUBTRACT',c.exposed,lookup('Station',(-1690,512)),(-1475,618))
    mid=math('DIVIDE',stamp,ROAD_SPEED,(-1249,618))
    born=math('GREATER_THAN',mid,0.,(-1012,472))
    active=math('LESS_THAN',mid,1.16,(-1012,287))
    exists=math('MULTIPLY',born,active,(-795,419))
    initial=node('ShaderNodeSeparateXYZ',(-994,1139))
    put(node('GeometryNodeInputPosition',(-1234,1139)).outputs[0],initial,0)
    vz=node('ShaderNodeSeparateXYZ',(-1288,917))
    put(lookup('Velocity',(-1548,931),'FLOAT_VECTOR'),vz,0)
    drop_mid=math('MULTIPLY',mid,-4.905,(-1034,776))
    rate=math('ADD',drop_mid,vz.outputs[2],(-810,853))
    rise=math('MULTIPLY',rate,mid,(-604,783))
    height=math('ADD',rise,initial.outputs[2],(-388,999))
    air=math('GREATER_THAN',height,-.021,(-352,737))
    show=math('MULTIPLY',exists,air,(-227,475))
    drop=math('MULTIPLY',math('MULTIPLY',t,t,(-679,-236)),-4.905,(-493,-207))
    offset=node('ShaderNodeVectorMath',(-67,-141),'Ballistic offset')
    offset.operation='ADD'
    put(scale(lookup('Velocity',(-683,-465),'FLOAT_VECTOR'),t,(-409,-406)),offset,0)
    put(scale((0.,0.,1.),drop,(-266,-205)),offset,1)
    mp=node('GeometryNodeMeshToPoints',(-179,240),'At the contact patch')
    mp.mode='VERTICES'
    put(start.outputs[0],mp,'Mesh');put(show,mp,'Selection')
    mp.inputs['Radius'].default_value=1.
    move=node('GeometryNodeSetPosition',(54,226),'Displace')
    put(mp.outputs[0],move,'Geometry');put(offset.outputs[0],move,'Offset')
    gem=node('GeometryNodeMeshIcoSphere',(24,-398),'Salt spray')
    gem.inputs['Subdivisions'].default_value=1
    shade=node('GeometryNodeSetShadeSmooth',(247,-411))
    put(gem.outputs[0],shade,'Geometry')
    paint=node('GeometryNodeSetMaterial',(457,-382))
    put(shade.outputs[0],paint,'Geometry')
    paint.inputs['Material'].default_value=drop_material()
    instance=node('GeometryNodeInstanceOnPoints',(719,233),'Above the waterline')
    put(move.outputs[0],instance,'Points')
    put(paint.outputs[0],instance,'Instance')
    put(lookup('Radii',(627,-632),'FLOAT_VECTOR'),instance,'Scale')
    real=node('GeometryNodeRealizeInstances',(976,224))
    put(instance.outputs[0],real,'Geometry')
    put(real.outputs[0],end,0)
    mod=ob.modifiers.new('Free flight','NODES')
    mod.node_group=ng
    c.salt=ob

def history(c,m):
    # Four continuous footprint curves embedded in the level water table.
    # The world-space wake behind the car remains behind on the flat.
    xs=np.r_[-660.,np.arange(-5.,172.,.061),679.]
    grid=np.empty((len(xs),4,3),'f')
    grid[:,:,0]=xs[:,None]
    grid[:,:,1]=(-592,-14,26,548)
    grid[:,:,2]=0.
    c.water=surf.net('One centimetre of water',grid,m)
    d=chase.MOTION[:,2]
    for j in range(4):
        x,y,course,slip,h,s=footprints(j,d)
        delta=np.minimum(.0,xs-x[0])+np.maximum(.0,xs-x[-1])
        station=np.interp(xs,x,d)+delta
        lateral=np.interp(xs,x,y)+np.tan(np.interp(xs,x,course))*delta
        carry=1.+np.abs(np.interp(xs,x,slip))*(.18 if j<2 else .51)
        curve=np.column_stack([station,lateral,carry])
        surf.assign(c.water,'Wheel '+str(j+1),np.repeat(curve,4,axis=0))
    c.ripple=M.node(m,'Value').outputs[0]
    c.ripple.node.label='Distance in metres'
    now=(c.ripple.node,0)
    where=(M.node(m,'NewGeometry'),'Position')
    pos=M.node(m,'SeparateXYZ')
    M.inp(m,where,pos,0)
    y=(pos,1)
    turbulence=M.noise(m,7.17,(.547,1.84,1.),3,src=where,distortion=.262)
    drift=M.scalar(m,turbulence,-.078,.084,(.27,.72))
    hull=ridges=wake=0.
    def maximum(a,b):return M.mathnode(m,'MAXIMUM',a,b)
    def distance(a,b):return M.mathnode(m,'ABSOLUTE',M.mathnode(m,'SUBTRACT',a,b))
    # Horizontal distances are in metres. The field is evaluated independently
    # for each track so a slide leaves two distinct intersecting trails.
    for j in range(4):
        parts=M.node(m,'SeparateXYZ')
        M.inp(m,attr(m,'Wheel '+str(j+1),'Vector'),parts,0)
        age=M.mathnode(m,'SUBTRACT',now,(parts,0))
        envelope=mul(m,M.scalar(m,age,.0,1.,(-.061,.261)),M.scalar(m,age,1.,0.,(.34,21.7)))
        width=mul(m,(parts,2),add(m,.109,mul(m,age,.104 if j<2 else .138)))
        radial=distance(y,(parts,1))
        cut=add(m,M.mathnode(m,'SUBTRACT',radial,width),drift)
        crest=mul(m,M.scalar(m,M.mathnode(m,'ABSOLUTE',cut),1.,.0,(.008,.167)),envelope)
        layer=mul(m,M.scalar(m,cut,1.,.0,(-.161,.211)),envelope)
        track=mul(m,M.scalar(m,radial,1.,.0,(.065,.314)),envelope)
        phase=M.mathnode(m,'SINE',mul(m,cut,34.47))
        scale=M.scalar(m,M.mathnode(m,'ABSOLUTE',cut),1.,.0,(.172,.613))
        ridge=mul(m,mul(m,add(m,1.,phase),scale),envelope)
        hull=maximum(hull,maximum(track,crest))
        wake=maximum(wake,layer)
        ridges=maximum(ridges,add(m,mul(m,ridge,.371),crest))
    flecks=M.mathnode(m,'ADD',M.noise(m,57.,detail=2,src=where),mul(m,turbulence,.9))
    plume=M.scalar(m,flecks,0.,.801,(1.071,1.367))
    lather=mul(m,plume,hull)
    rough=maximum(mul(m,hull,.129),mul(m,wake,.051))
    return ridges,rough,lather

def wet_lace():
    m=M.mat('Broken silk • bow and aerated edge',(.157,.393,.411),.147,.127,.674,.075,1.333)
    bs=M.surface(m)
    bs.inputs['Coat IOR'].default_value=1.333
    bs.inputs['Transmission Weight'].default_value=.154
    at=(M.node(m,'NewGeometry'),'Position')
    air=attr(m,'Air')
    holes=attr(m,'Edge')
    l=M.noise(m,3.9,(.647,1.35,1.12),detail=3,src=at,distortion=.536)
    h=M.noise(m,24.7,(.713,1.37,1.),detail=2,src=at,distortion=.21)
    f=M.noise(m,148.,detail=2,src=at)
    veil=add(m,mul(m,l,.577),add(m,mul(m,h,.343),mul(m,f,.21)))
    tint=M.colors(m,veil,[(.274,(.006,.063,.069)),(.54,(.062,.224,.259)),(.76,(.213,.413,.433))])
    white=M.colors(m,f,[(.181,(.204,.438,.519)),(.553,(.684,.746,.696)),(.712,(.87,.93,.864))])
    foam=M.scalar(m,add(m,mul(m,air,.513),veil),0.,1.,(.763,1.181))
    col=mix(m,foam,tint,white)
    M.wire(m,col,bs,'Base Color')
    M.wire(m,col,bs,'Emission Color')
    M.wire(m,M.scalar(m,foam,.08,.659),bs,'Emission Strength')
    M.wire(m,M.scalar(m,foam,.113,.424),bs,'Roughness')
    M.wire(m,M.scalar(m,foam,.98,.296),bs,'Coat Weight')
    M.wire(m,M.scalar(m,foam,.461,.084),bs,'Transmission Weight')
    veins=add(m,add(m,mul(m,f,.172),mul(m,h,.602)),mul(m,l,.352))
    al=M.scalar(m,add(m,holes,veins),.879,.0,(.647,.943))
    M.wire(m,al,bs,'Alpha')
    broad=M.bump(m,l,.0247,.482)
    fine=M.bump(m,h,.00287,.41,broad)
    M.bump(m,f,.00073,.643,fine)
    M.wire(m,fine,bs,'Coat Normal')
    return m

def pressure_surface(j,kind):
    """Cupped sheet, disturbed outer ridge and curling spray above it."""
    front=j<2
    bnk=-1 if not j&1 else 1
    length=(2.11 if front else 3.18) if kind==0 else (3.27 if front else 5.08)
    n=(153 if kind==0 else 128)
    d,u=np.meshgrid(np.linspace(0.,1.,n)**1.49*length,np.linspace(-.05,1.05,29),indexing='ij')
    x=.202-d
    k=surf.soft(d/.133)
    q=d/length
    rise=surf.soft(.99-q)
    v=np.clip(u,0.,1.)
    w=np.maximum(.0,np.sin(np.pi*v))
    noise=surf.values(j*11+d*4.7,u*2.8,41+kind)
    grain=surf.values(j*54+d*13.9,u*6.83,73+kind)
    s=noise+.572*grain
    rho=np.sqrt(d+.004)
    if kind==0:
        # A low wave of displaced water. The outside edge rolls forward,
        # while the toe of the sheet meets the undisturbed water at z=0.
        x+=.024*(1.-v)+.035*s*w
        y=.012+(.19*rho+.126*d)*v+(.047+.17*rho+.062*d)*v*v
        y+=.018*grain*w*k
        form=np.sin(np.pi*v**1.54)
        z=(-.008+.044*w*rise+(.073 if front else .112)*k*rise*form*(1.+.57*s))
        z+=.027*k*w*grain*rise-.016*q
        air=np.clip(.51+.347*form-.197*q+.124*s,.0,1.)
        holes=np.clip(.012+.198*q+.119*form-.085*noise,0.,.79)
    else:
        # Diminishing, torn sheet thrown over the first crest.
        x+=-.193*v*rho+.068*w*noise
        y=.045+.157*rho+.072*d+(.145+.092*d+.178*rho)*v
        y+=.072*k*w*grain
        arc=(.046+.085*rho)*np.exp(-.537*d)
        peak=.164 if front else .247
        z=-.018+rise*(arc+peak*np.sqrt(v)*w**.26)*(1.+.43*s)*k-.041*q
        z-=.119*surf.soft((v-.92)/.09)
        air=np.clip(.773+.194*v+.191*s,0.,1.)
        holes=np.clip(.182+.354*v+.149*q+.079*grain,.04,.871)
    z-=.044*(1.-k)
    z*=.531 if kind==1 else .592
    z*=.69+.31*surf.soft((d-.113)/.162)
    x+=.065*s*k
    y*=bnk
    p=np.stack((x,y,z),axis=-1)
    # Two quadrature modes propagate a short capillary ripple and a
    # slower lobe through the sheet, driven by travelled metres.
    modes=[]
    for wave,amp in ((8.7,.014),(24.19,.009)):
        alpha=d*wave+u*(4.612 if kind else 2.389)+s*.627
        rise1=(.3+.7*k)*rise*w**.47*(1.+kind*.563)
        vector=np.stack((.57*np.cos(alpha*.23),bnk*(.39+.47*v),np.ones_like(d)),axis=-1)
        for kf in (np.sin,np.cos):
            modes.append(p+amp*vector*(rise1*kf(alpha))[...,None])
    return p,air,holes,modes

def build(c):
    particle_graph(c)
    c.pressure=[]
    c.surface_keys=[]
    material=wet_lace()
    for j in range(4):
        datum=obj('Impact • %02d'%(j+1),None,scl(BANK))
        datum.parent=c.car
        datum.empty_display_size=.079
        datum.location=(1.185 if j<2 else -1.185,(1 if j&1 else -1)*(.665 if j<2 else .69),.0)
        c.pressure.append(datum)
        for k in (0,1):
            p,air,holes,modes=pressure_surface(j,k)
            ob=surf.net(('Pressure ridge ' if k==0 else 'Splintered lip ')+str(j+1),p,material,BANK)
            ob.parent=datum
            surf.assign(ob,'Air',air)
            surf.assign(ob,'Edge',holes)
            ob.shape_key_add(name='Still')
            for n,pp in enumerate(modes):
                key=ob.shape_key_add(name='Pulse '+str(n+1))
                key.slider_min=-1.
                key.data.foreach_set('co',np.ascontiguousarray(pp,dtype='f').ravel())
                c.surface_keys.append((key,n,j))

def update(c,t):
    c.station.default_value=c.distance
    c.exposed.default_value=float(chase.position(round(t))[2])
    c.ripple.default_value=c.distance
    for j,datum in enumerate(c.pressure):
        front=j<2
        bank=-1 if not j&1 else 1
        skid=np.clip(-bank*c.slip*2.8,-.6,1.)
        strength=.948+(.123 if front else .356)*skid
        datum.rotation_euler=(0.,0.,-c.slip*.81+c.steer[j]*.23)
        datum.scale=(1.,.871+(.13 if front else .521)*skid,strength*(1.+.087*sin(.957*c.distance+j)))
    for key,n,j in c.surface_keys:
        phi=(6.42 if n<2 else 14.7)*c.distance+1.789*j
        key.value=cos(phi) if n%2==0 else sin(phi)
