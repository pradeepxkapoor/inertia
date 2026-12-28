"""Monobloc castings, finned reservoir and cooler pipes."""
from metal import *
from power import C,AXIS,CAM,roller,gear

def apertures(p,c,axis,u,hx,hy,profiles,mat):
    """Circular through hole in a rectangular land with real annular faces."""
    u,v,n=plane(axis,u)
    angles=sorted(circle(32)+[atan2(y,x)%tau for y in (-hy,hy) for x in (-hx,hx)])
    rad=[cos(t)*u+sin(t)*v for t in angles]
    edge=[a*min(hx/max(1.e-6,abs(cos(t))),hy/max(1.e-6,abs(sin(t))))for t,a in zip(angles,rad)]
    rows=[[c+n*d+q for q in (edge if not r else [a*r for a in rad])] for d,r in profiles]
    p.grid(rows,mat,True)
def four(p,k):
    c=C+X*(145-290*k)
    for q in AXIS[4*k:4*k+4]:
        apertures(p,q,Z,X,33,47,[(267,0),(267,31.4),(266.1,30),(100,30),(98.4,31.6),(98,33),(98,0)],['block','gun','shaft','bright','gun','alu'])
        for s in (-1,1):
            p.cyl(q+Z*184+Y*s*46,Y,14,6,'block',20,1.2)
            p.cyl(q+Z*184+Y*s*49.3,Y,8.2,1.37,'bronze',18,.67)
            p.box(q+Z*184+Y*s*50.26,(9,.66,2.61),'piano',0)
            p.cyl(q+Z*242+Y*s*47,Y,3.76,1.9,'void',11)
            p.cyl(q+Z*111+Y*s*47,Y,4.37,1.9,'gun',10)
    for s in (-1,1):
        # external vertical casting walls; four bores remain open from below
        p.box(c+Y*s*44+Z*182.44,(264,6.,169.2),'block',1.23)
        p.box(c+Y*s*47+Z*228,(256,3.84,51),'alu',1.15)
        p.box(c+Y*s*49+Z*261,(260,5.5,6.7),'shaft',1.5)
        p.box(c+Y*s*50.4+Z*108,(267,10.2,9.7),'iron',1.42)
        p.box(c+X*s*130+Z*182,(5.,88,169.),'block',1.64)
        for a in (-90,-27,33,90):
            p.box(c+v3(a,s*47,159),(4.84,7.32,75),'block',1.23)
        p.cyl(c+Z*173+X*s*132,X,24,6,'iron',24,1.)
        p.sleeve(c+Z*173+X*s*135,X,16.36,12.1,6.,'bronze',25,.62)
        p.cyl(c+Z*173+X*s*136,X,11.59,2.42,'void',16)
    # paired jackets, small bright machined stripe on their rim
    p.box(c+X*(132.5*(-1 if k==0 else 1))+Z*181,(11,91,166),'block',3.23)
    p.rod(c+X*135+Z*233,c-X*135+Z*233,4.8,'gun',10)
    p.rod(c+Z*128+X*132,c+Z*128+X*140,7.9,'iron',18)
    # Valve pockets and intake faces
    for q in AXIS[4*k:4*k+4]:
        for x,y,r in ((-12,-9.68,10.53),(0,12.87,14.18),(12,-9.68,10.53)):
            v=q+v3(x,y,273)
            p.sleeve(v,Z,r+1.3,r-.5,12.1,'bronze',17,.54)
        p.sleeve(q+Z*280+Y*45,Y,21.41,15.2,13,'iron',22,.78)
        p.sleeve(q+Z*279-Y*45,-Y,19.9,14.4,11.81,'iron',24,.75)
        p.cyl(q+Z*279-Y*42,-Y,14.44,2.26,'void',17)
    for s in (-1,1):
        p.box(c+Y*s*42.3+Z*295,(267,12,53),'block',2.82)
        p.box(c+Y*s*51+Z*312,(268,7.85,7.81),'shaft',1.1)
        for a in (-126,-60,0,60,126):
            p.bolt(c+X*a+Z*311+Y*s*55,Y*s,5.4,'bronze')
    p.box(c+Z*303,(269,89.1,19.4),'block',3.03)
def shim(p,k):
    c=C+X*(145-290*k)
    for q in AXIS[4*k:4*k+4]:
        apertures(p,q,Z,X,33,55,[(97,0),(97,32.1),(90.5,32.1),(90.5,0)],['bronze','tube','bronze'])
        for s in (-1,1):
            p.box(q+Z*93.75+Y*s*54.5,(66,1.5,6.5),'tube')
            for a in (-21,21):
                p.cyl(q+Z*97.3+Y*s*43+X*a,Z,4.72,.87,'gun',10)
    for s in (-1,1):
        p.box(c+X*132*s+Z*93.75,(1.61,110,6.5),'tube')

