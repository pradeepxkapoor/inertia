"""The last moving part. An oil-grooved thrust washer from a front hub.
The roll constrains the contact point to the road. The descending section,
restitution and precession are deliberately stretched for the high-speed shot.
"""
from tooling import *
from cockpit import emblem
import finish as M

R=.0357
BORE=.0187
H=.0043
START=v(1.185,-.235,.346)
FACE=rot((pi*.5,0,0))
ARREST=v(3.378,-1.263,.443)
TOUCH=v(3.713,-1.351,0)
ROLL=.01218

def travelled(t):
    # Rolling distance with a short, continuous handoff to precession.
    k=t-490.
    if k<0:return ROLL*k
    if k<28:return ROLL*k-.000042*k*k
    x=ROLL*28-.000042*28*28
    t=clamp((k-28)/21)
    return x+21*(ROLL-.000084*28)*(t-t*t+.33333333333*t**3)
def wobble(f):
    t=clamp((f-512)/40)
    phi=.236*t+.42*t*t+2.114*t**3+3.907*t**5
    return tau*phi

def pose(f,c):
    if f<=450:
        age=clamp((c.release-.169)/(.974-.169))
        t=smooth(age)
        ctr=blend(START,ARREST,t)+4*t*(1-t)*v(-.06,-.259,.274)
        orientation=rot((t*.351,t*.826,t*2.263))@FACE@rot((0,0,-3.854*t))
        return ctr,orientation
    if f<490:
        a=clamp((f-450)/40)
        target=TOUCH+Z*(R+.00017)
        ctr=blend(ARREST,target,a*a)
        ctr[0]+=.174*a*a*(1.-a)
        ctr[1]-=.031*a*a*(1.-a)
        tilt=pi/2+.351*(1-a*a)
        yaw=2.263*(1-smooth(a))
        roll=-3.854-a*a*6.858
        orientation=rot((0,0,yaw))@rot((tilt,.826*(1-smooth(a)),0))@rot((0,0,roll))
        return ctr,orientation
    dx=travelled(f)
    bounce=0
    for start,end,h in [(490,498,.0275),(498,503,.0097),(503,506,.00247),(506,508,.00076)]:
        t=clamp((f-start)/(end-start))
        bounce+=4*t*(1.-t)*h
    yaw=wobble(f)
    u=clamp((f-511)/41)
    fade=ease(511,526,f)
    precess=1.-ease(514,552,f)
    tilt=(pi*.5+.021*sin((f-490)*.76)+.024*sin((f-490)*.31))*(1.-fade)
    tilt+=fade*(1.293*precess+.164*(1-u)*(1-u))*(1.+.074*sin(yaw+.9))
    # A residual 1-degree flutter closes down on the last contact.
    tilt+=.018*sin((f-541)*1.224)*ease(535,544,f)*(1-ease(547,552,f))
    roll=-10.712-dx/R-yaw*(.29+.702*ease(515,549,f))
    ctr=TOUCH+X*dx+Y*(-.018*ease(490,538,f))
    ctr+=R*.19*v(sin(yaw),1-cos(yaw),0)*fade*precess
    ctr[2]=bounce+R*abs(sin(tilt))+.5*H*abs(cos(tilt))+.000037
    orientation=rot((0,0,yaw))@rot((tilt,0,0))@rot((0,0,roll))
    return ctr,orientation

def make(c):
    def spin(ctx):
        point,basis=pose(ctx.frame,ctx)
        ctx.washer_pos=point
        ctx.washer_R=basis
        return around(O,basis,point)
    p=c.washer=Part('Thrust washer • No 17',fn=spin,col='09 • Last contact')
    metal=M.metalfinish('Thrust bronze',(.504,.265,.078),.323,.946,(1,1,.1),1367,.000023,.17)
    dark=M.mat('Bearing graphite',(.038,.021,.013),.43,.784)
    scored=M.mat('Stamped figures',(.022,.013,.008),.453,.441)
    turning=M.node(metal,'TexWave')
    turning.wave_type='RINGS';turning.rings_direction='Z'
    turning.inputs['Scale'].default_value=559.
    turning.inputs['Distortion'].default_value=1.4
    M.inp(metal,M.xyz(metal),turning,0)
    micro=M.noise(metal,1611.,detail=2)
    M.bump(metal,M.mathnode(metal,'ADD',turning,micro),.000031,.384)
    height=H*.5
    edge=.00049
    # Small relief scallops interrupt the full circular outer edge.
    n=256
    a=np.linspace(0,tau,n,endpoint=False)
    recess=np.minimum(1,np.maximum(0,(np.cos(4*a)-.977)*75))*.00135
    outline=cs(n)*(R-recess)[:,None]
    inner=cs(n)*(BORE+np.minimum(1,np.maximum(0,(np.cos(6*a)-.974)*52))*.00125)[:,None]
    for sg in [-1,1]:
        path=[]
        for contour,z,offset in [(outline,0,0),(outline,.00126,0),(outline,.00195,-.00021),(outline,.00215,-edge),(inner,.00215,edge),(inner,.00195,.00021),(inner,.00126,0),(inner,0,0)]:
            path.append(np.column_stack([contour+cs(n)*offset,np.zeros(n)+sg*z]))
        p.grid(np.stack(path[:4],axis=1),metal,True,rev=sg<0)
        p.grid(np.stack(path[3:5],axis=1),metal,True,rev=sg<0,shade=False)
        p.grid(np.stack(path[4:],axis=1),metal,True,rev=sg<0)
        # Fine concentric machining lines and a single dark oil-return groove.
        for i,r in enumerate([.0204,.02093,.0221,.02404,.02951,.032213,.03381]):
            p.torus(sg*(height-.000025)*Z,r,.000053 if i!=4 else .00016,dark if i in (0,4) else M.brass,Z,162,5)
        for i in range(8):
            th=i*tau/8+.24
            a=np.linspace(0,1,24)
            rr=.021+.011*a
            t=th+.05*np.sin(a*pi)
            pts=np.stack([rr*np.cos(t),rr*np.sin(t),np.zeros(len(rr))+sg*height],axis=1)
            p.tube(pts,.000143,dark,6,cap=True)
        # Period-style component mark. Align to the camera on the final frame.
        orientation=pose(552,c)[1]
        b=orientation.T@rot((0,0,.31))
        if sg<0:b=b@rot((pi,0,0))
        emblem(p,'17',b@v(0,.02591,height+.000098),b,.00391,scored,.064)
        for theta in [-1.6,-1.451,-1.312]:
            q=b@v(cos(theta)*.027,sin(theta)*.027,height)
            p.cyl(q,.000311,.000038,dark,b[:,2],12)
    p.bake()
