"""The coastal circuit. World space metres except at the vehicle interface."""
from metal import *
from wheels import BASE, RROLL, TRACK
from motion import smooth_distance, DRIVE

RADIUS=3.22
def raw(f):
    return (.475*f+(.073-.475)*smooth_distance(f,54,122)
             +(.024-.073)*smooth_distance(f,127,190)
             +(.745-.024)*smooth_distance(f,263,312))
ORIGIN=raw(112.)
def station(f):return raw(f)-ORIGIN
def blend01(a,x,y):
    t=np.clip((a-x)/(y-x),0.,1.)
    return t*t*(3.-2.*t)
def middle(x):
    u=np.clip((x+23.)/18.8,0.,1.)
    s=np.clip((x+37.)/18.,0.,1.)
    v=np.maximum(x-10.,0.)
    soft=lambda t:t**3*(10.+t*(-15.+6.*t))
    return (4.28*(1.-soft(u))+.97*np.sin(.22*x)*(1.-soft(s))+
            .0145*v*(v-1.36*(1.-np.exp(-v/1.36))))
def center(x):
    u=sat((x+23.)/18.8)
    s=sat((x+37.)/18.)
    v=max(x-10.,0.)
    soft=lambda t:t**3*(10.+t*(-15.+6.*t))
    return 4.28*(1.-soft(u))+.97*sin(.22*x)*(1.-soft(s))+.0145*v*(v-1.36*(1.-exp(-v/1.36)))
def slope(x):return (center(x+.008)-center(x-.008))/.016
def heading(x):return m.atan(slope(x))
def curvature(x):return (heading(x+.08)-heading(x-.08))/(.16*sqrt(1.+slope(x)**2))

# The rear wheels prescribe the heading. Integrate the distances at all
# four patches once so a steering correction cannot make the tyres slip.
STATIONS=np.linspace(-74.,78.,15201)
cy=middle(STATIONS)
prime=np.gradient(cy,STATIONS)
phi=np.arctan(prime)
patch={}
for j in (-1,1):
    for fore in (False,True):
        x=STATIONS+fore*2.4*np.cos(phi)-j*.60*np.sin(phi)
        y=cy+fore*2.4*np.sin(phi)+j*.60*np.cos(phi)
        a=np.r_[0.,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
        patch[(j,fore)]=a-np.interp(0.,STATIONS,a)

# The high outside loop. Its centre runs backwards and uphill once it has
# crossed the cape, but every vehicle position increases along the low cut.
def crest(x):
    return 2.*RADIUS+3.91*blend01(-x,.35,14.9)-3.27*blend01(-x,17.,32.)
def route(x,v):
    """Distance fields in the unrolled terrain. Values in metres."""
    raw=np.hypot(x,v-RADIUS)-RADIUS
    high=crest(x)
    tilt=(crest(x+.02)-crest(x-.02))/.04
    branch=np.where(x<0.,(v-high)/np.sqrt(1.+tilt*tilt),raw)
    close=(v<RADIUS)&(x<0.)
    branch=np.where(close,-np.minimum(np.abs(branch),np.hypot(x,v)),branch)
    grade=(middle(x+.02)-middle(x-.02))/.04
    main=-v/np.sqrt(1.+grade*grade)
    size=2.29-.346*blend01(x,-6.,.3)*(1.-blend01(x,6.,14.))+.086*np.sin(.58*x)
    bank=1.79+.034*np.cos(.61*x+.355*v)
    lower=np.abs(main)-size
    upper=np.abs(branch)-bank
    radius=.846
    joined=np.maximum(radius-np.abs(lower-upper),0.)/radius
    paved=np.minimum(lower,upper)-.25*radius*joined*joined
    return paved,main,branch

def bank(x):
    start=3.47+1.52*ease(x,-1.2,3.7)+1.3*ease(-x,17.,33.)
    angle=(.071+1.462*(1.-ease(x,2.3,8.1)))*ease(x,-44.,-20.)
    return start,max(angle,.0002)
def point(x,v):
    hinge,angle=bank(x)
    r=3.96/angle
    p=max(0.,v-hinge)
    t=min(p,3.96)/r
    out=max(0.,p-3.96)
    return v3(x,center(x)+min(v,hinge)+r*sin(t)+cos(t)*out,r*(1.-cos(t))+sin(t)*out)
def roll_land(x,v):
    hinge=3.47+1.52*blend01(x,-1.2,3.7)+1.3*blend01(-x,17.,33.)
    angle=(.071+1.462*(1.-blend01(x,2.3,8.1)))*blend01(x,-44.,-20.)
    r=3.96/np.maximum(angle,.0002)
    p=np.maximum(0.,v-hinge)
    t=np.minimum(p,3.96)/r
    out=np.maximum(0.,p-3.96)
    y=middle(x)+np.minimum(v,hinge)+r*np.sin(t)+np.cos(t)*out
    z=r*(1.-np.cos(t))+np.sin(t)*out
    return y,z,t
def flight(s,t=0.):
    a=min(pi,max(0.,s/RADIUS))
    x=(RADIUS-t)*sin(a)+min(s,0.)-max(0.,s-pi*RADIUS)
    y=RADIUS-(RADIUS-t)*cos(a)
    return point(x,y),a
def smooth5(f,a,b):
    u=sat((f-a)/(b-a))
    return u*u*u*(10.+u*(6.*u-15.))
class Path:
    def __init__(self,f):
        self.f=f
        self.d=station(f)
        d=self.d-1.2
        self.heading=heading(d)
        self.rot=Q(Z,self.heading)
        self.inv=self.rot.inverted()
        self.curv=curvature(d)
        self.car=v3(d,center(d),0.)+self.rot@(X*1.2)
        self.progress=float(np.interp(d,STATIONS,patch[(-1,False)]))
        self.angle=self.progress*DRIVE/(.001*RROLL)+1.07
        self.stride=ease(f,117.,210.)
        self.drift=self.d-.013*smooth_distance(f,258.,282.)
        self.release=ease(f,108.,203.)*(1.-smooth5(f,263.,282.))
        self.block=flight(self.drift+.29)[0]+Z*1.33
    def lock(self,s):
        return atan2(2.4*self.curv,1.-s*.6*self.curv)
    def roll(self,s,front):
        return (float(np.interp(self.d-1.2,STATIONS,patch[s,front]))/(.001*RROLL)
                +(.637 if front else -.385)+s*.08)
