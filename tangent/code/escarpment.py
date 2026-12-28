"""A finer fracture surface below the outside of the bend.

Only used by the sixth camera. The original road supplies its exact top line
and all asphalt UVs. Local axes are distance along the bend and depth below
the outer shoulder, both measured in metres.
"""
import bpy
import bmesh
import numpy as np
from finish import Finish
from motion import CURVE
from photo import image_asset
from metal import stats
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def fall(x,low,high):
    t=np.clip((x-low)/(high-low),0.,1.)
    return t*t*(3.-2.*t)

class Field:
    def __init__(self):
        self.rng=np.random.default_rng(240081)
        self.table=self.rng.uniform(-1.,1.,(5,512,512))

    def noise(self,u,v,k=0):
        x=np.floor(u).astype('i')
        y=np.floor(v).astype('i')
        a,b=fall(u-x,0.,1.),fall(v-y,0.,1.)
        n=self.table[k]
        top=n[x%512,y%512]*(1.-a)+n[(x+1)%512,y%512]*a
        bottom=n[x%512,(y+1)%512]*(1.-a)+n[(x+1)%512,(y+1)%512]*a
        return top*(1.-b)+bottom*b

    def blocks(self,u,v,decay=18.):
        # Nearest cell and the separation of the two nearest sites.
        # Displaced sites break the bedding into offset tilted slabs.
        u,v=np.broadcast_arrays(u,v)
        x=np.floor(u).astype('i')
        y=np.floor(v).astype('i')
        nearest=np.full_like(u,8.)
        nextbest=nearest.copy()
        lift=np.zeros_like(u)
        shade=np.zeros_like(u)
        for i in (-1,0,1):
            xx=(x+i)%512
            for j in (-1,0,1):
                yy=(y+j)%512
                dx=u-x-(i+.5)-.435*self.table[0,xx,yy]
                dy=v-y-(j+.5)-.435*self.table[1,xx,yy]
                r=dx*dx+dy*dy
                best=r<nearest
                nextbest=np.minimum(nextbest,np.maximum(r,nearest))
                nearest=np.minimum(r,nearest)
                lift=np.where(best,self.table[2,xx,yy]+dx*.21+dy*.37,lift)
                shade=np.where(best,self.table[3,xx,yy],shade)
        d=np.sqrt(nearest)
        seam=np.exp((d-np.sqrt(nextbest))*decay)
        shape=.71*lift+.42*(.59-d)-.83*seam
        return shape,seam,shade

def sample_road(obj,w,seam):
    # Find the longitudinal stations in the existing drawing, retaining
    # even the minute noise in the outer edge of the shoulder.
    m=obj.data
    count=len(m.vertices)
    xyz=np.empty((count,3),dtype='f')
    m.vertices.foreach_get('co',xyz.ravel())
    coords=np.empty_like(xyz)
    m.attributes['road'].data.foreach_get('vector',coords.ravel())
    return xyz[seam::w].astype('d'),coords[seam::w,0].astype('d')