def lower(p):
    # aluminium bed plate, lower bathtub and finned oil floor
    c=C
    cross=[(-98,-95),(-91,-109),(-85,-111),(-78,-111),(-72,-104),(-62,-92),
        (-56,-84),(0,-80),(56,-84),(62,-92),(72,-104),(78,-111),(85,-111),(91,-109),
        (98,-95),(99,-4),(107,-3),(108,7),(96,7),(88,0),(85,-45),(83,-70),
        (64,-91),(-64,-91),(-83,-70),(-85,-45),(-88,0),(-96,7),(-108,7),(-107,-3),(-99,-4)]
    # half barrel open to bolt face
    p.grid([[c+v3(x,y,z) for y,z in cross]for x in (-288,288)],'alu',True,caps=True)
    for s in (-1,1):
        p.box(c+Y*s*94+Z*(-135),(572,17,128),'alu',3)
        p.box(c+Y*s*90-Z*198,(580,27,14),'iron',2.6)
        p.box(c+Y*s*108+Z*4,(581,34,12),'alu',2.2)
        for x in lin(-247,247,10):
            p.box(c+X*x+Y*s*101-Z*96,(9,11,186),'block',1.82)
            p.bolt(c+X*x+Y*s*93-Z*205,-Z,6.7,'gun')
    p.box(c-Z*199,(574,186,12.9),'alu',3.1)
    p.bolt(c-Z*208,-Z,15.1,'bronze')
    for j,y in enumerate(lin(-96.,96.,7)):
        p.box(c+Y*y-Z*211,(576,3.1,18.86),'alu',1.1)
    # Eleven cooler tubes pass fore to aft in two groups of five and six.
    for i in (-1,1):
        p.box(c+X*280*i-Z*97,(17,178,190),'block',3.)
        p.box(c+X*286*i-Z*170,(12,183,62),'alu',3.)
        for j in range(2):
            for y in lin(-64+13.2*j,64-13.2*j,6-j):
                q=c+v3(292*i,y,-183+j*24)
                p.sleeve(q,X,10.7,7.55,6.8,'iron',16,.45)
                p.ring(q+X*i*3.42,X,8.92,.95,'bronze',16,5)
                p.cyl(q,X,7.89,1.6,'void',16)
        for y in (-89,89):
            p.bolt(c+v3(i*289,y,-137),X*i,9.7,'bright')
def upper(p):
    # two sides of the upper crankcase with the centre hollow for the cranktrain
    for s in (-1,1):
        section=[(64,91),(88,83),(99,74),(109,33),(106,10),(122,10),(122,0),(94,0),
            (87,34),(76,60),(67,75),(52,83),(47,83),(47,91)]
        p.grid([[C+v3(x,s*y,z)for y,z in section]for x in(-286,286)],'alu',True,flip=s<0,caps=True)
        p.box(C+Y*s*116+Z*12,(579,33,11),'alu',1.4)
        p.box(C+Y*s*60+Z*84,(582,36,13),'block',1.38)
        for x in lin(-247,247,7):
            for i in (-1,1):
                a=C+v3(x+i*14,78*s,86)
                d=C+v3(x+i*17,108*s,19)
                p.beam(a,d,4.3,7.5,'alu',1.39)
        for x in (-253.,239.):
            side=217. if x>0 else 275.
            p.plate(C+X*x,Y*s,Z,[(79,72),(side-36,-14),(side+24,-14),(side+24,-32),(side,-45),(82,-45)],51,'alu',9)
            p.box(C+v3(x,(side-6)*s,-24),(74,59,16),'gun',2.77)
            p.bolt(C+v3(x,(side-6)*s,-12),Z,14.6,'rim')
        for d in lin(-220,220,5):
            p.sleeve(C+X*d+Y*s*91+Z*58,Y,10.53,6.41,24,'bronze',12,.7)
    for x in (211,69,-69,-211):
        p.box(C+X*x+Z*86,(13,118,11),'alu',1.6)
def endring(p,s):
    p.sleeve(C+X*s*286,X,94,66,27,'block',46,2)
    p.sleeve(C+X*s*299,X,73,65,19,'iron',45,1.3)
    p.ring(C+X*s*307.5,X,70,1.54,'bronze',43,6)
    for a in circle(9):
        p.bolt(C+X*301*s+(Y*cos(a)+Z*sin(a))*81,X*s,8.16,'rim')

def cover(p,s):
    # Long removable engine-turned cover, brass keeper plates
    x=18.
    p.box(CAM+Y*s*42+Z*7+X*x,(616,9.3,120),'turned.side',2.51)
    for z,h in [(-47,6),(68,8)]:
        p.box(CAM+Y*s*43+X*x+Z*z,(618,14,h),'alu',1.79)
    for i in range(8):
        c=AXIS[i]+Z*386+Y*47*s
        p.sleeve(c,Y,9.65,6.8,5.4,'shaft',16,.54)
        p.cyl(c+Y*1.21*s,Y,7.4,2.33,'gun',12)
    for d in (-289.,327.):
        p.box(CAM+X*d+Y*s*22+Z*12,(9.1,44,114),'block',2.6)
def cap(p):
    p.box(CAM+X*18+Z*71,(619,97,11),'alu',3)
    p.box(CAM+X*18+Z*77,(596,84,3.5),'turned.top',1.14)
    p.lathe(CAM+X*284,Z,[(76,21),(91,21),(94,29),(108,29),(110.5,26),(112,20)],'nickel',31,caps=True)
    for a in circle(33):
        p.cyl(CAM+X*284+Z*101+(X*cos(a)+Y*sin(a))*29.,Z,1.29,11.54,'bright',6)
