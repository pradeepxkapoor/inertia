"""35 B • cranktrain and overhead cam. Coordinates from centre of crank.

The two iron blocks each carry four 60 mm bores. Each piston has a 100 mm
travel, line of stroke through its own crankpin and a 180 mm connecting rod.
The 1929 cross section, not the silhouette of a modern motor, guided the
architecture here. Clearances and lesser dimensions are interpretations.
"""
from metal import *

C=v3(526,0,402)
XPOS=(244.,178.,112.,46.,-46.,-112.,-178.,-244.)
AXIS=tuple(C+X*x for x in XPOS)
ORDER=(1,5,2,6,3,7,4,8)
PHASES=tuple(ORDER.index(k+1)*pi*.5 for k in range(8))
R=50.;L=180.
CAM=C+Z*412
VALVE_LIFT=7.6
WET='piano'
def tdc(theta):
    y=-R*sin(theta)
    z=R*cos(theta)
    pin=z+sqrt(L**2-y*y)
    return y,z,pin,m.asin(y/L)
def lift(theta,intake):
    a=(theta-(2*pi if intake else pi))%(4*pi)
    return VALVE_LIFT*sin(a)**2 if a<pi else 0.
def gear(p,c,n,r,h,z,mat='shaft',ring='gun',inner=0,phase=0,hub=True,stud=True):
    # Machined timing wheels. Root spaces and narrow polished flanks.
    u,w,d=plane(n)
    per=tau/z
    row=[]
    depth=r*2.12/z
    root=r-depth*.57
    tip=r+depth*.44
    for j in range(z):
        for f,a in ((-.5,root),(-.335,root),(-.275,root+depth*.18),(-.167,tip),(.167,tip),(.275,root+depth*.18),(.335,root)):
            theta=(j+f)*per+phase
            row.append((u*cos(theta)+w*sin(theta))*a)
    if inner==0:
        p.grid([[c+d*a+q for q in row]for a in (-h*.5,h*.5)],mat,True,sm=False,caps=True)
    else:
        cut=[q.normalized()*inner for q in row]
        p.grid([[c+d*a+q for q in pts]for a,pts in [(-h*.5,cut),(-h*.5,row),(h*.5,row),(h*.5,cut)]],mat,True,True,sm=False)
    if hub:
        p.sleeve(c,d,r*.41,r*.196,h+2.6,ring,26,.54)
        p.cyl(c,d,r*.20,h+4,mat,20,.5)
    for s in (-1,1):
        p.ring(c+n*s*h*.5,n,r*.82,.69,ring,32,5)
        if stud:
            for a in circle(7):
                p.cyl(c+d*s*(h*.5+.13)+(u*cos(a)+w*sin(a))*r*.585,d,r*.105,.29,'void',10)
def web(p,c,angle0):
    a=Y*cos(angle0)+Z*sin(angle0)
    step=X.cross(a)
    # A turned web and oil catcher groove
    p.cyl(c,X,79.1,14.2,'iron',49,1.66)
    p.cyl(c-a*19.3,X,53.6,17.1,'wet',37,1.11)
    for s in (-1,1):
        p.ring(c+X*(s*7.1),X,72.8,1.3,'shaft',42,6)
        p.ring(c+X*(s*7.1),X,69.05,1.2,'wet',42,6)
        p.cyl(c+a*R,X,24.,18.2,'shaft',27,1.7)
        p.bolt(c+X*s*9.45-a*49,X*s,6.84,'bright','iron',orient=step)
        for j in (-1,1):p.cyl(c+X*s*9.74+step*33*j-a*29,X,4.61,1,'void',10)
def roller(p,c,n,r,t,count,length,mat='shaft',inner=True):
    u,v,d=plane(n)
    p.sleeve(c,n,r+t+3.8,r+t,length+1.4,'piano',38,.48)
    if inner:p.sleeve(c,n,r-t,r-t-3.5,length+1.3,'bright',38,.43)
    for i,a in enumerate(circle(count)):
        axis=u*cos(a)+v*sin(a)
        p.cyl(c+r*axis,d,t,length,mat,10,.49)
        if i%2:
            for k in (-1,1):p.cyl(c+r*axis+d*k*length*.5,d,t*.31,.6,'gun',6)
    for k in (-1,1):p.ring(c+d*k*length*.45,d,r+t*.73,.82,'bronze',43,5)
def balls(p,c):
    # Four main ball races. At the centre two share the broad oil keeper.
    p.sleeve(c,X,43.4,39.98,13.1,'piano',39,.71)
    p.sleeve(c,X,28.29,24.34,13.2,'shaft',37,.51)
    for a in circle(15):
        q=Y*cos(a)+Z*sin(a)
        p.sphere(c+q*34.1,5.76,'bright',12,7)
    for side in (-1,1):
        p.ring(c+X*5.48*side,X,34.1,.92,'bronze',39,5)
        p.ring(c+X*6.54*side,X,41.9,.71,'shaft',42,5)