def surface(top,d):
    profile=Field()
    ns=profile.noise
    # Extra resolution goes to the visible cut. Subdivision at the top
    # interpolates exactly along the original straight edges.
    divisions=np.where((d>-1.)&(d<24.5),5,1)[:-1]
    interval=np.repeat(np.arange(len(d)-1),divisions)
    ix=np.arange(len(interval))-np.repeat(np.cumsum(divisions)-divisions,divisions)
    r=ix/divisions[interval]
    s=np.r_[d[interval]*(1.-r)+d[interval+1]*r,d[-1]]
    edge=np.vstack([top[interval]*(1.-r[:,None])+top[interval+1]*r[:,None],top[-1]])
    depth=np.r_[np.linspace(0.,.28,15,endpoint=False),
                np.linspace(.28,.94,19,endpoint=False),
                np.linspace(.94,2.54,18,endpoint=False),
                np.linspace(2.54,5.83,17,endpoint=False),
                np.linspace(5.83,13.,13,endpoint=False),
                np.linspace(13.,29.,9,endpoint=False),
                np.linspace(29.,92.,10)]
    # Perturb the grid inside each stone to avoid long aligned triangles.
    v=depth[None,:]+np.gradient(depth)[None,:]*profile.rng.uniform(-.24,.24,(len(s),len(depth)))
    v[:,0]=0.
    d=s[:,None]
    u=d+np.maximum(0.,d)*.34
    w=ns(.77*u+.36*v,-.27*u+1.03*v)
    slow=ns(u*.29-.07*v,.27*v+.08*u,2)
    mid=ns(u*2.21+.14*v,2.58*v-.69*u,3)
    tight=ns(u*7.57+.64*v,8.8*v-2.16*u,2)
    chip=ns(u*22.95-v*5.33,v*21.84+u*7.28)
    # Two sets of intersecting faults. The first has vertical furrows,
    # the second produces transverse chisel marks in the top strata.
    a=u-.15*v+.129*w+.027*tight
    z=v+.14*u-.28*slow+.041*mid+.012*chip
    boss,broad,iron=profile.blocks(a*.612,z*.508,13.)
    fissure,crack,mica=profile.blocks(2.18*a+11.,z*3.44-.817*a,11.6)
    lip,cut,small=profile.blocks(5.97*u+.44*v+.1*chip,z*8.17-.61*mid,8.9)
    shelf=.5-np.mod(z*.981+.06*tight,1.)
    taper=fall(v,0.,.136)
    underneath=fall(v,.01,1.25)
    # A sequence of shallow undercuts culminating in hanging ribs. The
    # deepest terrain is set back into the gorge to preserve the empty sky.
    height=np.interp(v,[0.,.038,.21,.49,1.32,2.51,3.94,6.92,11.,17.,27.,62.,94.],
                       [0.,.017,.039,.092,.216,.289,.302,.261,.233,.044,-.35,-.49,-1.89])
    # Cutback follows the large-scale swell of the wall. Erosion tends to
    # cluster in zones of softer rock, with resistant ledges between them.
    scale=.61+.54*fall(ns(.419*u+.23*v,.54*v,4),-.69,.62)
    fineness=scale*(1.-.53*fall(v,.72,6.49))
    main=.13*slow+.119*w+.186*boss+.045*mid
    main+=fineness*(.108*fissure+.044*lip+.042*tight+.027*chip)
    ledges=.072*shelf+.08*slow+.077*w+.046*mid+.018*chip+.109*boss
    ledges-=.142*np.sin(1.83*d+.11*v)
    # Shallow, broken capstone. Keep every road vertex above the drop.
    cap=np.clip(.096+.061*mid+.055*fissure+.043*lip+.054*chip,.003,.215)
    flare=fall(v,.0,.061)*(1.-fall(v,.12,.93))
    eroded=height+main*taper+underneath*ledges+cap*flare
    shear=(.119*np.sin(.737*v+.11*u)+.037*np.sin(2.6*v-.27*u))*underneath
    shear+=np.gradient(s)[:,None]*profile.rng.uniform(-.17,.17,v.shape)*taper
    theta=np.maximum(d,0.)/(CURVE*.001)
    ca,sa=np.cos(theta),np.sin(theta)
    X=edge[:,0,None]+sa*eroded+ca*shear
    Y=edge[:,1,None]-ca*eroded+sa*shear
    Z=edge[:,2,None]-v+np.minimum(cap*.5,v*.94)*flare
    surfaces=np.stack([X,Y,Z],axis=-1)
    trapped=np.clip(1.0-.40*broad-.27*crack-.22*cut+.17*iron+.12*mica+.061*small,.141,1.36)
    strata=np.clip(.49+.16*iron+.13*slow+.17*w+.12*mid+.053*small,0.,1.)
    detail=np.stack([v,trapped,strata],axis=-1)
    return surfaces,detail

