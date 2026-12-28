"""Hand-stitched seats, instrument board, turned wood wheel and flyscreen."""
from metal import *
from coach import beam,P,top
from finish import Finish

def turned(key='turned',axes='YZ'):
    # Turned finish machined in overlapping circular passes.
    if key=='turned':
        turned('turned.side','XZ')
        turned('turned.top','XY')
    f=Finish(key,(.49,.48,.44),.294,.88)
    uv=f.coord()
    s=f.node('SeparateXYZ')
    f.link(uv,s,0)
    c=f.node('CombineXYZ')
    f.link(s.outputs[axes[0]],c,0)
    f.link(s.outputs[axes[1]],c,1)
    for i in (0,1):
        pos=f.vec('MULTIPLY',c.outputs[0],(52.,52.,0))
        if i:pos=f.vec('ADD',pos,(.5,.5,0))
        pos=f.vec('FRACTION',pos,(0.,0.,0.))
        pos=f.vec('SUBTRACT',pos,(.5,.5,0))
        mag=f.node('VectorMath')
        mag.operation='LENGTH'
        f.link(pos,mag,0)
        r=mag.outputs['Value']
        n=f.math('SINE',f.math('MULTIPLY',r,61),0.)
        if i==0:out=n
        else:out=f.mix(out,n,f.math('LESS_THAN',r,.432))
    f.set('Roughness',f.math('ADD',.31,f.math('MULTIPLY',out,.054)))
    f.relief(out,.064,.000031)

def seats(p):
    # Shared edge curve on each fluted seat with a leather-wrapped cord.
    for s in (-1,1):
        yc=188*s
        side=[]
        profile=[(-549,488),(-567,500),(-588,501),(-666,487),(-770,474),(-823,474),(-845,482),(-861,502),(-914,737),(-947,849),(-967,884),(-979,892),(-992,894),(-1009,883),(-1027,844)]
        side_curve=curve([v3(x,0,z)for x,z in profile],6)
        for j in range(8):
            cy=yc+(j-3.5)*43.4
            rib=[]
            for i,d in enumerate(side_curve):
                tangent=(side_curve[min(i+1,len(side_curve)-1)]-side_curve[max(i-1,0)]).normalized()
                normal=Y.cross(tangent)
                # Shoulder wings curve forward beside the pointed fairing
                d=d+normal*(9*abs((j-3.5)/3.5)**2)+Y*cy
                d.z-=ease(d.z,664,889)*68*ease(abs(cy),179,376)
                d.x+=ease(d.z,682,882)*32*ease(abs(cy),165,350)
                offset=0.
                if j in (0,7):
                    offset=10*(1-ease(i,42,71))
                rib.append([d+Y*(21.64*sin(t))+normal*((12+offset)*cos(t)-.76*sin(i*.52+j*4)) for t in lin(-pi/2,pi/2,8)])
            p.grid(rib,'saddle',flip=True)
            p.tube([row[0]for row in rib],1.41,'saddle.trim',6)
            if j in (0,7):
                pipe=[row[0 if j==0 else -1] for row in rib]
                p.tube(pipe,5.1,'saddle.trim',8)
                for i in range(1,len(pipe)-1,2):
                    p.rod(pipe[i]-Y*(4.9 if j==0 else -4.9),pipe[i+1]-Y*(4.9 if j==0 else -4.9),.7,'cord',5)
        p.box((-740,yc,434),(392,352,95),'saddle',30,k=5)
        p.box((-946,yc,661),(82,339,366),'saddle',19,R(rad(-14),Y),k=6)
        p.box((-740,yc,375),(396,345,21),'blued',8)
        for yy in (-1,1):
            p.tube([(-572,yc+156*yy,308),(-594,yc+156*yy,351),(-806,yc+156*yy,352),(-893,yc+156*yy,282)],13,'rim',12,5)

def digits(p,c,text,size,u,w,mat):
    # short engraved dial marks: sans, manually struck
    numbers={
        '0':[(0,-.5),(-.25,-.44),(-.3,.33),(-.2,.48),(.23,.48),(.29,.32),(.28,-.4),(0,-.5)],
        '1':[(-.25,.26),(0,.5),(0,-.5)],
        '2':[(-.26,.3),(-.12,.49),(.2,.49),(.3,.32),(.23,.07),(-.3,-.42),(.33,-.42)],
        '3':[(-.3,.5),(.24,.5),(.27,.4),(0.,.02),(.27,-.07),(.28,-.34),(.18,-.48),(-.24,-.48)],
        '4':[(.2,-.48),(.2,.5),(-.3,-.18),(.36,-.18)],
        '5':[(.29,.49),(-.25,.49),(-.28,.07),(.2,.07),(.3,-.05),(.3,-.36),(.2,-.46),(-.29,-.46)],
        '6':[(.21,.48),(-.01,.39),(-.28,.1),(-.28,-.34),(-.13,-.49),(.18,-.49),(.27,-.34),(.27,-.09),(.19,.02),(-.28,.02)]}
    for j,k in enumerate(text):
        p.tube([c+u*((x+j*.85-.425*(len(text)-1))*size)+w*(z*size) for x,z in numbers[k]],size*.059,mat,4)
