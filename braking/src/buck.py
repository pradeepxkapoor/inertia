"""Cross-station metalworking buck used for every panel and trim fit.
Stations follow the open car, set out relative to axle centres. The rear has
the short Le Mans type deck and hydraulic blade, no Mille Miglia headrest.
"""
import numpy as np
from math import pi,sin,cos
AX=1.185
REAR=-2.325
FRONT=1.977
MAXQ=12
# station, max section half-breadth, centre crown, wing crown,
# undertray, wing waist at station, pullback around tail
sections=[
[-2.325,.712,.346,.351,.284,.312,.118],
[-2.310,.737,.390,.389,.260,.312,.114],
[-2.265,.763,.470,.456,.245,.318,.104],
[-2.170,.787,.552,.536,.235,.329,.077],
[-2.020,.813,.655,.641,.223,.352,.039],
[-1.790,.838,.756,.766,.216,.388,.010],
[-1.550,.850,.818,.848,.207,.405,0],
[-1.320,.853,.851,.897,.197,.410,0],
[-1.120,.854,.861,.909,.187,.410,0],
[-.865, .851,.852,.909,.179,.410,0],
[-.675, .844,.843,.890,.172,.410,0],
[-.420, .838,.835,.860,.167,.410,0],
[-.150, .833,.831,.844,.164,.410,0],
[.120,  .832,.849,.846,.164,.410,0],
[.415,  .833,.842,.862,.166,.410,0],
[.790,  .839,.832,.879,.172,.410,0],
[1.195, .846,.815,.875,.185,.409,0],
[1.400, .847,.791,.854,.196,.405,0],
[1.572, .838,.749,.818,.210,.398,-.007],
[1.718, .811,.699,.757,.222,.389,-.015],
[1.812, .764,.654,.697,.234,.384,-.024],
[1.889, .688,.602,.610,.243,.383,-.036],
[1.938, .604,.557,.519,.252,.389,-.050],
[1.963, .518,.536,.459,.259,.389,-.053],
[1.977, .474,.534,.447,.267,.388,-.054]]
def profiles():
    rows=[]
    for x,w,t,high,b,l,s in sections:
        # local controls include a subtle longitudinal swage dropping into the scoop
        h=t-b
        f=high-l
        q=np.array([
            (0,t),(.351*w,t-.005),(.615*w,t-.033),(.772*w,high+.009),
            (.906*w,high-.005),(.998*w,l+.756*f),(1.005*w,l+.38*f),
            (.999*w,l),(.977*w,b+.29*(l-b)),(.913*w,b+.018*(l-b)),
            (.71*w,b-.004),(.382*w,b),(0,b)])
        if x>1.885:
            port=np.array([(0,.533),(.154,.528),(.296,.514),(.418,.484),
                         (.471,.430),(.479,.375),(.462,.323),(.412,.287),
                         (.356,.273),(.280,.267),(.193,.267),(.099,.267),(0,.267)])
            blend=np.clip((x-1.87)/.107,0,1)
            port[:,0]*=w/.474
            port[:,1]=(port[:,1]-.267)*(t-b)/(.533-.267)+b
            q=q*(1-blend)+port*blend
        # Explicit end tangency. Grille rolls under toward inner edge.
        d=x+s*(q[:,0]/w)**2
        if x>1.49:
            d-=np.where(q[:,1]>.4,.026,.08)*(np.abs((q[:,1]-.4)/.17)**1.7)*((x-1.49)/.487)**5
        if x>=1.977:d-=.009
        if x<=-2.310:d+=.045*(np.arange(13)/12.)**2
        rows.append(np.column_stack([d,q]))
    return np.array(rows)
ROWS=profiles()
KNOT=np.array(sections)[:,0].copy()
def derivatives():
    x=KNOT
    h=np.diff(x)
    a=np.eye(len(x))
    a[1:-1,1:-1]*=0
    j=np.arange(1,len(x)-1)
    a[j,j-1]=h[:-1]; a[j,j]=2*(h[1:]+h[:-1]); a[j,j+1]=h[1:]
    b=np.zeros_like(ROWS)
    b[1:-1]=6*np.diff(np.diff(ROWS,axis=0)/h[:,None,None],axis=0)
    return np.linalg.solve(a,b.reshape((len(x),-1))).reshape(b.shape)
SECOND=derivatives()
def surface(x,q):
    x,q=np.broadcast_arrays(np.asarray(x,dtype=float),np.asarray(q,dtype=float))
    x=np.clip(x,REAR,FRONT)
    i=np.clip(np.searchsorted(KNOT,x,side='right')-1,0,len(KNOT)-2)
    dx=KNOT[i+1]-KNOT[i]
    f=((x-KNOT[i])/dx)
    g=1-f
    sd=np.where(q<0,-1.,1.)
    u=np.minimum(np.abs(q),MAXQ)
    j=np.floor(u).astype(np.int32)
    w=u-j
    w0=1-w
    result=np.zeros(x.shape+(3,))
    h=dx*dx/6
    for a,bw in enumerate([(w0**3)/6,(4-6*w*w+3*w**3)/6,(4-6*w0*w0+3*w0**3)/6,w**3/6]):
        k=j+a-1
        s=np.where((k<0)|(k>MAXQ),-sd,sd)
        k=MAXQ-np.abs(MAXQ-np.abs(k))
        v=ROWS[i,k]*g[...,None]+ROWS[i+1,k]*f[...,None]+SECOND[i,k]*((g**3-g)*h)[...,None]+SECOND[i+1,k]*((f**3-f)*h)[...,None]
        v[...,1]*=s
        result+=v*bw[...,None]
    # Shaped intake blister with a closed trailing taper.
    y=result[...,1]
    blister=np.exp(-((y+.329)/.141)**4)
    strength=np.exp(-((x-1.44)/.475)**2)
    fade=np.clip((1.834-x)/.23,0,1)
    result[...,2]+=.081*strength*blister*(fade**2*(3-2*fade))*np.clip((3.32-u)/.75,0,1)
    return result
def normals(x,q):
    dx=surface(x+.00015,q)-surface(x-.00015,q)
    dq=surface(x,q+.0005)-surface(x,q-.0005)
    n=np.cross(dx,dq)
    return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1.e-9)
def sideq(x,z):
    '''Find section coordinates for a projected elevation.'''
    x,z=np.broadcast_arrays(np.asarray(x,dtype=float),np.asarray(z,dtype=float))
    lo=x*0+3.36
    hi=x*0+9.6
    for _ in range(18):
        mid=(lo+hi)*.5
        test=surface(x,mid)[...,2]>z
        lo=np.where(test,mid,lo)
        hi=np.where(test,hi,mid)
    return (lo+hi)*.5
def topq(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,dtype=float),np.asarray(y,dtype=float))
    lo=x*0
    hi=lo+4.85
    for _ in range(18):
        mid=(lo+hi)*.5
        test=surface(x,mid)[...,1]<np.abs(y)
        lo=np.where(test,mid,lo)
        hi=np.where(test,hi,mid)
    return (lo+hi)*.5*np.sign(y)
def plan(x,y,d=0):
    q=topq(x,y)
    a=surface(x,q)
    return a+d*normals(x,q) if d else a
def side(x,z,sg=-1,d=0):
    q=sg*sideq(x,z)
    a=surface(x,q)
    return a+d*normals(x,q) if d else a