def crank(p):
    # Segmented main journals leave the swept volume of each big end clear.
    journals=[-327.5]
    for h in sorted(XPOS):journals.extend((h-20,h+20))
    journals.append(327.5)
    for a,d in zip(journals[::2],journals[1::2]):
        p.rod(C+X*a,C+X*d,24.,'shaft',32,.83)
    for i,x in enumerate(AXIS):
        # crankpin offset in the plane perpendicular to the shaft
        a=pi*.5-PHASES[i]
        unit=Y*cos(a)+Z*sin(a)
        for s in (-1,1):
            web(p,x+X*s*20,a)
        p.cyl(x+unit*R,X,19.7,39,'bright',24,1.)
    for d in (-285,-7.51,7.51,285):balls(p,C+X*d)
    for d in (-145,145):
        roller(p,C+X*d,X,32.17,4.41,16,8.81)
    p.sleeve(C,X,46,43.53,24.8,'gun',35,.87)
    for t in circle(8):
        u=Y*cos(t)+Z*sin(t)
        p.bolt(C+u*46,u,7,'rim')
    p.lathe(C,X,[(-368,20),(-364,31),(-341,35),(-339,64),(-334,64),
        (-331,48),(-328,26),(-302,26)],'shaft',38,caps=True)
    p.lathe(C,X,[(282,25),(298,25),(303,28),(326,27),(331,35),(348,35),
        (354,16),(393,16)],'bright',30,caps=True)
    gear(p,C+X*367,X,32,15,20,'iron','bronze')
    p.bolt(C+X*393,X,13.8,'bright')

def rod(p,c):
    # I-section con rod centred on the lower pin. Length measured between pins.
    roller(p,c,X,24.7,4.65,15,18.2,inner=False)
    p.sleeve(c,X,35.4,32.1,21.1,'gun',42,.54)
    p.sleeve(c,X,32.3,30.5,22.31,'rim',42,.4)
    p.sleeve(c+Z*L,X,14.5,9.17,24,'iron',31,.63)
    p.sleeve(c+Z*L,X,10.62,8.9,25.7,'bronze',27,.5)
    p.plate(c,Y,Z,[(-21,25),(-15,42),(-9,142),(-12,173),(12,173),(8,143),(15,44),(20,27)],7.4,'shaft',4)
    for s in (-1,1):
        q=Y*s
        p.tube([c+q*22+Z*24,c+q*13+Z*49,c+q*9+Z*131,c+q*9.7+Z*169],4.69,'iron',9,4)
        p.box(c+q*31,(19,12,13),'iron',1.7)
        p.bolt(c+q*31-Z*12,-Z,6.81,'bright','bronze',28)
        p.nut(c+q*31+Z*11,Z,6.11,'gun')
def piston(p,c):
    # Short skirt, bronze gudgeon pin, three independently modelled rings.
    profile=[(-30,27.2),(-30,29.1),(-29.1,29.81),(8,29.82),(9,28.6),(10.9,28.6),
             (11,29.7),(15.5,29.7),(16,27.8),(18,27.8),(18.4,29.7),(20.7,29.7),
             (21,27.8),(23,27.8),(23.51,29.7),(27,29.7),(28,28.8),(28.2,21.5),(27.45,20),(27.26,.63),(21.8,.63),(21.8,24.5),(13,25.2),(-28.5,25.7)]
    p.lathe(c,Z,profile,['wet','alu','skirt','wet','wet','wet','stain','wet','wet','wet','stain','wet','wet','wet','stain','carbon','carbon','carbon','carbon','carbon','wet','wet','wet','wet'],56,True)
    for d in (9.9,17.,22.1):
        p.sleeve(c+Z*d,Z,29.92,28.2,1.58,'wet' if d!=17 else 'iron',55,.23)
    p.cyl(c,X,8.83,57.3,'bright',22,.71)
    for s in (-1,1):
        p.sleeve(c+X*s*27.5,X,10.,7.8,5.1,'iron',22,.41)
        p.cyl(c+X*s*30,X,7.98,1.19,'piano',24,.3)
        p.ring(c+X*s*30.62,X,5.9,.67,'bright',18,5)
        p.cyl(c+X*s*30.81,X,4.41,.45,'void',16)
    for theta in circle(14):
        d=Y*cos(theta)+X*sin(theta)
        p.cyl(c+d*29.78+Z*4.5,d,1.9,.52,'void',9)
    p.cyl(c+Z*27.8,Z,11.73,.64,'carbon',22,.23)
    p.cyl(c+Z*28.3,Z,4.26,.79,'stain',8)
def camshaft(p):
    p.cyl(CAM,X,11.4,680,'shaft',23,.49)
    for index,c in enumerate(AXIS):
        for j,offset in enumerate((-13,0,13)):
            center=c+Z*412+X*offset
            phase=-pi/2-.5*(PHASES[index]+(1.5 if j==1 else 2.5)*pi)
            lobe=[]
            for a in circle(31):
                r=17.+VALVE_LIFT*max(0,cos(a-phase))**4
                lobe.append((Y*cos(a)+Z*sin(a))*r)
            p.grid([[center+q+X*w for q in lobe] for w in (-4.81,4.81)],'iron',True,caps=True)
            p.ring(center+X*4.82,X,14.5,.45,'bronze',20,5)
        if index in (0,2,4,6):
            p.cyl(c+X*31+Z*412,X,16.3,18.71,'bright',22,.94)
    p.cyl(CAM+X*304,X,18,71,'rim',21,1.1)
    # stepped bevel section and drive at nose
    gear(p,CAM+X*315,X,42,14,30,'iron','bronze')
    gear(p,CAM-X*309,X,27,14,18,'shaft','gun')
    p.cyl(CAM-X*360,X,13.59,134,'iron',21,2.)
    p.cyl(CAM-X*417,X,25.42,27,'bronze',20,2.5)
    p.sleeve(CAM-X*425,X,32,19,8.3,'shaft',28,.77)
