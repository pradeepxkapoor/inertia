"""Botanical plates and gusts on the folded coast.

Flower heads consist of bent ray florets, folded corollas or thin crinkled
cups. Each clump is instanced intact. Two travelling air fronts act on
rooted plants through the native Geometry Nodes field.
"""
from metal import *
from finish import Finish
from bend import route,blend01,flight
from cape import limits,ground
import os

GREEN=('Thyme','Vetch','Dry olive','Marram','Bleached rye')
GOLD=('Quince','Cadmium','Tangerine','Goldenrod')
RED=('Vermilion','Madder')
IVORY=('Oxeye','Cream')

def dye(name,c,rough=.61,passage=.0):
    f=Finish(name,c,rough)
    f.set('Specular IOR Level',.22)
    if passage:
        bs=f.node('BsdfTranslucent')
        f.link((*c,1.),bs,'Color')
        mx=f.node('MixShader')
        f.link(passage,mx,0)
        f.link(f.bs.outputs[0],mx,1)
        f.link(bs.outputs[0],mx,2)
        f.link(mx.outputs[0],f.nodes.get('Material Output'),'Surface')
    return f
def paint():
    for k,c in zip(GREEN,[(.066,.106,.014),(.14,.189,.027),(.259,.229,.042),(.47,.316,.089),(.74,.583,.251)]):
        dye(k,c,.74,.168)
    for k,c in zip(GOLD,[(.991,.581,.019),(.986,.386,.0065),(.965,.166,.0021),(.886,.264,.0035)]):
        dye(k,c,.628,.216)
    for k,c in zip(RED,[(.79,.027,.006),(.57,.006,.004)]):
        dye(k,c,.702,.252)
    for k,c in zip(IVORY,[(.95,.829,.578),(.992,.734,.315)]):
        dye(k,c,.679,.234)
    dye('Ochre',(.54,.182,.011),.623,.097)
    dye('Pollen',(.977,.599,.047),.627)
    dye('Pistil',(.029,.014,.0025),.726)

def axis(a):return v3(cos(a),sin(a),0.)
def leaf(p,a,d,bend,width,dye,detail):
    tang=V((-d.y,d.x,.0)).normalized()
    c=a+d*.53+Z*bend
    w=tang*width
    tip=a+d
    if detail>0:
        p.geometry([a,c-w,c+w,tip],[(0,1,2),(2,1,3)],dye)
    else:p.geometry([a-w,a+w,tip],[(0,2,1)],dye)
def stalk(p,a,h,bow,rng,c,detail):
    tip=a+h*Z+bow
    mid=a+(h*.52)*Z+.23*bow
    if detail==2:
        p.grid([[o+axis(t)*r for t in circle(4)] for o,r in ((a,2.3),(mid,1.53),(tip,1.24))],c,True)
    else:
        v=axis(rng.random()*tau)*1.86
        p.geometry([a-v,a+v,mid-v,mid+v,tip-v,tip+v],[(0,1,3,2),(2,3,5,4)],c)
    for i in range((1,3,6)[detail]):
        f=rng.uniform(.19,.78)
        root=a.lerp(mid,2*f) if f<.5 else mid.lerp(tip,2*f-1.)
        leaf(p,root,axis(i*2.087+rng.random())*rng.uniform(19.,43.)+Z*rng.uniform(11.,51.),11.,4.56,rng.choice(GREEN[:3]),detail)
    return tip

def ray(p,c,u,v,n,r,w,h,dye,detail,ruffle=.07):
    # The centre rib of each ray sits low and the notched outer lip folds up.
    a=c+u*(r*.46)+n*(h*.42)
    b=c+u*r+n*h
    if detail==2:
        g=n*(r*ruffle)
        p.grid([[c-v*w*.16,c,c+v*w*.16],[a-v*w+g,a-g*.42,a+v*w+g*.8],
                [b-v*w*.87-u*r*.086+g*.86,b-g*.17,b+v*w*.83-u*r*.112+g*.56]],dye,flip=True)
    else:
        p.geometry([c,a-v*w,b-v*w*.68-u*r*.074,b+v*w*.91,a+v*w],
            [(0,1,4),(1,2,3,4)],dye)
