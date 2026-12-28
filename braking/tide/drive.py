"""Steering, movable body, timed release and staggered gathering."""
from workshop import *
import finish as M, chase, track, packing, shots, wake, seats

def catch(p,carrier,phase,params):
    # Parts sharing a cut line travel together while their edges clear
    # the shell. The lens, reflector and grille then find separate paths.
    start,end,peak,amount=params
    a=carrier.T;b=p.T
    t=ease(start,end,phase)
    arc=ease(max(.031,start-.12),peak,phase)*(1.-ease(peak,end+.077,phase))
    if t>=1. and arc<=0:return
    pt=p.pivot
    v0=a[:3,:3]@pt+a[:3,3]
    v1=b[:3,:3]@pt+b[:3,3]
    rot0=Matrix(a[:3,:3]).to_quaternion()
    rot1=Matrix(b[:3,:3]).to_quaternion()
    q=A(rot0.slerp(rot1,t).to_matrix())
    p.T=around(pt,q,v0*(1.-t)+v1*t+arc*amount-pt)

def place(p,k):
    T=p.action(k)
    if p.parent:T=p.parent.T@T
    if p.parent is k.engine and k.spread>0.:
        # Dilation about the released mass centre preserves the geometry
        # of each casting. Wrist pins and retainers inherit their carrier.
        point=T[:3,:3]@p.pivot+T[:3,3]
        delta=(point-v(1.893,-.034,.771))*v(.408,.241,.281)
        delta=np.clip(delta,(-.361,-.24,.0),(.291,.194,.27))
        if p.name.startswith('High tension lead'):delta+=v(-.493,-.153,.143)
        if p.name.startswith('Piston '):
            delta+=v(-.183,-.167,.231+.107*cos(int(p.name.split()[-1])*4.385))
        if p.name.startswith('Connecting rod'):delta+=v(-.139,-.097,.143)
        if p.name.startswith('Desmodromic shaft'):
            delta+=v(-.413,-.137,-.148) if p.meshes[0].name.endswith('.001') else v(.037,.113,-.153)
        if p.name.startswith('Positive drive gear'):delta+=v(-.124,-.063,-.108)
        if p.name.startswith('Ram intake trumpet'):delta+=v(.149,.101,-.073)
        if p.name.startswith('Rocker fork'):delta+=v(-.243,-.092,.156)
        T[:3,3]+=delta*k.spread*ease(.461,.956,k.release)
    if p in k.departs:
        lo,mid,go,hi,offset=k.departs[p]
        phase=ease(lo,mid,k.release)*(1.-ease(go,hi,k.release))
        T[:3,3]+=phase*offset
    p.T=T
    if p in k.shared:
        carrier,parameters=k.shared[p]
        catch(p,carrier,k.release,parameters)
    for ob in p.meshes:ob.matrix_basis=Matrix(p.T)

