"""The coastal range, its sea stacks and a passage worn through the cape."""
from metal import *
from finish import Finish
from bend import center,heading,blend01
from cape import WATER,grid,col,split,tint,scale,tex,grey,mul,add,sub,pos

ledges=[]
@lru_cache(None)
def weather():
    from glass import asset
    image=asset('cliff_side_disp_2k.jpg')
    width,height=image.size
    buf=np.empty((height,width,4),'f')
    image.pixels.foreach_get(buf.ravel())
    return np.ascontiguousarray(buf[:,:,0])

def relief(xyz,strength,wrap=True):
    tile=weather()
    h,w=tile.shape
    def sample(u,v):
        return tile[np.floor(h*(v%1.)).astype('i'),np.floor(w*(u%1.)).astype('i')]
    if wrap:du=np.roll(xyz,-1,axis=1)-np.roll(xyz,1,axis=1)
    else:du=np.gradient(xyz,axis=1)
    dv=np.gradient(xyz,axis=0)
    n=np.cross(du,dv)
    n/=np.maximum(.0001,np.linalg.norm(n,axis=2))[:,:,None]
    x,y,z=(xyz*.162).transpose(2,0,1)
    p=(sample(y,z)*n[:,:,0]**2+sample(x,z)*n[:,:,1]**2+sample(x,y)*n[:,:,2]**2)
    amp=(p-.581)*strength
    return xyz+n*amp[:,:,None]

def air(f,density,sky=(.482,.594,.718),strength=.89):
    n=f.node('CameraData')
    view=n.outputs['View Distance']
    mist=f.ramp(mul(f,sub(f,view,34.),density),[(.0,.0),(.12,.103),(.41,.328),(.69,.491),(1.,.722)])
    e=f.node('Emission')
    f.link((*sky,1.),e,0)
    f.link(strength,e,1)
    mx=f.node('MixShader')
    f.link(mist,mx,0)
    f.link(f.bs.outputs[0],mx,1)
    f.link(e.outputs[0],mx,2)
    f.link(mx.outputs[0],f.nodes.get('Material Output'),'Surface')
    f.m.cycles.emission_sampling='NONE'

def limestone():
    f=Finish('Strata • chalk and scrub',(.42,.34,.24),.781)
    xyz=f.coord()
    x,y,z=split(f,xyz)
    terr=tint(f,xyz,(.47,.532,2.36))
    structure=f.noise(terr,.27,5,.59,.86)
    under=f.noise(tint(f,xyz,(1.62,1.32,.46)),.51,4,.61,.32)
    stone=tex(f,'cliff_side','diff',scale(f,xyz,.162),True)
    near=tint(f,stone,(1.54,1.43,1.29))
    near=f.mix(grey(f,near),near,.497)
    slope=split(f,f.node('NewGeometry').outputs['Normal'])[2]
    stain=f.ramp(f.mix(under,structure,.54),[(.183,(.288,.323,.347)),(.394,(.648,.687,.739)),(.54,(.946,.98,1.067)),(.738,(1.47,1.43,1.31))])
    exposed=tint(f,near,stain)
    verdure=f.ramp(under,[(.214,(.036,.053,.019)),(.483,(.107,.151,.04)),(.734,(.343,.294,.062))])
    slope=add(f,slope,mul(f,sub(f,structure,.4),1.26))
    exposed=f.mix(exposed,verdure,f.ramp(slope,[(.419,.0),(.69,.34),(.856,.99)]))
    above=mul(f,sub(f,z,WATER),.16)
    dry=f.ramp(add(f,above,mul(f,sub(f,under,.5),.41)),[(.05,.0),(.16,.14),(.327,.87),(.652,1.)])
    shingle=tex(f,'seaside_rock','diff',scale(f,xyz,.216),True)
    f.set('Base Color',f.mix(tint(f,shingle,(.37,.428,.513)),exposed,dry))
    f.set('Roughness',f.mix((.35,.35,.35,1.),(.777,.777,.777,1.),dry))
    f.set('Specular IOR Level',.216)
    vein=tex(f,'cliff_side','disp',scale(f,xyz,.162),True)
    f.relief(f.mix(vein,f.mix(under,structure,.51),.46),.68,.39)
    air(f,.00661,(.442,.513,.658),.84)

