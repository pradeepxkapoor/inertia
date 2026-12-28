"""Hand lofted body. Central hinge and lapped bonnets carry their own louvres,
metal returns, lacing, buckle tongues and stencil.
"""
from metal import *
from finish import label

class Loft:
    # Piecewise cubic ordinate tables, slope limited through sign changes.
    def __init__(self,stations):
        self.x,self.y=zip(*stations)
        dx=np.diff(self.x); dy=np.diff(self.y)
        s=dy/dx
        self.slopes=[s[0]]+[0. if a*b<=0 else 2*a*b/(a+b) for a,b in zip(s[:-1],s[1:])]+[s[-1]]
    def __call__(self,x):
        if x<=self.x[0]:return float(self.y[0])
        if x>=self.x[-1]:return float(self.y[-1])
        import bisect
        i=bisect.bisect(self.x,x)-1
        w=self.x[i+1]-self.x[i]
        t=(x-self.x[i])/w
        return float(blend(self.y[i],self.y[i+1],t*t*(3-2*t))+w*t*(1-t)*((1-t)*self.slopes[i]-t*self.slopes[i+1]))

beam=Loft([(-2092,3),(-2057,70),(-1975,153),(-1830,246),(-1645,315),(-1380,366),(-1180,395),(-992,411),(-660,423),(-400,417),(-167,402),(4,383),(219,357),(480,320),(768,266),(980,225),(1120,219)])
top=Loft([(-2092,716),(-2000,747),(-1732,824),(-1500,873),(-1247,910),(-1027,934),(-839,941),(-540,967),(-307,985),(-123,976),(-23,962),(99,951),(560,929),(890,910),(1010,904),(1140,904)])
base=Loft([(-2092,432),(-2000,385),(-1740,293),(-1470,235),(-1180,222),(-822,223),(-440,230),(-165,231),(255,231),(584,239),(928,255),(1123,258)])
cockpit=Loft([(-1058,1000),(-1039,858),(-1015,716),(-981,557),(-942,484),(-888,447),(-823,436),(-740,434),(-663,436),(-560,444),(-504,459),(-450,490),(-407,534),(-368,627),(-320,829),(-299,1000)])

@lru_cache(16000)
def axes(x):
    w=beam(x);z=top(x);q=base(x)
    lower=409+max(0,q-320)*.67
    h=538+max(0,q-325)*.20
    k=z-(132+w*.255)
    return (w,z,q,lower,h,k)

def P(x,t,s,d=0):
    # t grows from the returned sill, round the shoulder to the crown.
    w,z,q,lower,h,k=axes(x)
    if t<40:
        r=min(30.,w*.75)
        a=(1-t/40)*pi/2
        return v3(x,s*(w-r+(r+d)*cos(a)),q+r-(r+d)*sin(a))
    if t<220:y=w;zz=blend(q+min(30.,w*.75),lower,(t-40)/180)
    elif t<360:y=w;zz=blend(lower,h,(t-220)/140)
    elif t<540:y=w;zz=blend(h,k,(t-360)/180)
    else:
        a=(t-540)/460*pi/2
        y=w*cos(a);zz=k+(z-k)*sin(a)
        norm=v3(0.,s*(z-k)*cos(a),w*sin(a)).normalized()
        return v3(x,s*y,zz)+norm*d
    return v3(x,s*(y+d),zz)

def normal(x,t,s):
    return (P(x,t,s,1)-P(x,t,s)).normalized()
def brow(x,t,s,d=0):
    return P(x,t,s,d)+X*max(0,-x-2020)*.04

def shell(p,outer,inside,mat,back='alu',flip=False,ends='0123',edge='alu'):
    # 'outer' is V × U rows, oriented tangent-U cross tangent-V
    p.grid(outer,mat,flip=flip)
    p.grid(inside,back,flip=not flip)
    for n in ends:
        a,b={'0':(outer[0],inside[0]),'1':([v[-1] for v in outer],[v[-1] for v in inside]),'2':(outer[-1][::-1],inside[-1][::-1]),'3':([v[0] for v in outer[::-1]],[v[0] for v in inside[::-1]])}[n]
        p.grid([a,b],edge,flip=not flip,sm=False)