def crown(p,o,kind,detail,rng):
    poppy=kind==2
    daisy=kind==3
    c=rng.choice(RED if poppy else IVORY if daisy else GOLD[1:] if kind==1 else GOLD[:2])
    other=rng.choice(RED if poppy else IVORY if daisy else GOLD[2:] if kind==1 else GOLD[1:3])
    r=rng.uniform(22.,39.)*(.67 if daisy else 1.19 if poppy else 1.)
    a,b=axis(rng.random()*tau),axis(rng.random()*tau)
    n=(Z+.52*a+.38*b).normalized()
    u,v,_=plane(n)
    centre='Pistil' if poppy else 'Pollen' if daisy else 'Ochre'
    if not detail:
        m=8 if poppy else 12
        ring=[o+n*r*.13+(u*cos(q)+v*sin(q))*r*rng.uniform(.66,1.)+n*rng.uniform(0.,r*.29) for q in circle(m)]
        p.geometry([o,*ring],[(0,j+1,(j+1)%m+1) for j in range(m)],c)
        p.geometry([o+n*r*.29,*(o.lerp(pt,.33)+n*r*.188 for pt in ring[::2])],[(0,j+1,(j+1)%(m//2)+1) for j in range(m//2)],centre)
        return
    rows=1 if daisy or poppy or detail==1 else 3
    for i in range(rows):
        count=(6 if poppy else 15 if daisy else 13-i*3) if detail==2 else (5 if poppy else 10)
        for j,t in enumerate(circle(count)):
            a=t+.51*i+rng.uniform(-.083,.083)
            x=u*cos(a)+v*sin(a)
            y=v*cos(a)-u*sin(a)
            width=r*(.598 if poppy else .143 if daisy else .252)*(1.-.18*i)
            height=r*(rng.uniform(.26,.83) if poppy else rng.uniform(-.14,.26) if daisy else rng.uniform(.11,.39)+i*.19)
            ray(p,o,x,y,n,r*(1.-.214*i)*rng.uniform(.88,1.12),width,height,c if rng.random()<.774 else other,detail,.175 if poppy else .093)
    p.sphere(o+n*r*(.11 if daisy else .14 if poppy else .29),r*.212,centre,6,4)
    if detail==2:
        for t in circle(9 if poppy else 7):
            p.sphere(o+n*r*(.21 if poppy else .15 if daisy else .33)+(u*cos(t)+v*sin(t))*r*.232,r*.059,'Pistil' if poppy else rng.choice(('Pollen','Ochre')),4,3)

def clump(index,detail,kind,rng,library):
    p=Part(f'{index:02d} • '+('Calendula','Marigold','Poppy','Daisy','Marram','Rye')[kind],'Flowers')
    n=0 if kind>=4 else (5,4,2)[detail]
    for i in range(n):
        root=axis(2.25*i+rng.uniform(-.7,.7))*rng.uniform(19.,96.)
        h=rng.uniform(139.,299.)*(1.19 if kind==2 else 1.)
        bow=axis(rng.random()*tau)*rng.uniform(12.,61.)
        top=stalk(p,root,h,bow,rng,rng.choice(GREEN[:3]),detail)
        crown(p,top,kind,detail,rng)
    blades=(9,15,15)[detail] if kind<4 else (18,27,32)[detail]
    for i in range(blades):
        a=axis(rng.random()*tau)
        root=axis(rng.random()*tau)*rng.uniform(4.,91.)-Z*8.
        h=rng.uniform(67.,206.)*(1.31 if kind>=4 else .86)
        reach=rng.uniform(38.,130.)
        tip=a*reach+Z*h
        dye=rng.choice(GREEN[:3] if kind<4 else GREEN if kind==4 else GREEN[1:])
        leaf(p,root,tip,rng.uniform(19.,53.),rng.uniform(1.32,4.73) if detail else 7.1,dye,detail)
        if kind==5 and i%4==0:
            head=root+tip
            straw=rng.choice(GREEN[3:])
            leaf(p,head,(a*.33+Z)*rng.uniform(29.,66.),4.,3.1,straw,detail)
            if detail:
                for j in range(4):
                    leaf(p,head+Z*9.5*j,axis(tau*rng.random())*7.+Z*19.,.7,1.12,straw,0)
    obj=p.finish(O,sharp=56).obj
    library.objects.link(obj)
    getcoll('Flowers').objects.unlink(obj)

def plant(points,library,types,lean,size,rig,front,air):
    mesh=b.data.meshes.new('Root system')
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set('co',np.ascontiguousarray(points,'f').ravel())
    for nm,a in (('Lodging',lean),('Spread',size)):
        at=mesh.attributes.new(nm,'FLOAT_VECTOR','POINT')
        at.data.foreach_set('vector',np.ascontiguousarray(a,'f').ravel())
    at=mesh.attributes.new('Summer','INT','POINT')
    at.data.foreach_set('value',np.ascontiguousarray(types,'i').ravel())
    mesh.update()
    root=link('Marigolds • wind field',mesh,'Flowers')
    g=b.data.node_groups.new('Warm sirocco','GeometryNodeTree')
    for way in ('INPUT','OUTPUT'):
        g.interface.new_socket(name='Geometry',in_out=way,socket_type='NodeSocketGeometry')
    def node(name,x,y):
        r=g.nodes.new(name)
        r.location=(x*205.,y*204.)
        return r
    def set(n,port,x):
        if isinstance(x,b.types.NodeSocket):g.links.new(x,n.inputs[port])
        else:n.inputs[port].default_value=x
    def attr(nm,y,kind='FLOAT_VECTOR'):
        k=node('GeometryNodeInputNamedAttribute',0,y)
        k.data_type=kind
        set(k,'Name',nm)
        return k.outputs['Attribute']
    def calc(op,x,y,i,j):
        w=node('ShaderNodeMath',i,j);w.operation=op
        set(w,0,x);set(w,1,y)
        return w.outputs[0]
    def locate(obj,y):
        w=node('GeometryNodeObjectInfo',0,y)
        set(w,'Object',obj)
        return w.outputs['Location']
    def vec(x,y,z,i,j):
        w=node('ShaderNodeCombineXYZ',i,j)
        set(w,0,x);set(w,1,y);set(w,2,z)
        return w.outputs[0]
    def split(q,i,j):
        w=node('ShaderNodeSeparateXYZ',i,j)
        set(w,0,q)
        return w.outputs
    entry=node('NodeGroupInput',10,4)
    end=node('NodeGroupOutput',15,3)
    types=node('GeometryNodeCollectionInfo',9,3.2)
    set(types,'Collection',library)
    set(types,'Separate Children',True)
    set(types,'Reset Children',True)
    scatter=node('GeometryNodeInstanceOnPoints',13,3.4)
    set(scatter,'Points',entry.outputs[0])
    set(scatter,'Instance',types.outputs[0])
    set(scatter,'Pick Instance',True)
    set(scatter,'Instance Index',attr('Summer',4,'INT'))
    set(scatter,'Scale',attr('Spread',3))
    set(end,0,scatter.outputs[0])
    slope,yaw,freq=split(attr('Lodging',2),1,2)
    phase,pulse,_=split(locate(air,.2),1,.2)
    pos=node('GeometryNodeInputPosition',0,-1.5).outputs[0]
    field=node('ShaderNodeVectorMath',1,-1.5)
    field.operation='DOT_PRODUCT'
    set(field,0,pos);set(field,1,(-1.63,.68,.54))
    timed=calc('ADD',freq,phase,2,1)
    timed=calc('ADD',timed,field.outputs['Value'],3,1)
    gust=calc('SINE',timed,0.,4,1)
    gust=calc('MULTIPLY',gust,.115,5,1)
    def rush(obj,j):
        w=node('ShaderNodeVectorMath',1,j)
        w.operation='DISTANCE'
        set(w,0,pos);set(w,1,locate(obj,j))
        q=calc('SUBTRACT',3.62,w.outputs['Value'],2,j)
        q=calc('MAXIMUM',q,0.,3,j)
        return calc('MULTIPLY',q,q,4,j)
    slip=rush(rig,-2.4)
    push=calc('MULTIPLY',rush(front,-4.),pulse,5,-4.)
    drag=calc('MAXIMUM',slip,push,6,-3.)
    bend=calc('MULTIPLY',drag,.149,7,-3.)
    sway=calc('ADD',bend,gust,8,-1.)
    lean=calc('ADD',slope,calc('MULTIPLY',gust,.47,7,1.2),8,1.2)
    base=vec(lean,sway,.0,9,.53)
    twist=vec(0.,0.,yaw,9,-1.)
    def rot(q,j):
        w=node('FunctionNodeEulerToRotation',10,j)
        set(w,0,q)
        return w.outputs[0]
    rotate=node('FunctionNodeRotateRotation',11,.54)
    rotate.rotation_space='LOCAL'
    set(rotate,'Rotation',rot(base,.54))
    set(rotate,'Rotate By',rot(twist,-1.))
    set(scatter,'Rotation',rotate.outputs[0])
    root.modifiers.new('Bending in the slipstream','NODES').node_group=g
    return root

def roots(rig,front,air):
    rng=random.Random(6282)
    library=b.data.collections.new('Coastal flora • specimen trays')
    variants=2
    for detail in range(3):
        for kind in range(6):
            for i in range(variants):clump(len(library.objects),detail,kind,rng,library)
    seed=np.random.default_rng(661736)
    x=seed.uniform(-64.,71.,317000)
    v=seed.uniform(-9.,25.,len(x))
    lo,hi=limits(x)
    edge=route(x,v)[0]
    keep=(edge>.113+.16*seed.random(len(x)))&(v>lo+.041)&(v<hi-.074)
    x,v,edge=(k[keep]for k in (x,v,edge))
    a=np.sin(1.21*x+.82*v+.87*np.sin(2.67*v))*.37+.32*np.cos(2.14*v+1.29*np.sin(1.93*x))+.18*np.cos(5.3*x+4.27*v)+.11*np.sin(7.2*v-6.4*x)
    bands=np.cos(3.47*v-1.27*x)+.38*np.sin(3.62*x+1.37*v)
    # Untrimmed patches alternate between warm saffron, red and green.
    density=(.43+.26*blend01(a,-.46,.14)+.125*np.maximum(bands,.0))
    density*=1.-.57*blend01(np.abs(x),20.,50.)-.26*blend01(v,11.,18.)
    density*=float(os.environ.get('PLANTING','1'))
    keep=seed.random(len(x))<density
    x,v,a,bands,edge=(k[keep] for k in (x,v,a,bands,edge))
    y,z,tilt=ground(x,v,edge)
    points=np.stack((x,y+.022*np.sin(tilt),z-.022*np.cos(tilt)),axis=-1)
    det=np.where((np.abs(x)<22.)&(v<10.),1,0)
    det=np.where(((edge<.57)&(np.abs(x)<44.))|((np.abs(x)<6.)&(v<5.)),2,det)
    style=a+.17*seed.uniform(-1.,1.,len(x))
    kind=np.where(style<-.61,4,np.where(style<-.19,5,np.where(bands>.59,1,0)))
    kind=np.where((bands<-.94)&(a<.28),2,kind)
    kind=np.where(seed.random(len(x))<.048,3,kind)
    kind=np.where(seed.random(len(x))<.24,seed.choice(np.array([0,0,1,2,4,5]),len(x)),kind)
    types=(det*6+kind)*variants+seed.integers(0,variants,len(x))
    lean=np.stack((tilt+seed.normal(0.,.098,len(x)),seed.random(len(x))*tau,seed.normal(0.,.35,len(x))),axis=-1)
    width=seed.uniform(.74,1.43,len(x))+.21*(det==0)
    h=width*seed.uniform(.81,1.3,len(x))*(.57+.43*blend01(edge,.12,.8))*(1.+.26*a)
    patch=blend01(x,.0,.48)*(1.-blend01(x,2.46,2.91))*blend01(v,6.49,7.38)
    h*=1.-.621*patch
    sizes=np.stack((width,width,h),axis=-1)
    keep=patch<.982
    sizes,points,det,types,lean=(k[keep] for k in (sizes,points,det,types,lean))
    print('Meadow',len(points),'clumps',np.bincount(det),flush=True)
    return plant(points,library,types,lean,sizes,rig,front,air)

class Meadow:
    def __init__(self,rig):
        paint()
        self.stream=link('Pressure wave • curve',None,'Motion')
        self.time=link('Air • phase and strength',None,'Motion')
        self.root=roots(rig.obj,self.stream,self.time)
    def set(self,p):
        self.stream.location=flight(p.drift+.82)[0]+Z*.31
        self.time.location=(p.progress*.28+p.f*.023,p.release,.0)