def tower(i,x,y,w,h,top,rotation=0.,level=1,lean=.4,lush=.55):
    rng=np.random.default_rng(26452+i*73)
    cols=(48,92,219)[level]
    rows=(21,43,116)[level]
    alpha=np.linspace(0.,tau,cols,endpoint=False)[None,:]
    # Mid-height ribs split into smaller aligned fissures. Horizontal beds
    # advance at varying rates instead of a uniform fractal displacement.
    t=np.linspace(0.,1.,rows)[:,None]
    a=alpha+rng.random()*tau
    height=top-WATER+1.9
    yx=.5*(w+h)
    cut=np.zeros((rows,cols))
    for j in (2,3,5,7,11,16,19,27,38,49,67):
        slip=rng.uniform(-1.,1.)*(.018*j+.48)
        phase=rng.random()*tau
        a0=(a*j+phase+slip*t+.26*np.sin(2.3*t+phase))*1.
        cut+=(np.sin(a0)*.131-np.maximum(0.,np.cos(1.37+a0))**6*.127)*(2./j)**.79
    zlift=(.116*np.cos(2.*a)+.063*np.sin(4.*a)+.042*np.sin(7.*a+4.7*t)+.015*np.cos(21.*a+1.71*t))
    summit=np.sqrt(np.maximum(0.,1.-blend01(t,.782+.057*np.sin(3.*a),1.)**1.61))
    slant=.063*np.sin(a+2.34)+.023*np.cos(3.24*a)
    z=(WATER-1.9+height*(.887*t+.016*np.sin(pi*1.45*t))+np.minimum(yx*1.46,height)*(zlift+slant)*t**1.79*summit)
    low=(1.+.46*np.exp(-t*8.)+.19*(1.-t)+.033*np.cos(t*7.+2.2*a))
    wave=-.071*np.exp(-((z-WATER-.72)/1.09)**2)
    ledge=(.042*np.sin(z*.76+np.sin(3.*a))+.024*np.cos(z*2.6+4.*a)+.011*np.sin(z*5.+7.*a))
    ridge=(low+cut+wave+ledge)*summit
    u=(ridge*np.cos(alpha)+.31*lean*t+.071*np.sin(t*4.6))*w
    v=(ridge*np.sin(alpha)+.24*lean*t+.093*np.cos(t*5.7))*h
    cx=x+u*cos(rotation)-v*sin(rotation)
    cy=y+u*sin(rotation)+v*cos(rotation)
    name='Stack • %02d'%i
    xyz=np.stack((cx,cy,z),axis=-1)
    if level==2:
        xyz=relief(xyz,1.07)
    if i>=70:
        # The bore, cut before masonry goes in. Preserve the shallow
        # tooling along either face. Keep the rear spine behind the turn.
        phi=heading(70.)
        x0,y0=xyz[:,:,0]-70.,xyz[:,:,1]-center(70.)
        track=x0*cos(phi)+y0*sin(phi)
        cross=y0*cos(phi)-x0*sin(phi)
        if i==74:
            track=np.maximum(track,11.3+.19*np.sin(3.*cross))
        else:
            side=-1. if i in (70,73,78) else 1.
            cut=3.412+.129*np.sin(4.63*z+2.61*track)+.218*np.cos(track+.831*z)
            cross=side*np.maximum(cross*side,cut)
        xyz[:,:,0]=70.+track*cos(phi)-cross*sin(phi)
        xyz[:,:,1]=center(70.)+track*sin(phi)+cross*cos(phi)
    grid(name,xyz,'Strata • chalk and scrub','Coast',wrap=True)
    if level>0 and top>1.:
        du=np.roll(xyz,-1,axis=1)-np.roll(xyz,1,axis=1)
        dv=np.gradient(xyz,axis=0)
        normal=np.cross(du,dv)
        steep=normal[:,:,2]/np.maximum(np.linalg.norm(normal,axis=2),.0001)
        indices=np.argwhere((steep>.614)&(z>-4.))
        size=min(w,h)
        count=min(len(indices),int((10.+9.71*size)*lush*1.91))
        if count>0:
            for u,v in indices[rng.choice(len(indices),count,replace=False)]:
                if i>=70:
                    xx,yy,zz=xyz[u,v]
                    if abs((xx-70.)*sin(heading(70.))-(yy-center(70.))*cos(heading(70.)))<5.63 and zz<5.82:continue
                ledges.append((*xyz[u,v],rng.uniform(.224,.671)))
    return (x,y,w,h,rotation)