def strips(p,s,xs,ts,mat,d=0,th=2.4,edge='alu',back='alu',ends='0123'):
    stage=[[[P(x,t,s,r) for t in ts]for x in xs] for r in (d,d-th)]
    shell(p,*stage,mat,back,s<0,ends,edge)
def bead(p,s,xs,t,d=0,mat='alu',r=2.2):
    p.tube([P(x,t,s,d) for x in xs],r,mat,7)

def fleck(p,s,x,t,d,dx,dt,w,mat,rng):
    # A narrow irregular bare patch lofted on the original enamel.
    rows=[]
    mag=max(.1,m.hypot(dx,dt))
    for u in (0,.13,.26,.38,.61,.79,.9,1.):
        r=sin(u*pi)*.98+.02
        rows.append([P(x+u*dx-v*dt,t+u*dt+v*dx,s,d) for v in
                     (-r*w*rng.uniform(.45,1.25)/mag,r*w*rng.uniform(.41,1.12)/mag)])
    p.grid(rows,mat,flip=s>0)
def seep(p,s,x,t,d,rng):
    if rng.random()<.49:return
    r=rng.uniform(7.,36.)
    # A trace of oil slips down and back under the head.
    x-=2;t-=3
    tx=-r*rng.uniform(.43,1.7)
    ty=-r*.72
    fleck(p,s,x,t,d,tx,ty,rng.uniform(.63,2.34),'grease',rng)
    if rng.random()<.61:
        u=rng.uniform(.28,.56)
        fleck(p,s,x,t,d+.03,tx*u,ty*u,.65,'primer',rng)
    for _ in range(6):
        u=rng.uniform(.18,1.19)
        fleck(p,s,x+tx*u+rng.uniform(-2,2),t+ty*u+rng.uniform(-3,3),d+.067,-1.29,-.87,.29,'grease',rng)

def customs_seal(p,s,x):
    # This individual car carries a crimped lead token on red waxed thread.
    anchor=P(x,507,s,11)-X*23-Z*8
    v=Y*s
    knot=anchor-X*11+v*8-Z*12
    tag=knot-X*25+v*3-Z*34
    pts=[anchor+v*3,knot,tag+X*6+Z*9,tag-X*4-Z*10,tag-X*5+Z*9,knot-X*1.46,anchor-v*4,anchor+X*4,anchor+v*3]
    p.tube(pts,1.04,'twine',7,5)
    for j in range(3):p.ring(knot+Z*j*1.39,X+Z,2.14,.953,'twine',11,5)
    for j in (-1,1):
        p.tube([knot+X*2*j,knot+X*7*j+v*3-Z*3,knot+X*(11*j-2)+v*4-Z*(9+6*j)],.92,'twine',6,4)
    n=(v+X*.13-Z*.07).normalized()
    p.cyl(tag,n,10.44,5.29,'iron',20,1.38)
    p.ring(tag+n*2.5,n,7.73,.64,'alu',16,5)
    for z in (-2.47,2.47):p.ring(tag+n*2.67+Z*z,n,2.76,.63,'rim',11,5)

def vents(p,s,start,stop,n,t1,t2,h,mat='bonnet',d=0):
    # Rolled cuts. The rear lip has a visibly darker opening beneath it.
    pitch=(stop-start)/n
    for i in range(n):
        x=start+i*pitch
        w=.895*pitch
        # normal blend from sealed shoulders into open centre
        margin=min(.18,7/(t2-t1))
        tt=[0.,margin*.29,margin,1-margin,1-margin*.29,1.]
        profile=[0.,.68,1.,1.,.68,0.]
        if t1>=530:
            tt[3:3]=[.34,.5,.66]
            profile[3:3]=[1.,1.,1.]
        rt=[blend(t1,t2,u) for u in tt]
        rows=[]
        for dx,q in ((-.05,.01),(-.044,.67),(0,1),(.11,.986),(.68,.49),(.93,.095),(1,-.035)):
            rows.append([P(x+dx*w,t,s,d+.069+f*h*q) for t,f in zip(rt,profile)])
        p.grid(rows,['void','gun',mat,mat,mat,mat],flip=s<0)
