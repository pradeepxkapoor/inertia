"""Nickel plated horseshoe radiator, honeycomb core, screen and instrument."""
from metal import *
from finish import label

def point(t):
    return v3(0,cos(t),sin(t))
def arched(r=220.,z=703.,y=0.,bottom=348.,rz=202.):
    # curve in the Y Z plane. Ordered CCW from car left base to right.
    return [v3(0,y+r,bottom),v3(0,y+r,z)]+[v3(0,y+r*cos(t),z+rz*sin(t))for t in lin(0,pi,69)[1:-1]]+[v3(0,y-r,z),v3(0,y-r,bottom)]
def casing(p):
    rows=[]
    for x,d in [(985,6),(986,2),(989,0),(996,-1),(1003,0),(1117,0),(1121,.4),(1124,2),(1126,6),
                (1126.5,14),(1126.,16.5),(1124.5,19),(1123,20.4),(1112,20.4),(1111,23.5),
                (1006,24),(985,23),(985,6)]:
        rows.append([q+X*x for q in arched(223-d,710,bottom=359,rz=195-d)])
    p.grid(rows,'nickel')
    p.tube([q+X*992 for q in arched(224.5,710,bottom=360,rz=196.6)],1.59,'bright',7)
    p.tube([q+X*1118.5 for q in arched(223.6,710,bottom=360,rz=195.72)],1.67,'nickel',7)
    p.tube([q+X*1124.3 for q in arched(203.5,710,bottom=360,rz=175.64)],2.96,'alu',7)
    p.tube([q+X*1122.7 for q in arched(199.5,710,bottom=360,rz=171.7)],1.65,'bronze',7)
    for s in (-1,1):
        p.box((1056,212*s,360),(144,24,9),'nickel',3)
        p.box((1058,216*s,393),(141,17,57),'nickel',1)
        p.bolt((1088,226*s,394),Y*s,7.5,'bright')
        p.cyl((1057,228*s,512),Y,22.,8.3,'nickel',26,1.9)
        p.cyl((1057,232*s,512),Y,18.3,3.2,'gun',25,.64)
        p.cyl((1057,234*s,512),Y,14,4.2,'nickel',25,1)
        p.bolt((1057,236*s,512),Y*s,7,'bright')
        p.screw((1127,212*s,436),X,4.1)
    p.box((1058,0,361),(144,431,18),'gun',2.8)
def fins(p):
    # separated fin pack and tanks
    outline=arched(201,710,bottom=359,rz=173)
    p.plate((1043,0,0),Y,Z,[(q.y,q.z)for q in outline],101,'piano')
    p.box((1044,0,356),(102,417,48),'blued',6.)
    for x in (992,1094):
        for j in range(-27,28):
            y=j*7.11
            h=342+167*sqrt(max(0,1-(y/199)**2))
            p.box((x,y,371+h*.5),(4.1,1.37,h),'boot',0.)
    for s in (-1,1):
        p.cyl((981,159*s,409),X,22,47,'gun',22,2)
        p.cyl((978,159*s,409),X,26,7,'bronze',30,1.6)
        p.cyl((971,159*s,409),X,19,18,'void')
def screen(p):
    # Slightly standing hex mesh, carrying an enamelled 8.
    # Duplicate edges intentionally overlap where the wires are crimped.
    R=6.61
    i=0
    for row in range(50):
        z=395+1.5*R*row
        for col in range(-18,19):
            y=(col+.5*(row%2))*R*sqrt(3)
            if abs(y)>199:continue
            if z>709 and ((z-709)/176)**2+(y/201)**2>1:continue
            c=v3(1112.8,y,z)
            radial=[point(a+pi/6)for a in circle(6)]
            p.grid([[c+X*d+u*r for u in radial]for d,r in ((-2.6,R),(.2,R),(.31,R-.71),(-1.7,R-1.02))],'grille',True,sm=False)
            i+=1