def table(c):
    c.car=obj('Chassis datum • advance and heading',None,scl('00 • Path'))
    c.car.empty_display_type='PLAIN_AXES'
    c.car.empty_display_size=.145
    c.tub.fn=lambda k:around(v(-.176,0,.37),rot((k.roll,k.pitch,0)),k.heave*Z)
    # Wheel vertices are expressed about the bearing axis. Keep that axis
    # fixed even when the shutter samples an intermediate steering angle.
    for j,p in enumerate(c.tyres):
        point=v(1.185 if j<2 else -1.185,(-1 if j%2==0 else 1)*(.665 if j<2 else .69),.346 if j<2 else .368)
        def wheel(k,j=j,point=point):
            Q=rot((0.,0.,k.steer[j]))@rot((0.,k.spins[j],0.))
            return around(O,Q,point)
        p.fn=wheel
    c.pieces=list(rig.all)
    c.drums=[]
    # The brake drums are inboard. Each mesh spins at the angular rate of
    # the corresponding tyre and has a local origin on its bearing.
    for j,(front,bank) in enumerate(((True,-1),(True,1),(False,-1),(False,1))):
        title=('Front' if front else 'Rear')+(' right' if bank<0 else ' left')
        drum=rig.by_name[title+' / Alfin brake drum']
        pivot=drum.origin.copy()
        for ob in drum.meshes:ob.data.transform(Matrix.Translation(Vector(-pivot)))
        drum.fn=lambda k,j=j,pivot=pivot:around(O,rot((0.,k.spins[j],0.)),pivot)
        c.drums.append(drum)
    c.parts=[]
    c.departs={c.hood:(.032,.212,.714,.967,v(.083,-.071,.133))}
    c.shared={}
    for bank in (-1,1):
        wing=c.wings[bank]
        c.departs[wing]=(.046,.169,.373,.744,v(.036,bank*.317,.119))
        c.shared[c.lenses[bank]]=wing,(.192,.718,.335,v(.268,bank*.203,.278))
    for p in c.pieces:
        p.update=lambda k,p=p:place(p,k)
        fragment=p.collection.startswith('08')
        for o in p.meshes:o.parent=c.car
        if not p.meshes:continue
        ancestor=p
        while ancestor.parent and ancestor.parent!=c.tub:
            ancestor=ancestor.parent
        if fragment:
            timing=(268.,282.3)
        elif ancestor in (c.nose,c.hood,*c.wings.values()):
            timing=(267.9,281.71) if ancestor==c.hood else (267.,280.57)
        elif p.collection.startswith('06'):timing=(264.,276.6)
        elif p.collection.startswith(('04 • Running','05','07')):timing=(265.,278.31)
        else:timing=(266.,279.21)
        bank=1 if p.pivot[1]>0 else -1
        if p.name=='Main reflector':
            c.shared[p]=c.wings[bank],(.171,.588,.211,v(-.108,-bank*.197,-.065))
        if p.name=='Long range lamp':
            c.shared[p]=c.nose,(.189,.712,.31,v(-.231,bank*.036,.041))
        if p.name=='Radiator screen':
            c.shared[p]=c.nose,(.157,.693,.342,v(-.503,.0,-.033))
        if p.name=='Worm box and centre link':
            c.departs[p]=(.032,.262,.454,.752,v(.027,-.111,.165))
        if p.name=='Oil reservoir':
            c.departs[p]=(.184,.478,.592,.816,v(-.064,-.136,.128))
        if p.name.startswith('Front / drive yoke'):
            c.departs[p]=(.19,.442,1.,1.13,v(.052,-bank*.127,.021))
        if p.name.startswith('Front ') and p.name.endswith(('hydraulic damper','lower A-arm','top link')):
            c.departs[p]=(.128,.314,.681,.881,v(.012,-bank*.164,.071))
        p.gather=(267.,280.57) if p in c.shared else timing
        c.parts.append(p)
    c.hardware=[(p,o) for p in c.parts if p.collection.startswith('08') for o in p.meshes]
    c.stop_glow=M.surface(M.taillamp).inputs['Emission Strength']
    c.nose.shift+=v(.523,.083,.137)
    c.nose.turn=np.radians((-8.,-5.,-27.))
    c.hood.shift+=v(.235,-.028,.431)
    c.hood.turn=np.radians((46.,18.,21.))
    c.wings[-1].shift+=v(.424,-.207,.044)
    c.wings[-1].turn=np.radians((17.,-16.,-25.))
    c.wings[1].shift+=v(.137,.176,.637)
    # The outer shell rotates in the slipstream after the clearances have
    # opened. Its momentum continues even while the camera accelerates.
    c.panels_in_flight=[]
    for part,start,finish,travel in (
        (c.hood,(33.,15.,7.),(56.,22.,33.),(.147,-.118,.013)),
        (c.wings[1],(-31.,-63.,26.),(-14.,-48.,19.),(.061,.074,.137)),
        (c.wings[-1],(14.,-22.,-16.),(26.,-9.,-34.),(.093,-.184,.049)),
        (c.nose,(-17.,5.,-26.),(13.,-29.,-42.),(.153,-.118,.236)),
        (c.engine,(-4.,-7.,7.),(-6.,-10.,9.7),(.123,-.11,.126))):
        c.panels_in_flight.append((part,np.radians(start),np.radians(finish),part.shift.copy(),v(*travel)))
    c.seats=[(bpy.data.objects[name],Vector(np.asarray(translation)*.001)) for name,translation in seats.OFFSETS.items()]
    packing.prepare(c)