def clocks(p):
    # bevel drive tower and oil gallery
    a=C+X*336.
    p.box(a+Z*224,(61,73,364),'block',11.)
    p.box(a+X*31+Z*226,(13,79,340),'alu',3.5)
    p.cyl(a+Z*404,X,60,51,'turned',42,3)
    p.cyl(a+Z*404+X*31,X,44,20,'shaft',38,2)
    p.cyl(a+Z*404+X*42,X,27,12,'nickel',31,3)
    for s in (-1,1):
        p.tube([a+v3(30,43*s,53),a+v3(37,43*s,137),a+v3(38,42*s,341),a+v3(22,52*s,390)],3.62,'tube',8,5)
        for z in lin(109,352,6):
            p.bolt(a+v3(37,33*s,z),X,5.2,'bright')
    for a1 in circle(8):
        p.bolt(a+Z*404+X*26+(Y*cos(a1)+Z*sin(a1))*50,X,6,'iron')
    p.sleeve(a+X*8,X,101,30,56,'alu',47,3)
    p.sleeve(a+X*39,X,93,30,14,'iron',47,2)
    for a1 in circle(13):
        p.bolt(a+X*46+(Y*cos(a1)+Z*sin(a1))*81,X,8.45,'bright')
def wet_clutch(p):
    a=C-X*374
    p.lathe(a,X,[(-41,29),(-39,49),(-31,61),(-29,93),(-14,94),(-11,87),(-20,81),(-21,43),(-27,29)],'iron',44,True)
    p.cyl(a-X*38,X,25,84,'shaft',24,2.)
    p.cyl(a-X*76,X,36,19,'bronze',28,1.3)
    for t in circle(8):
        d=Y*cos(t)+Z*sin(t)
        p.cyl(a+d*84+X*13,X,5.87,72,'bright',11,1)
        p.bolt(a+d*84-X*29,-X,8.7,'rim')
        p.spring(a+d*65-X*43,a+d*65-X*25,6,1.36,4,'gun',5,9)
def clutch_plate(p,i):
    c=C-X*(347+i*5.6)
    p.sleeve(c,X,77,33,4.61,'iron' if i%2 else 'bronze',50,.63)
    p.ring(c+X*2.25,X,70,1.3,'shaft',45,5)
    p.ring(c-X*2.25,X,43,1.32,'brass',45,5)
    for j,a in enumerate(circle(8)):
        d=Y*cos(a)+Z*sin(a)
        p.cyl(c+d*57,X,5.12,5.73,'gun',10)
    return c

class Case:
    def __init__(self,rig,groups,stock):
        def put(p,name,pivot=None):
            node=p.finish(pivot,rig)
            groups[name]=node
            return node
        for i in range(2):
            c=C+X*(145-290*i)
            p=Part('Monobloc '+str(i+1),'Motor')
            four(p,i)
            node=put(p,'monobloc'+str(i))
            for s in (-1,1):
                for x in (-120,-60,0,60,120):
                    stock.add(node,c+v3(x,45*s,128),Y*s,5.63,'short','rim')
                for x in (-126,0,126):
                    stock.add(node,c+v3(x,s*30,309),Z,6.4,'stud','gun')
            p=Part('Copper compression plate','Motor')
            shim(p,i)
            put(p,'shim'+str(i))
        p=Part('Finned sump • eleven cooling tubes','Motor')
        lower(p)
        l=put(p,'sump')
        p=Part('Crankcase • mounting brackets','Motor')
        upper(p)
        k=put(p,'crankcase')
        for s in (-1,1):
            p=Part('Crankcase • bearing carrier','Motor')
            endring(p,s)
            put(p,'carrier'+str(s))
            for x in lin(-271,271,18):
                stock.stud(k,C+v3(x,s*120,17),Z,7.13,'rim','stud')
                stock.add(l,C+v3(x,s*120,-3),-Z,6.87,'nut','iron')
            p=Part('Turned cam cover','Motor')
            cover(p,s)
            covernode=put(p,'cover'+str(s))
            for i in range(18):
                q=AXIS[i//2]+X*(14*(i%2)*2-14) if i<16 else C+X*(294 if i==16 else -284)
                stock.add(covernode,q+Z*386+Y*50*s,Y*s,6.2,'bolt','nickel')
        p=Part('Cam cover • filler','Motor')
        cap(p)
        k=put(p,'cam top')
        for s in (-1,1):
            for x in lin(-279,315,11):
                stock.stud(k,CAM+v3(x,s*39,79),Z,6.01,'bright','bolt')
        p=Part('Timing chest','Motor')
        clocks(p)
        put(p,'timing')
        p=Part('Wet clutch • spring cage','Motor')
        wet_clutch(p)
        put(p,'clutch',C-X*374)
        for i in range(8):
            p=Part('Plate '+str(i+1)+' • wet clutch','Motor')
            point=clutch_plate(p,i)
            put(p,'plate'+str(i),point)