def grotto():
    core=70.
    origin=v3(core,center(core),0.)
    phi=heading(core)
    d=v3(cos(phi),sin(phi),.0)
    n=Z.cross(d)
    def rock(i,a,u,w,h,z,r=0.):
        p=origin+d*a+n*u
        return tower(i,p.x,p.y,w,h,z,phi+r,2,.46)
    positions=[rock(70,3.,-6.25,5.44,4.16,7.6,.17),
               rock(71,3.41,7.37,8.4,4.51,8.14,-.19),
               rock(72,9.38,12.51,11.7,6.27,10.77,-.28),
               rock(73,13.72,-7.66,11.37,5.08,5.99,.17),
               rock(74,24.,.03,8.15,11.1,8.01,.1),
               rock(75,4.87,16.59,7.17,5.38,5.31,.18),
               rock(76,-4.71,8.64,4.16,3.19,5.38,.37),
               rock(77,-4.9,7.62,6.47,4.24,8.94,.17),
               rock(78,-4.4,-7.62,5.6,4.3,8.37,-.21)]
    import portal
    portal.vault(origin,phi)
    # The roof disappears underneath the limestone mantle. Extend the
    # eroded profile down to the courses on either side of the opening.
    u=np.linspace(-1.,1.,127)[None,:]
    t=np.linspace(0.,1.,47)[:,None]
    face=-5.39+.44*np.sin(u*5.73)+.21*np.cos(u*12.56)+.074*np.cos(u*33.1)
    local=face+t*12.1
    half=u*8.64
    rise=(.061*np.sin(18.4*u+2.4*t)+.127*np.cos(7.83*u+4.16*t)+.076*np.sin(44.1*u+7.53*t))
    z=5.44+1.2*np.cos(u*2.6)-.53*np.sin(u*7.36)+.51*np.sin(t*9.1+u)
    z+=(.39+rise)*np.sin(t*pi)+rise
    x=origin.x+local*d.x+half*n.x
    y=origin.y+local*d.y+half*n.y
    roof=relief(np.stack((x,y,z),axis=-1),.83,False)
    grid('Tunnel • roof',roof,'Strata • chalk and scrub','Coast',flip=True)
    foot=roof[0].copy()
    foot[:,2]=np.minimum(5.36-1.34*np.abs(u[0])**3,foot[:,2])
    worn=foot[None,:,:]*(1.-t[:,:,None])+roof[0][None,:,:]*t[:,:,None]
    grid('Tunnel • eyebrow',relief(worn,.4*4.*t*(1.-t),False),'Strata • chalk and scrub','Coast')
    rng=np.random.default_rng(581)
    for _ in range(229):
        j=rng.integers(0,23)
        k=rng.integers(4,124)
        ledges.append((*roof[j,k],rng.uniform(.19,.73)))
    return positions

def stacks():
    specs=[
        (-96.,18.1,6.81,5.71,7.77,-.29,2),
        (-85.,23.,4.14,4.43,3.73,-.12,2),
        (-101.,22.7,7.81,6.13,10.31,.64,1),
        (-119.,38.2,14.17,11.42,7.08,-.4,1),
        (-37.,76.,8.61,5.67,5.67,.47,1),
        (-32.32,87.14,6.81,6.04,7.77,.72,1),
        (-23.71,109.41,26.62,17.56,12.59,.77,1),
        (116.68,8.52,11.85,14.81,8.48,-.58,1),
        (93.74,6.86,4.36,2.99,.42,-.37,1),
        (19.81,128.75,10.42,13.36,-1.81,-.15,1),
        (14.61,103.61,7.21,10.16,-8.39,-.4,1),
        (12.83,71.13,4.64,3.99,-7.74,.4,1),
        (3.48,55.3,4.21,5.41,-10.45,-.6,1),
        (7.22,47.2,2.26,3.99,-12.72,.51,1),
        (42.1,39.5,1.98,1.74,-16.56,.33,1),
        (35.4,31.7,.816,1.05,-17.09,.17,1),
        (34.7,31.9,.648,.531,-17.7,-.37,1),
        (33.8,31.7,.299,.342,-18.3,-.26,1),
        (39.13,37.8,.823,1.04,-16.61,.21,1),
        (43.04,40.5,1.11,1.21,-15.38,-.61,1),
        (40.7,37.3,.615,.31,-17.21,.271,1)]
    positions=[]
    for i,j in enumerate(specs):
        positions.append(tower(i,*j))
    rng=random.Random(71247)
    return positions

