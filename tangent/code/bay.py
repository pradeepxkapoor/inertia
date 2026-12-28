"""What remains in the car when its engine is gone."""
from metal import *
from frame import framepoint,width,height
from coach import P
from motion import spill,radians3
from hardware import Stock

def hose(p,points,r,mat='boot',fitting='bright',bands=True):
    p.tube(points,r,mat,n=12,steps=5)
    for i,j in ((0,1),(-1,-2)):
        c=V(points[i])
        n=(c-V(points[j])).normalized()
        p.sleeve(c,n,r*1.3,r*.81,r*2.1,fitting,14,.29)
        p.sleeve(c+n*r,n,r*1.55,r*.79,r*1.19,'brass',6,min(.82,r*.12))
        p.cyl(c+n*(r*.90),n,r*.78,r*.31,'void',12)
        if bands:
            p.ring(c-n*1.25*r,n,r*1.01,r*.21,'rim',13,5)
            p.ring(c-n*1.81*r,n,r*1.01,r*.21,'gun',13,5)

def bulkhead(p):
    # The scuttle has a return lip seated inside the hand-beaten body.
    x=3
    rs=[P(x,t,s,-6)for s in (-1,1) for t in (lin(218,1000,42)if s<0 else lin(989,218,42))]
    p.plate((x,0,0),Y,Z,[(a.y,a.z) for a in rs],6.2,'blued')
    p.tube(rs,4.83,'alu',9)
    for a in rs[2::4]:
        p.screw(a+X*4.-Y*a.y*.032-Z*(a.z-550)*.024,X,4.6,'bright')
    for y in (-297,-126,116,274):
        p.beam((8,y,416),(8,y,813-abs(y)*.24),13,13,'iron',2.8,X)
        for z in lin(472.,786.-abs(y)*.24,4):
            p.bolt((15,y,z),X,6.4,'rim')
    # Magneto, lead comb and rear face of the instrument heads.
    c=v3(7,0,815)
    p.lathe(c,X,[(0,81),(6,82),(12,76),(28,72),(32,68),(63,67),(69,62),(72,61)],'gun',48,caps=True)
    p.cyl(c+X*79,X,44,16,'iron',31,2.15)
    p.cyl(c+X*97,X,21,38,'bronze',24,2.1)
    p.cyl(c+X*118,X,16,13,'shaft',24,1.6)
    p.cyl(c+X*123,X,9.41,4,'void',19)
    for a in circle(8):
        d=Y*cos(a)+Z*sin(a)
        p.cyl(c+X*55+d*62,X,9.28,29,'bakelite',15,.83)
        p.sleeve(c+X*72+d*62,X,6.3,4.2,8,'brass',14)
        p.bolt(c+X*79+d*39,X,5.8,'rim')
        p.cyl(c+X*76+d*62,X,3.9,.7,'void',12)
    for i,(y,z,r) in enumerate(((-171,813,52.),(-245,718,36.),(174,837,45.),(224,737,38.))):
        q=v3(7.,y,z)
        p.cyl(q+X*7,X,r,17,'iron',29,1.8)
        p.cyl(q+X*15,X,r*.84,13,'gun',22,1.5)
        p.ring(q+X*21,X,r*.72,1.41,'bronze',19)
        p.bolt(q+X*20,X,11.1,'brass')
        p.tube([q+X*21,q+X*42,q+v3(52,24,-45),q+v3(54,28,-132),
                v3(34,y*.84,564),v3(34,y*.79,515)],3.2,'tube',n=8,steps=5)
        for j in range(3):
            a=j*tau/3+i
            p.screw(q+X*16+(Y*cos(a)+Z*sin(a))*r*.91,X,3.8,'rim')
    for s in (-1,1):
        p.box((16,s*237,528),(15,155,117),'block',3.1,fillet=11)
        p.box((27,s*237,525),(12,116,81),'piano',2.1,fillet=12)
        for dy in (-61,61):
            for dz in (-45,45):p.bolt((25,s*237+dy,528+dz),X,5.8,'bright')
        for y in lin(-35,35,4):p.cyl((36,s*237+y,529),X,6.,16.,'brass',9,1.)
    # Stepped rear pressure vessel and hand-pump pipe.
    c=v3(68,256,627)
    p.cyl(c,Z,45,139,'iron',32,6.)
    for d in (-53,47):
        p.sleeve(c+Z*d,Z,48.,44.6,13.5,'brass',25,.9)
        p.box(c+Z*d-X*41,(42,77,14),'bronze',4)
    p.cyl(c+Z*71,Z,33,9,'rim',26,1.33)
    p.bolt(c+Z*76,Z,18.,'bronze')
    p.bolt(c-Z*68,-Z,11,'bright')
    hose(p,[c-Z*76,c-Z*147,c+v3(46,-7,-188),c+v3(96,-33,-232),c+v3(92,-47,-271)],5.7,'tube','bronze')
    # Distinctive high cross shaft for the throttle linkage.
    p.cyl((106,24,492),Y,5.6,441,'shaft',11)
    for y in (-168,-117,205):
        c=v3(106,y,492)
        p.sleeve(c,Y,9.8,5.68,18,'bronze',17)
        p.beam(c,c+X*37+Z*48,6.27,9.69,'shaft',1.58,Y)
        p.bolt(c+X*37+Z*48,-Y,6.43,'nickel')
    p.rod((105,-164,488),(13,-168,421),3.6,'gun')

