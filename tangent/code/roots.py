"""Three-lobe supercharger, carburettor, induction and relief valve.
The mating lobe pair is generated from alternating cycloidal flanks.
"""
from metal import *
from power import C,CAM,gear,AXIS

ORIGIN=C+v3(8,-164,130)
PITCH=34.
CENTRES=(ORIGIN+Y*PITCH,ORIGIN-Y*PITCH)
def lobes():
    n=3
    r=PITCH/(n*2)
    curve=[]
    for i in range(n):
        for j in (1,-1):
            base=i*tau/n+(0 if j==1 else pi/n)
            R=PITCH+j*r
            for k in range(25):
                a=pi/n*k/25
                u=R*cos(a)-r*j*cos(a*R/r)
                v=R*sin(a)-r*sin(a*R/r)
                c=Y*(cos(base)*u-sin(base)*v)+Z*(sin(base)*u+cos(base)*v)
                curve.append(c*.986)
    return curve
def rotor(p,c):
    section=lobes()
    p.grid([[c+X*w+q*r for q in section]for w,r in ((-134,.97),(-132,1.),(132,1.),(134,.97))],'alu',True,caps=True,sm=True)
    for a in circle(3):
        u=Y*cos(a+pi/6)+Z*sin(a+pi/6)
        for s in (-1,1):
            p.cyl(c+u*31+X*s*134.2,X,11.51,1.84,'gun',21,.36)
            p.cyl(c+u*31+X*s*135,X,8.7,.52,'void',17)
            p.ring(c+u*31+X*s*135.11,X,10.3,.6,'bright',21,5)
        # Longitudinal sealing lands. Five fine polished edges per lobe.
        for off in (-2.,-1.,0.,1.,2.):
            t=a+pi/6+off*.035
            d=Y*cos(t)+Z*sin(t)
            p.cyl(c+d*44.56,X,.55,261,'shaft',7)
    p.cyl(c,X,11.64,342,'shaft',22,1.71)
    for s in (-1,1):
        p.sleeve(c+X*s*138,X,18,11.69,9,'bronze',27,1.)
        p.ring(c+X*s*140,X,16,1.17,'nickel',25,5)
        p.bolt(c+X*s*171,X*s,12.62,'gun')
def casing(p):
    def outline(r):
        value=[]
        a=m.acos(-PITCH/r)
        for t in lin(-a,a,43)[:-1]:
            value.append(Y*(PITCH+r*cos(t))+Z*(r*sin(t)))
        for t in lin(pi-a,pi+a,43)[:-1]:
            value.append(Y*(-PITCH+r*cos(t))+Z*(r*sin(t)))
        return value
    p.grid([[ORIGIN+X*w+v for v in outline(r)]for w,r in [(-138,51.1),(-138,57),(-133,60),(133,60),(138,57),(138,51.1),(136,48),(-136,48)]],'block',True,True)
    for i in range(10):
        t=pi*.16+i/10.*pi*.84
        if i>=5:t+=pi*.17
        d=Y*cos(t)+Z*sin(t)
        c=ORIGIN+d*59+Y*(PITCH if cos(t)>0 else -PITCH)
        p.box(c,(261.,10.1,8.6),'alu',2.6,R(t,X))
    for x in (-128,-91,91,128):
        p.grid([[ORIGIN+X*(x+offset)+v for v in outline(r)] for offset,r in ((-4,59),(-2.8,64.8),(2.8,64.8),(4,59))],'iron',True)
    for s in (-1,1):
        p.box(ORIGIN+Z*58*s,(148,72,18),'block',4)
        p.cyl(ORIGIN+Z*s*71,Z,41,13,'alu',27,2)
        p.cyl(ORIGIN+Z*s*78,Z,29.6,1.4,'void',27)
def end_plate(p,s):
    c=ORIGIN+X*(147*s)
    p.box(c,(17.4,187,112),'alu',6.3,fillet=14.)
    for y in (PITCH,-PITCH):
        p.sleeve(c+Y*y+X*s*9,X,29.,12.81,12.33,'iron',22,1.38)
        p.cyl(c+Y*y+X*s*19,X,15.7,9.41,'bronze',23,1.44)
        p.ring(c+Y*y+X*s*23,X,11.58,1.21,'gun',19,6)
    for i in (-1,1):
        p.box(c+Y*i*87,(18,20,77),'iron',3.51)
def feed(p):
    # shaft to the front drive with dog coupling
    a=ORIGIN+X*179+Y*PITCH
    p.cyl(a+X*63,X,11.32,129,'shaft',25,1.)
    p.cyl(a+X*88,X,17,32,'bronze',22,1.6)
    for x in (74,103):
        p.cyl(a+X*x,X,21,7,'bright',24,1.41)
    p.sleeve(a+X*161,X,61.1,27,61.4,'block',35,2.9)
    p.sleeve(a+X*193,X,52,31,12,'iron',30,1.63)
    p.cyl(a+X*196,X,37,16,'alu',24,1.16)
    p.bolt(a+X*204,X,16,'gun')
    for t in circle(9):
        p.bolt(a+X*192+(Y*cos(t)+Z*sin(t))*54,X,6.6,'bright')
    p.rod(a+X*158,C+X*326,23,'iron',26,2.)
    for s in (-1,1):
        c=ORIGIN+X*93*s
        p.beam(c-Y*19-Z*40,c+Y*49-Z*93,25,18,'iron',3.)
        p.bolt(c+Y*46-Z*78,Z,11.5,'rim')