def stone():
    f=Finish('Cut • eroded rock',(.048,.045,.038),.803)
    f.m.cycles.emission_sampling='NONE'
    def mul(a,b):return f.math('MULTIPLY',a,b)
    def mod(a,b):return f.vec('MULTIPLY',a,b)
    def scale(v,k):return mod(v,(k,k,k))
    at=f.node('Attribute')
    at.attribute_name='stone'
    sep=f.node('SeparateXYZ')
    f.link(at.outputs['Vector'],sep,0)
    depth,occlusion,grain=sep.outputs[:3]
    xyz=f.coord()
    coord=scale(xyz,.436)
    scan=f.texture(image_asset('rock_face_diff_2k.jpg'),coord,projection='BOX',crossfade=.24)
    relief=f.texture(image_asset('rock_face_disp_2k.jpg'),coord,projection='BOX',crossfade=.24)
    grey=f.node('RGBToBW')
    f.link(scan,grey,0)
    base=f.mix(grey.outputs[0],scan,.427)
    weather=f.noise(mod(xyz,(.96,1.11,2.86)),7.2,4,.64,.48)
    rake=f.noise(mod(xyz,(.83,1.09,4.37)),32.,3,.69,.15)
    veins=f.ramp(f.mix(grain,weather,.37),[(.24,(.135,.155,.18)),(.446,(.363,.371,.389)),(.578,(.49,.455,.363)),(.75,(.661,.611,.562))])
    wet=f.ramp(depth,[(.0,(1.78,1.45,1.15)),(.16,(1.21,1.132,1.02)),(.32,(1.,1.01,1.09)),(1.,(.59,.75,.926))])
    stone=mod(mod(mod(base,veins),wet),occlusion)
    f.set('Base Color',stone)
    f.set('Specular IOR Level',.214)
    f.set('Roughness',f.ramp(weather,[(.36,.639),(.71,.871)]))
    coarse=f.relief(f.mix(relief,weather,.31),.69,.046)
    f.relief(rake,.43,.0042,coarse)
    air=f.ramp(mul(depth,.031),[(.0,(.00012,.000137,.000151)),(.018,(.0014,.00163,.0021)),(.081,(.0045,.0058,.0084)),(.214,(.0116,.0154,.0216)),(.541,(.028,.036,.05)),(1.,(.043,.058,.083))])
    diff=f.ramp(f.mix(grain,relief,.61),[(.21,.59),(.72,1.31)])
    air=f.mix(mod(mod(air,occlusion),diff),air,f.ramp(mul(depth,.061),[(0.,.04),(.45,.36),(.995,.83)]))
    f.set('Emission Color',air).set('Emission Strength',.87)
    return f.m

