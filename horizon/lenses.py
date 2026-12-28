"""Cameras for a run across the two opposing coasts."""
from core import *
from motors import ring_pose
def pose(pos,at,mm,stop,roll=0,point=None):
    eye=V(pos);vector=V(at)-eye
    rot=vector.to_track_quat('-Z','Y')@Q(Z,radians(roll))
    focus=(V(point)-eye).dot(vector.normalized()) if point is not None else vector.length
    return eye,rot,mm,stop,max(.02,focus)
def track(f):
    # Positions in the local car frame. The two vehicles truly sit on
    # opposite faces of the pass for the long shot.
    if f<59.5:
        keys=[
        (0,2.96,-2.364,.19,1.058,-.25,.34,48,4.5,-5,1.2,-.60,.349),
        (20,3.15,-2.625,.267,.654,-.182,.41,46,4.3,-3,1.27,-.41,.512),
        (44,3.97,-3.72,.61,.115,-.07,.506,42,4.6,-1.4,1.26,-.24,.547),
        (60,4.2,-4.91,.86,-.229,-.08,.475,41,5.4,.4,1.01,-.25,.421)]
    elif f<107.5:
        keys=[
        (59,-3.69,-2.33,.519,-.879,-.107,.456,47.,4.51,3,-1.36,-.56,.402),
        (79,-2.32,-3.33,.392,-.45,-.085,.405,40,4.63,1.5,-.6,-.69,.508),
        (94,-.94,-4.32,.393,.036,-.025,.467,37,4.25,0,.21,-.757,.508),
        (108,.62,-4.36,.63,.175,-.021,.511,36,4.31,-1,.31,-.70,.514)]
    elif f<179.5:
        keys=[
        (107,6.315,-1.46,1.061,.199,0.,.56,56,4.8,-.1,.85,-.5,.646),
        (136,5.64,-3.05,.62,.13,0.,.6,54,4.45,.1,.902,-.45,.568),
        (164,4.75,-4.17,.44,.072,0,.584,52.6,4.38,.204,.93,-.41,.489),
        (180,3.67,-5.25,.433,.054,0,.554,51,4.8,.03,.83,-.41,.551)]
    else:
        keys=[
        (515,4.01,-4.36,.451,.32,-.22,.542,45,5.1,.05,.781,-.6,.49),
        (535,4.09,-2.61,.416,.88,-.51,.495,48,4.3,-.28,1.472,-.702,.466),
        (552,3.67,-1.36,.546,1.586,-.637,.546,54,5.3,-1.2,1.726,-.61,.54),
        (564,3.00,-.743,.631,1.77,-.561,.643,64,5.15,-3.2,1.775,-.596,.624)]
    a=interp(f,keys)
    pos,rot,mm,stop,focus=pose(a[:3],a[3:6],*a[6:9],a[9:])
    red=downward(f)
    q=Q(Y,pi if red else 0.)
    return base(f,red)+q@pos,q@rot,mm,stop,focus

def above(f):
    # A departure from the red car turns the view through half a circle.
    keys=[(899,-2.97,-3.56,4.415,-.16,.16,4.319,42,4.5,179.5,1.),
          (921,-3.122,-5.254,4.047,-.09,.136,4.324,38.26,5.7,171.,1.),
          (939,-2.39,-8.44,3.541,.062,.16,3.972,35.5,6.3,141.,.918),
          (968,-.61,-14.816,2.428,.093,.16,2.898,31.7,8.,68.,.418),
          (989,.214,-15.714,1.794,.021,-.139,2.52,33.42,7.1,22.,.035),
          (1017,1.436,-15.374,1.541,-.039,-.094,2.46,39.45,7.5,1.,0.),
          (1058,2.139,-15.726,1.889,.149,-.167,2.439,42.1,8.7,-.36,0.),
          (1100,.564,-15.34,2.52,.105,-.22,2.431,43.66,8.5,0.,0.),
          (1140,-2.91,-13.515,3.14,.084,-.238,2.446,40.9,7.9,.16,0.)]
    a=interp(f,keys)
    factor=1.-ease(966,998,f)
    c=separation(f)*factor
    a[5]=a[5]*(1.-factor)+4.30*factor
    a[6]*=1.-.137*ease(964,1015,f)
    a[0]+=c;a[3]+=c
    return pose(a[:3],a[3:6],*a[6:9])

def distance(n):
    # Logarithmic dolly with a shallow speed ramp past the macro stop.
    keys=[(-1,.087,.023),(5,.100,.039),(17,.371,.124),(31,2.92,.112),
          (55,9.97,.035),(84,14.26,.0046),(119,15.98,.0017),(121,16.017,.001)]
    for (k,u,m),(l,v,w) in zip(keys,keys[1:]):
        if n<=l:
            a=(n-k)/(l-k)
            return exp(math.log(u)+(math.log(v)-math.log(u))*smooth(a)+(l-k)*a*(1-a)*(m*(1-a)-w*a))
