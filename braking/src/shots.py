"""Camera score for THE BRAKING DISTANCE • 24 frames per second.
All channels are functions of a continuous frame argument. Rate curves use
integrated smoothstep segments so shutter samples follow the same path.
"""
from workshop import *
import finish as M, track, coda, packing

CUTS={'At speed':0,'Silver':60,'Air brake':132,'Inertia':180,'Piston No. 3':252,'Braking distance':340,'The washer':480}
ROAD=((0,.996),(132,.996),(142,.908),(154,.713),(168,.414),(180,.213),(191,.117),(213,.062),(252,.033),(311,.017),(357,.0064),(390,0))
ENGINE=((0,2.118),(127,2.391),(138,2.199),(155,1.767),(176,.835),(202,.384),(231,.231),(258,.157),(292,.096),(329,.033),(381,.007),(411,0))
DISTANCE=171.67
# Set to zero for the higher, more frontal end view.
LATERAL_TRAVEL=1.
def remaining(f,keys):
    total=max(0.,keys[0][0]-f)*keys[0][1]
    for (a,s),(b,t) in zip(keys,keys[1:]):
        u=clamp((f-a)/(b-a))
        total+=(b-a)*((1.-u)*s+(t-s)*(.5-u**3+.5*u**4))
    return total

def road_position(f):
    if f>=59.5:return DISTANCE-remaining(f,ROAD)
    # Overcrank the opening insert so the two spinner ears visibly advance
    # on successive exposures. The contact patch and tarmac share one clock.
    # Match the original road position at the last frame before the cut.
    travel=.038*f+.015*f*f/59.
    return DISTANCE-remaining(59,ROAD)+travel-.053*59.

def release(f):
    # The end tangents vanish. Keep the first pin ahead of panel movement.
    table=((180,0.),(194,.036),(209,.107),(231,.227),(252,.369),(267,.454),(316,.673),(340,.761),(384,.901),(428,.981),(465,1.))
    return clamp(float(hermite(f,table,True)[0]))
def prepare(c):
    c.tub.fn=lambda s:around(v(-.206,0,.371),rot((s.roll,s.pitch,0)),Z*s.heave)
    c.pace=track.area('Straight • passing canopy',(8.,-1.5,3.93),(3.,0,.457),1.,1.27,6.44,(.91,.956,1.))
    c.stop_glow=M.surface(M.taillamp).inputs['Emission Strength']
    c.coinrim=track.area('Thrust washer • edge',(3.862,-.671,.392),(4.091,-1.357,.014),0,.81,.141,(1.,.787,.534))
    c.coinface=track.area('Thrust washer • face',(4.127,-1.991,.332),(3.996,-1.372,.043),0,.73,.31,(1.,.871,.703))
    c.macrokey=track.area('Sheltered bounce',(.44,-.106,.572),(.21,.031,.443),0,.34,.072,(1.,.832,.613))
    coda.make(c)
def clock(c,f):
    c.frame=f
    c.phase=float(hermite(f,[(0,0),(180,180),(206,206),(223,232),(252,281),(278,309),(306,337),(340,365),(390,404),(425,425),(460,460),(575,575)])[0])
    c.release=release(c.phase)
    SC.render.motion_blur_shutter=.267 if f<59.5 else .245 if f<131.5 else .25 if f<179.5 else .267
    # A controlled nose dive precedes the displacement. Weight returns to
    # the suspension as the engine separates and the road itself arrests.
    compression=ease(133.,148.,f)*(1.-ease(164.,263.,f))
    ripple=(1-ease(155,210,f))*(.15 if f<59.5 else .62 if f<179.5 else 1.)
    c.roll=.00114*ripple*(.617*sin(f*.1131)+.39*sin(f*.5293))
    c.pitch=.0134*compression+.000913*ripple*(.63*sin(f*.381)+.37*sin(f*.577))
    c.heave=ripple*(.00059*sin(f*.656)+.00032*sin(f*1.151)+.00083*cos(f*.23))
    c.flap=radians(76.*ease(136.,165.,f)+1.641*ease(151.,164.,f)*(1-ease(165.,174.,f)))
    c.stop_glow.default_value=.138+7.27*ease(133.1,134.43,f)*(1-ease(382.,421.,f))
    blade=131.5<=f<179.5
    c.tailkey.data.energy=164 if blade else 302
    SC.view_settings.exposure=-.594 if blade else -.218
    c.coinrim.data.energy=1.04 if f>=479.5 else 0.
    c.coinface.data.energy=8.15*(1.-.69*ease(526,552,f)) if f>=479.5 else 0.
    c.distance=road_position(f)
    c.ground.location=-c.distance*X
    c.theta=(-.051-remaining(c.phase,ENGINE))%(2*tau)
    # A single travelling reflection from each cross-light. No strobing.
    hit=0.
    for start,end in [(3,24),(49,73),(96,125),(146,191)]:
        if start<=f<=end:
            t=(f-start)/(end-start)
            x=6.21-12.28*t
            hit=423.*sin(t*pi)**2
            c.pace.location=(x,-1.84,3.82)
            c.pace.rotation_euler=Vector((-.39,1.37,-3.416)).to_track_quat('-Z','Y').to_euler()
            break
    c.pace.data.energy=hit
    c.macrokey.data.energy=0.
    rig.apply(c)
    packing.adjust(c)