def bonnet_panel(s,rig):
    p=Part(('Near' if s<0 else 'Far')+' • folded bonnet','Bonnet')
    a,b=10,983
    ts=[360,493,540]+lin(550,998,37)
    strips(p,s,lin(a,b,36),ts,'bonnet',1.5,2.05)
    bead(p,s,lin(10,983,27),362,1.9,'bleu',2.15)
    for x in (a,b):
        p.tube([P(x,t,s,-2) for t in ts],2.4,'rim',7)
        for t in [378,433,493,545,638,697,776,884,982]:
            p.screw(P(x+(5 if x==a else -5),t,s,1.72),normal(x,t,s),2.7,'rim')
    vents(p,s,74,934,34,388,526,9.3,'bonnet',1.5)
    if s<0:
        vents(p,s,123,484,17,552,618,6.7,'bonnet',1.5)
        vents(p,s,594,887,14,552,618,6.7,'bonnet',1.5)
        c=P(537,625,s,2)
        n=normal(537,625,s)
        p.sleeve(c+n*2,n,31,24,4.3,'nickel',40,.82)
        p.cyl(c+n*.72,n,24.4,1.2,'void',38)
        p.ring(c+n*2,n,17,1.7,'gun')
        p.cyl(c+n*1.58,n,14.5,.7,'piano',28)
    else:vents(p,s,130,886,36,552,618,6.5,'bonnet',1.5)
    vents(p,s,154,734,26,697,804,6.3,'bonnet',1.5)
    vents(p,s,94,871,35,828,953,6.4,'bonnet',1.5)
    # Inside beads and hinge knuckles
    for t in (368,988):
        bead(p,s,lin(10,983,34),t,-2.3,'alu',3.1)
    for k in range(21):
        x=22+45.55*k+(0 if s<0 else 22.4)
        c=v3(x,0,top(x)+4.4)
        p.cyl(c,X,5.3,21.5,'brass',14,.61)
        p.box(c-Z*3+Y*(7*s),(20.7,13.5,1.9),'brass',.51)
        p.cyl(c-Z*1.68+Y*(10*s),Z,2.,1.4,'bronze',7)
    p.tube([P(x,1000,s,-1)for x in lin(14,983,31)],2.41,'bronze')
    rng=random.Random(53+s)
    for x in (13,977):
        for _ in range(17):
            t=rng.uniform(371,927)
            w=rng.uniform(.18,.79)
            fleck(p,s,x+rng.uniform(-1.6,3.),t,1.712,rng.uniform(-1.,1.),rng.uniform(1.2,9.),w,'exposed' if rng.random()<.53 else 'primer',rng)
    for _ in range(32):
        x=rng.uniform(11.,967.)
        fleck(p,s,x,365+rng.uniform(-1.,3.3),1.72,rng.uniform(1.2,8.),rng.uniform(-.82,1.26),rng.uniform(.13,.73),'exposed',rng)
    o=p.finish((485,0,top(485)),rig)
    label(o)
    return o