def make_skin(parent,top,stations):
    points,properties=surface(top,stations)
    h,w=points.shape[:2]
    ix=np.arange(h*w,dtype='i').reshape(h,w)[:-1,:-1].ravel()
    # t increases along the traffic and v increases downward.
    quads=np.stack((ix,ix+1,ix+w+1,ix+w),axis=1)
    mesh=bpy.data.meshes.new('Outer lip • erosion faces')
    mesh.from_pydata(points.reshape(-1,3).tolist(),[],quads.tolist())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(quads),bool))
    mesh.set_sharp_from_angle(angle=np.deg2rad(49.6))
    attr=mesh.attributes.new('stone','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.asarray(properties,dtype='f').ravel())
    mesh.materials.append(stone())
    mesh.update()
    obj=bpy.data.objects.new('Hanging rock • valley side',mesh)
    parent.objects.link(obj)
    return obj

def diffuse_horizon(terrain,cliff,bounds):
    """Estimate broad illumination on the orchard below the bend.

    Visibility to the small solar disc is sampled against both the terrain
    and this particular cliff. Broad scattering in the intervening air is
    approximated by a second, filtered term on the orchard height grid.
    """
    mesh=terrain.data
    xyz=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    (x0,x1,w),(y0,y1,h)=bounds
    floor=xyz[:w*h].reshape(h,w,3)
    dy,dx=np.gradient(floor,axis=(0,1))
    nv=np.cross(dx,dy)
    nv/=np.linalg.norm(nv,axis=2,keepdims=True)
    # Dominant direction of the rotated Rolling Hills light map.
    sun=Vector((-.98715,-.01785,.15811)).normalized()
    amount=np.maximum(0.,nv@np.array(sun))
    dg=bpy.context.evaluated_depsgraph_get()
    below=BVHTree.FromObject(terrain,dg)
    above=BVHTree.FromObject(cliff,dg)
    for i,point in enumerate((floor+nv*.011).reshape(-1,3)):
        if amount.flat[i]<=0.:continue
        p=Vector(point)
        if below.ray_cast(p,sun)[0] is not None or above.ray_cast(p,sun)[0] is not None:
            amount.flat[i]=0.
    def scatter(a):
        k=np.arange(-4,5)
        weights=np.exp(-k**2/(2*1.39**2))
        weights/=weights.sum()
        seq=np.pad(a,((0,0),(4,4)),mode='edge')
        b=sum(y*seq[:,x:x+w]for x,y in enumerate(weights))
        seq=np.pad(b,((4,4),(0,0)),mode='edge')
        return sum(y*seq[x:x+h,:]for x,y in enumerate(weights))
    values=scatter(amount)
    gradient=fall(np.maximum(0.,scatter(amount*amount)-values**2),.011,.086)
    data=np.zeros_like(xyz)
    data[:w*h,0]=values.ravel()
    data[:w*h,1]=gradient.ravel()
    # Crown vertices use the same slowly varying field as the earth below.
    crown=xyz[w*h:]
    ix=np.clip(np.rint((crown[:,0]-x0)*(w-1)/(x1-x0)).astype('i'),0,w-1)
    iy=np.clip(np.rint((crown[:,1]-y0)*(h-1)/(y1-y0)).astype('i'),0,h-1)
    data[w*h:,:2]=data[iy*w+ix,:2]
    return data

def scatter_material(source,leaves=False):
    # Only the camera sees the softened component. All illumination and
    # reflections retain the unaltered physical shader on the valley floor.
    m=source.copy()
    m.name=source.name+' • distant air'
    m.cycles.emission_sampling='NONE'
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    output=tree.nodes.get('Material Output')
    def node(kind):return tree.nodes.new('ShaderNode'+kind)
    def connect(source,socket):
        if isinstance(source,bpy.types.NodeSocket):tree.links.new(source,socket)
        else:socket.default_value=source
    def get(label):
        port=bs.inputs[label]
        return port.links[0].from_socket if port.is_linked else port.default_value
    def op(method,a,b):
        n=node('VectorMath')
        n.operation=method
        connect(a,n.inputs[0]);connect(b,n.inputs[1])
        return n.outputs[0]
    def mul(a,b):return op('MULTIPLY',a,b)
    def add(a,b):return op('ADD',a,b)
    attr=node('Attribute');attr.attribute_name='sun'
    sep=node('SeparateXYZ')
    connect(attr.outputs['Vector'],sep.inputs[0])
    illumination,contrast=sep.outputs[:2]
    ambient=add(mul(illumination,(.72,.529,.312)),(.048,.054,.067))
    # Local colour of the rock still modulates the scattered component.
    f=get('Emission Strength')
    haze=mul(get('Emission Color'),(f,f,f))
    shade=add(mul(ambient,get('Base Color')),haze)
    mist=node('Emission')
    connect(shade,mist.inputs[0])
    factor=(.34,.34,.34) if leaves else (.48,.48,.48)
    variable=mul(contrast,(.283,.283,.283))
    weight=mul(node('LightPath').outputs['Is Camera Ray'],add(factor,variable))
    mixture=node('MixShader')
    connect(weight,mixture.inputs[0])
    connect(bs.outputs[0],mixture.inputs[1])
    connect(mist.outputs[0],mixture.inputs[2])
    connect(mixture.outputs[0],output.inputs['Surface'])
    return m

def distant_air(group,original,cliff,bounds):
    copy=original.copy()
    copy.data=original.data.copy()
    copy.name='Olive terraces • sun filtered by distance'
    group.objects.link(copy)
    attr=copy.data.attributes.new('sun','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',diffuse_horizon(original,cliff,bounds).ravel())
    for i,mat in enumerate(original.data.materials):
        copy.data.materials[i]=scatter_material(mat,i==1)
    return copy

def install(road,across,terraces,bounds):
    # Match the 426 mm margin outside the original road shoulder.
    w,seam=len(across),across.index(-4176)
    ground=road.copy()
    ground.data=road.data.copy()
    ground.name='La curva • shoulder'
    group=road.users_collection[0]
    group.objects.link(ground)
    top,stations=sample_road(road,w,seam)
    # Cutting a copy avoids changing any frame before the camera rises.
    bm=bmesh.new()
    bm.from_mesh(ground.data)
    unwanted=[p for p in bm.faces if p.index%(w-1)<seam]
    bmesh.ops.delete(bm,geom=unwanted,context='FACES')
    bm.to_mesh(ground.data)
    bm.free()
    ground.data.update()
    stone_obj=make_skin(group,top,stations)
    valley=distant_air(group,terraces,stone_obj,bounds)
    for obj in (ground,stone_obj,valley):
        stats['objects']+=1
        stats['verts']+=len(obj.data.vertices)
        stats['faces']+=len(obj.data.polygons)
    def activate(f):
        active=f>=467.5
        road.hide_render=road.hide_viewport=active
        ground.hide_render=ground.hide_viewport=not active
        stone_obj.hide_render=stone_obj.hide_viewport=not active
        terraces.hide_render=terraces.hide_viewport=active
        valley.hide_render=valley.hide_viewport=not active
    activate(0.)
    return activate