def setup(c,f,keys):
    # Aim and eye have separate channels from the plane of sharpness.
    v=hermite(f,keys)
    target=v[:3];eye=v[3:6]
    lens,aperture,roll=v[6:9]
    spot=v[9:12] if len(v)>9 else target
    if 131.5<=f<179.5:
        lens*=.87-.062*ease(139,165,f)
        target[2]-=.025+.045*ease(139,165,f)
    elif 59.5<=f<131.5:lens*=.95
    elif f<59.5:lens*=.91
    elif 339.5<f<479.5:target[0]+=.098
    track.look(c,target,eye,lens,aperture,radians(roll),spot)
    if 339.5<=f<479.5 and LATERAL_TRAVEL:
        # The camera continues around the plane of sharpness as the wheel
        # stops. Return to the broadside line of the first composition.
        k=LATERAL_TRAVEL*ease(337,479,f)
        optic=c.camera
        R=optic.rotation_euler.to_matrix()
        D=optic.data.dof.focus_distance
        mid=optic.location-R@Vector((0.,0.,D))
        pose=Matrix.Rotation(radians(-12.35*k),3,'Z')@R@Matrix.Rotation(radians(4.08*k),3,'X')
        pull=(1+.018*k)*D
        optic.location=mid+pose@Vector((0.,0.,pull))
        optic.rotation_euler=pose.to_euler()
        optic.data.dof.focus_distance=pull
        optic.data.dof.aperture_fstop=aperture+1.97*k
def bore(c,f):
    # Enter the newly opened gap behind No 3, then drift away on the
    # crankshaft side. The film plane remains slaved to the metal, avoiding
    # any need for a cut in the middle of the hand-off.
    part=rig.by_name['Piston 3']
    o=part.meshes[0]
    pt=A(o.rotation_euler.to_matrix()@Vector(part.pivot)+o.location)
    params=hermite(f,[
        [251,-26.,67.,.389,52.,9.53,-7.,.004],
        [268,-15.,57.,.461,52.,8.59,-4.,.006],
        [289,3.,35.,.612,54.,7.44,1.,.009],
        [309,19.,13.,.843,57.,6.1,2.,.016],
        [327,25.,5.,1.076,59.,5.46,.77,.022],
        [340,27.,3.,1.199,61.,5.13,0,.027]])
    yaw,el,r,lens,stop,roll,dx=params
    a=radians(yaw);e=radians(el)
    d=v(cos(e)*cos(a),cos(e)*sin(a),sin(e))
    eye=pt+r*d
    target=pt+dx*v(-sin(a),cos(a),0)
    track.look(c,target,eye,lens,stop,radians(roll),pt-(.031-.009*ease(255,284,f))*d)
    c.macrokey.location=pt+v(.141,-.288,.254)
    c.macrokey.rotation_euler=Vector((-.141,.288,-.254)).to_track_quat('-Z','Y').to_euler()
    c.macrokey.data.energy=1.92*(1.-.44*ease(287,334,f))
