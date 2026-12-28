"""Continuous path, steering, exposure and moving lens. Metres and frames at 24 fps."""
import numpy as np
from math import pi,sin,cos
COUNT=336
RATE=24
CUTS={'Running water':0,'Opposite lock':68,'Release':112,'Crest':212,'Return':265,'Exit':283}

def smooth(a,b,t):
    v=max(0.,min(1.,(t-a)/(b-a)))
    return v*v*(3.-2.*v)

def curve(t,table,closed=False):
    """Slope-continuous interpolation on unequally spaced keys."""
    data=np.asarray(table,dtype=float)
    x,y=data[:,0],data[:,1:]
    u=np.clip(t,x[0],x[-1])
    i=np.clip(np.searchsorted(x,u,side='right')-1,0,len(x)-2)
    sec=np.diff(y,axis=0)/np.diff(x)[:,None]
    tangents=np.vstack((sec[0],.5*(sec[1:]+sec[:-1]),sec[-1]))
    if closed:tangents[0]=tangents[-1]=0.
    dt=x[i+1]-x[i]
    k=((u-x[i])/dt)[...,None]
    return y[i]+k*k*(3.-2.*k)*(y[i+1]-y[i])+dt[...,None]*k*(1.-k)*((1.-k)*tangents[i]-k*tangents[i+1])

def speed(t):
    # Camera time stretches while the path continues to advance.
    table=[(-2,.959),(21,.994),(59,.937),(80,.883),(93,.669),
           (102,.311),(112,.139),(130,.081),(161,.055),(191,.042),
           (213,.033),(252,.026),(265,.029),(274,.086),(282,.267),
           (290,.53),(304,.905),(315,.963),(337,1.006)]
    x,y=np.array(table).T
    i=np.clip(np.searchsorted(x,t,side='right')-1,0,len(x)-2)
    f=np.clip((t-x[i])/(x[i+1]-x[i]),0.,1.)
    return y[i]+(y[i+1]-y[i])*f*f*(3.-2.*f)

def integrate(t,v):
    a=np.r_[0.,np.cumsum(.5*(v[1:]+v[:-1])*np.diff(t))]
    return a-np.interp(0.,t,a)

def tabulate():
    t=np.arange(-2,338.001,.0625)
    v=speed(t)
    s=integrate(t,v)
    # The centreline bends left slowly. Slip is heading minus tangent.
    course=np.radians(curve(s,[(-3,-6.8),(27,-6.1),(57,-1.5),(76,3.0),
                     (90,6.6),(99,9.85),(104,11.4),(109,11.9),
                     (119,10.7),(136,6.2),(158,3.6)])[:,0])
    yaw=np.radians(curve(t,[(-2,-1.6),(42,-.31),(57,.23),(68,1.8),(79,8.3),
                         (94,18.5),(108,21.35),(128,20.04),(157,17.45),(191,14.5),
                         (235,10.7),(263,8.3),(275,6.38),(287,2.29),
                         (302,-1.29),(319,.61),(337,.18)])[:,0])
    # A quick catch at the limit of the drift. Align the rolling direction with the path.
    steering=-yaw*.877+np.radians(curve(t,[(-2,.2),(64,.61),(73,2.8),(83,-.41),
                             (95,-2.48),(111,-1.31),(176,.32),(242,.29),
                             (274,.7),(288,-.45),(305,-1.05),(337,.24)])[:,0])
    heading=course+yaw
    x=integrate(t,v*np.cos(course))
    y=integrate(t,v*np.sin(course))
    spin=[]
    steer=[]
    for k in range(4):
        front=k<2
        side=1 if k&1 else -1
        turn=steering*(1.+side*.083*np.sin(steering)) if front else 0.*t
        axle_vx=v*np.cos(yaw)-side*(.665 if front else .69)*np.gradient(heading,t)
        axle_vy=-v*np.sin(yaw)+(1.185 if front else -1.185)*np.gradient(heading,t)
        along=axle_vx*np.cos(turn)+axle_vy*np.sin(turn)
        circum=along*(1. if front else 1.+.68*np.abs(np.sin(yaw)))
        spin.append(integrate(t,circum)/(.348 if front else .37))
        steer.append(turn)
    return t,np.stack([x,y,s,v,course,yaw,heading,*spin,*steer],axis=1)

