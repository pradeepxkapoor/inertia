"""Pressed rails, swept front axle, quarter elliptic rear suspension,
Friction dampers, control rods and the lower drive train."""
from metal import *
from coach import beam,base,Loft,P
from wheels import RROLL

height=Loft([(-1710,427),(-1330,399),(-1100,403),(-950,390),(-820,304),(-542,285),(333,286),(670,309),(851,337),(1190,379),(1410,341),(1630,228)])
width=Loft([(-1710,226),(-1230,315),(-930,346),(-340,357),(13,324),(390,275),(711,250),(930,247),(1190,250),(1600,248)])
def framepoint(x,s):return v3(x,width(x)*s,height(x))

def rails(p):
    for s in (-1,1):
        rows=[]
        for x in lin(-1654,1620,143):
            c=framepoint(x,s)
            h=45.-27*ease(x,1100,1610)
            w=18.
            rows.append([c+Y*s*u+Z*v for u,v in [
                (-w,-h),(w-3,-h),(w,-h+3),(w,h-3),(w-3,h),(-w,h),
                (-w,h-6),(w-6,h-6),(w-6,-h+6),(-w,-h+6)]])
        p.grid(rows,'blued',True,flip=s<0,caps=True)
        for i,x in enumerate(lin(-1540,1510,31)):
            c=framepoint(x,s)
            p.bolt(c+Y*s*18,Y*s,6.6,'bright' if i%2 else 'iron','gun')
            if x<1140:p.bolt(c+Z*45,Z,5.1,'bronze','iron')
        for x in (-1309,-883,120,327,662,904,970):
            p.box(framepoint(x,s)+Y*s*23,(128,8.,71),'blued',3.)
            for k in (-1,1):
                p.bolt(framepoint(x,s)+X*k*47+Y*s*27,Y*s,9,'rim','gun')
    for x in (-1604,-866,-450,-205,42,888,1100,1617):
        a,b=framepoint(x,-1),framepoint(x,1)
        p.rod(a,b,17.2 if x!=1617 else 14.25,'nickel' if x==1617 else 'iron',18,1.33)
        for s,q in ((-1,a),(1,b)):
            p.cyl(q,Y,23,43,'iron',26,1.8)
            p.bolt(q+Y*s*21,Y*s,14.7,'rim','gun')
    for x in (-1105,-757,-405,-147,222,537,850):
        a,b=framepoint(x,-1),framepoint(x,1)
        p.beam(a-Z*29,b-Z*29,39,23,'iron',1.25)

def pan(p):
    # removable aluminium floor pan
    xs=lin(-2082,985,164)
    p.grid([[v3(x,u*(beam(x)-min(31.,beam(x)*.7)),base(x)+d) for u in (-1,1)]for x in xs for d in (0.,)],'alu')
    for s in (-1,1):
        p.tube([v3(x,s*(beam(x)-min(31.,beam(x)*.7)),base(x)) for x in xs],3.2,'blued',7)
        for x in lin(-1919,960,35):
            p.bolt(v3(x,s*(beam(x)-52),base(x)),-Z,4.54,'rim','gun')
    # rear saddle tank
    p.box((-1310,0,621),(471,524,228),'alu',41,fillet=80,k=5)
    for x in (-1470,-1124):
        p.box((x,0,629),(32,529,225),'gun',8)
        p.box((x,0,737),(33,461,15),'rim',4)
    p.cyl((-1223,0,814),Z,28,201,'iron',32)
    for s in (-1,1):
        p.tube([(-1100,233*s,646),(-1060,246*s,613),(-1030,273*s,453),(-919,325*s,333),(-436,330*s,309),(-38,276*s,334),(471,251*s,351)],4.7,'tube',7,4)

