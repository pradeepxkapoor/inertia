"""A travelling pressure front in loose gravel and flowers.
The two flowers picked by the thermometer retain the moving cap as their
support until the blue body has completely closed around the engine.
"""
from metal import *
from finish import Finish
from bend import route,center,slope,point,heading,flight,RADIUS,Path
from cape import ground
from meadow import axis,ray,crown,leaf,GOLD,RED,GREEN,IVORY
import botany
import random

def spiral(src,n,rng):
    # A petal has one end fixed to the corolla, a thin, cupped edge and a
    # coarser vein. Each tumble shows a little of both faces to the sun.
    red=rng.random()<.227
    dye=rng.choice(RED if red else GOLD if rng.random()<.94 else IVORY)
    for i in range(n):
        o=v3(rng.gauss(0.,33.),rng.gauss(0.,36.),rng.uniform(-9.,9.)) if i else O
        r=rng.uniform(23.,44.) if red else rng.uniform(19.,38.)
        w=r*(.46 if red else .219)
        base=axis(rng.uniform(-pi,pi));side=Z.cross(base)
        ray(src,o-base*r*.49,base,side,Z,r,w,r*.16,dye,2,.152)

def aggregate():
    rng=np.random.default_rng(3462)
    rr=random.Random(21189)
    x=rng.uniform(-52.,59.,237000)
    v=rng.uniform(-5.2,14.7,len(x))
    edge=route(x,v)[0]
    limit=-.39-.78*rng.random(len(x))**7
    keep=(edge>limit)&(edge<.22)
    x=x[keep];v=v[keep];edge=edge[keep]
    y,z,a=ground(x,v,edge)
    chert=('Pale quartz','Clay','Chert','Aggregate','Porphyry','Dust')
    for name,c in zip(chert,[(.473,.421,.35),(.329,.229,.138),(.081,.082,.079),(.164,.156,.147),(.127,.063,.037),(.378,.305,.212)]):
        Finish(name,c,.781).set('Specular IOR Level',.201)
    grains=Part('Runoff • aggregate','Promontory')
    blades=Part('Fallen petals','Flowers')
    indices=[(0,2,1),(1,2,3),(3,2,4),(4,2,0),(0,1,3,4)]
    for i,(u,w,h,t,d) in enumerate(zip(x,y,z,a,edge)):
        if not -.17<d<.18 and rr.random()<.737:continue
        loc=v3(u,w,h)*1000.
        n=v3(0.,-sin(t),cos(t))
        xdir=axis(rr.random()*tau)
        u=Q(X,t)@xdir
        v=n.cross(u)
        if rr.random()<(.037 if d<.06 else .13):
            dye=rr.choice(RED if rr.random()<.29 else GOLD)
            r=rr.uniform(17.,36.)
            size=r*rr.uniform(.176,.39)
            ray(blades,loc+n*2.,u,v,n,r,size,r*.09,dye,2,.121)
            continue
        scale=rr.uniform(2.1,9.2)*(1.+.72*ease(d,-.063,.147))
        pts=[loc+u*(scale*rr.uniform(.73,1.21)),loc+v*(scale*rr.uniform(.51,.97)),
             loc+n*(scale*rr.uniform(.42,1.12))+u*(scale*.18),loc-u*scale,loc-v*scale*.82]
        grains.geometry(pts,indices,rr.choice(chert),False)
    grains.finish(O)
    blades.finish(O,sharp=48)

def follow(part,p):
    return p.car+p.rot@part.obj.location,p.rot@part.obj.rotation_quaternion