def carb(p):
    q=ORIGIN-Z*132
    p.box(q,(103,83,88),'block',11.,fillet=19.)
    p.cyl(q,Z,32.4,118,'iron',23,1.9)
    for z,h,r,mat in [(-57,17,46,'alu'),(-64,8,42,'bronze'),(-77,18,37,'block'),(-91,12,43,'bronze'),(43,11,47,'shaft')]:
        p.cyl(q+Z*z,Z,r,h,mat,30,1.61)
    p.cyl(q-Z*98,Z,31.11,4.21,'void',27,1)
    p.lathe(q+X*71,Z,[(-45,26),(-43,33),(-35,37),(32,37),(36,41),(42,40),(43,21),(52,16)],'brass',36,caps=True)
    p.bolt(q+X*71+Z*52,Z,11.2,'gun')
    for n in (-1,1):
        p.rod(q+Z*n*22+Y*37,q+Z*n*22-Y*57,5.4,'shaft',14)
        p.bolt(q+Z*n*22-Y*58,-Y,8.46,'bronze')
        p.rod(q+Z*n*22-Y*61,q+Z*n*42-Y*61+X*37,4.64,'iron')
    p.tube([q+v3(71,-44,0),q+v3(84,-54,33),q+v3(73,-74,69),q+v3(-4,-83,74),q+v3(-84,-54,97),q+v3(-97,-52,181)],3.6,'tube',8,5)
    p.sphere(q+X*71-Y*32,11,'brass')
def plenum(p):
    # central T and blowoff branch opposite RH bonnet aperture
    a=ORIGIN+Z*164
    p.lathe(a,Z,[(-92,43),(-86,44),(-79,29),(-37,29),(-33,36),(-29,36),(37,36),(43,30),(61,29),(67,33),(82,33)],'alu',35,caps=True)
    for z,r in ((-72,30),(-39,30),(7,37),(43,32),(64,33)):
        p.ring(a+Z*z,Z,r,2.5,'nickel')
    p.cyl(a+Z*55,Z,31.4,15,'gun',30,1.)
    p.spring(a+Z*66,a+Z*114,19.5,2.34,4.3,'piano',7,13)
    p.cyl(a+Z*106,Z,33,14,'alu',28,2.)
    p.cyl(a+Z*98,Z,18,59,'shaft',21,1)
    p.bolt(a+Z*127,Z,13.1,'bronze')
    p.cyl(a+Z*78-Y*37,Y,19,86,'alu',21,1.)
    p.sleeve(a+Z*78-Y*102,Y,22,17,66,'nickel',22,1.22)
    p.cyl(a+Z*78-Y*128,Y,16.8,1.33,'void',21)
    for s in (-1,1):
        # twin polished Y-tree arms reach the two four-cylinder blocks
        pts=[a,a+v3(39*s,0,2),a+v3(126*s,9,-16),a+v3(145*s,49,-16),a+v3(145*s,94,-16)]
        p.tube(pts,24.8,'bright',18,6)
        b=a+v3(145*s,79,-16)
        p.box(b,(173,61,62),'block',12,fillet=26.)
        p.sleeve(b-Y*33,Y,34,22,12,'shaft',24,1.4)
        p.ring(b-Y*39,Y,29,2.7,'nickel')
        for z in (-1,1):
            p.bolt(b-Y*28+X*z*66,-Y,8.3,'bright')
            p.box(b+X*z*58,(31.7,82,63),'alu',6.8)
            p.bolt(b-Y*41+X*z*58,-Y,8.1,'nickel')
        p.tube([b-X*33+Z*29,b-X*11+Z*58,b+X*48+Z*58,b+X*155+Z*81],2.8,'tube',9,4)
def throttle(p):
    c=ORIGIN-Z*77-Y*87
    p.cyl(c,X,3.3,467,'iron',10)
    for s in (-1,1):
        p.cyl(c+X*s*188,X,8.8,17,'brass',13,1.1)
        p.rod(c+X*s*188,c+X*s*168+Z*58,4.6,'bright',11)
    p.spring(c-X*165,c-X*96,8.1,1.4,13,'iron')
    p.rod(c+X*108,c+X*78+Z*33,4.1,'bronze')
    p.rod(c+X*78+Z*33,c+X*14+Z*78,2.2,'rim')

class Blower:
    def __init__(self,rig,groups,stock):
        self.rotors=[]
        self.gears=[]
        for i,c in enumerate(CENTRES):
            j=joint('Rotor '+str(i),c,rig)
            groups['rotor'+str(i)]=j
            p=Part('Cycloidal rotor '+str(i+1),'Roots')
            rotor(p,c)
            self.rotors.append(p.finish(c,j))
            a=c-X*195
            j=joint('Timing wheel '+str(i),a,rig)
            groups['Roots gear'+str(i)]=j
            p=Part('Coupling gear','Roots')
            gear(p,a,X,PITCH,18.,24,'shaft','gun')
            self.gears.append(p.finish(a,j))
        p=Part('Roots • waisted jacket','Roots')
        casing(p)
        groups['blower']=p.finish(rig=rig)
        for s in (-1,1):
            p=Part('Bearing plate','Roots')
            end_plate(p,s)
            a=p.finish(rig=rig)
            groups['blower cap'+str(s)]=a
            for z in (-41,41):
                for y in (-83,-44,0,44,83):
                    stock.stud(a,ORIGIN+v3(157*s,y,z),X*s,6.85,'bright','stud')
        for name,func in (('drive',feed),('Zenith',carb),('manifold',plenum),('throttle',throttle)):
            p=Part(name.capitalize(),'Roots')
            func(p)
            groups[name]=p.finish(rig=rig)
    def set(self,theta):
        self.rotors[0].pose(O,Q(X,theta))
        self.rotors[1].pose(O,Q(X,-theta+pi/3))
        self.gears[0].pose(O,Q(X,theta))
        self.gears[1].pose(O,Q(X,-theta+pi/24))
