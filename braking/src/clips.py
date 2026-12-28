"""Stamped retainers, threaded fixings and the hardware that links the cut.
Every flying part starts on the car. A dislodged part follows its own arc.
"""
from tooling import *
from coachwork import pointnet,hump
import buck as B, finish as M

def release(carrier,anchor,endpos,rpy,offset,end,loft,wind,normal=O,snap=0):
    # Retain the movement of the carrier while the shank clears its hole.
    # A low-energy impulse in the surface normal precedes the free flight.
    endpos=A(endpos)
    rpy=np.radians(rpy)
    anchor=A(anchor)
    def fly(ctx):
        T=carrier.T;R=T[:3,:3]
        age=(ctx.release-offset)/(end-offset)
        if age<=0:return T
        t=min(1.,age)
        s=.82*smooth(t)+.18*t*t*(2.-t)
        kick=ease(0,.071,t)*(1.-s)
        n=R@normal
        base=R@anchor+T[:3,3]+kick*n*snap
        d=blend(base,endpos,s)+4*s*(1-s)*v(0,wind,loft)
        ang=rpy*(.28*t+.72*s)
        return around(anchor,rot(ang)@R,d-anchor)
    return fly

def release_part(label,parent,pt,goal,generator,s=.12,early=None,normal=O,snap=0,turn=None):
    rnd=generator.uniform
    if turn is None:turn=(rnd(-235,253),rnd(-163,194),rnd(-192,211))
    offset=rnd(.002,s) if early is None else early
    duration=rnd(.833,.984)
    arc=rnd(.048,.251)
    wind=rnd(-.184,.179)
    return Part(label,fn=release(parent,pt,goal,turn,offset,duration,arc,wind,normal,snap),col='08 • Free hardware')

def dzus_head(p,at,n,r,ang,brass=False):
    """Turn a shouldered pin and mill a true slot through the head."""
    b=frame(n)@rot((0,0,ang))
    c=at+n*.0025
    metal=M.brass if brass else M.bright
    p.cyl(c-.009*n,r*.682,.021,M.steel,n,12,.00062)
    p.bar(c-.016*n-r*.83*b[:,1],c-.016*n+r*.83*b[:,1],.0014,M.bronze,7)
    p.cyl(c+.00081*n,1.453*r,.0019,M.iron,n,17,.00028)
    a=np.linspace(.116,pi-.116,11)
    path=np.stack([np.cos(a),np.sin(a)],axis=1)*r*1.413
    for sign in [-1,1]:
        p.prism(c+.0023*n,path*sign,.0021,metal,b,.00047)
    p.torus(c+.0015*n,r*1.42,r*.049,M.alu,n,20,5)

def shim(p,pt,n,r,kind=0):
    if kind==0:
        p.ring(pt,r*2.115,r*.792,.00261,M.alu,n,24,.00037)
        p.torus(pt+n*.00131,r*1.883,.00042,M.steel,n,21,5)
    elif kind==1:
        p.ring(pt,r*1.954,r*.836,.0023,M.bronze,n,22,.00041)
    else:
        a=np.linspace(0,tau*.913,23)
        q=frame(n)
        curve=pt+(q[:,0]*np.cos(a)[:,None]+q[:,1]*np.sin(a)[:,None])*1.53*r
        p.tube(curve,.298*r,M.steel,7,cap=True)
        for a,b in [(curve[0],curve[1]),(curve[-1],curve[-2])]:
            p.ring(a+.0012*unit(a-b),.0033,.00136,.0024,M.alu,n,9)

def stamped_clip(p,pt,n,r,angle):
    b=frame(n)@rot((0,0,angle))
    path=rounded_xy(.021,.009,.0045,4)
    drilled(p,pt,path,[ellipse(.0045,.0045,12),ellipse(.0022,.0022,9)+(.014,0),ellipse(.0022,.0022,9)+(-.014,0)],.0018,M.steel,b,M.iron)
    for sg in [-1,1]:
        off=pt+b[:,0]*.016*sg-b[:,2]*.004
        p.box(off,(.006,.016,.0091),M.alu,.0014,b,n=2)
    pts=A([[.016,0,.0],[.011,.0,-.008],[.006,.002,-.011],[0,.004,-.012],[-.007,.001,-.011],[-.016,0,-.003]])
    p.tube(pts@b.T+pt,.00165,M.steel,6,s=3,cap=True)

