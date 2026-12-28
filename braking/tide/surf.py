"""Folded wave, breaking shoulder and reflective intertidal shelf."""
from workshop import *
from pathlib import Path
import finish as M

STAGE='22 • Tidal shelf'
ASSETS=Path(__file__).resolve().parents[2]/'horizon'/'assets'

def mix(m,t,a,b,mode='MIX'):
    n=M.node(m,'MixRGB');n.blend_type=mode
    for i,k in enumerate((t,a,b)):M.inp(m,list(k) if isinstance(k,tuple) and len(k)>2 else k,n,i)
    return n
def power(m,x,k):return M.mathnode(m,'POWER',x,k)
def mul(m,x,y):return M.mathnode(m,'MULTIPLY',x,y)
def add(m,x,y):return M.mathnode(m,'ADD',x,y)
def attr(m,name,output='Fac'):
    n=M.node(m,'Attribute');n.attribute_name=name
    return n,output
def assign(ob,name,data):
    d=np.ascontiguousarray(data,dtype='f')
    vector=d.size==len(ob.data.vertices)*3
    a=ob.data.attributes.new(name,'FLOAT_VECTOR' if vector else 'FLOAT','POINT')
    a.data.foreach_set('vector' if vector else 'value',d.ravel())
def solid(name,pts,faces,material,col=STAGE,smooth=True):
    pts=np.ascontiguousarray(pts,'f').reshape(-1,3)
    faces=np.ascontiguousarray(faces,'i')
    n,m=faces.shape
    mesh=bpy.data.meshes.new(name)
    mesh.vertices.add(len(pts));mesh.vertices.foreach_set('co',pts.ravel())
    mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(n);mesh.polygons.foreach_set('loop_start',np.arange(0,n*m,m,dtype='i'))
    mesh.materials.append(material)
    mesh.update(calc_edges=True)
    if smooth:mesh.shade_smooth()
    return obj(name,mesh,scl(col))
def net(name,pts,material,col=STAGE):
    n,m=pts.shape[:2]
    return solid(name,pts,quadgrid(n,m,False,False,False),material,col)
