"""Mount two complete racing cars on opposite road surfaces.
Each piece flies about its own centre. The integral of road motion also
drives the rotation of each wheel about its spindle.
"""
from core import *
import livery

def import_car(red):
    name='The-Braking-Distance' if red else 'Tangent'
    with bpy.data.libraries.load(str(ROOT/'deliverables'/'Scenes'/(name+'.blend')),link=False) as (source,target):
        target.scenes=source.scenes
    original=target.scenes[0]
    bpy.context.window.scene=original
    saved=[]
    for o in original.objects:
        if o.type!='MESH':continue
        unit=o.users_collection[0].name
        if unit in ('Pass','Valley','Verge','Edge') or unit.startswith(('20 ','21 ','22 ')):continue
        if o.dimensions.length>12.:continue
        saved.append(o)
    hub=lambda o:(' / race tyre' in o.name or '710 / 19 tyre' in o.name or '35B • wheel' in o.name)
    views=[]
    for f in ((84,420,552) if red else (91,386)):
        original.frame_set(f)
        bpy.context.view_layer.update()
        tyres=[o for o in saved if hub(o)]
        assert len(tyres)==4
        points=[o.matrix_world.translation for o in tyres]
        centre=sum(points,V((0,0,0)))*.25;centre.z=0
        axis=points[0]+points[1]-points[2]-points[3] if not red else V(X)
        mat=M.Rotation(-atan2(axis.y,axis.x),4,'Z')@M.Translation(-centre)
        state={o:mat@o.matrix_world for o in saved if not o.hide_render}
        views.append(state)
    first,second=views[:2]
    tick(name,len(first),len(second),'meshes')
    bpy.context.window.scene=sc
    col=collection('03   /   The red car' if red else '02   /   The blue car')
    motor=add('Over the sea' if red else 'Over the cliffs',col=col)
    motion(motor,T,[base(f,red) for f in T],[Q(Y,pi if red else 0) for f in T])
    # Separate sprung mass from the bearing carriers. The millimetre-scale
    # movement is integrated in road distance and damps in the long exposure.
    sprung=add('Coachwork   /   suspension',col=col,parent=motor)
    def body(f):
        x=race(f,red)
        phase=1.3 if red else -.4
        w=.00136*sin(x*1.403+phase)+.00195*sin(.821*x+1.301)
        if red:w*=.79
        unload=ease(947,1038,f)*(1.-ease(1258,1278,f))
        pitch=.0027*sin(.719*x-1.7+phase)-.0047*unload
        roll=.0028*cos(.912*x+phase)
        return V((0.,0.,w+.0025*unload)),Q(Y,pitch)@Q(X,roll)
    shifts,angles=zip(*(body(f) for f in T))
    motion(sprung,T,shifts,angles)
    framepos=domain(900,1293)
    if os.environ.get('TEST_POSES'):framepos=np.array(sorted(set(f for f in T if f>899.)|{899.,1293.}))
    else:framepos=np.array([899.,*framepos,1293.])
    counter=0;pieces=[];generator=random.Random(881+int(red))
    wind=random.Random(520+int(red))
    for old in saved:
        if old not in first and old not in second:continue
        o=add(old.name+' • pass',old.data,col,motor)
        pieces.append(o)
        prefix=old.users_collection[0].name
        home=first.get(old,second.get(old))
        far=second.get(old,home)
        kind=old.name
        pivot=sum(map(V,old.bound_box),V((0,0,0)))/8.
        o.matrix_basis=home
        o.rotation_mode='QUATERNION'
        if old not in first or old not in second:
            show=(old in second)
            knots=[0,961,962,1280,1281,1355]
            animate(o,'hide_render',knots,[show,show,not show,not show,show,show],True)
        else:
            visible(o,lambda f:f>=900 or (live(f) and downward(f)==red))
        if (hub(old) or (' / wire wheel' in kind)):
            front=home.translation.x>0
            rr=(.348 if front else .370) if red else .3525
            rot=home.to_quaternion()
            ax=V(Y) if red else (rot@V(Y))*(-1 if home.translation.y>0 else 1)
            angles=[Q(ax,race(f,red)/rr)@rot for f in T]
            orient(o,T,angles)
            continue
        if (red and not any(k in kind for k in ('drum','Brake shoe','Upright','Axle shaft'))) or (not red and 'Cable brake' not in kind and 'Hartford' not in kind):
            o.parent=sprung
        if red and 'Alfin brake drum' in kind:
            front=kind.startswith('Front')
            r=.348 if front else .37
            sign=-1 if 'right' in kind else 1
            pivot=V((1.185 if front else -1.185,sign*(.142 if front else .175),.346 if front else .368))
            moved=add(kind+' • bearings',col=col,parent=motor)
            home=home@M.Translation(pivot)
            far=far@M.Translation(pivot)
            if not front:far=home.copy()
            moved.matrix_basis=home
            moved.rotation_mode='QUATERNION'
            o.data.transform(M.Translation(-pivot))
            o.parent=moved;o.matrix_basis=M.Identity(4)
            orient(o,T,[Q(Y,race(f,True)/r) for f in T])
            o=moved
            pivot=V((0.,0.,0.))
        if 'Thrust washer' in kind:
            # This washer has its own camera move.
            o.parent=None
            ring(o,home,views[2][old],body)
            continue
        local=home@pivot
        distant=far@pivot
        qa=home.to_quaternion();qb=far.to_quaternion()
        scatter=prefix.startswith(('Fasteners','08 '))
        duration=1.
        lift=0.
        if not red:
            # The power train unwinds into a plane almost parallel to the lens.
            # The other half of the bonnet travels with the chassis.
            if prefix=='Radiator':
                n=next((j for j,k in enumerate(('Nickel','Enamel','Core','Cap')) if k in kind),0)
                turn=Q(Z,-.89-.123*n)@Q(Y,-.35+.06*n)@Q(X,.09*n)
                origin=V((1.36,0,.57))
                distant=V(((5.59,5.13,4.26,4.28)[n],(-.884,-2.11,.11,-1.19)[n],(1.285,1.021,1.729,1.829)[n]))+turn@(local-origin)
                qb=turn@qa
                lift=.23
            elif (local-distant).length>.09 and prefix in ['Fasteners','Motor','Valves','Eight','Roots','Bonnet','Services']:
                rotation=Q(Z,1.27)
                distant=V((1.16,-.06,.1))+rotation@(distant-V((.08,0,0)))
                qb=rotation@qb
                # A rising arc of small parts has to clear the descending
                # bonnet of the other car. Split the train at the head.
                forward=1.43*(distant.x-1.86)+2.56
                distant.x=forward-.553*distant.y-.246
                distant.z*=1.313
                distant.z-=.337
                if scatter:
                    distant+=V((generator.uniform(-.63,1.29),generator.uniform(-.38,.56),generator.uniform(-.04,.71)))
                    if generator.random()<.174:
                        s=generator.random()
                        distant=V((1.57+5.18*s,-.973+.344*generator.uniform(-1,1),1.75+.9*s+.384*sin(s*pi)+generator.uniform(-.14,.18)))
                elif prefix=='Bonnet':
                    near=local.y<0
                    if 'folded bonnet' in kind:
                        turn=Q(Z,-.212 if near else .257)@Q(Y,.27 if near else -.196)@Q(X,.913 if near else -1.897)
                        distant=V((1.326,-1.1,1.874) if near else (2.294,.62,2.377))
                        qb=turn@qa
                    else:
                        distant.x=max(.29,distant.x-.361)
                        distant.z=1.225+.363*distant.z
                        distant.y*=.57
                else:
                    distant.z=min(2.254,max(.481,distant.z))
                distant.z=min(2.692,max(.328,distant.z))
                lift=.19
            else:
                continue
        else:
            if (local-distant).length<.003 and qa.rotation_difference(qb).angle<.012:continue
            if distant.x>1.25:distant.x+=.375*(distant.x-1.25)
            if scatter:
                distant.x+=generator.uniform(-.31,1.13)
                distant.z+=generator.uniform(-.026,.506)
            if distant.z>1.60:distant.z-=.125*(distant.z-1.60)
            lift=.038 if prefix.startswith(('04 ','05 ')) else .085
        if not red and not scatter:
            if kind.startswith(('Connecting rod','Short piston','Rod ','Piston ')):
                num=1 if kind.startswith(('Connecting rod','Short piston')) else int(kind.split()[1])
                piston=kind.startswith(('Short piston','Piston '))
                u=(8-num)/7.
                # The eight short-skirt pistons rise above the crankshaft
                # on the near side of the casting, like a lifted wave.
                phase=(u-.36)*3.5
                x=1.847+u*1.812
                y=-1.18-.87*u+.09*sin(3.28*num)
                z=.743+.502*u+.161*sin(phase)+.042*sin(num*1.38)
                distant=V((x+.051*piston,y-.078*piston,z+(.259 if piston else 0)))
                qb=Q(Z,.06+phase*.275)@Q(Y,.356+.171*cos(num*1.7))@Q(X,-.128+sin(num)*.20)@qa
            elif kind.startswith('Crank •'):
                distant=V((2.815,-1.463,.708))
                qb=Q(Y,-.269)@Q(X,2.01)@qa
            elif kind.startswith(('SOHC','Long rocker')):
                distant.x+=.13
                distant.z+=.205
                qb=Q(Z,-.767)@qb
            elif kind in ('Monobloc 1','Monobloc 2'):
                n=int(kind[-1])
                distant=V((3.921,-.424,1.163) if n==1 else (2.182,.282,1.348))
                qb=Q(Z,.56*n)@Q(Y,.351 if n==1 else -.362)@qa
            elif kind.startswith(('Inlet','Rocker','Valve','Exhaust.')):
                distant.x+=3.632*(local.x-.514)+wind.uniform(.016,.18)
                distant.z=1.341+.35*(distant.z-1.56)+.429*(local.x-.07)+wind.uniform(-.19,.37)
                distant.y+=wind.uniform(-.21,.212)
            elif kind.startswith('Finned sump'):
                distant=V((3.281,.692,.813))
            elif kind.startswith('Far • folded'):
                qb=Q(Y,-.454)@Q(X,1.44)@Q(Z,.244)@qa
        wake=scatter and wind.random()<.606
        if wake:
            # Filaments are made from the shell's own small fasteners.
            # A few run close to the lens as it retreats from the washer.
            d=wind.random()**.93
            if wind.random()<.527:
                up=1.07+1.58*sin(1.74*d)+wind.gauss(0,.169)
                side=-.7-1.31*d+wind.gauss(0,.265)
                distant=V((1.389+d*4.023,side,up))
            else:
                up=1.381+1.22*d+.36*sin(5.29*d)+wind.gauss(0,.285)
                side=-.81+.624*d+wind.gauss(0,.792)
                if wind.random()<.28:side-=2.57*wind.random()
                distant=V((.606+4.499*d,side,up))
            if red:distant.x+=.081
        dist=(distant-local).length
        if dist<.012 and qa.rotation_difference(qb).angle<.02:continue
        counter+=1
        start=951.+(-13. if scatter else 0.)+generator.random()*(24 if scatter else 7.)
        end=1044.+generator.random()*(70. if scatter else 24.)
        final=1278.+(generator.uniform(-3.,5.) if scatter else 0.)
        restore=1253.+(generator.uniform(-4.,2.) if scatter else 0.)
        if prefix=='Radiator':restore+=3.;final+=2.
        angle=generator.uniform(-.16,.16) if scatter else 0.
        if qa.dot(qb)<0:qb.negate()
        moves=[];rotations=[]
        lift+=generator.random()*.32 if scatter else 0.
        arm=V((wind.uniform(-.85,.85),wind.uniform(-.75,.82),wind.uniform(-.3,.4))).normalized()
        turn=wind.uniform(-1.72,1.72) if scatter else wind.uniform(-.24,.274)
        if not red and 'folded bonnet' in kind:turn=.387;arm=V((.705,-.32,.185)).normalized()
        for f in framepos:
            s=ease(start,end,f)
            r=ease(restore,final,f)
            e=s*(1-r)
            if e<=0:
                moves.append(home.translation);rotations.append(qa);continue
            k=(.89*e+.11*ease(start,1241.,f)*(1-r))
            a=qa.slerp(qb,k)
            delta=4.*k*(1.-k)
            if angle:a=Q(X,delta*angle)@a
            carry=clamp((f-1002.)/251.)
            a=Q(arm,turn*(carry-.39)*k)@a
            p=local.lerp(distant,k)
            p.z+=lift*delta
            if wake:
                p.z+=.51*(carry-.418)*k
                p.y-=.69*(carry-.418)*k
            if scatter:
                p.y+=angle*3.18*(s-r)
                p.x+=angle*2.27*delta
                p.z+=.36*angle*(s-r)
            moves.append(p-a@pivot)
            rotations.append(a)
        motion(o,framepos,moves,rotations)
    if red:
        livery.apply(pieces)
        assert len(livery.optics(pieces))==2
    # Clear linked driver actions on duplicate paint and dashboard shaders.
    for m in {m for o in pieces for m in o.data.materials if m}:
        if m.node_tree:m.node_tree.animation_data_clear()
    tick('Projected travelling groups',counter)
    bpy.data.scenes.remove(original)
    return pieces