def badge(p):
    # Enameled oval; letter strokes are drawn onto the badge itself.
    c=v3(1129,0,866)
    def oval(pos,r,w,h,ma):
        p.grid([[pos+X*offset+Y*(r*k*cos(a))+Z*(w*k*sin(a)) for a in circle(60)]for offset,k in ((-h/2,1),(h/2-.5,1),(h/2,.98))],ma,True,caps=True)
    oval(c,50.3,25.,6.1,'nickel')
    oval(c+X*3.01,48.8,23.6,1.53,'ceramic')
    oval(c+X*3.79,45.3,20.,1.28,'red')
    for a in circle(54):
        p.cyl(c+X*3.85+Y*(47*cos(a))+Z*(21.8*sin(a)),X,.91,.42,'red',6)
    glyphs={
        'B':[[(-.31,-.5),(-.31,.5),(.156,.5),(.31,.36),(.31,.14),(.14,.01),(-.31,.01)],
             [(.14,.01),(.33,-.13),(.33,-.35),(.18,-.5),(-.31,-.5)]],
        'U':[[(-.29,.5),(-.29,-.34),(-.12,-.5),(.13,-.5),(.29,-.34),(.29,.5)]],
        'G':[[ (.3,.23),(.3,.38),(.18,.5),(-.18,.5),(-.31,.38),(-.31,-.37),(-.16,-.5),(.16,-.5),(.3,-.37),(.3,-.04),(0,-.04)]],
        'A':[[(-.35,-.5),(-.143,.5),(.14,.5),(.35,-.5)],[(-.18,-.12),(.19,-.12)]],
        'T':[[(-.37,.5),(.37,.5)],[(0,.5),(0,-.5)]],
        'I':[[(0,.5),(0,-.5)]]}
    for i,k in enumerate('BUGATTI'):
        centre=c+X*4.79+Y*((i-3)*10.54+1.25)-Z*2.38
        for stroke in glyphs[k]:
            line=[centre+Y*(a*11.3)+Z*(j*12.2) for a,j in stroke]
            p.tube([q+Y*.45-Z*.67 for q in line],1.4,'void',6)
            p.tube([q+X*1.17 for q in line],1.01,'ceramic',7)
    # black EB monogram
    for line in [[(-5,-2.3),(3,-2.3),(4,-1),(2,0),(4,1.7),(3,2.85),(-5,2.85)],[(0,-2),(0,2)], [(-3,0),(2,0)]]:
        p.tube([c+X*4.62+Y*y+Z*(10.8+z) for y,z in line],.82,'void',6)
def temp(p):
    c=v3(1052,0,906)
    p.lathe(c,Z,[(0,26),(2,37),(8,38),(10,35),(11,31),(13,31),(14,37),(26,37),(29,34),(29,16),(39,14),(43,11),(56,8)],'nickel',43,caps=True)
    p.ring(c+Z*11,Z,32.5,1.59,'gun',46)
    for a in circle(62):
        p.cyl(c+Z*20+(X*cos(a)+Y*sin(a))*37,Z,.85,11.58,'bright',6)
    g=c+Z*88
    p.lathe(g,X,[(-9,33),(-7,37),(-4,39),(4,39),(8,37),(9,34),(9,31),(7,30),(-8,30)],'nickel',44,True)
    p.cyl(g,X,30.2,7,'clay',44,.88)
    for s in (-1,1):
        for j,a in enumerate(lin(-pi/5,pi*1.2,25)):
            v=point(a)
            p.rod(g+X*s*4+v*27,g+X*s*4+v*(22 if j%3==0 else 25),.6,'void',6)
        p.rod(g+X*s*4-Z*20,g+X*s*4+Z*21,1.86,'red',7)
        p.cyl(g+X*s*6,X,29,1.8,'glass',40,.54)
        p.sphere(g+X*s*5-Z*21,3.78,'red',12,6)

class Radiator:
    def __init__(self,rig):
        p=Part('Nickel horseshoe • grille surround','Radiator')
        casing(p);badge(p)
        self.casing=p.finish(rig=rig)
        p=Part('Enamelled honeycomb screen','Radiator')
        screen(p)
        self.screen=p.finish(rig=rig)
        label(self.screen)
        p=Part('Core and headers','Radiator')
        fins(p);self.core=p.finish(rig=rig)
        p=Part('Cap and thermometer','Radiator')
        temp(p)
        self.cap=p.finish(rig=rig)