def strap(s,x,rig):
    p=Part('Bonnet tie • leather upper','Bonnet')
    width=35
    # Cross section of aged leather, two outer seams, darkened holes.
    rowts=lin(500,1000,39)
    strips(p,s,lin(x-width/2,x+width/2,5),rowts,'strap',8.9,4.7,'saddle.trim','saddle')
    for side in (-1,1):
        x1=x+side*(width/2-2)
        p.tube([P(x1,t,s,9.25)for t in rowts],.55,'saddle.trim',5)
        for t in range(518,961,12):
            p.rod(P(x1,t,s,9.29),P(x1,t+7,s,9.29),.54,'cord',5)
    c=P(x,507,s,11)
    u=normal(x,507,s)
    for k in (-1,1):
        p.cyl(c+X*23*k,Z,3.23,41,'nickel',10,.59)
        p.cyl(c+Z*18.5*k,X,3.1,48,'nickel',10,.66)
    p.cyl(c+Z*18,X,5.0,37,'bright',14,.75)
    p.rod(c-Z*17,c+Z*19+u*6.1,2.,'nickel',10)
    for t in (547,569,591,613,635):
        c=P(x,t,s,9.6)
        p.cyl(c,normal(x,t,s),2.64,.67,'void',10)
    # top lacing loop
    strips(p,s,lin(x-20,x+20,3),lin(535,548,6),'saddle.trim',12,9,'strap','saddle')
    if x==960 and s<0:customs_seal(p,s,x)
    upper=p.finish(P(x,992,s),rig)
    p=Part('Bonnet tie • keeper & toggle','Bonnet')
    strips(p,s,lin(x-width/2,x+width/2,4),[432,447,495,515,537],'strap',7,4,'saddle.trim','strap')
    # folded leather end splays away from car in a tiny arc
    rows=[]
    for t,depth,w in ((518,12,16),(503,17,16),(476,21,16),(452,22,16),(437,26,15),(427,30,10),(424,32,5)):
        rows.append([P(x+j*w,t,s,depth)for j in (-1,0,1)])
    shell(p,rows,[[pt-Y*s*3.22 for pt in row] for row in rows],'strap','saddle',s>0,edge='saddle.trim')
    c=P(x,428,s,9)
    p.cyl(c,X,5,31,'nickel',12,.7)
    p.cyl(c-Z*29,Z,6.4,52,'gun',15,1.05)
    p.spring(c-Z*53,c-Z*5,6.96,1.3,13,'bright',5,10)
    p.cyl(c-Z*62,Z,3.4,22,'bright',12,.6)
    p.ring(c-Z*71,X,6.23,2.4,'nickel',16,6)
    p.bolt(c-Z*72-Y*s*9,Y*s,7.3,'iron')
    return upper,p.finish(c-Z*72,rig)

def seat_opening(s,p):
    # Keep the cockpit cut-out rolled over the padded leather edge.
    xs=lin(-1058,-299,116)
    over=[]
    for x in xs:
        stop=cockpit(x)
        over.append([P(x,t,s)for t in lin(220,stop,39)])
    inside=[[P(x,t,s,-2.3)for t in lin(220,cockpit(x),39)]for x in xs]
    shell(p,over,inside,'bleu','blued',flip=s<0,ends='1',edge='rim')
    p.tube([P(x,cockpit(x),s,-1.5) for x in xs],5.4,'blued',10)
    p.tube([P(x,cockpit(x),s,-1.16)-Z*3.4 for x in xs],4.82,'saddle.trim',10)
    for x in lin(-997,-368,15):
        t=cockpit(x)-20
        p.screw(P(x,t,s),normal(x,t,s),3.69,'bright')
    # rolled horseshoe edge of the door interrupted by a small step bracket
    x=-770
    p.box(P(x,428,s,3.),(84,12,13),'rim',5.3)
    for j in (-1,1):p.screw(P(x+j*31,429,s,8),Y*s,3.1,'iron')
def tail_panel(s,p):
    xs=lin(-2092,-1058,64)
    ts=[0,8,16,24,32,40,105,180,220,360,460,540]+lin(553,1000,35)
    strips(p,s,xs,ts,'tail',-.21,2.61,'bleu','blued',ends='03')
    # Curved join down the aft quarter where sheet meets chassis
    p.tube([P(x,220,s) for x in xs],1.21,'blued',6)
    # Fuel tank louvres
    for q in (313,455):vents(p,s,-2032,-1951,4,q,q+67,6.1,'bleu')
    for x in lin(-1805,-1150,16):
        p.bolt(P(x,233,s),s*Y,4,'alu','gun')
    for t in (81,133,191,242,300):
        p.screw(P(-1790,t,s),s*Y,3.7,'bright')
    p.tube([P(-1790,t,s,.87) for t in lin(29,221,9)],1.19,'blued',5)