class Lift:
    def __init__(self,rack,fixture,n):
        self.hook=fixture
        self.hit=(221.,232.)[n]
        self.loose=(283.,286.)[n]
        self.offset=(v3(.0085,.04,.027),v3(.009,-.038,.004))[n]
        self.n=n
        rng=random.Random(6028+n)
        p=Path(self.hit)
        rack.set(p)
        centre,rot=follow(fixture,p)
        self.tip=tip=centre+rot@self.offset
        self.rest=rot
        x=tip.x+(.19 if n==0 else -.117)
        v=3.22+sqrt(max(0.,5.235**2-x*x))
        y,z,_=ground(x,v)
        root=v3(x,y,z)
        f=Part('A stem gives way','Flowers')
        mid=root.lerp(tip,.49)+v3(-.029,.029,.079)
        tangent=root.lerp(tip,.807)+v3(-.013,.011,.027)
        f.tube([u*1000. for u in (root,mid,tangent,tip)],1.76,'Vetch',6,4)
        for j in range(7):
            a=mid.lerp(root,.147*j)
            botany.blade(f,a*1000.,axis(j*2.03)*81.+Z*(21.+1.4*j),7.18,'Vetch',j)
        self.base=root
        self.stem=f.finish(root*1000.)
        self.head=botany.cut_flower(n)
        self.orientation=rot
        p=Path(self.loose)
        rack.set(p)
        self.end=p.d
        self.post,self.wash=self.collared(p)
        self.air=V((-.8,.31,-.69)).normalized() if n else V((.27,.85,.21)).normalized()
    def collared(self,p):
        base,q=follow(self.hook,p)
        local=q@self.offset
        # The short remaining stem folds around the nickel tube.
        u=ease(p.f,self.hit,self.hit+9.)
        wiggle=.197*sin((p.f-self.hit)*.337)*u
        spring=.38*sin(pi*ease(p.f,self.hit,self.hit+7.))
        qhead=q@Q(X,wiggle+spring*(-1. if self.n else 1.))@Q(Y,.77*wiggle)@Q(Z,u*(-.381 if self.n==0 else .171))
        return base+local,qhead
    def set(self,p):
        a=p.f-self.hit
        bend=ease(a,.0,8.)*.553+.131*sin(a*.66)*ease(a,.0,3.)*(1.-ease(a,8.,27.))
        breeze=.057*sin(a*.176)*(1.-ease(a,-9.,.0))
        stalk=Q(X,bend)@Q(Z,breeze-.94*bend)
        self.stem.obj.rotation_quaternion=stalk
        if p.f<self.hit:
            x=self.base+stalk@(self.tip-self.base)
            turn=stalk@self.orientation
        elif p.f<self.loose:
            x,turn=self.collared(p)
        else:
            d=min(p.d-self.end,9.6)
            t=d/9.6
            # At first it has the car's speed. Drag wins before it passes
            # the windscreen. Let one head fall either side of the tail.
            move=d*(1.-.75*t+.11*t*t)
            dz=(.41+self.n*.27)*sin(pi*t)-self.post.z*t*t
            x=self.post+v3(move,(1.06 if self.n else -1.51)*ease(t,0.,.79),dz+.033*t)
            turn=Q(self.air,t*15.)@Q(Z,5.72*t)@self.wash
        self.head.obj.location=x
        self.head.obj.rotation_quaternion=turn

class Leaves:
    def __init__(self,release,fixture):
        aggregate()
        botany.paint()
        botany.verge()
        self.flowers=[Lift(release,fixture,n)for n in (0,1)]
        rng=random.Random(69161)
        tray=[]
        for i in range(23):
            p=Part(f'Spent corolla {i:02}','Flowers')
            spiral(p,1+int(rng.random()**1.83*3),rng)
            tray.append(p.finish(O))
        self.loose=[]
        for i in range(323):
            x=0.
            loop=i>199
            if loop:
                x=rng.uniform(1.97,9.37)
                side=-1 if rng.random()<.72 else 1
                t0=side*rng.uniform(1.59,2.18)
                t1=t0-side*rng.uniform(.37,1.67)
                start=x-rng.uniform(1.03,3.57)
                reach=rng.uniform(2.34,5.74)
                dx=rng.uniform(.317,1.72)
                height=rng.uniform(.119,.847)
                h0=(.134 if abs(t0)>1.84 else .023)
            else:
                x=rng.uniform(-46.,44.) if i<158 else rng.uniform(.5,9.64)
                side=-1 if rng.random()<.5 else 1
                t0=side*rng.uniform(.97,2.26)
                t1=t0-side*rng.uniform(-.23,.674)
                start=x-rng.uniform(-.56,2.23)
                reach=rng.uniform(4.83,11.71)
                dx=rng.uniform(.94,3.71)
                height=.062+rng.random()**1.51*.612
                h0=.047 if abs(t0)>2.0 else .013
            skew=rng.uniform(-.38,.38)
            roll=rng.uniform(-pi,pi)
            swivel=V((rng.random(),rng.random(),rng.random())).normalized()
            angle=rng.uniform(4.,19.)
            phase=rng.uniform(-pi,pi)
            source=tray[i] if i<len(tray) else rng.choice(tray).clone()
            k=rng.uniform(.638,1.381)
            source.obj.scale=(k,)*3
            self.loose.append((source.obj,x,t0,t1,start,reach,dx,height,h0,skew,roll,swivel,angle,phase,loop))
    def set(self,p):
        for head in self.flowers:head.set(p)
        for obj,x,t0,t1,start,reach,dx,height,h0,skew,roll,swivel,angle,phase,loop in self.loose:
            u=sat(((p.drift if loop else p.d)-start)/reach)
            k=1.-(1.-u)**1.63
            along=x+dx*k
            up=4.*u*(1.-u)
            spiral=sin(phase+u*10.7)*up
            across=blend(t0,t1,k)+skew*spiral
            z=blend(h0,.011,u)+up*height+.057*up*spiral
            if loop:
                loc,deg=flight(along,across)
            else:
                loc=v3(along,center(along)+across*sqrt(1.+slope(along)**2),.0)
            obj.location=loc+Z*z
            obj.rotation_quaternion=Q(swivel,angle*k)@Q(Z,roll+u*3.17)