def dial(p,c,r,angle,color='clay',needle='void'):
    n=-X
    p.lathe(c,n,[(0,r*.96),(2,r),(10,r),(12,r*.965),(13,r*.9),(12,r*.853),(7,r*.835),(7,.83*r)],'nickel',44,caps=True)
    p.ring(c+n*11,n,r*.9,1.52,'brass',40,7)
    p.cyl(c+n*8,n,r*.837,1.3,color,43)
    for j,a in enumerate(lin(-.27*pi,1.27*pi,37)):
        t=Y*cos(a)+Z*sin(a)
        p.rod(c+n*8.92+t*r*.743,c+n*8.92+t*r*(.60 if j%6==0 else .67),r*(.0094 if j%6 else .0127),needle,4)
        if j%6==0:
            digits(p,c+n*8.95+t*r*.47,str(6-j//6),r*.154,-Y,Z,needle)
    v=Y*cos(angle)+Z*sin(angle)
    p.rod(c+n*9-v*r*.23,c+n*9+v*r*.66,r*.018,'red',5)
    p.cyl(c+n*9.5,n,r*.080,1.92,'gun',10)
    p.cyl(c+n*11.65,n,r*.836,1.36,'glass',39,.21)
    for z in (-1,1):
        p.screw(c+Z*(r*1.10*z),n,3.76,'bright')
def dash(p):
    # brushed scuttle
    x=-169
    ts=[220,360,485,540]+lin(554,1000,28)
    q=[P(x,t,1,-7)for t in ts]+[P(x,t,-1,-7)for t in ts[::-1]]
    poly=[(d.y,d.z) for d in q]
    p.plate((x,0,0),Y,Z,poly,9,'turned')
    p.tube(q,6.1,'rim',9)
    for d in q[::4]:
        p.screw(d-X*5.0+v3(0,-d.y/32,-(d.z-612)/28),-X,3.5,'bronze')
    # footwells, pedals and heel board
    for s in (-1,1):
        y=s*188
        p.box((-175,y,535),(12,278,214),'blued',4,fillet=9.)
        p.box((-354,y,331),(407,287,11),'iron',4.42)
        for yy in lin(-132,132,11):
            p.box((-355,y+yy,338),(390,4.6,4.0),'alu',1.7)
        for j in (-1,1):
            p.cyl((-431,y+j*141,354),X,7,443,'bright',9,1.31)
    for j in range(3):
        y=-301+71*j
        p.rod((-216,y,340),(-272,y,477),7,'rim',12)
        p.box((-276,y,479),(8,42,70),'boot',3.5,R(-.38,Y))
        for k in range(4):p.box((-282+k*4.5,y,492-12*k),(3,40,3),'gun',.9)
    # round Jaeger and pressure gauges
    dial(p,v3(-173,238,814),68,1.19)
    dial(p,v3(-173,277,690),39,2.04)
    dial(p,v3(-173,150,697),39,1.11)
    dial(p,v3(-173,-178,850),56,.88)
    dial(p,v3(-173,-305,736),41,1.54)
    # magneto pod and eight elbow leads.
    c=v3(-180,12,816)
    p.cyl(c-X*21,-X,70,57,'boot',43,5)
    p.cyl(c-X*53,-X,53,12,'bakelite',40,2.)
    p.cyl(c-X*62,-X,22,13,'bronze',25,2.2)
    p.bolt(c-X*68,-X,12,'gun')
    for k,a in enumerate(circle(8)):
        u=Z*cos(a)+Y*sin(a)
        origin=c+u*59-X*39
        p.rod(origin,origin+u*27,8,'piano',10)
        p.tube([origin+u*27,origin+u*39+X*9,c+u*103+X*36,c+u*104+X*61],3.16,'boot',7,4)
    for y in (-74,27,95):
        c=v3(-177,y,663)
        p.cyl(c-X*10,-X,17,19,'brass',23,1.29)
        p.cyl(c-X*27,-X,5,23,'shaft',12)
        p.cyl(c-X*41,-X,13,15,'bakelite',16,2.)
        p.cyl(c-X*49,-X,8,.81,'brass',16)
    p.tube([(-201,-346,712),(-214,-351,682),(-206,-355,600),(-248,-359,541),(-274,-368,449)],3.81,'tube',8,5)
    p.box((-214,-356,604),(36,30,35),'brass',3)
    p.cyl((-242,-356,605),-X,5,59,'nickel',12)
    p.cyl((-271,-356,605),Y,4.18,44,'brass',10)

def steering(rig,p):
    c=v3(-469,-180,825)
    start=v3(257,-309,442)
    n=(c-start).normalized()
    u,w,n=plane(n,-Y)
    p.rod(start,c,15.4,'nickel',22,2)
    for a,r,h,m in ((415,23,100,'bright'),(482,32,9,'gun'),(493,33,14,'bronze'),(511,26,17,'gun'),(542,21,56,'bright')):
        p.cyl(start+a*n,n,r,h,m,26,1.72)
    # slender riveted wood rim, rounded finger grips on the far side
    s=Part('Four-spoke ash wheel','Cabin')
    s.ring(c,n,187,12.4,'wood',130,12)
    s.ring(c+n*10.6,n,187.5,1.87,'saddle.trim',128,5)
    for j,a in enumerate(circle(36)):
        d=u*cos(a)+w*sin(a)
        s.sphere(c+d*177-n*1.36,(5.7,8,9),'wood',9,6,axes=(d,n,n.cross(d)))
        if j%3==0:s.screw(c+d*188+12*n,n,2.06,'brass')
    for a in circle(4):
        d=u*cos(a)+w*sin(a)
        m=n.cross(d)
        poly=[(17,-19),(36,-12),(117,-8.2),(161,-7.2),(178,-15),(180,15),(161,7.2),(117,8.2),(36,12),(17,19)]
        s.plate(c,d,m,poly,5.5,'bright',3.1)
    s.cyl(c-n*18,n,26,39,'iron',29,2.58)
    s.cyl(c+n*4,n,35,6.21,'nickel',41,1.54)
    s.cyl(c+n*7.5,n,30.6,2.61,'alu',41,1.1)
    for a in circle(6):
        s.screw(c+n*8.86+(u*cos(a)+w*sin(a))*26,n,3.5,'bright')
    return s.finish(c,rig),n
def deflector(p):
    # one arched aero screen in a tiltable bronze cradle
    c=v3(-232,-180,1045)
    v=v3(-.22,0,.976)
    r=125
    corners=[(-r,1),(-r,31)]+[(r*cos(a),31+102*sin(a))for a in lin(pi-.068,0,29)]+[(r,1)]
    p.plate(c,Y,v,corners,4,'glass')
    p.rod(c-Y*130,c+Y*130,9.7,'bright',14,1.6)
    for s in (-1,1):
        d=c+Y*s*126
        p.rod(d-v*11,d+v*70,5.93,'nickel',12,1.36)
        p.cyl(d,Y,17.1,14.2,'bronze',22,1.3)
        p.bolt(d+Y*s*7,s*Y,10,'bright')
        p.plate(d,X,Z,[(-22,-160),(-17,-8),(0,7),(12,0),(83,-155)],6.5,'bright',6)
        p.rod(d+X*49-Z*77,d,5.18,'nickel',12)
    # small fairing beneath screen follows cross-section, open at rear.
    a=[]
    for u in lin(0,1,20):
        row=[]
        for y in lin(-126,126,23):
            x=-245+142*u
            z=981-40*((y-126)/245)**4+63*(1-u)**1.65
            row.append(v3(x,c.y+y,z))
        a.append(row)
    p.grid(a,'bleu',flip=True)
    p.tube(a[0],3.56,'bright',9)
    for side in (0,-1):
        p.grid([[v[side]for v in a],[v[side]-Z*79 for v in a]],'bleu')
class Cabin:
    def __init__(self,rig):
        turned()
        p=Part('Seating • cockpit','Cabin')
        seats(p)
        self.seats=p.finish(rig=rig)
        p=Part('Instrument board • Jaeger dials','Cabin')
        dash(p)
        self.wheel,self.axis=steering(rig,p)
        self.dash=p.finish(rig=rig)
        p=Part('Aero screen','Cabin')
        deflector(p)
        self.screen=p.finish(rig=rig)
    def set(self,path):
        self.wheel.pose(O,Q(self.axis,path.lock(0)*-8.2))
