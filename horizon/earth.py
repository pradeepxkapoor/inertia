"""The two cliff roads, sky light, worn stone and the distant coast."""
from core import *
ASSETS=ROOT/'shared/assets'
GEO=collection('04   /   The two coasts')
def col(c):return (*c,1.) if len(c)==3 else c
def shader(material,name):
    n=material.node_tree.nodes.new('ShaderNode'+name)
    return n
def connect(m,n,i,s):
    if isinstance(s,bpy.types.NodeSocket):m.node_tree.links.new(s,n.inputs[i])
    else:n.inputs[i].default_value=s
    return n
def plug(m,n,*a):
    for j,s in enumerate(a):connect(m,n,j,s)
    return n.outputs[0]
def op(m,method,*a):
    n=shader(m,'Math');n.operation=method
    return plug(m,n,*a)
def blend(m,t,a,b,kind='MIX'):
    n=shader(m,'MixRGB');n.blend_type=kind
    return plug(m,n,t,a,b)
def rgb(m,op,*a):
    n=shader(m,'VectorMath');n.operation=op
    return plug(m,n,*a)
def obj(m):return shader(m,'TexCoord').outputs['Object']
def geo(m):return shader(m,'NewGeometry').outputs['Position']
def xyz(m,v):return shader(m,'SeparateXYZ') if v is None else connect(m,shader(m,'SeparateXYZ'),0,v).outputs
def noise(m,v,scale,detail=3,rough=.588):
    n=shader(m,'TexNoise')
    for k,x in [('Vector',v),('Scale',scale),('Roughness',rough),('Detail',float(detail))]:connect(m,n,k,x)
    return n.outputs['Fac']
def remap(m,v,lower=0.,upper=1.,a=0.,b=1.):return plug(m,shader(m,'MapRange'),v,lower,upper,a,b)
def tex(m,filename,coords,raw=True,box=False):
    n=shader(m,'TexImage')
    n.image=bpy.data.images.load(str(filename),check_existing=True)
    if raw:n.image.colorspace_settings.name='Non-Color'
    if box:n.projection='BOX';n.projection_blend=.21
    return plug(m,n,coords)
