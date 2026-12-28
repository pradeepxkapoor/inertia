"""The two paths.

Station d is the distance travelled at the centre of the rear axle. Time is
retimed continuously in the negative. Before the bend every velocity agrees.
Past the turn-in, only the Bugatti is permitted to change its heading.
"""
from metal import *
from wheels import RROLL,TRACK,BASE

CURVE=12500.      # rear axle centreline
EPOCH=165.
SLOW=16.5        # mm per photographed frame near release
DRIVE=54./14.
SEPARATE=242.
COAST=412.

def smooth_distance(t,a,b):
    """Integral of smoothstep(t,a,b) with zero left boundary."""
    if t<=a:return 0.
    if t>=b:return t-(a+b)*.5
    x=(t-a)/(b-a)
    return (b-a)*x**3*(1.-.5*x)
def station(f):
    return ((f-EPOCH)*SLOW-(385-SLOW)*smooth_distance(-f,-155,-106)
            +(26.5-SLOW)*smooth_distance(f,245,347)
            +(56.-26.5)*smooth_distance(f,425,514))
def crank_angle(f):
    if f<=SEPARATE:return station(f)*DRIVE/RROLL+1.07
    # Once the shaft is free there is precisely one more revolution.
    # The polynomial matches speed at the join and ends at rest.
    w=SLOW*DRIVE/RROLL
    exponent=w*(COAST-SEPARATE)/tau
    u=sat((f-SEPARATE)/(COAST-SEPARATE))
    return station(SEPARATE)*DRIVE/RROLL+1.07+tau*(1-(1-u)**exponent)

def rear(d):
    if d<=0:return v3(d-BASE/2,0,0)
    h=d/CURVE
    return v3(CURVE*sin(h)-BASE/2,CURVE*(1-cos(h)),0)
def road(d,t=0):
    return rear(d)+v3(-sin(max(d,0)/CURVE)*t,cos(max(d,0)/CURVE)*t,0)
class Path:
    def __init__(self,f):
        self.f=f
        self.d=station(f)
        self.curved=smooth_distance(self.d,-212.,212.)
        self.heading=self.curved/CURVE
        self.angle=crank_angle(f)
        self.rot=Q(Z,self.heading)
        self.inv=self.rot.inverted()
        self.root=rear(self.d)
        self.car=self.root+self.rot@(X*(BASE/2))
        self.tangent=X*self.d
    def locate(self,p):
        return self.car+self.rot@V(p)
    def lock(self,s):
        return atan2(BASE,CURVE-TRACK*.5*s)*ease(self.d,-212,212)
    def roll(self,s,front):
        radius=CURVE-s*TRACK*.5
        ratio=(m.hypot(radius,BASE) if front else radius)/CURVE
        return (self.d+(ratio-1)*self.curved)/RROLL+(.637 if front else -.385)+s*.08
    def depart(self,part,weight,offset,rotation):
        """Pose a chassis-mounted part in the tangent coordinate system."""
        k=weight
        drift=self.tangent+part.pivot-self.locate(part.pivot)
        part.pose(self.inv@(drift*k+offset),Q(Z,-self.heading*k)@rotation)

def spill(f,a,b):
    # Preserve inertia after a quick release. Even the quiet hold breathes.
    return .82*ease(f,a,b)+.18*ease(f,a,b+91.)+.23*smooth_distance(f,b-5,b+74)/158.

def radians3(degrees,u=1.):
    return rotxyz(*(rad(u*v) for v in degrees))