def ring_pose(f):
    t=(f-1140.)/119.
    x=.35-.46*t
    loc=V((x,-1.94+.18*t,2.27+.29*t))
    face=V((.198,-.968,.141)).normalized()
    forward=(-face).to_track_quat('-Z','Y')
    return loc,face,forward
def ring(o,home,stamp,body):
    moves=[];rots=[]
    tag=stamp.to_quaternion()@Q(Z,-.31)
    for f in T:
        shift,q=body(f)
        start=base(f,True)+Q(Y,pi)@(shift+q@home.translation)
        a=Q(Y,pi)@q@home.to_quaternion()
        if f<948 or f>1284:
            moves.append(start);rots.append(a);continue
        n=f-1140.
        pos,face,forw=ring_pose(f)
        k=ease(948,1133,f)*(1.-ease(1255,1284,f))
        moves.append(start.lerp(pos,k))
        # Interpolate the mount once, then spin in the ring's own frame.
        # A fresh shortest-arc choice on every frame would flip at 180°.
        rest=forw@tag
        if a.dot(rest)<0:rest.negate()
        spin=Q(Y,radians(-7.+1.79*n)*k)@Q(X,radians(-13+15*cos(.05*n))*k)@Q(Z,radians(11+1.96*n)*k)
        rots.append(a.slerp(rest,k)@tag.inverted()@spin@tag)
    motion(o,T,moves,rots)
def cars():
    a=import_car(False);b=import_car(True)
    for block in list(bpy.data.sounds):bpy.data.sounds.remove(block)
    for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
    bpy.data.orphans_purge(do_recursive=True)
    return a,b