def position(c,t):
    x,y,d,s,course,slip,heading,*moving=map(float,chase.position(t))
    c.x=x;c.y=y;c.distance=d;c.speed=s
    c.course=course;c.slip=slip;c.heading=heading
    c.spins=moving[:4];c.steer=moving[4:]
    c.car.location=(x,y,0.)
    c.car.rotation_euler=(0.,0.,heading)
    c.driving=t
    c.theta=(d*2.319+.061*t+.632)%(2*tau)
    c.roll=-.0236*slip+.00054*sin(d*1.2)
    c.pitch=.0033*ease(61.,93.,t)*(1.-ease(100.,125.,t))-.0048*ease(278.,291.,t)*(1.-ease(297.,333.,t))
    c.heave=.00078*sin(d*.678)+.00037*sin(d*1.43)
    c.flap=radians(63.*ease(74.,119.,t)+9.*ease(119.,208.,t))*(1.-ease(258.,286.,t))
    c.stop_glow.default_value=.111+3.17*ease(66,83,t)*(1.-ease(117,139,t))

def release(c,t):
    # The return overlaps four close intervals. Centre drive and power unit
    # seat first and support the engine cover. The fasteners are the last to arrive.
    k=ease(162.,254.,t)
    c.spread=k*(1.-ease(264.,276.,t))
    wind=ease(153.,276.,t)*(1.-ease(269.,280.,t))
    for part,a,b,anchor,travel in c.panels_in_flight:
        part.turn=a+(b-a)*wind
        part.shift=anchor+travel*wind
    if t<264.:
        c.phase=float(chase.flight(t))
        c.frame=c.phase
        c.release=shots.release(c.phase)
        rig.apply(c)
    else:
        c.phase=c.frame=180.+285.*(1.-ease(264.,279.,t))
        main=1.-ease(265.5,279.2,t)
        for p in c.pieces:
            lo,hi=getattr(p,'gather',(265.5,279.2))
            c.release=1.-ease(lo,hi,t)
            p.update(c)
        c.release=main
    packing.adjust(c)
    weight=ease(165.,214.,t)*(1.-ease(265.,274.,t))
    if weight:
        for ob,delta in c.seats:ob.location+=weight*delta
    # Small hardware follows a widening swash. The return tucks under the
    # first path while the frame advances and the eight stays in motion.
    u=c.release
    if t>111 and t<283:
        elapsed=ease(116.,238.,t)
        closing=ease(264.,282.,t)
        wave=elapsed*(1.-closing)
        for index,(p,ob) in enumerate(c.hardware):
            point=p.pivot
            a=(index*1.286+.431*point[0]+.131*point[1])
            drift=.295*wave
            shift=v((.49+.37*sin(a*2.04))*(.736+.432*elapsed),
                    -.301+.763*cos(a*1.73)+.539*closing,
                    .437+.542*sin(a+elapsed*1.405))
            flow=ease(151.,275.,t)*(1.-ease(265.,282.,t))
            spin=.3+1.22*flow
            twist=v(.091+.257*sin(a*.729+spin),.333*sin(1.93*a-spin*.847),.118+.194*cos(1.38*a+spin))
            ob.location+=Vector(drift*shift+flow*twist)
            if ob.name=='Clevis / pivot.013':
                ob.location+=Vector(wave*v(.126,.058,.031))

def camera(c,t):
    eye,point,lens,stop,roll,focus=chase.optics(t)
    track.look(c,point,eye,lens,stop,roll,focus)
def update(c,t):
    position(c,t)
    release(c,t)
    wake.update(c,t)
    wake.surf.advance(c)
    camera(c,t)
