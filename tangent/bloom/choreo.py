"""The turn releases the car's running gear.

Each pivot has an address on the long route: advance, normal offset and
clearance above its pavement. The initial detents operate in the local axes
of the vehicle. All the free mechanisms keep their crank phase.
"""
from metal import *
from bend import RADIUS,flight,smooth5

class Release:
    def __init__(self,motor,skin,nose,frame,bridge):
        items=self.items=[]
        self.identity={obj:key for key,obj in motor.groups.items()}
        self.identity.update({skin.hoods[-1]:'bonnet R',skin.hoods[1]:'bonnet L',skin.wings[-1]:'wing R',
                              skin.wings[1]:'wing L',frame.apron:'apron',nose.screen:'screen',nose.cap:'thermometer'})
        assigned=set()
        self.latches=[]
        def seat(p,addr,rot,delay=0,lift=(0.,0.,.54),pitch=(0.,0.,0.),spin=False,start=None,finish=None):
            station,normal,alt=addr
            if start is None:start=265.1+.52*station
            if finish is None:finish=277.65+.52*station
            items.append((p,*addr,V(rot)*rad(1),delay,V(lift),V(pitch)*rad(1),spin,start,finish))
        def fit(name,addr,rot,delay=0,lift=(0.,0.,.54)):
            assigned.add(name)
            seat(motor.groups[name],addr,rot,delay,lift,spin=name=='clutch' or name.startswith('plate'))
        # Spearhead. The grille is a separate blue plate attached from the
        # front, the fin pack and polished frame drift behind it.
        seat(nose.core,(2.47,-.23,1.08),(-4,15,29),-9,(.31,0.,.17),start=266.,finish=279.)
        seat(nose.casing,(2.94,.00,1.18),(17,-16,44),-11,(.43,0.,.21),start=266.4,finish=279.7)
        seat(nose.screen,(3.43,.07,1.29),(21,-32,58),-13,(.56,0.,.24),start=266.9,finish=280.3)
        seat(nose.cap,(3.64,-.71,1.41),(-13,14,37),-19,(.42,.12,.38),start=267.5,finish=281.)
        seat(frame.apron,(2.12,.33,.59),(10,-14,14),-15,(.72,0.,.036),start=267.3,finish=280.65)
        # The two bonnet flanks clear the supercharger before the power unit
        # rises from the rails. Opposite profiles keep the numerals distinct.
        seat(skin.hoods[-1],(-1.98,.33,1.25),(-36,21,-9),-19,(.07,-.48,.39),(-62,3.,-9.),False,266.,281.6)
        seat(skin.hoods[1],(1.83,-.11,1.59),(72,-12,-23),-16,(.05,.45,.42),(67,-6.,9.),False,265.,281.8)
        seat(skin.wings[-1],(-1.48,.49,.71),(-28,-14,14),-3,(-.154,-.19,.155),(-43,1.,-7.),finish=280.7)
        seat(skin.wings[1],(1.61,-.31,.59),(37,21,23),2,(.03,.24,.47),(14,1.,7.),finish=280.9)
        for s,x,top,base in skin.ties:
            j=1 if x>400 else -1
            seat(top,(-2.04+.66*j,.65,1.47-.22*j) if s<0 else (1.81+.63*j,-.72,1.86+.09*j),
                 (105*s,15*j,37*s),-23+s,(.16*j,.64*s,.43+.2*j),(96*s,24*j,6*s),False,266.,282.)
            self.latches.append((base,j,s))
        # Four paired side pipes retain their exact coupling radii.
        for i,(p,w,r) in enumerate(bridge.loose):
            s=(1,1,-1,1)[i]
            seat(p,[(-.84,.64,1.61),(1.14,-.69,1.39),(.72,-.61,.47),(-.32,.47,.51)][i],
                 [(22,15,29),(-14,-16,-3),(-23,8,-16),(24,-11,9)][i],-6+i,(.08,.25*s,.41))
        # Cores and shoes.
        fit('moving train',(.10,.21,1.29),(17,6,21),10)
        fit('cam gear',(.16,-.13,1.94),(-18,-11,12),-4,(0.,0.,.986))
        fit('valves0',(.53,.15,1.67),(-31,-9,7),-4,(0.,0.,.929))
        fit('valves1',(-.31,.04,1.74),(11,23,-19),-4,(0.,0.,.929))
        fit('monobloc0',(.95,.094,1.18),(-26,-22,-19),8,(0.,0.,.829))
        fit('monobloc1',(-.81,-.27,1.15),(33,19,33),8,(0.,0.,.829))
        fit('shim0',(.87,-.39,.97),(-23,38,28),8,(0.,0.,.772))
        fit('shim1',(-.82,.36,.91),(-32,18,24),8,(0.,0.,.772))
        fit('sump',(-.24,-.27,.48),(18,14,-18),17,(0.,0.,.31))
        fit('crankcase',(.32,-.22,.82),(-22,-3,18),17,(0.,0.,.42))
        fit('carrier-1',(-.98,-.14,.79),(-43,13,18),13,(-.12,0.,.54))
        fit('carrier1',(.93,.12,.71),(14,12,21),13,(.12,0.,.54))
        fit('cover-1',(-.77,.48,1.91),(-69,23,31),-11,(0.,-.14,1.036))
        fit('cover1',(.98,-.51,1.81),(54,-27,17),-12,(0.,.14,1.036))
        fit('cam top',(.21,-.46,2.18),(28,3,-15),-16,(0.,0.,1.19))
        fit('timing',(1.41,.12,1.03),(-19,-14,34),1,(.17,0.,.48))
        fit('clutch',(-2.96,-.482,1.05),(59,-27,-13),3,(-.27,0.,.57))
        for i in range(8):
            n=i+1
            fit('plate'+str(i),(-1.63-.143*n,-.26-.026*n,.86-.019*n+.0047*n*n),
                (19+5*n,-9-2*n,21-4*n),3,(-.024-.014*i,0.,.57))
        for i in range(2):
            s=1. if i==0 else -1.
            fit('rotor'+str(i),(-1.22+.057*s,.12+.09*s,1.24+.12*s),(21*s,14*s,-17),7,(-.17,-.25+.062*s,.51))
            fit('Roots gear'+str(i),(-1.46-.10*i,-.04-.10*i,1.38+.14*i),(-15,-14,14),8,(-.25,-.25,.51))
        fit('blower',(1.58,.27,1.37),(-21,18,22),-3,(.19,-.25,.46))
        fit('blower cap-1',(-1.74,-.13,1.57),(41,23,-27),-4,(-.29,-.25,.46))
        fit('blower cap1',(1.84,.32,1.46),(-21,28,-24),-4,(.27,-.25,.46))
        fit('drive',(1.48,.65,.75),(19,17,-22),-2,(.23,-.18,.47))
        fit('Zenith',(1.76,.586,1.16),(-21,-9,-39),0,(.02,-.13,.45))
        fit('manifold',(.21,.64,1.39),(-58,-17,24),-3,(0.,-.21,.65))
        fit('throttle',(-1.03,.51,.83),(25,24,27),-4,(0.,-.21,.55))
        for i in range(8):
            j=i-3.5
            fit('plug'+str(i),(-.21-.33*j,.81-.08*cos(j*1.6),1.46+.13*sin(i)+.23*cos(j*.7)),
                (-29-11*i,-16+15*i,41+29*i),-6+i,(0.,-.14,.88))
            fit('lead'+str(i),(-.37-.18*j,.37-.22*cos(j*.7),2.08+.085*sin(i)),
                (-23-5*i,-17+3*i,23+3*i),-10+i,(0.,-.12,.89))
        fit('header0',(1.24,-.41,1.06),(31,-24,16),-3,(.03,.18,.64))
        fit('header1',(-.86,-.62,1.33),(23,31,-38),-5,(.03,.18,.64))
        fit('loom',(-1.31,.13,1.76),(-38,-13,15),-7,(0.,-.14,.86))
        fit('pump',(1.94,.31,.91),(-27,16,-21),-4,(.17,-.09,.47))
        fit('coolant',(1.83,.36,1.96),(-22,8,32),-9,(.13,-.22,.74))
        fit('oil',(-1.32,-.58,.66),(38,8,21),-4,(.01,.13,.56))
        assert (set(motor.groups)-assigned)=={'exhaust0','exhaust1'}
        # Guide the large panels around the near wheel and the paired
        # stacks. These intermediate clearances vanish at full extension.
        self.skirt={n:V(v) for n,v in {
                'bonnet R':(.15,-.78,.27),'bonnet L':(.0,.34,.16),
                'wing R':(-.731,-1.04,.52),'wing L':(-.51,.892,.309),
                'apron':(.28,.0,-.128),'sump':(0.,-.13,.494),
                'crankcase':(0.,.0,.315),'moving train':(0.,.0,.18),
                'carrier-1':(-.13,-.094,.172),'carrier1':(.13,.076,.13),
                'header0':(-.12,.34,.235),'header1':(.0,.31,.207),
                'shim0':(.186,.16,.108),'shim1':(-.14,-.26,.064),
                'coolant':(.14,-.27,.13),'throttle':(.191,-.67,.02),
                'rotor0':(-.07,-.17,-.039),'rotor1':(-.07,-.21,-.039),
                'Zenith':(.243,-.24,-.065),'manifold':(.04,-.22,.27),
                'clutch':(0.,-.08,.132)}.items()}
        # Captive fixings loosen by one turn at their own thread pitch.
        # The free travel is skewed heavily towards short hops.
        rng=random.Random(34765)
        self.fasteners=[]
        for fast in motor.stock.all+bridge.stock.all:
            def rnd():return rng.uniform(-1.,1.)
            extent=rng.random()**1.19
            travel=(fast.axis+V((.39*rnd(),.41*rnd(),.37*rnd()))).normalized()
            displacement=travel*(27.+extent*(704. if fast.kind=='stud' else 826.))
            displacement+=V((460.*rnd(),355.*rnd(),141.+155.*rnd()))*extent
            if displacement.z<0.:displacement.z*=.44
            spin=V((rnd(),rnd(),rnd())).normalized()
            self.fasteners.append((fast,displacement,spin,rng.uniform(.57,6.2),rng.uniform(-13.,17.),rng.uniform(-10.,32.),extent))
    def set(self,path):
        f=path.f
        for p,station,normal,alt,tilt,lag,rise,peel,spin,start,stop in self.items:
            key=self.identity.get(p,'')
            if key in ('cam top','cover1','cover-1'):stop=278.4
            if spin:start=263.8;stop=276.47
            home=p.pivot*.001
            spring=ease(f,118.+lag*.72,146.+lag*.72)*(1.-smooth5(f,stop-6.4,stop))
            spread=ease(f,129.+lag*.72,194.+lag*.82)
            close=smooth5(f,start,stop-2.6)
            share=spread*(1.-close)
            joined=home+rise*spring
            # Arrival tangents use unwrapped Euler components before
            # composing quaternions. No shortest-arc flips at 180 degrees.
            across=normal*path.stride
            if key=='thermometer':across+=.227*ease(f,234.,263.)
            landing,arc=flight(path.drift+blend(home.x,station,path.stride),across)
            landing+=Z*alt
            if key=='thermometer':landing.y-=.671*ease(f,232.,259.)
            local=joined.lerp(path.inv@(landing-path.car),share)
            throw=sin(pi*spread)
            sweep=self.skirt.get(key,O)
            if key.startswith('plate'):sweep=self.skirt['clutch']
            local+=(v3(.835+.072*station,.0,.192)+sweep)*throw
            if key=='wing R':
                local.z+=.255*ease(f,151.,165.)*(1.-ease(f,166.,184.))
                local.y-=.064*throw
            elif spin:
                local.z+=.391*ease(f,147.,171.)*(1.-ease(f,191.,234.))
            # A short, convex return carries the train over the front wheel.
            over=.0
            if key in ('wing R','wing L','sump','crankcase','carrier-1','clutch')or key.startswith('plate'):over=.71
            if key=='sump':over=.96
            if key in ('screen','bonnet L'):over=.29 if key=='bonnet L' else -.09
            local+=(v3(.11*station,-.14,.23+.13*normal+over)+sweep*.39)*sin(pi*close)
            angles=peel*(spring*(1.-share))+tilt*share
            if key=='wing R':angles.x-=.626*throw
            if key=='thermometer':
                angles.x+=(-.183+.419*ease(f,184.,253.))*share
                angles.z-=.112*ease(f,221.,248.)*share
            bank=share*(.53+.47*ease(f,155.,193.))
            orient=Q(Z,(arc-path.heading)*bank)@rotxyz(*angles)
            if spin:orient=orient@Q(X,path.angle)
            p.obj.location=local
            p.obj.rotation_quaternion=orient
        for p,j,s in self.latches:
            u=ease(f,96.+2*j,111.+2*j)*(1.-smooth5(f,278.,282.))
            p.pose(Y*(19.*s*u),rotxyz(rad(-111.*s*u),rad(-12.*j*u),rad(9.*s*u)))
        for fast,travel,spin,amount,lag,lag2,extent in self.fasteners:
            turn=ease(f,108.+lag,135.+lag)*(1.-smooth5(f,274.,281.))
            surge=.79*ease(f,119.+lag,178.+lag2)+.21*ease(f,147.+lag,256.+lag2)
            k=surge*(1.-smooth5(f,264.+.15*lag,278.+.045*lag2))
            r=Q(spin,k*amount)@Q(fast.axis,.94*turn*tau)@fast.rotation
            shift=fast.axis*((25. if fast.kind=='stud' else 9.)*turn)+travel*k
            fast.part.pose(shift,r)