TIMES,MOTION=tabulate()
def position(t):
    q=(t-TIMES[0])*16.
    j=max(0,min(len(TIMES)-2,int(q)))
    return MOTION[j]+(q-j)*(MOTION[j+1]-MOTION[j])

# frame, look point in vehicle coordinates, world azimuth from the exhaust side,
# camera height, horizontal range, focal length in mm, aperture and bank.
CAMERA=[
    [-14,-.16,-.09,.527, 74.5,2.364,16.88,63.,5.6,-.56],
    [  0,-.127,-.085,.54, 69.5,1.941,14.09,61.,5.96,-.54],
    [ 26,-.063,-.067,.553,61.,1.268,10.92,56.,6.31,-.36],
    [ 52, .018,-.044,.548,53.,.686,8.419,49.,6.41,-.145],
    [ 68, .042,-.04,.551,47.,.49,7.864,48.4,6.7,.112],
    [ 88,-.108,-.03,.567,39.,.581,7.805,48.2,6.56,.21],
    [110,-.158,-.016,.591,37.,.675,7.872,47.3,6.37,-.041],
    [129, .145,-.024,.662,36.5,.747,8.359,45.6,6.51,-.327],
    [148, .613,-.027,.834,39.3,.913,9.719,44.6,6.95,-.645],
    [173, 1.065,-.053,1.112,44.5,1.225,11.742,45.3,7.43,-.728],
    [199, 1.399,-.043,1.336,52.1,1.59,13.336,47.1,7.82,-.418],
    [225, 1.563,-.013,1.394,56.8,1.934,14.13,48.6,8.25,-.087],
    [250, 1.611,.024,1.413,49.7,2.013,14.356,49.7,8.48,.186],
    [263, 1.594,.022,1.398,44.7,1.792,14.034,49.5,8.34,.27],
    [271, 1.431,.018,1.331,41.,1.556,13.189,49.,7.96,.254],
    [282, .52,-.019,.768,35.1,1.113,10.783,48.,7.12,.117],
    [296, .013,-.077,.621,25.,.803,8.58,46.4,6.37,-.092],
    [310,-.446,-.051,.554,10.6,.626,7.47,45.2,6.29,-.282],
    [324,-1.089,-.014,.563,-9.7,.534,8.49,46.,6.22,-.399],
    [336,-1.937,0.,.604,-28.,.501,11.86,48.1,6.05,-.29],
    [351,-2.884,0.,.643,-43.,.494,17.9,51.,6.0,-.147]]

def optics(t):
    x,y,_,_,_,slip,heading,*_=position(t)
    cx,cy,cz,bearing,h,d,lens,stop,roll=curve(t,CAMERA)
    a=np.radians(bearing)
    point=np.array([x+cx*cos(heading)-cy*sin(heading),y+cx*sin(heading)+cy*cos(heading),cz])
    eye=point+np.array([d*sin(a),-d*cos(a),h-cz])
    focus=point+.36*np.array([sin(a),-cos(a),-.22])
    return eye,point,lens,stop,np.radians(roll),focus

def flight(t):
    # Source poses define the clearances of the straight eight.
    return curve(t,[(112,180),(121,204),(139,241),(159,282),(186,338),
                       (211,393),(238,431),(264,465)],True)[0]

def estimate(t,plane=25):
    eye,target,lens,_,_,_=optics(t)
    v=target-eye
    k=(plane-eye[1])/v[1]
    hit=eye+k*v
    fov=36*.421875/lens
    radius=np.linalg.norm(v)*k*fov*.5
    path=position(t)
    print('f %3d  X %6.2f Y %6.2f  yaw %5.1f°  angular %4.1f°  wave X %6.2f, z %4.2f–%5.2f' % (
        t,*path[:2],np.degrees(path[6]),curve(t,CAMERA)[3]-np.degrees(path[6]),hit[0],hit[2]-radius,hit[2]+radius))
if __name__=='__main__':
    for t in (0,26,52,68,88,110,129,148,173,199,225,250,263,271,282,296,310,324,335):estimate(t)