def camera(c,f):
    if f<59.5:
        setup(c,f,[
            [0,1.217,-.764,.233,1.548,-2.144,.183,62.,4.7,.61,1.161,-.745,.261],
            [18,1.187,-.745,.285,1.629,-2.206,.247,61.,4.82,.31,1.176,-.764,.324],
            [41,1.059,-.73,.363,1.894,-2.449,.397,60.,5.1,.07,1.181,-.754,.338],
            [60,.888,-.709,.387,2.079,-2.906,.548,58.,5.51,-.21,1.157,-.751,.346]])
    elif f<131.5:
        setup(c,f,[
            [59,-.077,-.126,.546,5.857,-6.092,1.074,60.9,5.56,-.378,.703,-.578,.556],
            [86,-.145,-.093,.551,4.712,-6.712,1.171,61.7,5.9,-.144,.53,-.606,.584],
            [114,-.041,-.067,.568,3.383,-7.264,1.409,60.8,6.23,.092,.461,-.648,.512],
            [132,.053,-.052,.601,2.455,-7.739,1.566,60.7,6.36,.231,.288,-.626,.527]])
    elif f<179.5:
        setup(c,f,[
            [131,-1.539,-.021,.637,-4.45,-2.938,1.258,55.,6.09,.186,-1.839,-.323,.571],
            [143,-1.528,-.029,.66,-4.656,-2.809,1.309,54.,6.31,.013,-1.716,-.334,.741],
            [162,-1.454,-.017,.851,-4.982,-2.535,1.658,49.1,6.6,-.169,-1.499,-.245,1.086],
            [180,-1.386,-.011,.87,-5.203,-2.186,1.816,48.8,6.75,-.229,-1.428,-.211,1.142]])
    elif f<251.5:
        setup(c,f,[
            [179,.564,-.654,.506,2.818,-3.977,.976,68.,5.4,-.173,.552,-.84,.563],
            [195,.617,-.638,.552,3.075,-4.181,1.092,67.,5.32,-.063,.581,-.849,.549],
            [214,.742,-.519,.623,3.492,-4.872,1.276,65.,5.44,.073,.733,-.829,.548],
            [236,.91,-.288,.712,4.014,-6.121,1.685,60.,5.78,.231,.929,-.614,.62],
            [252,1.062,-.133,.797,4.347,-7.137,2.046,58.,6.1,.281,1.121,-.395,.728]])
    elif f<339.5:
        bore(c,f)
    elif f<479.5:
        setup(c,f,[
            [339,1.269,.018,1.059,10.59,-12.044,3.596,62.21,7.07,.174,1.594,-.217,1.034],
            [376,1.436,.012,1.107,9.767,-12.766,3.692,61.9,7.56,.091,1.614,-.221,1.039],
            [417,1.52,0,1.123,8.553,-13.617,3.592,62.,8.12,.0,1.654,-.25,1.041],
            [452,1.522,-.002,1.131,7.839,-13.981,3.413,63.31,8.2,-.054,1.696,-.304,1.101],
            [480,1.528,-.009,1.126,7.413,-14.073,3.253,64.21,8.06,-.068,1.776,-.347,1.111]])
    else:
        q=c.washer_pos
        # Avoid chasing the impact with the lens. Isolate the small ring of
        # contact, then hold focus as the engraved face comes to rest.
        ahead=clamp((f-499.)/56)
        params=hermite(f,[
            [479,.151,.125,-1.117,.184,66.,5.61,.23],
            [490,.068,.121,-.878,.162,69.,5.36,.128],
            [505,.041,.102,-.763,.137,72.4,5.31,.039],
            [523,.034,.071,-.591,.134,76.,5.71,0],
            [543,.019,.052,-.461,.161,79.,6.34,-.044],
            [558,.011,.059,-.421,.19,80.,6.74,-.065],
            [576,.008,.078,-.412,.207,81.,6.91,-.071]])
        z,x,y,h,lens,aperture,roll=params
        # The carriage coasts without inheriting the little axial wobble.
        a=coda.TOUCH[0]+coda.travelled(f)
        a=blend(q[0],a,ease(491,511,f))
        ctr=v(a+.011*(1-ahead),coda.TOUCH[1]-.018*ease(490,538,f),z)
        track.look(c,ctr,ctr+v(x,y,h),lens,aperture,radians(roll),q)
def update(c,f):
    clock(c,f);camera(c,f)
