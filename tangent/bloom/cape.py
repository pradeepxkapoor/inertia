"""A continuous ribbon: macadam and soil share the same rolled metric.
The second road is folded towards vertical across the high side of the bend.
"""
from metal import *
from bend import blend01,roll_land,route,crest
from finish import Finish
import photo, glass

WATER=-18.7
def grid(name,points,mat,collection='Promontory',attrs=None,flip=False,sm=True,wrap=False):
    rows,cols=points.shape[:2]
    xyz=np.ascontiguousarray(points,dtype='f').reshape(-1,3)
    indices=np.arange(rows*cols,dtype='i').reshape(rows,cols)
    if wrap:indices=np.c_[indices,indices[:,:1]]
    faces=np.stack((indices[:-1,:-1],indices[:-1,1:],indices[1:,1:],indices[1:,:-1]),axis=-1)
    if flip:faces=faces[:,:,::-1]
    n=(rows-1)*(indices.shape[1]-1)
    mesh=b.data.meshes.new(name)
    mesh.vertices.add(len(xyz))
    mesh.vertices.foreach_set('co',xyz.ravel())
    mesh.loops.add(n*4)
    mesh.loops.foreach_set('vertex_index',np.ascontiguousarray(faces,dtype='i').ravel())
    mesh.polygons.add(n)
    mesh.polygons.foreach_set('loop_start',4*np.arange(n,dtype='i'))
    if sm:mesh.polygons.foreach_set('use_smooth',np.ones(n,dtype=bool))
    mesh.materials.append(materials[mat])
    if attrs:
        for key,val in attrs.items():
            a=mesh.attributes.new(key,'FLOAT_VECTOR','POINT')
            a.data.foreach_set('vector',np.ascontiguousarray(val,dtype='f').ravel())
    mesh.update()
    return link(name,mesh,collection)

def col(f,key):
    a=f.node('Attribute');a.attribute_name=key
    return a.outputs['Vector']
def split(f,v):
    n=f.node('SeparateXYZ');f.link(v,n,0)
    return n.outputs[:3]
def grey(f,c):
    n=f.node('RGBToBW')
    f.link(c,n,0)
    return n.outputs[0]
def mul(f,x,y):return f.math('MULTIPLY',x,y)
def add(f,x,y):return f.math('ADD',x,y)
def sub(f,x,y):return f.math('SUBTRACT',x,y)
def pos(f,x):return f.math('ABSOLUTE',x,0.)
def tint(f,x,c):return f.vec('MULTIPLY',x,c)
def scale(f,x,k):return tint(f,x,(k,k,k))
def tex(f,name,channel,xyz,box=False):
    src=photo.image_asset if name.startswith(('asphalt','rock_face')) else glass.asset
    image=src(name+'_'+channel+'_2k.jpg')
    if channel!='diff':image.colorspace_settings.name='Non-Color'
    return f.texture(image,xyz,projection='BOX' if box else 'FLAT',crossfade=.25)