def poppet(p,c,r):
    p.lathe(c,Z,[(0,r-.75),(.72,r),(2.1,r),(3.0,r-.8),(4.2,r*.62),(6,4.25),(9,3.1),
                 (114,3.1),(114,5.62),(117,5.62),(118,4.24)],'shaft',18,caps=True)
    p.cyl(c-Z*.4,Z,2.98,1.7,'iron',10,.22)
    p.cyl(c+Z*111,Z,10.43,4.24,'piano',19,.83)
    p.cyl(c+Z*114,Z,8.52,2.42,'brass',18,.57)
    p.ring(c+Z*117,Z,3.42,.66,'bright',12,5)

class Train:
    def __init__(self,rig,groups):
        def attach(key,location):
            j=joint(key,location,rig)
            groups[key]=j
            return j
        self.cradle=attach('moving train',C+Z*90)
        p=Part('Crank • bolted webs','Eight')
        crank(p)
        self.crank=p.finish(C,self.cradle)
        self.sliders=[];self.rods=[]
        self.phases=PHASES
        for i,c in enumerate(AXIS):
            if i==0:
                p=Part('Connecting rod • caged rollers','Eight')
                rod(p,c)
                r=p.finish(c,self.cradle)
                p=Part('Short piston • rings','Eight')
                piston(p,c+Z*L)
                s=p.finish(c+Z*L,self.cradle)
            else:
                r=self.rods[0].clone('Rod '+str(i+1),c)
                s=self.sliders[0].clone('Piston '+str(i+1),c+Z*L)
            self.rods.append(r); self.sliders.append(s)
        self.camcarrier=attach('cam gear',CAM)
        p=Part('SOHC • 24 lobes','Eight')
        camshaft(p)
        self.cam=p.finish(CAM,self.camcarrier)
        self.valves=[]
        # a moving pair of valve plates under each four-cylinder cam cover
        for k in range(2):
            j=attach('valves'+str(k),C+X*(145-290*k)+Z*335)
            cradle=Part('Long rocker shafts','Eight')
            for s in (-1,1):
                a=j.pivot+Y*(29*s)+Z*50
                cradle.cyl(a,X,6.1,267,'gun',15,.8)
                for x in (-128,0,128):
                    cradle.sleeve(a+X*x,X,11.5,6.2,8,'brass',12)
                    cradle.box(a+X*x-Z*13,(8,15,22),'iron',1.32)
            for i in range(4*k,4*k+4):
                for n,(x,y,r) in enumerate(((-12,-9.68,10.53),(0,12.87,14.18),(12,-9.68,10.53))):
                    pos=AXIS[i]+v3(x,y,266)
                    p=Part('Inlet' if y<0 else 'Exhaust','Valves')
                    poppet(p,pos,r)
                    valve=p.finish(pos,j)
                    p=Part('Valve spring','Valves')
                    p.spring(pos+Z*61,pos+Z*108,8.6,1.28,7.42,'piano',6,12)
                    spring=p.finish(pos+Z*61,j)
                    cradle.sleeve(pos+Z*43,Z,5.1,3.21,35,'bronze',15,.45)
                    cradle.sleeve(pos+Z*60,Z,11.1,4.7,4.1,'gun',18,.53)
                    axis=pos+Y*(m.copysign(29.,y)-y)+Z*119
                    p=Part('Rocker','Valves')
                    p.sleeve(axis,X,8.43,6.12,9.1,'iron',13)
                    p.beam(axis,pos-Y*y+Z*121,8.92,5.2,'gun',1.21)
                    p.cyl(pos-Y*y+Z*123,X,4.74,8.,'bright',13,.45)
                    p.bolt(pos+Z*124,Z,3.82,'iron',None)
                    rocker=p.finish(axis,j)
                    self.valves.append((i,n,valve,spring,rocker))
            cradle.finish(rig=j)
    def set(self,theta):
        self.crank.pose(O,Q(X,theta))
        self.cam.pose(O,Q(X,theta*.5))
        for i,a in enumerate(PHASES):
            y,z,p,r=tdc(theta-a)
            self.rods[i].pose(v3(0,y,z),Q(X,r))
            self.sliders[i].pose(Z*(p-L))
        for i,n,valve,spring,rocker in self.valves:
            d=lift(theta-PHASES[i],n!=1)
            valve.pose(-Z*d)
            spring.obj.scale.z=(47.-d)/47.
            rocker.pose(O,Q(X,d*(.05 if n==1 else -.052)))