def horizon():
    # Long slopes behind the nearer vertical monoliths. Height tends toward
    # sea level at each exposed end.
    f=Finish('Distant cape',(.0137,.0146,.0191),.92)
    z=split(f,f.coord())[2]
    grade=f.ramp(mul(f,sub(f,z,WATER),.041),
                 [(.052,(.212,.296,.409)),(.48,(.159,.241,.332)),(.78,(.12,.174,.257))])
    f.set('Emission Color',grade)
    f.set('Emission Strength',.83)
    f.set('Specular IOR Level',.011)
    f.m.cycles.emission_sampling='NONE'
    rng=random.Random(51961)
    for i,(az,dist,half,rise) in enumerate((
        (16.,316.,93.,18.),(36.,412.,131.,26.),(54.,431.,72.,21.),
        (112.,279.,77.,24.),(127.,361.,139.,26.),(153.,376.,107.,28.))):
        a=rad(az)
        u=np.linspace(-1.,1.,249)[None,:]
        v=np.linspace(-1.,1.,38)[:,None]
        p=rng.random()*tau
        ridge=.79+.137*np.cos(p+u*7.3)+.091*np.sin(11.6*u+4.*v+p)+.072*np.cos(29.*u+v*9.)
        ridge+=.039*np.cos(61.*u+7.4*v+p)+.019*np.sin(121.*u+11.1*v)+.011*np.sin(176.*u+11.9*v-p)
        ridge+=np.random.default_rng(681+i).normal(0.,.014,ridge.shape)
        steep=.31*np.sin(5.48*u-p)+.21*np.cos(9.4*u+2.6*p)
        far=dist+v*half*.34+steep*13.
        lateral=half*u
        x=far*cos(a)-lateral*sin(a)
        y=far*sin(a)+lateral*cos(a)
        cap=(1.-blend01(np.abs(u),.29,.84))*.26+.74*(1.-u*u)
        z=WATER-2.+rise*ridge*cap*(1.-np.abs(v)**1.38)
        grid('Offshore • %02d'%i,np.stack((x,y,z),axis=-1),'Distant cape','Coast',flip=True)

def water(positions):
    f=Finish('Ionian shelf',(.0045,.074,.18),.19)
    xyz=f.coord()
    long=tint(f,xyz,(1.65,.65,1.))
    chop=f.noise(long,1.13,4,.62,.14)
    ripple=f.noise(long,7.82,3,.62,.17)
    region=f.noise(xyz,.032,4,.71,.48)
    water=f.ramp(region,[(.226,(.002,.015,.096)),(.48,(.003,.047,.192)),(.68,(.005,.127,.312)),(.81,(.009,.227,.391))])
    margin=add(f,split(f,col(f,'shore'))[0],mul(f,sub(f,f.noise(xyz,.39,4,.651,.34),.51),.414))
    lace=f.ramp(add(f,margin,mul(f,sub(f,chop,.5),.36)),[(.03,.97),(.13,.73),(.19,.0),(.24,.36),(.295,.0)])
    near=f.ramp(add(f,margin,mul(f,sub(f,region,.5),.62)),[(.017,.86),(.27,.72),(.62,.22),(.89,.0)])
    water=f.mix(water,(.009,.37,.39,1.),near)
    foam=mul(f,lace,f.ramp(f.mix(ripple,chop,.56),[(.36,.04),(.483,.47),(.645,1.)]))
    water=f.mix(water,(.61,.772,.827,1.),foam)
    f.set('Base Color',water)
    f.set('Emission Color',(.32,.591,.784,1.))
    f.set('Emission Strength',mul(f,foam,.49))
    f.m.cycles.emission_sampling='NONE'
    f.set('Specular IOR Level',.426)
    f.set('Roughness',f.ramp(f.mix(chop,ripple,.53),[(.21,.106),(.78,.248)]))
    f.relief(f.mix(chop,ripple,.218),.57,.146)
    air(f,.00349,(.279,.466,.716),.75)
    space=np.r_[-2000.,-330.,np.linspace(-144.,154.,424),330.,2000.]
    x,y=np.meshgrid(space,space)
    shore=np.full_like(x,2.)
    for ox,oy,w,h,a in positions:
        u=(x-ox)*cos(a)+(y-oy)*sin(a)
        v=(y-oy)*cos(a)-(x-ox)*sin(a)
        shore=np.minimum(shore,(np.hypot(u/w,v/h)-1.29)*min(w,h)*.135)
    # Broken pale band below the near face.
    edge=(np.abs(y)-11.5+.47*np.cos(x*1.53)+.61*np.cos(.81*x))
    shore=np.minimum(shore,(edge+np.maximum(0.,np.abs(x)-18.)*.56)*.216)
    chop=.06*np.sin(.96*x+.31*y)+.041*np.cos(2.28*x+1.42*y)+.027*np.cos(.56*x+3.49*y)
    crest=WATER+chop+.27*chop*np.sin(x*1.85)+.148*np.cos(.19*x+.32*y)
    field=np.stack((shore,chop,crest),axis=-1)
    grid('Ionian shelf',np.stack((x,y,crest),axis=-1),'Ionian shelf','Coast',attrs={'shore':field})

def setup():
    import grove
    limestone()
    positions=stacks()+grotto()
    grove.setup(ledges)
    weather.cache_clear()
    horizon()
    water(positions)