def tank_cap(p):
    c=P(-1223,1000,-1)
    p.lathe(c,Z,[(0,58),(2,59),(5,52),(6,43),(17,42),(19,51),(29,51),(30,48),(31,38),(32,37)],'nickel',59,caps=True)
    p.ring(c+Z*16,Z,44,1.8,'gun',40)
    p.cyl(c+Z*33,Z,25,3,'alu',38,1)
    for a in circle(46):
        p.cyl(c+Z*24+(X*cos(a)+Y*sin(a))*51,Z,1.82,9.1,'bright',6)
    for a in circle(8):
        p.screw(c+Z*2+(X*cos(a)+Y*sin(a))*55,Z,2.75,'bright')
    p.box(c+Z*35,(115,16.5,6.5),'nickel',2.95,R(-.21,Z))
    p.cyl(c+Z*39,Z,8,4.6,'bronze',8,.7)

def long_panel(s,rig):
    # bolted lower sides stay under the cockpit, leading belly pan peels later
    p=Part('Chassis side plate','Coachwork')
    ts=[0,8,16,24,32,40,89,130,170,220]
    strips(p,s,lin(-1057,221,61),ts,'bleu',-1.2,2.27,'bleu','blued',ends='023')
    vents(p,s,-856,180,49,42,118,7.,'bleu',-1)
    strips(p,s,lin(-299,6,23),[220,360,452,540]+lin(551,1000,27),'bleu',0,2.5,'bleu','blued',ends='02')
    # scuttle/join stiffener at the hinge end
    p.tube([P(3.5,t,s,-1.5)for t in [220,360,490,540]+lin(554,994,28)],3.1,'bleu',8)
    for t in lin(244,945,15):
        p.screw(P(-4,t,s,.32),normal(-4,t,s),2.89,'rim')
    rng=random.Random(473+s)
    for x in lin(-944,180,25):
        p.bolt(P(x,175,s),Y*s,4.7,'rim','bronze')
        seep(p,s,x,175,-.95,rng)
    # safety-wire paired heads, irregularly tensioned
    for x in lin(-929,199,14):
        for t in (200,236):
            if x>8 and t>200:continue
            p.bolt(P(x,t,s),Y*s,5.96,'bright','gun')
            if t<220:seep(p,s,x,t,-.97,rng)
        if x<0:
            p.tube([P(x,199,s,4.4),P(x,236,s,4.4),P(x+86.7,199,s,4.4)],.61,'bright',5)
    bead(p,s,lin(-1055,218,40),219,0,'blued',1.86)
    # Rear cable adjusters and traction hardware
    for x in (-1000,-522,-407):
        c=P(x,204,s,12)
        p.box(c,(27,19,53),'blued',3.1)
        p.cyl(c+Y*s*12,Y,11.4,13,'bright',14,1.15)
        p.bolt(c+Y*s*18,Y*s,6.12,'bright')
    p.rod(P(-986,204,s,28),P(-519,204,s,28),4.47,'gun',14)
    p.rod(P(-644,204,s,28),P(-545,204,s,28),8.8,'rim',8,.54)
    return p.finish(rig=rig)