def differential(p):
    c=v3(-1200,0,RROLL)
    p.lathe(c,X,[(-135,34),(-132,54),(-117,68),(-71,81),(-54,116),(-42,127),
        (-22,129),(15,128),(45,123),(63,97),(137,62),(147,61),(157,52),(170,43)],'gun',39,caps=True)
    p.lathe(c,Y,[(-161,52),(-112,73),(-67,117),(-31,133),(31,133),(62,115),(109,75),(160,53)],'iron',39,caps=True)
    p.cyl(c+X*14,X,134,13,'piano',38,2.2)
    for a in circle(17):
        q=Y*cos(a)+Z*sin(a)
        p.bolt(c+q*127+X*22,X,7.3,'rim')
        p.rod(c+q*131-X*24,c+q*102-X*72,6.2,'gun')
    for s in (-1,1):
        d=Y*s
        p.lathe(c,d,[(112,66),(135,55),(148,54),(151,48),(164,46),(164,54),(178,54),(181,45),(394,35),(423,37),(447,43),(486,43),(490,36),(520,36)],'piano',32,caps=True)
        for a in circle(8):
            p.bolt(c+d*178+(X*cos(a)+Z*sin(a))*48,d,6,'bronze')
        for k in (391,419):
            p.cyl(c+d*k,d,46,14,'iron',25,1.5)
        p.rod(c+d*374+Z*19,v3(-793,s*365,295),11.8,'gun',13)
        p.rod(c+d*376-Z*19,v3(-781,s*364,265),9.1,'iron',12)
        # inverted quarter elliptics at the rear
        for j in range(8):
            end=-1186-j*52
            pts=[]
            for x in lin(-1632,end,14):
                t=(x+1632)/446
                z=473-64*t*t-j*7.3
                y=(226+92*t)*s
                pts.append([v3(x,y+q*s,z+v)for q,v in ((-25,-3.2),(25,-3.2),(25,3.2),(-25,3.2))])
            p.grid(pts,'piano',True,caps=True,flip=s<0,sm=False)
        for x,y,z in ((-1560,241,442),(-1433,266,438),(-1200,312,406)):
            p.box((x,s*y,z),(27,62,68),'iron',3.5)
            p.bolt((x,s*y,z+34),Z,8,'bronze')
    p.cyl((-996,0,RROLL),X,35,115,'iron',25,3)
    p.rod((-943,0,RROLL),(-286,0,385),26.5,'gun',21)
    for x in (-935,-355,-306):
        p.cyl((x,0,RROLL+(x+943)*.044),X,44,27,'iron',23,3)
    p.box((-59,0,387),(330,227,181),'block',13)
    p.box((-62,0,478),(313,232,19),'iron',7)
    for x in lin(-200,74,6):
        for s in (-1,1):p.bolt((x,98*s,489),Z,8,'bright')
    p.cyl((-259,0,385),X,62,79,'iron',27,4)
    p.rod((-57,-107,394),(-109,-380,400),12,'rim')
    p.cyl((-110,-364,404),Y,25,40,'iron')
    p.bolt((-111,-382,404),-Y,10,'bright')
    p.cyl((120,0,407),X,56,45,'gun',28,2.1)