def skin_hardware(c,g):
    rnd=g.uniform
    sites=c.dzus
    u,q=np.asarray([a[1:3] for a in sites]).T
    points=B.surface(u,q);norm=B.normals(u,q)
    for j,(name,x,theta,r) in enumerate(sites):
        parent=c.skin[name]
        pt,n=points[j].copy(),norm[j]
        a=rnd(0,pi)
        if name=='airbrake':pt[2]+=hump(pt)
        parent.ring(pt-.00048*n,r*1.32,r*.979,.00284,M.gunmetal,n,21,.00027)
        parent.torus(pt+.00044*n,r*1.017,.00051,M.bright,n,19,5)
        owner='Dzus / '+name
        # A narrow converging wake above the left side of the car, opening
        # up into a wider bow of fixings ahead of the radiator and lamps.
        if name=='tub':
            mid=v(x+rnd(.259,1.294),pt[1]+rnd(-.334,.416),rnd(.827,1.575))
            span=v(.334,.217,.211)
        elif name=='airbrake':
            mid=v(-1.462+rnd(.261,1.653),pt[1]+rnd(-.26,.166),rnd(1.384,1.932))
            span=v(.338,.326,.226)
        elif name=='tonneau':
            mid=v(x+rnd(.193,1.713),pt[1]+rnd(-.284,.426),rnd(1.314,1.989))
            span=v(.583,.283,.262)
        elif name=='hood':
            mid=v(x+rnd(.314,2.379),pt[1]+rnd(-.5,.39),rnd(1.582,2.424))
            span=v(.587,.395,.238)
        elif name.endswith('panel'):
            mid=v(x+rnd(.174,1.316),pt[1]+rnd(-.358,.377),rnd(.541,1.506))
            span=v(.424,.363,.296)
        else:
            mid=v(x+rnd(1.071,3.288),pt[1]+rnd(-.178,.223),rnd(.648,1.754))
            span=v(.483,.317,.342)
        for k in range(3 if j%4 else 2):
            loc=mid+span*v(rnd(-1,1),rnd(-1,1),rnd(-1,1))
            loc[0]=max(x+.071,min(loc[0],5.064))
            loc[2]=np.clip(loc[2],.342,2.441-.116*max(0,loc[0]-2.780))
            label=[' / quarter-turn pin',' / washer',' / backplate'][k]
            onset=.00031 if k==0 and name=='nearpanel' and x<.45 else None
            # The rolled edge retains a soft sealing shim.
            active=release_part(owner+label,parent,pt,loc,g,s=.109+.021*k,early=onset,normal=n,snap=[.061,.039,-.019][k])
            if k==0:dzus_head(active,pt,n,r,a,j%17==2)
            elif k==1:shim(active,pt+.00186*n,n,r*1.124,(j//3)%3 if j%3 else 0)
            else:
                if j%3==1:
                    spring(active,pt-.018*n,n,.0046,.015,.00117,M.alu,5,10)
                else:stamped_clip(active,pt-.0041*n,n,r,a)
            active.bake()

def radiator_hardware(c,g):
    rnd=g.uniform
    # A thin cage of spring clips, pivot screws and electrical connectors
    # describes the air beyond the front edge of the lamps.
    for sg in [-1,1]:
        for j in range(13):
            if j<8:
                ctr=v(1.716,.636*sg,.581)
                ang=.376+j*tau/8
                pt=ctr+.099*(cos(ang)*Y+sin(ang)*Z)
                n=X
                base=c.wings[sg]
            else:
                pt=v(1.668,.347*sg,.296+(j-8)*.051)
                n=sg*Y
                base=c.coolers[int(sg==1)]
            tip=v(rnd(3.426,5.072),sg*rnd(.452,1.138),rnd(.579,1.742))
            for k in range(2 if j%3 else 3):
                point=tip+v(rnd(-.354,.214),rnd(-.226,.242),rnd(-.277,.312))
                point[0]=min(point[0],5.069)
                p=release_part('Optical mount / stay',base,pt,point,g,.135,normal=n,snap=.062)
                if k==0:
                    if j%2:
                        spring(p,pt-.053*n,n,.0068,.047,.00156,M.bright,9,11)
                        p.torus(pt-.055*n,.0068,.0012,M.steel,frame(n)[:,1],13,4)
                    else:lock(p,pt,.0089,n,.043,ma=M.alu,washer=M.steel)
                elif k==1:shim(p,pt,n,.00941,(j+int(sg==1))%3)
                else:
                    p.cyl(pt+n*.0091,.008,.026,M.ebony,n,13,.0017)
                    p.ring(pt+n*.02,.0098,.004,.009,M.brass,n,13,.00062)
                    p.cyl(pt+n*.028,.0045,.011,M.alu,n,11,.00056)
                p.bake()

def utility_parts(c,g):
    rnd=g.uniform
    # Trunnion pins and splined collars on the frame. Washers heading
    # downwards refer back to the one exceptional piece of brass in the coda.
    for sg in [-1,1]:
        base,tray,diag=c.trellis[sg]
        for j in range(21):
            idx=j%3
            u=j/20
            x=.224+u*1.337
            z=.258 if idx==0 else .646-.119*u
            y=(.584-.286*u)*sg
            anchor=v(x,y,z)
            owner=[base,tray,diag][idx]
            reach=(rnd(.324,1.766) if idx==0 else rnd(.449,2.821))
            goal=v(x+reach,y+rnd(-.513,.512),rnd(.181,.638) if idx==0 else rnd(1.107,2.157))
            n=unit(v(.285,sg,.2))
            p=release_part('Clevis / pivot',owner,anchor,goal,g,.267,normal=n,snap=.044)
            if j%4==0:
                p.cyl(anchor,.0086,.062,M.bright,n,16,.001)
                p.stud(anchor+n*.031,.0125,M.steel,n,M.alu)
                for a in [-.029,-.024,-.018]:p.torus(anchor+a*n,.0086,.00048,M.iron,n,14,5)
            elif j%4==1:
                lock(p,anchor,.0117,n,.049,M.alu,M.steel)
                for a in [-.042,-.038,-.034,-.03]:p.torus(anchor+a*n,.006,.00068,M.steel,n,11,5)
            elif j%4==2:
                p.ring(anchor,.018,.011,.019,M.iron,n,21,.001)
                p.ring(anchor,.0115,.007,.023,M.bronze,n,19,.00085)
                p.torus(anchor+n*.008,.0173,.0016,M.alu,n,19,6)
            else:
                p.ring(anchor,.0123,.0065,.0117,M.bright,n,6,.0007,False)
                p.ring(anchor-.005*n,.0138,.0074,.003,M.steel,n,12,.00041)
            p.bake()
            if j%2:
                t=goal+v(rnd(-.423,.341),rnd(-.357,.384),rnd(-.23,.27))
                t[2]=max(.109,t[2])
                w=release_part('Clevis / keeper',owner,anchor,t,g,.183,normal=n,snap=.037)
                shim(w,anchor+n*.017,n,.0104,(j//2)%3)
                w.bake()

def tail_hardware(c,g):
    rnd=g.uniform
    # Pins and split rings from the two hinge plates on the wind brake.
    for sg in [-1,1]:
        point=B.plan(-1.582,.506*sg)
        for i in range(7):
            n=Y*sg
            x=rnd(-1.081,.421)
            z=rnd(1.297,1.938)
            goal=v(x,rnd(-.657,.665),z+.223*x)
            q=point+n*((i-3)*.0137)
            p=release_part('Wind brake / retainer',c.tub,q,goal,g,.089,normal=n,snap=.031)
            if i==3:
                p.cyl(q,.008,.077,M.steel,n,17,.00081)
                p.cyl(q+n*.037,.012,.01,M.alu,n,16,.001)
                p.torus(q-n*.031,.008,.00072,M.bronze,n,13,5)
            elif i>3:shim(p,q,n,.0097,(i-1)%3)
            else:
                p.ring(q,.0131,.0083,.009,M.steel,n,19,.0011)
                p.torus(q+.004*n,.0123,.0013,M.bright,n,16,5)
            p.bake()
    # Filler locking spring, press-in strainer and its return spring.
    pt=B.plan(-1.844,.265)
    p=release_part('Petrol filler / return spring',c.tub,pt,(-1.137,.273,1.59),g,.048,normal=Z,snap=.078,turn=(41,-42,-117))
    spring(p,pt+.036*Z,Z,.022,.065,.00242,M.steel,8,16)
    p.ring(pt+.097*Z,.027,.014,.0055,M.alu,Z,22,.0011)
    for j in range(5):
        q=pt+v(0,0,.036+j*.01)
        goal=v(rnd(-1.529,-.497),rnd(-.173,.546),rnd(1.017,1.647))
        part=release_part('Petrol filler / keeper',c.tub,q,goal,g,.097,normal=Z,snap=.051)
        if j==0:
            part.ring(q,.041,.034,.004,M.iron,Z,28,.00081)
            part.torus(q+.0019*Z,.036,.00177,M.alu,Z,34,6)
        else:shim(part,q,Z,.009+j*.00075,j%3)
        part.bake()

def make(c):
    g=random.Random(196055)
    skin_hardware(c,g);radiator_hardware(c,g);utility_parts(c,g);tail_hardware(c,g)
