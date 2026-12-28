"""Serviceable parts outside the block: HT wires, ignition, oil feed pipes,
radiator plumbing, four-into-one exhausts, pump and twin exhaust pipes."""
from metal import *
from power import C,AXIS,CAM,gear

def plug(p,c):
    n=-Y
    p.cyl(c+n*7,n,7.65,19,'iron',14,.6)
    for k in range(6):p.ring(c+n*(k*1.9),n,7.4,.76,'bright',12,4)
    p.cyl(c+n*14,n,10.23,2.9,'tube',15,.8)
    p.cyl(c+n*21,n,11.2,11,'bright',6,1.6,False)
    p.lathe(c,n,[(26,8),(29,7.42),(31,6.71),(45,6.17),(48,4),(50,4)],'ceramic',17,caps=True)
    for d in (34,37,40,43):
        p.ring(c+n*d,n,6.3,.94,'clay',16,5)
    p.cyl(c+n*52,n,3.2,9.1,'bronze',14)
    p.bolt(c+n*56,n,4.2,'brass',None)
def leads(p,q,index):
    # braided cord in red ochre, bakelite collet and pin clip
    d=q-Y*58
    a=q+v3(27*(1 if index%2==0 else -1),-46.,70.)
    b=q+v3((47-11*index),-69,125.)
    pts=[d,d+v3(3,-13,0),d+v3(-10,-29,13),a-Y*28,a,b-Y*17,b]
    p.tube(pts,3.71,'strap',9,6)
    p.cyl(d-Y*10,-Y,5.22,12.3,'boot',13,1.2)
    p.sleeve(d-Y*4,-Y,5.73,3.9,6.1,'nickel',14,.32)
    p.sleeve(b-Y*11,Y,5.94,3.3,12,'piano',13,.72)
def loom(p):
    a=C+v3(0,-117,379)
    p.cyl(a-X*18,X,16.6,646,'saddle',21,1.32)
    for x in (-330,-247,-23,221,306):
        c=a+X*x
        p.sleeve(c,X,19.2,16.4,12.2,'nickel',20,.81)
        p.rod(c,c+Y*72+Z*3.3,4.21,'rim',11)
        p.bolt(c-Y*19.,-Y,4.61,'bronze')
    p.cyl(a-X*352,X,22.1,40.81,'boot',19,2.)
    p.cyl(a-X*378,X,22.1,26,'brass',19,1.25)
    for i in range(8):
        v=Y*cos(i*pi/4)+Z*sin(i*pi/4)
        p.tube([a-X*370+v*12,a-X*433+v*18,a-X*539+v*24+Y*40,a-X*663+v*53+Y*90+Z*31],3.66,'boot',8,6)
def header(p,k):
    c=C+X*(145-290*k)
    p.box(c+v3(0,51,277),(269,13,47),'iron',5.36)
    for j in range(4):
        q=AXIS[4*k+j]+v3(0,54,277)
        t=1.5-j
        pts=[q,q+Y*29,q+v3(-3*t,58,-3),c+v3(t*55,153-10*t*t,231),
             c+v3(t*38,174,174),c+v3(t*25,168,129),c+v3(t*22,164,103)]
        p.tube(pts,20.7,'iron',18,6)
        p.ring(q+Y*12,Y,21.16,2.62,'gun',19,7)
        p.sleeve(q+Y*9,Y,24.8,16,9.4,'iron',18,1.)
        p.cyl(q+Y*2,Y,17.3,6,'void',17)
    p.grid([[c+v3(w*x,164+h*y,z)for x,y in trig(29)]for z,w,h in ((50,38,33),(74,41,37),(117,59,36),(138,61,32))],'iron',True,caps=True)
    p.sleeve(c+v3(0,164,54),Z,43,31,11.2,'gun',28,1.44)
    p.ring(c+v3(0,164,49),Z,38,2.59,'bronze',24,7)
def exhaust(p,k):
    c=C+X*(145-290*k)+Y*164
    y=108 if k else 212
    # Two pipes under floor with angle-cut ends
    z=184
    pts=[c+Z*48,c-Z*11,c-Z*99,c-Z*152,v3(c.x-31,y,z+19),v3(c.x-106,y,z),v3(c.x-219,y,z),v3(-233,y,z),v3(-1221,y,z),v3(-1803,y,z)]
    p.tube(pts,28.9,'iron',18,5)
    p.cyl(c+Z*37,Z,38,14,'bronze',19,1.6)
    for x in (-1364,-684,21,204):
        p.cyl((x,y,z),X,31.3,41.2,'piano',24,1.43)
        p.ring((x-17,y,z),X,32,2.11,'rim',22,6)
    for x in (-1614,-209):
        p.sleeve((x,y,z),X,34.4,30,22,'bright',22)
        p.rod((x,y,z+30),(x,y,347 if x<-1110 else 245),6.57,'rim',9)
    a=v3(-1797,y,z)
    rows=[]
    for x,r,k in ((0,28.95,0),(-110,29,0),(-206,29,.50),(-206,26,.50),(-108,26,0)):
        rows.append([a+v3(x+k*r*sin(t),r*cos(t),r*sin(t))for t in circle(27)])
    p.grid(rows,['iron','gun','bright','void'],True,flip=True)
    p.cyl(a-X*111,X,26.21,3,'void',27)
