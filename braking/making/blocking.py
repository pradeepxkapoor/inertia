"""Continuous camera and mechanical cues for a 144-frame bench study."""
import math
import numpy as np

COUNT = 144
RATE = 24
def smooth(lo, hi, t):
    u=max(0.,min(1.,(t-lo)/(hi-lo)))
    return u*u*(3.-2.*u)

def brake(t):
    return math.radians(76*smooth(103,136,t) + 1.42*smooth(124,136,t)*(1.-smooth(136,143,t)))

def sweep(start,end,t):
    u=max(0.,min(1.,(t-start)/(end-start)))
    # Settle outside the two ends of the buck. Hold a steady speed on the metal.
    return 2.57 - 5.67*(.73*u+.27*u*u*(3.-2.*u))

def exposure(t):
    """Abscissae of the forming ribs, longitudinal curves and sheet edge."""
    return (sweep(10.,51.,t), sweep(22.,57.,t), sweep(53.,105.,t))

# Time, target XYZ, azimuth from the exhaust side, elevation,
# distance from subject, 36 mm gate focal length, bank.
SHOT=np.array([
    [-14,  1.165,-.641,.341,  53.,  21.2, 2.046, 46.,-2.2],
    [  0,  1.023,-.506,.354,  43.,  23.4, 2.609, 47.,-1.6],
    [ 16,   .562,-.179,.399,  33.,  25.2, 4.222, 49.,-1.1],
    [ 34,   .081,-.036,.427,  22.,  24.8, 6.033, 51.,-.52],
    [ 54,  -.136,-.006,.459,  12.,  21.8, 7.154, 52.,-.12],
    [ 74,  -.164,-.024,.479,   2.,  17.6, 7.589, 54., .13],
    [ 92,  -.201,-.058,.52,   -7.,  16.2, 7.598, 54., .32],
    [101,  -.312,-.073,.568,  -8.4, 16.7, 7.211, 53., .43],
    [110,  -.697,-.077,.69,   -6.4, 18.2, 5.986, 52., .54],
    [119, -1.023,-.063,.858,   1.,  20.4, 4.618, 51., .62],
    [133, -1.158,-.052,1.018, 16.,  21.1, 3.618, 50., .46],
    [147, -1.224,-.039,1.087, 29.,  19.7, 3.188, 50., .24],
    [163, -1.258,-.034,1.11,  35.,  18.1, 2.999, 50., .08]],np.float64)

def optics(t):
    x,y=SHOT[:,0],SHOT[:,1:]
    i=np.clip(np.searchsorted(x,t)-1,0,len(x)-2)
    deriv=np.diff(y,axis=0)/np.diff(x)[:,None]
    tangents=np.vstack((deriv[0],.5*(deriv[1:]+deriv[:-1]),deriv[-1]))
    w=x[i+1]-x[i];a=(t-x[i])/w
    v=y[i]+a*a*(3-2*a)*(y[i+1]-y[i])+w*a*(1-a)*((1-a)*tangents[i]-a*tangents[i+1])
    center=v[:3]
    yaw,el,roll=np.radians(v[[3,4,7]])
    dist,lens=v[5:7]
    d=np.array([math.cos(el)*math.sin(yaw),-math.cos(el)*math.cos(yaw),math.sin(el)])
    right=np.array([math.cos(yaw),math.sin(yaw),0.])
    up=np.cross(d,right)
    r=math.cos(roll)*right+math.sin(roll)*up
    u=np.cross(d,r)
    eye=center+dist*d
    view=np.vstack((r,-u,-d))
    # Pull from the nearest hub to the body buck, then to the right-hand ram.
    hub=np.array([1.185,-.624,.4])
    ram=np.array([-1.379,-.29,1.116])
    a=smooth(0.,38.,t)
    b=smooth(96.,134.,t)
    focus=(1.-a)*np.dot(hub-eye,-d)+(a-b)*dist+b*np.dot(ram-eye,-d)
    stop=(1.-a)*2.27+(a-b)*5.7+b*2.19
    return eye,view,lens/36,focus,stop

def shutter(t):
    return .211-.16*smooth(11.,39.,t)+.125*smooth(98.,121.,t)