def front_springs(p,s):
    y=283*s
    # leaf ends captured in trunnions. Stack passes through axle.
    for k in range(10):
        start=791+39*k;end=1615-39*k
        rows=[]
        for x in lin(start,end,28):
            v=(x-1200)/415.
            z=282-44*v*v-8*v-6.65*k
            rows.append([v3(x,y+q,z+h)for q,h in ((-24,-3.08),(24,-3.08),(24,3.08),(-24,3.08))])
        p.grid(rows,'iron' if k%2 else 'patina',True,sm=False,caps=True)
    for x in (805,1613):
        v=(x-1200)/415
        z=282-44*v*v-8*v
        c=v3(x,y,z)
        p.cyl(c,Y,19,71,'iron',18,2.)
        p.cyl(c,Y,11.3,82,'rim',14,1.)
        p.bolt(c+Y*39*s,s*Y,12.7,'bright')
        if x>1200:
            p.rod((1618,246*s,231),c,15,'bright')
            p.cyl(c+Y*s*41,Y*s,14,11,'bronze',12)
        else:
            p.rod(c,framepoint(x,s),9.91,'iron')
    for x in (967,1108,1291,1411):
        v=(x-1200)/415.
        z=282-44*v*v-8*v
        d=32 if abs(v)>.4 else 57
        for k in (-1,1):
            p.box((x,y+k*25.6,z-d*.5+3),(28,6.1,d+12),'iron',.9)
        p.box((x,y,z+8),(28,53,7.1),'bronze',.84)
        p.box((x,y,z-d),(29,55,6),'iron',.66)
        p.bolt((x,y,z+12),Z,6,'rim')
    # Hartford friction damper and link
    c=v3(1074,s*276,404)
    d=Y*s
    for h,r,m in ((0,62,'gun'),(9,59,'patina'),(16,59,'bronze'),(23,57,'iron'),(29,57,'blued'),(35,56,'rim'),(40,53,'bleu')):
        p.cyl(c+d*h,Y,r,7,m,30,1.26)
    p.bolt(c+d*44,d,16,'bright')
    for a in circle(5):
        q=X*cos(a)+Z*sin(a)
        p.bolt(c+d*43+q*39,d,5.1,'bronze')
        p.rod(c+d*44+q*19,c+d*44+q*34,4,'gun',9)
    p.plate(c+d*26,X,Z,[(-43,12),(11,32),(138,-8),(136,-28),(66,-14),(14,-16),(-34,-15)],7,'bleu',6)
    c2=c+d*30+X*132-Z*17
    p.cyl(c2,Y,14,43,'blued',18,2)
    p.bolt(c2+d*21,d,12,'bright')
    p.rod(c2+d*10,v3(1200,s*317,276),8.4,'bright',12)
    p.bolt((1201,325*s,276),d,11,'bronze')

def axle(p):
    c=v3(1200,0,259)
    # Central hollow forging swept upwards to the kingpins.
    pts=[v3(1200,y,z)for y,z in [(-511,RROLL),(-460,RROLL),(-336,276),(-264,255),(-182,250),(0,248),(182,250),(264,255),(336,276),(460,RROLL),(511,RROLL)]]
    path=curve(pts,6)
    rr=[19.4+9.42*ease(abs(q.y),286,419) for q in path]
    p.tube(path,rr,'iron',18)
    for s in (-1,1):
        y=283*s
        c=v3(1200,y,257)
        # two ears flanking each leaf and upper/lower capture plates
        for k in (-1,1):
            p.box(c+Y*31*k,(68,14,88),'iron',5)
            p.box(c+Z*42*k,(64,75,9),'iron',2)
            p.cyl(c+Y*k*35,Y,22,13,'iron',18,2)
        p.bolt(c+Z*47,Z,15,'rim')
        p.cyl(c+Z*56,Z,7,16,'bright',11,1.21)
        p.bolt(c-Z*45,-Z,13,'gun')
        p.cyl((1200,s*468,RROLL),Z,25,91,'iron',25,3)
        p.bolt((1200,s*468,RROLL+47),Z,15,'bronze')
        p.bolt((1200,s*468,RROLL-47),-Z,14,'rim')
        p.cyl((1200,s*490,RROLL),Y,28,44,'blued',19,3)
        p.tube([(1200,s*479,RROLL+71),(1200,s*418,RROLL+69),(1124,s*344,445),(962,s*267,445),(740,s*259,397),(270,s*321,309),(79,s*345,290)],2.07,'iron',8,4)
        p.sleeve((1122,s*344,445),X,6.4,3,38,'bronze',12)
        p.rod((1181,s*478,RROLL-33),(1071,s*445,284),11,'iron',15,1.1)
        p.sphere((1070,s*445,284),18,'bronze')
        p.bolt((1072,s*444,296),Z,11,'bright')
        front_springs(p,s)
    # tie rod
    p.rod((1072,-445,284),(1072,445,284),10.6,'bright',19)
    for s in (-1,1):p.cyl((1072,416*s,284),Y,15,40,'iron',8,.58)