class Ballistics:
    def __init__(self,machine):
        self.motor=machine
        self.parts=[]
        self.fasteners=[]
        self.design()
        rng=random.Random(24051927)
        def rnd():return rng.uniform(-1,1)
        for fast in self.motor.stock.all:
            u=fast.axis
            travel=rng.uniform(.05,1.)**1.86
            # Oil adhesion, release angle and wind distinguish neighbouring
            # fasteners. A handful remain on stud axes as the plates lift.
            axis=(u+v3(rnd()*.39,rnd()*.4,rnd()*.67)).normalized()
            area=fast.size**2
            scale=15+travel*(.89 if fast.kind=='stud' else 1.)*max(340,805-area*2.2)
            air=axis*scale
            air+=v3(rnd()*196,-163+183*rnd(),128+rnd()*163)*travel
            if air.z<0:air.z*=.58
            turn=v3(rnd(),rnd(),rnd()).normalized()
            delay=rng.uniform(-8,22)+(.0 if fast.kind in ('stud','bolt','screw')else 5.)
            self.fasteners.append((fast,air,turn,rng.uniform(.5,5.6),delay,rng.uniform(-26,27),travel))
    def design(self):
        def choose(name,off,angles,delay=0,length=129):
            self.parts.append((name,self.motor.groups[name],V(off),angles,delay,length))
        # Offsets in mm in the coasting frame after the whole engine rises.
        # The rod and piston group is deliberately readable between the two
        # old castings. Height order plays against the direction of travel.
        choose('moving train',(-153,-481,194),(12,11,29),23,115)
        choose('cam gear',(-397,-264,338),(-24,17,17),-4)
        choose('valves0',(112,-74,217),(-31,-14,15),-4)
        choose('valves1',(-341,-132,253),(8,23,-15),2)
        choose('monobloc0',(456,88,57),(-22,-31,-17),23,96)
        choose('shim0',(330,-166,116),(-27,23,14),29)
        choose('monobloc1',(-471,-44,213),(46,19,22),23,89)
        choose('shim1',(-509,-322,203),(-28,23,16),29)
        choose('sump',(46,-238,-187),(23,16,-12),28)
        choose('crankcase',(261,349,-86),(-24,-11,16),30)
        choose('carrier-1',(-345,-187,-92),(-47,16,3),30)
        choose('carrier1',(419,-247,-188),(27,16,12),30)
        choose('cover-1',(-512,-832,326),(-75,11,17),-11)
        choose('cover1',(411,156,153),(32,-18,-48),-17)
        choose('cam top',(-184,17,405),(23,15,-19),-20)
        choose('timing',(696,72,-133),(-17,29,24),5)
        choose('clutch',(-480,-556,90),(-47,-16,12),5)
        for i in range(8):
            d=i+1
            choose('plate'+str(i),(-465-43*d,-542-19*d,85+7*d+1.5*d**2),
                   (-22+13*d,-18-3*d,16-5*d),7+i,137)
        for i in range(2):
            # From below the cam cover the two three-lobe rotors escape in
            # opposite directions and their paired timing wheels keep turning.
            sign=1-2*i
            choose('rotor'+str(i),(-117+43*sign,-915+52*sign,-12+31*sign),
                   (19,16,21+8*sign),-13,104)
            choose('Roots gear'+str(i),(-247-31*i,-1046-66*i,-34+28*i),
                   (5,-17+13*i,11+11*i),-6,121)
        choose('blower',(334,-710,-166),(-26,18,21),-20,98)
        choose('blower cap-1',(-496,-883,-140),(17,-25,41),-23,94)
        choose('blower cap1',(387,-691,-99),(-26,25,-18),-23,94)
        choose('drive',(619,-436,-261),(15,19,-37),-15,108)
        choose('Zenith',(319,-489,-267),(-26,-9,-42),-8,125)
        choose('manifold',(457,-407,146),(-74,-26,34),-21,92)
        choose('throttle',(-311,-615,-114),(20,13,26),-22,122)
        for i in range(8):
            a=(i-3.5)/4.
            z=305+195*cos(3.2+a*2)
            choose('plug'+str(i),(-188-338*a,-682-237*sin(a*1.6+.52),z+73*cos(i)),
                  (-24+i*11,15*i,58*cos(i*4.3)),-3+3*sin(i),113+4*i)
            choose('lead'+str(i),(-14-378*a,-280-310*cos(a),z+138),
                  (-10+13*i,-30+4*i,26*cos(i)),-2-i)
        choose('header0',(352,467,211),(32,-24,16),-3)
        choose('header1',(-356,327,114),(24,31,-36),-5)
        choose('loom',(-519,-582,338),(-38,-13,15),-15)
        choose('pump',(649,-246,-34),(-25,23,-22),-9)
        choose('coolant',(558,75,354),(-12,6,31),-17)
        choose('oil',(-361,436,-138),(36,8,31),-9)
        others=set(self.motor.groups)-set(n for n,*_ in self.parts)
        assert others=={'exhaust0','exhaust1'}
    def set(self,path):
        f=path.f
        lift=Z*(455*ease(f,195,265)+74*ease(f,261,446))
        free=ease(f,213,277)
        for name,p,offset,angles,delay,length in self.parts:
            k=spill(f,228+delay,228+delay+length)
            p_angle=radians3(angles,k)
            if name.startswith('plate')or name=='clutch':
                p_angle=p_angle@Q(X,path.angle)
            # The blocks and copper gaskets must travel a bore's length
            # vertically before they can separate from the crown rings.
            first=O
            stay=1.
            if name.startswith(('monobloc','shim')):
                h=187 if name.startswith('shim') else 226
                first=Z*h*ease(f,224,251)*(1-ease(f,278,348))
            elif name.startswith(('valves','cam gear')):
                first=Z*249*ease(f,218,254)*(1-ease(f,264,346))
            elif name.startswith(('cover','cam top')):
                first=Z*285*ease(f,208,251)*(1-ease(f,263,351))
            elif name=='manifold':first=-Y*135*ease(f,220,243)*(1-ease(f,253,335))
            elif name=='coolant':
                stay=.745
                first=-Y*162*ease(f,216,251)*(1-ease(f,274,365))
            elif name=='oil':
                first=Y*134*ease(f,222,247)*(1-ease(f,257,322))
            elif name=='sump':
                first=-Z*253*ease(f,228,263)*(1-ease(f,282,358))
            elif name=='crankcase':
                first=-Z*121*ease(f,236,264)*(1-ease(f,275,357))
            elif name.startswith('carrier'):
                sign=-1 if name.endswith('-1')else 1
                first=X*sign*138*ease(f,228,262)*(1-ease(f,281,356))
            elif name.startswith(('rotor','Roots gear','blower')):
                # Slide clear of the blower axis before introducing yaw.
                axial=-158 if name.startswith('rotor')else -253
                if name=='blower':axial=197
                elif name=='blower cap1':axial=276
                elif name=='blower cap-1':axial=-234
                releasing=ease(f,224,269)
                sideways=ease(f,265,340)
                k=spill(f,265,348)
                p_angle=radians3(angles,k)
                first=v3(axial*releasing,-238*ease(f,214,254),-84*ease(f,225,271))*(1.-sideways)
            elif name=='pump':stay=.875
            elif name=='timing':stay=.92
            path.depart(p,free*stay,lift+offset*k+first,p_angle)
        for i in range(2):
            p=self.motor.groups['exhaust'+str(i)]
            k=sin((f-213)*.092)*ease(f,213,251)*(1.-ease(f,266,390))
            p.pose(v3(0,0,4.6)*k,radians3((.3,-.2,0.),k))
        for fast,offset,axis,spin,delay,stretch,travel in self.fasteners:
            u=spill(f,202+delay,351+stretch)
            # Partial unscrewing in the thread prior to ejection.
            turn=ease(f,185+delay,230+delay)
            rise=fast.axis*((25 if fast.kind=='stud' else 9)*turn)
            rot=Q(axis,u*spin)@Q(fast.axis,tau*turn*.95)@fast.rotation
            # All coordinates relative to the parent escaping plate. Ground
            # acceptance is handled after testing the actual assembly.
            fast.part.pose(rise+offset*u,rot)