def wing(s,rig):
    p=Part('Fore valance','Coachwork')
    xs=lin(222,977,35)
    strips(p,s,xs,[0,8,16,24,32,40,89,130,173,219],'bleu',-1.2,2.2)
    strips(p,s,lin(9,984,42),[220,264,300,358],'bleu',-.5,2.2)
    bead(p,s,xs,217,0,'blued',1.26)
    bead(p,s,lin(10,982,41),355,.6,'gun',1.46)
    vents(p,s,244,764,25,43,124,6.,'bleu',-1.)
    vents(p,s,860,955,5,43,124,6.,'bleu',-1.)
    # fastener safety wiring
    prev=None
    rng=random.Random(251+s)
    for x in lin(47,972,13):
        for t in (180,236):
            if x<222 and t==180:continue
            p.bolt(P(x,t,s),s*Y,5.45,'bright')
            seep(p,s,x,t,-.36 if t>220 else -.95,rng)
        a=P(x,236,s,4.9);d=P(x,180,s,4.9)
        if x>222:
            p.tube([prev,d,a],.74,'bright',6)
        prev=a
    # little flared air scoop near the cowl
    shape=[]
    for x,k in ((146,1.),(126,.84),(90,.56),(74,.33),(65,.1)):
        shape.append([P(x,313+27*sin(a),s,1+k*22*cos(a)) for a in lin(-pi/2,pi/2,13)])
    p.grid(shape,'bleu')
    p.tube(shape[0],1.56,'bleu',6)
    p.geometry(shape[0],[tuple(range(len(shape[0])))],'void',False)
    # Stone strikes on the outer lip and returned sill.
    for _ in range(83):
        x=rng.uniform(228.,952.)
        t=rng.uniform(335.,354.) if rng.random()>.72 else rng.uniform(21.,43.)
        fleck(p,s,x,t,-.28 if t>300 else -.89,-rng.uniform(1.2,7.),rng.uniform(-1.6,1.6),rng.uniform(.19,.87),'exposed' if rng.random()>.63 else 'primer',rng)
    if s<0:
        # A fatigue crack was stop-drilled. Three staples hold the old seam.
        pts=[(698,357),(702,352),(702,347),(699,339),(700,336),(692,329),(690,321),(684,318),(683,312)]
        p.tube([P(x,t,s,-.37)for x,t in pts],.67,'primer',5)
        for x,t in pts[::4]:p.cyl(P(x,t,s,-.42),Y,1.58,.46,'void',8)
        for x,t in pts[1:-1:2]:
            p.tube([P(x+i,t-i*.33,s,d)for i,d in ((-5,-2),(-5,1),(-3,2.8),(3,2.7),(5,1),(5,-2))],.731,'bronze',6)
    return p.finish(rig=rig)

def gear_change(p):
    # Right-hand position only. Brake and shift levers are outside.
    a=P(-233,333,-1,4)
    p.box(a,(97,9,124),'boot',4,fillet=14)
    for i in (-1,1):
        for j in (-1,0,1):p.screw(a+X*44*i+Z*49*j-Y*6,-Y,4,'bright')
    p.box(a+Z*20-Y*6,(82,3,15),'void',1.2)
    p.rod(a+Z*16-Y*10,a+X*22+Z*181-Y*66,9.7,'iron',14,1.)
    p.cyl(a+X*22+Z*183-Y*66,Z,11,14,'brass',14,1.)
    d=P(-393,211,-1,41)
    p.cyl(d+Y*21,Y,21,58,'gun',20,1)
    p.cyl(d,-Y,20,18,'nickel',20,2.5)
    p.bolt(d-Y*11,-Y,12,'bronze')
    p.tube([d-X*40-Z*70,d,d+X*66+Z*118,d+X*218+Z*281],9.68,'bright',16,4)
    p.sphere(d+X*218+Z*281,16.16,'bronze',20,11)
    p.rod(d-X*42-Z*71,P(-950,184,-1,37),2.33,'iron')
    p.rod(d-X*44-Z*72,d-X*89-Z*69,4.6,'brass',10)
    p.box(d-X*23-Z*40,(28,36,12),'gun',2.7,R(-.45,Y))

class Coach:
    def __init__(self,rig):
        self.hoods={}; self.ties=[];self.wings={};self.hinges=[]
        body=Part('Monoposto • boat tail','Coachwork')
        for s in (-1,1):
            tail_panel(s,body)
            seat_opening(s,body)
            self.hoods[s]=bonnet_panel(s,rig)
            long_panel(s,rig)
            self.wings[s]=wing(s,rig)
            for x in (46,960):self.ties.append((s,x,*strap(s,x,rig)))
        tank_cap(body)
        gear_change(body)
        # close tail vertical ridge
        body.tube([P(-2092,t,1)-Y*3 for t in [42,220,360,540,640,795,986]],3.28,'bleu',7)
        o=body.finish(rig=rig)
        label(o)