def steering(p):
    c=P(267,321,-1,5)
    p.lathe(c,-Y,[(-45,26),(-40,31),(9,31),(18,27),(19,21),(33,21),(35,13)],'iron',34,caps=True)
    p.cyl(c-Y*25,Y,20,61,'bright',20,2)
    p.bolt(c-Y*57,-Y,12,'bright')
    end=c-Y*49-Z*157-X*19
    p.plate(c-Y*47,X,Z,[(-36,-153),(-21,5),(-11,19),(13,19),(20,-6),(-5,-153),(-11,-167),(-28,-167)],14,'rim',8)
    p.sphere(end,19,'bright')
    p.bolt(end-Y*18,-Y,9.7,'bronze')
    front=v3(1145,-466,381)
    p.rod(end,front,11.7,'bright',18)
    p.cyl(end+(front-end).normalized()*48,front-end,15.2,73,'iron',15,2.)
    p.cyl(front-(front-end).normalized()*45,front-end,16.4,73,'bronze',12,1.)
    p.rod(front,v3(1200,-470,RROLL),13,'gun')
    p.bolt(front,Z,14,'rim')
def nose(p):
    # detachable cover over axle, relief louvres and starter pin
    rows=[]
    for x in lin(1119,1394,36):
        t=(x-1119)/275
        z=413.7-48*t*t
        width=221+11*sin(pi*t)
        rows.append([v3(x,u*width,z+d)for u,d in [(-1,-19),(-.992,-7),(-.96,-2),(-.9,0),(.9,0),(.96,-2),(.992,-7),(1,-19)]])
    p.grid(rows,'bleu',flip=True)
    for side in (0,-1):
        p.tube([row[side] for row in rows],2.43,'blued',8)
        p.tube(rows[side],2.42,'blued',8)
    for j in range(6):
        y=(j-2.5)*60.5
        c=v3(1238,y,405)
        top=[v3(1173,y-17,413),v3(1173,y+17,413),v3(1307,y+17,402),v3(1307,y-17,402)]
        side=[]
        for t in lin(0,1,9):
            x=1172+t*140
            z=414-48*((x-1119)/275)**2
            h=2+12*(1-t)**.76
            side.append([v3(x,y+a,z+off*h)for a,off in ((-18,-.3),(-17,.6),(-12,1),(12,1),(17,.6),(18,-.3))])
        p.grid(side,'bleu',flip=True)
        p.geometry(side[0],[tuple(range(6))],'void')
        p.tube(side[0],1.3,'rim',6)
    for x in (1148,1259,1366):
        for s in (-1,1):
            z=414-48*((x-1119)/275)**2
            p.screw((x,206*s,z),Z,4.67,'bright')
    for s in (-1,1):
        p.beam((1351,203*s,357),(1434,245*s,326),30,7,'blued',1.4)
    c=v3(1211,0,323)
    p.cyl(c+X*126,X,12,435,'bright',18,.77)
    p.cyl(c+X*232,X,19,43,'iron',15,2)
    p.cyl(c+X*263,X,9,59,'rim',13,.54)
    p.box(c+X*284,(24,7,29),'gun',1.67)

class Frame:
    def __init__(self,rig):
        p=Part('Chassis & fuel tank','Frame')
        rails(p);pan(p)
        self.rails=p.finish(rig=rig)
        p=Part('Transaxle • quarter elliptic stacks','Frame')
        differential(p)
        self.diff=p.finish(rig=rig)
        p=Part('Swept forging and Hartford shocks','Frame')
        axle(p)
        self.front=p.finish(rig=rig)
        p=Part('Steering drag link','Frame')
        steering(p)
        self.drag=p.finish(rig=rig)
        p=Part('Apron and louvres','Frame')
        nose(p)
        self.apron=p.finish(rig=rig)