def macadam():
    f=Finish('Coastal road',(.073,.065,.047),.72)
    # These two coordinates survive the high fold. Neither road nor its
    # aggregate is stretched across a world-space vertical wall.
    ribbon=col(f,'stretched')
    edge,main,turn=split(f,col(f,'racing'))
    xyz=f.coord()
    p=scale(f,ribbon,.579)
    q=scale(f,ribbon,.241)
    coarse=tex(f,'asphalt_01','diff',p)
    fine=tex(f,'asphalt_track','diff',q)
    weather=f.noise(xyz,.56,5,.73,.24)
    flake=f.noise(ribbon,18.7,4,.63,.37)
    grit=f.noise(ribbon,191.,2,.56)
    damage=grey(f,f.mix(flake,grit,.29))
    variation=f.ramp(weather,[(.23,.119),(.57,.61),(.74,.848)])
    road=f.mix(tint(f,coarse,(.419,.474,.567)),tint(f,fine,(2.14,2.54,3.26)),variation)
    road=tint(f,road,f.ramp(damage,[(.284,.611),(.49,.909),(.715,1.42)]))
    # Both the racing line and the old lane climbing the cliff have a paired
    # strip of polished, compacted aggregate under the actual tread width.
    dist=f.math('MINIMUM',pos(f,sub(f,main,.6)),pos(f,sub(f,turn,.6)))
    scuffed=f.ramp(dist,[(.0,.87),(.216,.74),(.48,.14),(.72,.0)])
    road=f.mix(road,scale(f,road,.56),scuffed)
    dist=add(f,dist,mul(f,sub(f,damage,.5),.083))
    track=f.ramp(dist,[(.0,.79),(.036,.812),(.047,.58),(.061,.855),(.073,.53),(.089,.0)])
    granular=f.noise(tint(f,ribbon,(1.,3.4,1.)),7.81,4,.586,.31)
    faint=f.ramp(f.mix(granular,flake,.37),[(.24,.31),(.38,.71),(.58,.97),(.74,.81)])
    track=mul(f,track,mul(f,faint,f.ramp(damage,[(.284,.067),(.473,.784),(.631,1.)])))
    road=f.mix(road,tint(f,road,(.107,.126,.164)),track)
    # Broken pale shoulders, an irregular bead of lime on the outside edge.
    lane=pos(f,add(f,edge,add(f,.211,mul(f,sub(f,damage,.5),.074))))
    stripe=f.ramp(lane,[(.015,.81),(.029,.88),(.041,.14),(.047,.0)])
    spot=f.ramp(add(f,mul(f,damage,.74),mul(f,weather,.26)),[(.372,.0),(.471,.46),(.63,.85)])
    road=f.mix(road,tint(f,coarse,(2.91,2.65,1.94)),mul(f,stripe,spot))
    dust=tint(f,coarse,(1.63,1.39,.92))
    worn=add(f,edge,add(f,mul(f,sub(f,weather,.55),.34),mul(f,sub(f,damage,.5),.41)))
    road=f.mix(road,dust,f.ramp(add(f,worn,.32),[(.0,.0),(.26,.16),(.327,.89),(.419,1.)]))
    soil=tint(f,coarse,f.ramp(f.noise(xyz,1.42,5),[(.231,(.213,.208,.065)),(.489,(.88,.72,.124)),(.679,(1.69,1.07,.24))]))
    plant=f.ramp(worn,[(.06,.0),(.19,.76),(.43,1.)])
    f.set('Base Color',f.mix(road,soil,plant))
    rough=f.ramp(f.mix(weather,tex(f,'asphalt_01','rough',p),.51),[(.279,.531),(.777,.806)])
    f.set('Roughness',f.mix(rough,(.734,.734,.734,1.),track))
    f.set('Specular IOR Level',f.mix((.219,.219,.219,1.),(.097,.097,.097,1.),track))
    f.relief(f.mix(flake,grey(f,coarse),.56),.51,.0084)

def limits(x):
    lo=-3.95-.53*np.sin(.49*x+.61)-.26*np.sin(1.47*x)-.078*np.sin(6.41*x)-4.*blend01(x,20.,68.)
    irregular=.359*np.sin(1.18*x)+.418*np.sin(2.71*x+.3)+.148*np.sin(11.73*x)
    high=crest(x)+2.99+3.25*blend01(-x,1.2,17.6)+.179*np.sin(1.14*x)+.42*irregular
    u=blend01(x,1.44,7.01)
    hi=(1.-u)*high+u*(3.67+.52*np.cos(.44*x)+.49*irregular+4.45*blend01(x,21.,66.))
    floor=3.22+np.sqrt(np.maximum(5.01**2-x*x,0.))+.524+.15*irregular
    hi=np.where((x>0.)&(x<5.11),np.maximum(hi,floor),hi)
    return lo,hi