class Bonnet:
    def __init__(self,coach,radiator):
        self.body=coach
        self.rad=radiator
    def set(self,path):
        f=path.f
        for s in (-1,1):
            delay=0 if s<0 else 9
            flop=ease(f,168+delay,239+delay)
            peel=spill(f,213+delay,362+delay)
            first=s*78*flop
            split=ease(f,188+delay*.4,228+delay*.4)
            if s<0:
                off=v3(-849,-571,285)*peel+v3(0,-332,369)*split
                tilts=(first+51*peel,10*peel,17*peel)
                k=.962
            else:
                # The far wing stays in the bend, held by its rear keeper.
                off=v3(-104,-64,-61)*peel+v3(0,204,126)*split
                tilts=(first*.71-39*peel,5*peel,-6*peel)
                k=.0
            rot=radians3(tilts)
            hood=self.body.hoods[s]
            path.depart(hood,k*peel,off,rot)
            valance=self.body.wings[s]
            sweep=spill(f,236+delay,390+delay)
            valance.pose(v3(24*s,s*125,-41)*sweep,radians3((-s*13,5,7*s),sweep))
            for side,x,upper,lower in self.body.ties:
                if side!=s:continue
                j=(1 if x>400 else -1)
                press=ease(f,162+delay-3*j,181+delay-3*j)
                release=spill(f,165+delay+2*j,355+delay-4*j)
                arc=sin(pi*ease(f,165+delay,273+delay))
                root=upper.pivot-hood.pivot
                diff=(rot@root-root)*peel
                if s<0:
                    shift=off+diff+v3(153*j,-183,76+73*j)*release+Z*55*arc
                    dangle=radians3((s*(72+27*j),21*j,28*j),release)@rot
                else:
                    shift=off+diff+v3(24*j,42,53+36*j)*release+Z*33*arc
                    dangle=radians3((s*(17+11*j),4*j,6*j),release)@rot
                path.depart(upper,min(1.,k*peel*1.06),shift,dangle)
                lower.pose(Y*s*19*press,radians3((-s*111,-12*j,9*s),press))
        k=spill(f,201,353)
        path.depart(self.rad.cap,k*.78,v3(309,-246,363)*k,radians3((26,-57,22),k))