def pump(p):
    c=C+v3(309,136,146)
    p.lathe(c,Y,[(-96,19.),(-92,32.),(-51,31.),(-46,43.),(-30,47.),(-22,64.),(13,66.),(17,68.),(22,68.),(31,60.),(34,43.),(41,35.),(44,29.),(49,16.)],'alu',37,caps=True)
    p.ring(c+Y*16,Y,67,2.45,'bronze')
    p.cyl(c+Y*58,Y,13,22,'gun',17,1.31)
    p.bolt(c+Y*67,Y,13.5,'brass')
    for a in circle(9):
        p.bolt(c+Y*28+(Z*cos(a)+X*sin(a))*59,Y,5.67,'gun','bright')
    p.tube([c+X*26,c+v3(68,1,-13),c+v3(90,0,-39),c+v3(104,0,-92)],16.28,'bright',18,6)
    p.sleeve(c+v3(104,0,-89),Z,21,13,20,'bronze',18,2.)
    p.tube([c-X*26,c-X*90,c-X*127-Y*28,c-X*176-Y*73],15.63,'shaft',15,5)
    p.cyl(c-X*179-Y*75,Y,22,27,'iron',19,1.4)
def pipejoint(p,pos,n,r,extent):
    unit=V(n).normalized()
    p.cyl(pos,n,r*1.23,extent,'boot',26,1.4)
    for j in (-1,1):
        c=V(pos)+unit*j*(extent*.5-9)
        p.sleeve(c,n,r*1.29,r*1.21,10.6,'bright',24,.76)
        p.cyl(c+Z*(r*1.3),Y,6.4,14.2,'bronze',9,.62)
        p.bolt(c+Z*(r*1.3)-Y*7.3,-Y,4.,'gun',None)
def cooling(p):
    c=C+v3(0,-97,222)
    p.cyl(c,X,16.3,585,'nickel',25,1.32)
    for x in (-228,-39,126,247):
        q=c+X*x
        p.rod(q,q+Y*66,11,'iron')
        p.sleeve(q+Y*38,Y,17.6,12,17,'alu',18,1.62)
        p.ring(q,X,17.3,1.76,'bright',20,6)
    p.tube([c+X*277,c+X*328,c+X*369-Z*33,c+X*419-Z*90,c+X*456-Z*99],15.91,'nickel',19,4)
    pipejoint(p,c+X*329,X,16.62,47.3)
    pipejoint(p,c+X*446-Z*97,X,18.5,50)
    q=C+v3(292,34,372)
    p.cyl(q,Y,31.,44,'alu',22,2.12)
    p.tube([q,q+Y*64,q+v3(47,92,0),q+v3(105,80,-7),q+v3(152,53,-25),q+v3(184,43,-31)],22,'alu',20,6)
    pipejoint(p,q+v3(118,76,-11),v3(1,-.33,-.31),23.7,55)
def oil(p):
    # hard copper lines with old brass compression fittings.
    c=C+Y*131
    for i in range(6):
        q=c+X*(i*79-202)+Z*38
        p.tube([q-Y*38,q-Y*10,q+v3(13,6,-14),q+v3(44,6,-46),q+v3(55,3,-105),q+v3(53,-43,-125)],3.6,'tube',9,5)
        p.rod(q-Y*20,q-Y*38,7.5,'brass',8,1.02)
        p.bolt(q+v3(53,-23,-125),Y,7.1,'bronze')
    p.tube([c+v3(-296,-37,67),c+v3(-283,9,67),c+v3(-173,17,67),c+v3(135,16,63),c+v3(221,8,79),c+v3(303,-52,97)],5.42,'tube',9,5)
    p.rod(c+v3(-67,-12,-118),c+v3(-67,-12,254),2.96,'shaft',12)
    p.ring(c+v3(-67,-12,263),Y,13.9,2.74,'brass',23,6)
    for x in (-233,-84,75,199):
        p.cyl(c+v3(x,15,66),X,7,16,'bronze',8,.74)

class Works:
    def __init__(self,rig,groups,stock):
        def add(name,p):
            node=p.finish(rig=rig)
            groups[name]=node
            return node
        for i,q in enumerate(AXIS):
            c=q+v3(0,-50,254)
            p=Part('KLG plug '+str(i+1),'Services')
            plug(p,c)
            a=add('plug'+str(i),p)
            stock.add(a,c-Y*9,-Y,8.8,'washer','tube')
            p=Part('HT lead '+str(i+1),'Services')
            leads(p,c,i)
            add('lead'+str(i),p)
        for k in range(2):
            p=Part('Exhaust manifold '+str(k+1),'Services')
            header(p,k)
            a=add('header'+str(k),p)
            for x in lin(-124,124,5):
                for z in (257,298):
                    stock.stud(a,C+v3(145-290*k+x,58,z),Y,6.12,'bronze','short')
            p=Part('Exhaust pipe '+str(k+1),'Services')
            exhaust(p,k)
            add('exhaust'+str(k),p)
        for label,func in (('loom',loom),('pump',pump),('coolant',cooling),('oil',oil)):
            p=Part(label.capitalize(),'Services')
            func(p)
            add(label,p)