def relief(x,v,edge):
    garden=blend01(edge,.045,.62)
    ripple=(.4*np.sin(1.69*x+.63*v)+.49*np.sin(2.37*v+1.41*np.cos(1.07*x))+
            .213*np.cos(5.76*x+3.28*v)+.123*np.sin(10.14*v+9.18*x)+.046*np.sin(32.51*x+18.5*v))
    return (.112+.137*ripple)*garden+.014*np.sin(17.01*x+23.4*v)*blend01(edge,-.18,.23)
def ground(x,v,rim=None):
    if rim is None:rim=route(x,v)[0]
    y,z,a=roll_land(x,v)
    h=relief(x,v,rim)
    return y-h*np.sin(a),z+h*np.cos(a),a
def cape():
    xs=np.r_[np.linspace(-78.,-17.,384,endpoint=False),np.linspace(-17.,14.,628,endpoint=False),np.linspace(14.,82.,372)]
    lo,hi=limits(xs)
    v=lo[None,:]+(hi-lo)[None,:]*np.linspace(0.,1.,354)[:,None]
    x=np.broadcast_to(xs,v.shape)
    edge,main,turn=route(x,v)
    y,z,tilt=ground(x,v,edge)
    # At the heel of the loop the lower circular portion terminates in the
    # straight. Avoid a false pair of marks around that mathematical endpoint.
    turn=np.abs(turn)+blend01(-x,0.,.2)*(1.-blend01(v,1.73,2.72))*1.5
    field=np.stack((edge,np.abs(main),turn),axis=-1)
    coords=np.stack((x,v,np.zeros_like(v)),axis=-1)
    xyz=np.stack((x,y,z),axis=-1)
    grid('The fold',xyz,'Coastal road',attrs={'racing':field,'stretched':coords})
    for s,k in ((1,-1),(-1,0)):
        face(s,xyz[k])

def stone():
    f=Finish('Travertine',(.48,.389,.263),.769)
    xyz=f.coord()
    sample=tex(f,'cliff_side','diff',scale(f,xyz,.189),True)
    layer=tint(f,xyz,(.6,.6,2.58))
    low=f.noise(layer,.26,4,.7,.37)
    mid=f.noise(xyz,2.3,4,.72,.37)
    fleck=f.noise(xyz,37.,3,.61)
    rock=f.mix(grey(f,sample),sample,.41)
    rock=tint(f,rock,f.ramp(f.mix(mid,low,.62),[(.171,(.32,.359,.403)),(.411,(1.12,1.16,1.1)),(.64,(1.89,1.84,1.63)),(.74,(2.31,2.18,1.97))]))
    f.set('Base Color',rock)
    f.set('Specular IOR Level',.17)
    f.relief(f.mix(tex(f,'cliff_side','disp',scale(f,xyz,.189),True),f.mix(mid,fleck,.36),.47),.59,.19)
def face(s,rim):
    n=64
    u=np.linspace(0.,1.,n)[:,None]**1.59
    x0,y0,z0=rim.T
    depth=(z0[None,:]-WATER+1.8)*u
    k=blend01(depth,.0,.81)
    ridge=(.26*np.sin(.81*x0+.47*depth)+.33*np.cos(2.4*x0+.45*np.sin(.46*depth))+
           .129*np.sin(6.4*x0+1.41*depth)+.063*np.cos(17.*x0+6.1*depth))
    x=x0[None,:]+ridge*.08*blend01(depth,1.,3.)
    outcrop=np.maximum(.21*np.tanh(depth*1.84),.156*depth+.119*np.maximum(depth-9.,0.)+ridge*k)
    y=y0[None,:]+s*outcrop
    z=z0[None,:]-depth
    grid('Limestone • '+('bank' if s>0 else 'cut'),np.stack((x,y,z),axis=-1),'Travertine',flip=s<0)

def setup():
    import coast
    macadam()
    stone()
    coast.setup()
    cape()