def spray(name,centres,radii,m,col=STAGE):
    # Faceted octahedral drops, smooth normals, positive local z aligned with gravity.
    shape=A([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)],'f')
    tri=A([(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],'i')
    r=A(radii)
    if r.ndim==1:r=r[:,None]
    pp=A(centres)[:,None,:]+shape[None,:,:]*r[:,None,:]
    ff=tri[None,:,:]+6*np.arange(len(centres),dtype='i')[:,None,None]
    return solid(name,pp,ff.reshape(-1,3),m,col)

def soft(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

def values(x,y,key):
    # Smooth, reproducible lattice noise. This drives geometry, including the
    # irregular upper edge of the lip, before the optical-scale surface shader.
    def h(a,b):
        q=(a*372413+b*781927+key*288749).astype(np.int64)
        q=(q^(q>>13))*1274126177
        return ((q^(q>>16))&0xffffff)/8388608.-1.
    i=np.floor(x).astype(np.int64);j=np.floor(y).astype(np.int64)
    f=soft(x-i);g=soft(y-j)
    return (1.-g)*((1.-f)*h(i,j)+f*h(i+1,j))+g*((1.-f)*h(i,j+1)+f*h(i+1,j+1))

def surfacing():
    m=M.mat('Salt water • an overhead fold',(.014,.158,.168),.14,.08,.85,.065,1.333)
    b=M.surface(m)
    b.inputs['Coat IOR'].default_value=1.333
    b.inputs['Transmission Weight'].default_value=.026
    flow=attr(m,'Flow','Vector')
    height=attr(m,'Translucence')
    white=attr(m,'Crown')
    # Air pockets entrained from below, elongated by the lifting face.
    wash=M.noise(m,.847,(1.,.298,1.),4,src=flow,distortion=.529)
    trails=M.noise(m,3.65,(1.,.143,1.),4,src=flow,distortion=.74)
    ripples=M.noise(m,6.49,(.716,1.47,1.),3,src=flow,distortion=.398)
    film=M.noise(m,23.8,(1.,.71,1.),2,src=flow)
    lace=M.noise(m,2.66,(1.27,.741,1.08),3,src=flow,distortion=.678)
    body=add(m,height,add(m,mul(m,M.scalar(m,wash,-1,1),.21),mul(m,M.scalar(m,trails,-1,1),.116)))
    tint=M.colors(m,body,[(.0,(.0019,.012,.024)),(.197,(.002,.04,.062)),(.428,(.004,.127,.181)),
                          (.704,(.009,.329,.387)),(.868,(.024,.664,.536)),(1,(.387,.91,.692))])
    n=add(m,mul(m,ripples,.53),add(m,mul(m,lace,.227),mul(m,film,.243)))
    swell=add(m,mul(m,white,.88),mul(m,M.scalar(m,lace,-1.,1.),.347))
    whitecap=M.scalar(m,add(m,swell,add(m,n,mul(m,wash,.28))),.0,1.,(.861,1.293))
    streak=M.scalar(m,add(m,mul(m,wash,.612),mul(m,trails,.388)),0,.791,(.614,.754))
    froth=M.mathnode(m,'MAXIMUM',whitecap,streak)
    foam=M.colors(m,n,[(.19,(.154,.352,.41)),(.478,(.564,.74,.757)),(.731,(1.,.98,.823))])
    M.wire(m,mix(m,froth,tint,foam),b,'Base Color')
    M.wire(m,M.scalar(m,froth,.123,.522),b,'Roughness')
    M.wire(m,M.scalar(m,froth,.051,.43),b,'Coat Roughness')
    M.wire(m,M.scalar(m,froth,.752,.147),b,'Coat Weight')
    scattering=mix(m,froth,tint,foam)
    M.wire(m,scattering,b,'Emission Color')
    M.wire(m,add(m,M.scalar(m,height,.052,1.05,(.238,.945)),mul(m,froth,.281)),b,'Emission Strength')
    stream=add(m,mul(m,wash,.48),mul(m,trails,.52))
    base=M.bump(m,stream,.063,.542)
    small=M.bump(m,ripples,.015,.518,base)
    M.bump(m,film,.0034,.37,small)
    M.wire(m,small,b,'Coat Normal')
    return m

def wave_front(x):
    # Swells meet over an obstacle. Break on the west edge, stand upright east of it.
    H=1.09+7.06*np.exp(-((x-68.)/24.66)**2)+1.59*np.exp(-((x-13.)/17.)**2)
    H+=1.477*np.exp(-((x+54.)/19.)**2)+2.98*np.exp(-((x-148.)/13.)**2)
    H+=.268*np.sin(.24*x+1.7)+.157*np.sin(.731*x-.33)+.11*np.sin(1.13*x)
    H+=.587*values(x*.151,x*.049,19)+.211*values(x*.434,-.074*x,39)
    H=np.maximum(.437,H)
    y0=24.9+3.41*np.sin(.072*x+1.61)-1.38*np.sin(.138*x-.15)
    y0+=.398*values(x*.154,x*.03,11)+.253*values(x*.51,x*.067,14)
    fall=.081+1.043*(1.-soft((x-53.)/31.))
    fall+=.295*np.exp(-((x-107.)/8.6)**2)+.974*soft((x-124.)/36.)
    fall+=.082*np.sin(.58*x)+.054*np.sin(1.188*x)+.017*np.sin(3.33*x)
    fall+=.067*values(x*.326,x*.09,36)
    fall=np.clip(fall,.059,1.184)
    return H,y0,fall

def edge(x,s):
    H,Y,F=wave_front(x)
    t=F*s
    # Inner face lifts into an overhang, then free-falls in a thinning curtain.
    y=Y+H*(-.13-.338*np.sin(1.62*t)-.181*t)
    z=H*(.916-.779*t**1.818)
    return y,z

def water_points(x,u):
    # An open chain in the vertical plane, front trough to rear of the crest.
    # 0 floor, 1 trough, 2 underside of the crest, 3 curled edge, 4 rear shoulder.
    x,u=np.broadcast_arrays(x,u)
    H,Y,F=wave_front(x)
    toe=np.clip(u,0,1)
    angle=np.clip(u-1,0,1)*pi
    a=np.clip(u-2.,0,1)
    b=np.clip(4.-u,0,1)
    back=np.clip((u-4.)/1.87,0,1)
    q=np.where(u<=3.,a,b)
    lip=F*q
    roll=soft(q)
    # The crown folds back over itself. Width diminishes towards the falling edge.
    lift=.11*(1.-roll)+.022*roll
    y=Y+H*(-.13+.481*np.sin(angle)+.053*np.sin(2.*angle)-1.338*(1.-toe))
    z=H*(.076*toe*toe+.42*(1.-np.cos(angle)))-.042*(1.-toe)
    ey,ez=edge(x,q)
    y=np.where(u>=2.,ey,y);z=np.where(u>=2.,ez,z)
    z=np.where((u>3.)&(u<=4.),z+H*lift*(1.-soft((q-.96)/.04)),z)
    y=np.where((u>3.)&(u<=4.),y-H*.086*roll*(1.-soft((q-.93)/.07)),y)
    y=np.where(u>=4.,Y+H*(-.13+1.78*back),y)
    z=np.where(u>=4.,H*(1.026-1.09*soft(back)),z)
    # Finite-amplitude billows. Increasing frequency approaching the torn lip.
    apex=np.exp(-((u-3.)/.25)**2)
    active=soft((u-.12)*1.36)
    top=np.exp(-((u-4.)/.34)**2)
    hh=values(x*.82+1.6,u*4.37+3.,3)
    curls=values(x*2.14+44,u*12.6+5.7,11)
    fine=values(x*7.9,u*31.85,47)
    z+=active*(.05+.009*H+.13*apex+.073*top)*(hh+.47*curls+.32*fine)
    y+=active*(.076+.079*apex+.027*top)*(hh+.55*curls+.26*fine)
    # Slight along-crest contraction breaks the exact alignment of contours.
    xp=x+active*(.104*hh+.023*curls)*(.37+top+apex)
    wet=soft(1.-np.abs((u-2.191)/1.006))
    wet=np.where(u>2.,.92-.442*q*F,wet)
    wet=np.where(u>=4.,.724-.553*back,wet)
    wet+=.117*apex+.092*hh+.037*curls+.04*fine
    wet-=.16*np.exp(-((u-2.05)/.3)**2)*F
    air=np.exp(-((u-3.)/.172)**2)
    bubbles=(.597*air+.356*top+.532*np.exp(-((u-.941)/.267)**2)*soft((F-.15)*1.21)
            +.143*soft(q)*F+.104*hh+.094*curls+.048*fine)
    flow=np.stack([xp,u*H*.68+hh*.15,z*.29],axis=-1)
    return np.stack((xp,y,z),axis=-1),wet,bubbles,flow

def foam_material():
    m=M.mat('Torn water • foam',(.644,.816,.815),.436,.0,.28,.171,1.333,emission=.39)
    return m

def churn(x,y,z,bias=0):
    seeds=values(x*1.16+y*.18,y*.86,71+bias)
    shock=values(x*3.73,y*3.2,19+bias)
    fine=values(x*8.4,y*10.,11+bias)
    return seeds+.493*shock+.296*fine

def boil(x,u,distance=0.):
    """The breaker hits the shoal to the west of the hollow."""
    x,u=np.broadcast_arrays(x,u)
    H,Y,F=wave_front(x)
    active=soft((F-.599)*2.53)
    field=soft(1.-np.abs(u)*.989)
    centre=Y-H*(.519+.118*F)
    y=centre-(.26+.21*H)*(1.-active)+u*(1.479+.268*H)-distance
    s=churn(x,y,0.)
    z=(-.073+field*(active*(.205+.097*H)+.133)*(1.+.64*s))
    y=y+field*.126*s
    p=np.stack([x+.057*s*field,y,z],axis=-1)
    air=.292+.314*active+.157*s+.076*field
    wet=.161+.227*active+.083*s
    return p,wet,air

def foam_line(x,u):
    """Smaller returning swells in the flooded foreground of the breaker."""
    x,u=np.broadcast_arrays(x,u)
    H,Y,F=wave_front(x)
    field=np.exp(-u*u*2.98)
    centre=Y-1.21*H-1.81+.59*np.sin(.571*x)+.27*np.sin(x*1.39)
    y=centre+u*(1.14+.124*H)
    s=churn(x,y,0.,49)
    z=-.038+field*(.108+.041*H)*(.53+.57*soft((F-.35)*2.331))*(1.+.774*s)
    p=np.stack([x,y+field*.14*s,z],axis=-1)
    air=.154+.274*F+.217*s
    wet=.191+.223*s
    return p,wet,air

def falling_silk(x,rng,mat):
    """Rivulets separated from the white underside of the crest."""
    n=len(x)
    H,Y,F=wave_front(x)
    root=water_points(x,3.+rng.normal(0.,.052,n))[0]
    root[:,1]-=rng.uniform(.03,.16,n)
    root[:,2]+=rng.normal(-.022,.084,n)
    t=np.linspace(.0,1.,8)[None,:]
    scale=np.clip(rng.exponential(.226,n)+.047,.042,1.04)*(.593+F*.68)
    spread=rng.uniform(-.375,.429,n)
    x=root[:,0,None]+scale[:,None]*(spread[:,None]*t+.084*t*t)
    y=root[:,1,None]-.211*t*scale[:,None]-.038*t*t
    z=root[:,2,None]-.873*scale[:,None]*(.76*t+.24*t*t)
    u=values(root[:,0,None]*9.37,t*2.52,15)
    x+=u*.022
    y+=u*.031
    r=np.clip(rng.exponential(.00947,n)+.003,.002,.046)[:,None]
    r=r*(1.+.537*u)*(.16+.84*(1.-t)**.442)
    points=np.stack((x,y,z),axis=-1)
    tri=np.array([[1.,0.,0.],[-.5,.866,.1],[-.5,-.866,-.1]])
    pp=points[:,:,None,:]+tri[None,None,:,:]*r[:,:,None,None]
    ij=np.arange(8*3,dtype='i').reshape(8,3)
    sides=np.stack([ij[:-1],np.roll(ij[:-1],-1,axis=1),np.roll(ij[1:],-1,axis=1),ij[1:]],axis=-1)
    ii=sides[None,:,:,:]+24*np.arange(n,dtype='i')[:,None,None,None]
    return solid('Lace underneath the crest',pp,ii.reshape(-1,4),mat)

def swell(c):
    x=np.unique(np.r_[np.arange(-330,-146,3.),np.arange(-146,34,.315),np.arange(34,102,.061),
                      np.arange(102,124,.211),np.arange(124,183,.108),np.arange(183,320,1.)])
    u=np.unique(np.r_[np.arange(.0,1.,.051),np.arange(1.,2.001,.021),np.arange(2.,3.,.018),
                         np.linspace(3.,3.08,11),np.arange(3.08,4.,.029),np.arange(4.,5.87,.069)])
    p,d,f,vv=water_points(x[:,None],u[None,:])
    skin=surfacing()
    o=net('The lip • folded travelling sea',p,skin)
    assign(o,'Translucence',d);assign(o,'Crown',f);assign(o,'Flow',vv)
    c.wave=[o]
    c.crest=obj('Tide • held in air',None,scl(STAGE))
    c.crest.empty_display_size=.2
    for j,fn in enumerate((boil,foam_line)):
        p,d,f=fn(x[:,None],np.linspace(-1.,1.,46 if j==0 else 28)[None,:])
        o=net('Foot of the breaker' if not j else 'Backwash',p,skin)
        assign(o,'Translucence',d);assign(o,'Crown',f);assign(o,'Flow',p)
        c.wave.append(o)
    g=np.random.default_rng(8379)
    cream=foam_material()
    x=np.r_[g.uniform(42.,87.,2412),g.uniform(121.,161.,986),g.uniform(-93,51.,734)]
    c.wave.append(falling_silk(x,g,cream))
    c.flakes=[]
    for band in ('falling curtain','wind comb','white water'):
        lip=band=='falling curtain'
        foot=band=='white water'
        n=(26170 if lip else 21820) if not foot else 18419
        x=np.r_[g.uniform(28.,98.,n),g.uniform(111.,175.,int(n*.42)),g.uniform(-108.,28.,int(n*.27))]
        n=len(x)
        u=g.normal(.0,.29,n) if foot else g.normal(3.,.093,n) if lip else g.normal(4.,.102,n)
        base=boil(x,u)[0] if foot else water_points(x,u)[0]
        wind=values(x*.597,u*.8,7)
        spread=g.exponential(.328 if lip else .429,n)*(.99+.787*wind)
        base[:,0]+=g.normal(.0,.13,n)+.689*spread
        base[:,1]+=g.normal(.0,.15,n)+spread*(-1.13 if foot else -.717 if lip else 1.46)
        base[:,2]+=g.normal(.0,.134,n)+spread*(.457 if foot else -.76 if lip else .616)
        if foot:
            H,Y,F=wave_front(x)
            base[:,2]*=soft((F-.54)*1.817)
        size=np.clip(.003+g.exponential(.0167,n),.005,.071)/(1.+spread)
        sizes=np.column_stack((size,size*1.16,size*(1.917 if lip else 1.07)))
        o=spray('Salt in flight • '+band,base,sizes,cream)
        c.wave.append(o)
        c.flakes.append(o)
    for ob in c.wave:ob.parent=c.crest
    return c.wave

def advance(c):
    amount=(c.distance-92.)/94.
    c.crest.location=(.24*amount,-1.06*amount,.0)
    c.crest.scale=(1.,1.,1.+.027*sin(2.471*amount))
    c.flakes[0].location=(.107*amount,-.084*amount,-.263*amount)
    c.flakes[1].location=(.486*amount,.577*amount,.196*amount)
    c.flakes[2].location=(.208*amount,-.137*amount,.083*amount)

def shallows(c):
    m=M.mat('Flooded hard sand',(.009,.049,.058),.292,.046,.993,.063,1.333)
    b=M.surface(m)
    b.inputs['Coat IOR'].default_value=1.333
    b.inputs['Specular IOR Level'].default_value=.09
    shallow=M.noise(m,.152,(.72,2.29,1.),3,distortion=.41)
    slack=M.noise(m,2.13,(.63,2.9,1.),3,distortion=.25)
    grain=M.noise(m,105.,detail=2)
    thin=M.noise(m,16.41,(.76,2.88,1.),3,distortion=.247)
    mask=add(m,mul(m,shallow,.763),mul(m,slack,.237))
    dry=M.scalar(m,mask,0.,.84,(.537,.714))
    wet=M.colors(m,mask,[(.1,(.003,.028,.034)),(.386,(.017,.081,.099)),(.55,(.042,.118,.118)),(.8,(.122,.154,.117))])
    sand=M.colors(m,grain,[(.25,(.024,.021,.017)),(.622,(.179,.156,.112)),(.75,(.42,.344,.26))])
    import wake
    pulse,scuff,foam=wake.history(c,m)
    M.wire(m,mix(m,foam,mix(m,dry,wet,sand),(.341,.572,.622,1.)),b,'Base Color')
    M.wire(m,add(m,M.scalar(m,dry,.041,.427),scuff),b,'Coat Roughness')
    M.wire(m,M.scalar(m,dry,.99,.408),b,'Coat Weight')
    M.wire(m,M.scalar(m,grain,.239,.603),b,'Roughness')
    broad=M.bump(m,slack,.00138,.39)
    ripple=M.bump(m,pulse,.0031,.634,broad)
    fine=M.bump(m,thin,.000089,.42,ripple)
    M.bump(m,grain,.000506,.636,fine)
    M.wire(m,fine,b,'Coat Normal')