def iris(f):
    centre,axis,orient=ring_pose(f)
    n=f-1140.
    frame=orient@Q(Y,radians(-7.+1.79*n))@Q(X,radians(-13+15*cos(.05*n)))@Q(Z,radians(11+1.96*n))
    near=centre+frame@V((.001,.024,.002))
    aim=centre+frame@V((.002,.021,.002))*(1-ease(2,21,n))
    point=aim.lerp(V((.059,-.134,DECK*.5)),ease(22,88,n))
    direction=axis.lerp(V((.032,-1.,.0)).normalized(),ease(4,107,n))
    direction.z+=.116*sin(n*pi/119)
    eye=point+direction.normalized()*distance(n)
    def project(q):return max(.023,(q-eye).dot((point-eye).normalized()))
    flat=project(V((0,-.12,DECK/2)))
    p,v,mm,s,_=pose(eye,point,49.-10.12*ease(20,72,n),14.5-10.2*ease(6,24,n)+3.6*ease(34,68,n))
    k=ease(17,39,n)
    return p,v,mm,s,1/((1-k)/project(near)+k/flat)
def exit_run(f):
    start=iris(1259.)
    a=interp(f,[(1259,*start[0],.059,-.134,DECK/2,38.88,7.9,0.,0.),
                (1273,.402,-16.12,2.29,.015,-.153,2.41,39.17,7.8,.0,.0),
                (1288,.19,-15.92,1.956,.0,-.136,2.315,39.6,6.95,-.4,.0),
                (1300,-1.16,-11.155,1.643,.279,-.11,1.35,35.,5.39,-1.3,.82),
                (1315,-2.83,-6.721,1.211,.836,-.17,.701,38.,5.23,-2.55,.98),
                (1334,-4.939,-3.229,.515,.312,-.063,.548,44.16,4.45,-1.56,1.),
                (1343,-6.647,-1.739,.397,.419,-.06,.477,46.1,4.55,-.112,1.),
                (1356,-15.678,-.778,.516,.121,-.147,.881,44.1,6.55,-.001,1.)])
    a[0]-=a[9]*separation(f);a[3]-=a[9]*separation(f)
    return pose(a[:3],a[3:6],*a[6:9])
def shot(f):
    if f<899.5:return track(f)
    if f<1139.5:return above(f)
    if f<1259.5:return iris(f)
    return exit_run(f)
def number17(f):
    """Reverse angle for the Mercedes workshop film. Wait just above
    the wet road as No. 8 passes over the body of the Mercedes."""
    a=interp(f,[
        (1254,4.296,-7.78,1.756,1.928,-.28,1.237,26.25,6.3,3.8,2.12,-.2,.888),
        (1266,5.76,-4.284,1.17,1.884,-.44,.891,32.5,5.83,1.64,2.26,-.3,.881),
        (1276,4.213,-3.45,.412,1.064,-.467,.518,36.5,5.7,-.46,1.746,-.58,.496),
        (1283,3.48,-4.981,.454,.289,-.266,.69,33.8,6.42,-2.,1.43,-.44,.546),
        (1292,1.089,-7.517,.757,.14,-.1,2.246,20.3,7.41,-1.38,1.,-.19,1.24),
        (1299,-.87,-7.85,.958,.128,-.017,2.324,18.37,8.,.31,.27,-.1,1.436),
        (1305,-2.71,-7.533,.863,.08,-.193,2.198,19.84,7.31,.57,-.99,-.39,1.157),
        (1316,-4.84,-5.302,.686,-.47,-.03,.64,39.,6.33,1.1,-1.33,-.374,.663),
        (1333,-5.19,-2.861,.66,-.931,-.11,.61,49.,5.09,-.14,-1.71,-.316,.618),
        (1345,-6.35,-1.65,.341,-.68,-.038,.566,51.,4.8,-.71,-1.46,-.307,.565),
        (1356,-15.334,-1.12,.321,.655,-.14,.95,44.,6.1,.04,-1.,0,.634)])
    pos,rot,mm,stop,focus=pose(a[:3],a[3:6],*a[6:9],a[9:])
    return base(f,True)+Q(Y,pi)@pos,Q(Y,pi)@rot,mm,stop,focus

def camera():
    c=bpy.data.cameras.new('Running film')
    o=sc.camera=add('The other horizon',c)
    c.dof.use_dof=True
    c.dof.aperture_blades=9
    c.clip_start=.009;c.clip_end=3500;c.sensor_width=36.
    rows=[shot(f) for f in T]
    loc,rot,focal,irisn,d=zip(*rows)
    motion(o,T,loc,rot)
    for name,values in [('lens',focal),('dof.aperture_fstop',irisn),('dof.focus_distance',d)]:
        animate(c,name,T,values)
    sc.render.use_motion_blur=True
    sc.render.motion_blur_position='CENTER'
    animate(sc,'render.motion_blur_shutter',T,[.344 if f<900 else .284-.147*ease(1139,1140,f)*(1-ease(1156,1178,f)) for f in T])
    for i,label in CUTS.items():sc.timeline_markers.new(label,frame=i)
    late=T[T>=1255.5]
    if len(late):
        rear=c.copy()
        rear.name='Reverse angle'
        rear.animation_data_clear()
        obj=add('Seventeen',rear)
        loc,rot,focal,irisn,d=zip(*(number17(f) for f in late))
        motion(obj,late,loc,rot)
        for name,values in [('lens',focal),('dof.aperture_fstop',irisn),('dof.focus_distance',d)]:
            animate(rear,name,late,values)
        if os.environ.get('ANGLE_17')=='1':sc.camera=obj
    tick('Optics',len(rows))