def mat(name,color,rough=.38,metal=0.,coat=0.):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF')
    for k,x in [('Base Color',col(color)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Coat Roughness',.086)]:connect(m,n,k,x)
    m.diffuse_color=col(color)
    return m,n
def haze(m,n,fog=(.481,.347,.35),amount=.0028):
    d=shader(m,'CameraData').outputs['View Distance']
    v=op(m,'SUBTRACT',1.,op(m,'EXPONENT',op(m,'MULTIPLY',d,-amount)))
    light=plug(m,shader(m,'Emission'),col(fog),1.0)
    mix=plug(m,shader(m,'MixShader'),v,n.outputs[0],light)
    connect(m,m.node_tree.nodes.get('Material Output'),0,mix)
    m.cycles.emission_sampling='NONE'
def sky():
    w=sc.world=bpy.data.worlds.new('Evening   /   Two seas')
    w.use_nodes=True
    b=w.node_tree.nodes.get('Background')
    ray=shader(w,'TexCoord').outputs['Generated']
    x,y,z=xyz(w,ray)
    def spin(v,a):
        n=shader(w,'VectorRotate');n.rotation_type='Z_AXIS'
        connect(w,n,'Vector',v);connect(w,n,'Angle',a)
        return n.outputs[0]
    def env(file,u,height,angle,lean=0.):
        e=shader(w,'TexEnvironment')
        e.image=bpy.data.images.load(str(HERE/'assets'/file),check_existing=True)
        if lean:
            # Use the shoulder of the clouds, including the sunset between
            # headlands. The lower panorama is occluded by the limestone.
            altitude=op(w,'SQRT',op(w,'MULTIPLY_ADD',op(w,'POWER',op(w,'ABSOLUTE',op(w,'ADD',z,.071)),2.),u*u,height*height))
            xx=op(w,'MULTIPLY',x,1.538)
        else:
            altitude=op(w,'SQRT',op(w,'MULTIPLY_ADD',op(w,'MULTIPLY',z,z),u**2,height**2))
            xx=x
        flat=plug(w,shader(w,'CombineXYZ'),xx,y,altitude)
        return plug(w,e,spin(flat,op(w,'MULTIPLY_ADD',z,lean,radians(angle))))
    # Daylight is supplied by two real, latitude-remapped panoramas.
    # The narrow orange sector is pulled into the long focus of the
    # canyon. Outside it the cloud exposure becomes cool and grey.
    fire=env('the_sky_is_on_fire_4k.hdr',2.731,.093,-137.,.035)
    sky=env('industrial_sunset_puresky_2k.hdr',2.35,.105,-158.,0.)
    sector=op(w,'MULTIPLY',remap(w,y,.754,.964),remap(w,op(w,'ABSOLUTE',z),.16,.43,1.,0.))
    grey=blend(w,1.,sky,(.495,.817,1.332,1.),'MULTIPLY')
    embers=blend(w,1.,fire,(1.078,.978,1.341,1.),'MULTIPLY')
    color=blend(w,op(w,'MULTIPLY',sector,.88),grey,embers)
    # Volume-coloured light on the inner horizon. Smooth shoulders on
    # the disc keep the hot reflection from aliasing at the edge.
    r=rgb(w,'SUBTRACT',ray,(.107,.9937,-.018))
    leng=shader(w,'VectorMath');leng.operation='LENGTH'
    connect(w,leng,0,r)
    radius=leng.outputs['Value']
    glow=op(w,'EXPONENT',op(w,'MULTIPLY',radius,-12.85))
    disc=remap(w,radius,.0043,.0132,1.,0.)
    light=blend(w,glow,color,(7.51,3.15,1.18,1.),'ADD')
    light=blend(w,disc,light,(15.,10.,3.,1.),'ADD')
    # The setting sun at the far end of the run reflects in the opposing
    # sea. This low bank of warm light is slowly uncovered by the bend.
    end=shader(w,'VectorMath');end.operation='LENGTH'
    connect(w,end,0,rgb(w,'SUBTRACT',ray,(.994,.088,.036)))
    radius2=end.outputs['Value']
    light=blend(w,op(w,'EXPONENT',op(w,'MULTIPLY',radius2,-5.04)),light,(5.72,2.47,1.49,1.),'ADD')
    light=blend(w,op(w,'EXPONENT',op(w,'MULTIPLY',radius2,-24.2)),light,(10.49,7.69,4.38,1.),'ADD')
    light=blend(w,op(w,'EXPONENT',op(w,'MULTIPLY',radius,-62.86)),light,(24.,16.,6.,1.),'ADD')
    saturation=shader(w,'HueSaturation')
    connect(w,saturation,'Saturation',1.24)
    connect(w,saturation,'Color',light)
    connect(w,b,'Color',saturation.outputs[0])
    connect(w,b,'Strength',.607)
    w.cycles.sampling_method='AUTOMATIC'
    return w
def lamp(name,loc,aim,w,h,p,c,shape='AREA'):
    data=bpy.data.lights.new(name,shape)
    data.color=c;data.energy=p
    if shape=='AREA':
        data.shape='RECTANGLE';data.size=w;data.size_y=h
    elif shape=='SUN':data.angle=w
    o=add(name,data)
    o.location=loc
    o.rotation_euler=(V(aim)-V(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False
    return o
def lights():
    sky()
    sun=lamp('Dusk',(-.58,1,.285),(0,0,0),.055,0,6.68,(1.,.672,.339),'SUN')
    opposing=lamp('Second dusk',(.8,.77,-.31),(0,0,0),.045,0,5.39,(1.,.572,.373),'SUN')
    # A large silk just outside the field of view returns blue into the body.
    for tag,offset,w,h,p,c in [
        ('Indian summer',(-2.4,-4.05,4.89),9.,2.89,480,(.704,.818,1.)),
        ('Pale sun',(2.7,3.18,3.52),8.,1.34,686,(1.,.775,.576)),
        ('Horizon',(.7,-6.1,1.45),12.,.72,301,(.848,.912,1.))]:
        for red in (False,True):
            at=V((0,0,.52))
            lamp1=lamp(tag,offset,at,w,h,p,c)
            lamp1.visible_transmission=False
            positions=[base(f,red)+V((-offset[0],offset[1],-offset[2]) if red else offset) for f in T]
            if red:lamp1.rotation_euler=(Q(Y,pi)@lamp1.rotation_euler.to_quaternion()).to_euler()
            animate(lamp1,'location',T,positions)
            animate(lamp1.data,'energy',T,[p*(.76 if f>=900 else 1.) if f>=900 or downward(f)==red else 0. for f in T])
    ice=lamp('Skylight skim',(-.58,-.311,.19),(0,0,0),.108,0,1.021,(.681,.829,1.),'SUN')
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.815
def surfacing():
    m,n=mat('Wet basalt and ochre',(.053,.046,.042),.68)
    co=obj(m)
    x,y,z=xyz(m,co)
    v=rgb(m,'MULTIPLY',co,(.208,.208,.208))
    r=tex(m,ASSETS/'asphalt_track_rough_2k.jpg',v)
    diffuse=tex(m,ASSETS/'asphalt_track_diff_2k.jpg',v,False)
    nor=tex(m,ASSETS/'asphalt_track_nor_gl_2k.jpg',v)
    p=rgb(m,'MULTIPLY',co,(.41,.86,.19))
    dry=noise(m,p,.68,5)
    dry=remap(m,dry,.34,.66,.01,1)
    patches=noise(m,co,.19,4)
    film=remap(m,op(m,'ADD',dry,patches),.45,1.35,1.,.04)
    sh=op(m,'MULTIPLY',r,op(m,'MULTIPLY_ADD',film,-.717,.98))
    natural=blend(m,.84,diffuse,(.214,.315,.486,1.),'MULTIPLY')
    dryground=blend(m,.34,natural,blend(m,.65,natural,(.479,.356,.141,1.),'MULTIPLY'))
    fore=op(m,'ABSOLUTE',y)
    band=op(m,'ABSOLUTE',op(m,'SUBTRACT',fore,2.54))
    enamel=remap(m,band,.048,.056,1.,0.)
    gouge=remap(m,noise(m,co,28.6,5),.4,.61,.02,.745)
    paint=blend(m,op(m,'MULTIPLY',enamel,gouge),dryground,(.80,.719,.558,1.))
    tyre=remap(m,op(m,'ABSOLUTE',op(m,'SUBTRACT',fore,.691)),.073,.156,1.,0.)
    wear=blend(m,op(m,'MULTIPLY',tyre,.38),paint,(.009,.008,.007,1.))
    connect(m,n,'Base Color',wear)
    connect(m,n,'Roughness',sh)
    connect(m,n,'Coat Weight',op(m,'MULTIPLY',film,.72))
    connect(m,n,'Coat Roughness',remap(m,r,.15,.88,.031,.163))
    mapped=shader(m,'NormalMap')
    connect(m,mapped,'Color',nor)
    connect(m,mapped,'Strength',.76)
    connect(m,n,'Normal',mapped.outputs[0])
    # Pools of water suppress most but not all of the asphalt relief.
    rr=shader(m,'NormalMap')
    connect(m,rr,'Color',nor)
    connect(m,rr,'Strength',remap(m,film,.05,.95,.265,.043))
    connect(m,n,'Coat Normal',rr.outputs[0])
    return m
def bluff():
    m,n=mat('Limestone   /   in shadow',(.24,.23,.20),.72)
    scale=rgb(m,'MULTIPLY',obj(m),(.22,.28,.29))
    stone=tex(m,HERE/'assets/cliff_side_diff_2k.jpg',scale,False,True)
    height=tex(m,HERE/'assets/cliff_side_disp_2k.jpg',scale,True,True)
    strata=noise(m,rgb(m,'MULTIPLY',obj(m),(.71,.62,5.08)),.224,5)
    clr=blend(m,strata,(.254,.207,.234,1.),(.897,.745,.571,1.))
    connect(m,n,'Base Color',blend(m,.93,stone,clr,'MULTIPLY'))
    rim=shader(m,'Bump')
    for k,v in [('Height',height),('Distance',.115),('Strength',.48)]:connect(m,rim,k,v)
    connect(m,n,'Normal',rim.outputs[0])
    haze(m,n,(.741,.474,.382),.006)
    return m
def put(name,m,root,red):
    o=add(name,m,GEO,root)
    visible(o,lambda f:f>=900 or (live(f) and downward(f)==red))
    return o
def road(red,pavement,rock):
    pivot=add('Causeway   /   '+('sea' if red else 'land'),col=GEO)
    if red:pivot.location=(0,0,DECK);pivot.rotation_euler[1]=pi
    # Independent scarps, individually mapped. They split just outside
    # the racing line and splay out to open the space between both worlds.
    rng=np.random.default_rng(4718 if red else 4724)
    u=np.linspace(-196.,160.,2401)
    phase=1 if red else 3
    dy=.036*np.sin(u*.401+phase)+.053*np.sin(u*.292)+rng.normal(0,.015,len(u))
    sides=np.array([[-2.74,2.74]])+dy[:,None]
    x=np.repeat(u,2);y=sides.ravel()
    mat=geometry('Tar',np.stack([x,y,0*x],1),faces(len(u),2),[pavement],tex=np.stack([x,y],1))
    put('The running surface',mat,pivot,red)
    for sign in (1,-1):
        inner=sides[:,int(sign>0)]
        f=.93+.158*np.sin(u*.49)+.067*np.sin(u*.68+phase)+.184*np.sin(u*.96+1.)+.062*np.sin(u*2.43)
        ledge=f+.062*rng.normal(size=len(u))
        z=np.array([-.0003,-.007,.0015,-.011,-.048,-.078,-.154,-.225,-.34,-.515,-.73,-1.,-1.344,-1.61,-2.06,-2.42,-3.25,-5.7,-10.1,-27.,-128.])
        step=np.array([0,.045,.136,.255,.468,.564,.592,.625,.657,.639,.574,.506,.53,.659,.686,.55,.57,.71,1.62,2.1,4.])
        stretch=np.clip(-z*.75,0,1.)
        ry=inner[:,None]+sign*ledge[:,None]*step[None,:]+rng.normal(size=(len(u),len(z)))*(.025+stretch*.142)
        rz=z[None,:]+rng.normal(size=ry.shape)*(stretch*.096+.012)
        rz[:,0]=-.00035
        ry[:,0]=inner-sign*.027
        rx=u[:,None]+rng.normal(size=ry.shape)*(.008+stretch*.099)
        grid=np.stack([rx,ry,rz],-1)
        order=faces(*ry.shape)
        if sign<0:order=order[:,::-1]
        mat=geometry('Karst',grid,order,[rock])
        put('Limestone edge',mat,pivot,red)
    return pivot
def curve_ends(pivot):
    """The two roads separate into individual turns on both approaches.
    Work in road coordinates so the mouldings and the verges follow too.
    """
    for o in pivot.children:
        if o.type!='MESH':continue
        m=o.data
        pts=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',pts.ravel())
        x,y,z=pts.T
        d=np.maximum(0.,np.abs(x)-55.)
        sign=np.sign(x);radius=28.5;limit=1.09
        angle=np.minimum(limit,d/radius);post=np.maximum(0.,d-limit*radius)
        x+=sign*(radius*np.sin(angle)+post*np.cos(angle)-d)+y*np.sin(angle)
        y[:]=y*np.cos(angle)-sign*((1.-np.cos(angle))*radius+post*np.sin(angle))
        z[:]-=.146*(d-radius*np.sin(angle)-post*np.cos(angle))
        m.vertices.foreach_set('co',pts.ravel())
        m.update()
def stage():
    lights()
    t=surfacing();s=bluff()
    for red in (False,True):
        pivot=road(red,t,s)
        from borders import borders
        borders(pivot,red)
        curve_ends(pivot)
    from littoral import shore
    shore()