def crossbracing(p):
    # Four engine bearers with bolted rubber seats and triangular gussets.
    for x in (273.,765.):
        for s in (-1,1):
            n=Y*s
            a=framepoint(x,s)
            c=v3(x,(275 if x<500 else 217)*s,358)
            p.box(c-Z*6,(83,67,16),'gun',2.4)
            p.box(c+Z*6,(84,57,11),'boot',1.68)
            p.sleeve(c+Z*13,Z,19,10.53,5.,'bright',21,.89)
            p.cyl(c+Z*15,Z,10.26,1.34,'void',19)
            p.box(a-n*19,(95,8,84),'iron',2.18)
            for dx in (-34,34):
                p.plate(c+X*dx,n,Z,[(-21,-13),(20,-13),(20,-58),(12,-63),(-24,-25)],6.,'block',2)
                for dz in (14,-23):
                    p.bolt(a-n*24+X*dx+Z*dz,-n,8.5,'alu')
                p.screw(c+X*dx+Z*9,Z,4.8,'rim')
    # Radiator stay rods taper towards brass clevises. Below, the old
    # aluminium catch tray shows longitudinal beads of pressed metal.
    for s in (-1,1):
        a=v3(33,s*317,531)
        z=v3(986,s*180,443)
        n=(a-z).normalized()
        p.rod(a,z,5.3,'shaft',11,1.)
        for q in (a,z):
            p.cyl(q,n,8.91,38,'bronze',12,1.)
            p.bolt(q+Z*7,Z,7.1,'bright')
            p.box(q-Z*10,(32,38,19),'blued',3.)
        aChange=(z-a).normalized()
        q=a+aChange*136
        p.cyl(q,aChange,12.1,44,'bright',6,.9,False)
        for i in (-1,1):p.nut(q+aChange*i*25,aChange,9.9,'bronze')
        for k in range(3):
            first=v3(24,s*(226+17*k),344)
            hose(p,[first,first+X*111,v3(362,s*(227+12*k),342),v3(558,s*(192+12*k),311),
                    v3(875,s*(177+9*k),352),v3(968,s*(169+9*k),410)],4.6,'tube' if k!=1 else 'boot','alu')
        p.tube([v3(x,s*144,265+16*ease(x,555,920))for x in lin(74,942,17)],6.7,'blued',9)
        for x in lin(113,901,12):p.screw((x,s*141,268+16*ease(x,555,920)),Z,4.7,'rim')
    p.box((507,0,249),(785,344,14),'gun',4.6,fillet=24)
    for y in lin(-102,102,7):
        p.rod((161,y,257),(837,y,257),4.3,'iron',7)
    for x in lin(174,861,6):
        p.box((x,0,258),(22,274,14),'blued',3)
        for y in (-110,110):p.bolt((x,y,264),Z,5.8,'rim')
    c=v3(145,0,407)
    p.cyl(c,X,51,15,'rim',29,1.7)
    p.cyl(c+X*9,X,42,12,'gun',29,1.24)
    p.cyl(c+X*21,X,19,48,'shaft',19,.8)
    for a in circle(12):
        p.cyl(c+X*33+(Y*cos(a)+Z*sin(a))*18,X,2.41,24.,'iron',7)
    for a in circle(8):
        p.bolt(c+X*10+(Y*cos(a)+Z*sin(a))*41,X,5.67,'bright')

class Bridge:
    def __init__(self,rig):
        p=Part('Firewall • instruments and magneto','Frame')
        bulkhead(p)
        crossbracing(p)
        p.finish(rig=rig)
        self.loose=[]
        self.stock=Stock()
        # Four formed lines preserve an intermittent bridge between routes.
        for i,(points,r,mat,weight,ang) in enumerate((
            ([(102,227,529),(169,226,516),(242,185,499),(401,150,515),(605,111,515),(612,85,506)],7.1,'tube',.43,(27,-13,52)),
            ([(974,157,669),(937,139,672),(854,128,649),(814,124,554),(812,99,551)],11.1,'boot',.68,(-42,13,17)),
            ([(115,-248,531),(197,-265,523),(296,-233,480),(313,-221,454),(322,-202,407)],5.3,'tube',.31,(51,19,-27)),
            ([(23,115,675),(103,116,679),(174,124,655),(315,95,612),(430,113,574),(607,75,587),(621,48,617)],4.2,'tube',.60,(-32,36,42)))):
            p=Part('Formed line '+str(i+1),'Services')
            hose(p,points,r,mat,'bright')
            for a in points[1:-1]:
                p.cyl(a,X,r+1.43,8.91,'bright',14)
                p.ring(a,X,r+1.61,1.01,'iron',13,5)
            o=p.finish(rig=rig)
            self.loose.append((o,weight,ang))
            for a in (points[1],points[-2]):
                self.stock.stud(o,a,Z,r*.85,'rim','short')
                for kind in ('tab','ring','lockwire'):self.stock.add(o,V(a)+Z*11,Z,r,kind,'bronze')
    def set(self,path):
        for i,(p,w,angles) in enumerate(self.loose):
            u=spill(path.f,225+i*5,354+i*9)
            path.depart(p,w*min(1.,u),v3(168+34*i,-89+28*i,423+207*sin(i*2.45))*u,radians3(angles,u))
        for fast in self.stock.all:
            i=fast.id
            u=spill(path.f,233+5*sin(i),374+21*cos(i))
            fast.part.pose(v3(167*cos(i*3.1),337*sin(2.1*i),178*cos(1.3*i))*u,Q(Y,u*(5+sin(i)))@fast.rotation)
