"""M 196 S study. Eight 78 mm bores, centre-drive crank in ten bearings,
kinematic slider-cranks, split four-cylinder castings, positive valve gear.
The hang is choreographed. Internal offsets beyond the main dimensions are
interpretive, based on period cutaways and photographs rather than tooling.
"""
from workshop import *
from tooling import *
import finish as M
from cockpit import emblem
from math import asin

ORIGIN=v(.627,.053,.351)
# Open sports-car variant. Published descriptions also give 53°.
TILT=deg((57,0,0))
SITES=A([.397,.301,.205,.109,-.109,-.205,-.301,-.397])
BEARINGS=A([.445,.349,.253,.157,.061,-.061,-.157,-.253,-.349,-.445])
# Adopt the M196 S data printed for the Uhlenhaut specification.
FIRE=(1,2,4,6,8,7,5,3)
PHASES=[-FIRE.index(j+1)*pi/2 for j in range(8)]
R=.039
LINK=.159
BORE=.039
def crank(angle):
    return rot((angle,0,0))
def pin(angle):return v(0,-sin(angle)*R,cos(angle)*R)
def travel(angle):
    y,z=pin(angle)[1:]
    return z+sqrt(LINK*LINK-y*y)
def mounted(RM):
    return TILT@RM@TILT.T
def world(pt):
    return ORIGIN+TILT@pt
def engine_pose(pivot,local_shift,m,ctx,offset,turn,start,end,lift=.0,curve=.0):
    t=clamp((ctx.release-start)/(end-start))
    f=smooth(t)
    displaced=f*A(offset)+4*f*(1-f)*v(0,curve,lift)
    R=deg(f*A(turn))@mounted(m)
    return around(world(pivot),R,displaced+TILT@local_shift)
class EnginePart(Piece):
    def __init__(self,name,*args,**kwargs):
        super().__init__(name,*args,origin=ORIGIN,basis=TILT,**kwargs)

def drive(c):
    master=c.engine=EnginePart('M196 S • power unit',c.tub,O,shift=(.719,.065,.211),turn=(-4,-7,7),start=.111,end=.862,lift=.031,col='06 • Straight eight')
    pivot=v(.0,0,0)
    def spin_carrier(ctx):
        return engine_pose(O,O,crank(ctx.theta),ctx,(.421,-.361,.098),(-13,-14,1),.219,.941,.057)
    main=EnginePart('Built-up crankshaft',master,fn=spin_carrier)
    for j,x in enumerate(BEARINGS):
        main.cyl(x*X,.026,.018,M.steel,X,32,.001)
        main.cyl(x*X,.031,.011,M.alu,X,32,.001)
        # Ten ring and roller assemblies. Alternate races spin off.
        sg=1 if j<5 else -1
        race=EnginePart(f'Main race {j+1:02}',master,x*X,shift=(.307+.09*cos(j),-.439-.031*j,.194+.171*sin(j*5)),turn=(j*23,-34+9*j,19+sg*11),start=.285,end=.9,lift=.15)
        bearing(race,x*X,.046,.014,X,16)
        for d in [-1,1]:main.torus(x*X+d*X*.009,.024,.0013,M.bronze,X,22,5)
    for j,(x,phase) in enumerate(zip(SITES,PHASES)):
        loc=x*X+pin(phase)
        main.cyl(loc,.0228,.046,M.bright,X,30,.00072)
        main.cyl(loc+X*.022,.028,.002,M.steel,X,24)
        main.cyl(loc-X*.022,.028,.002,M.steel,X,24)
        bs=crank(phase)@frame(X,Y)
        for sg in [-1,1]:
            q=x*X+sg*.029*X
            profile=A([[-.019,.049],[-.029,.031],[-.032,-.009],[-.05,-.03],[-.049,-.041],[-.025,-.058],[.0,-.063],[.027,-.057],[.049,-.041],[.05,-.03],[.032,-.009],[.029,.03],[.017,.05],[0,.058]])
            main.prism(q,profile,.012,M.iron,bs,.0021)
            main.cyl(q+.0061*sg*X+pin(phase),.018,.0011,M.alu,X,24)
            main.cyl(q+.0067*sg*X+pin(phase),.007,.0012,M.graphite,X,18)
            main.torus(q+.0075*sg*X+pin(phase),.007,.00063,M.bright,X,18,5)
            caphead(main,q+.006*sg*X+bs[:,1]*-.035,.007,sg*X,0,M.steel)
    for j,x in enumerate([-.037,-.019,.021,.042]):
        main.cyl(x*X,.036,.021,M.bright,X,32,.00041)
        main.torus(x*X,.036,.0021,M.bronze,X,24,6)
    cog(main,O,.064,.025,7,axis=X,teeth=34)
    main.cyl(.481*X,.024,.072,M.iron,X,22,.001)
    main.cyl(-.475*X,.024,.054,M.iron,X,22,.001)
    fly=EnginePart('Crankshaft damper, castellated',master,.505*X,shift=(1.071,.091,.216),turn=(34,45,-63),start=.289,end=.919,lift=.211)
    cog(fly,.509*X,.076,.018,8,X,42,M.bronze)
    fly.cyl(.534*X,.022,.036,M.steel,X,17,.001)
    fly.stud(.551*X,.0158,M.bright,X,M.alu)
    main.bake()

def wrist_boss(p,S):
    # Ruled patches from the reamed pin hole to the edge of the skirt.
    # The axis passes through both bosses and both walls.
    bound=A([(.5*pi,-.025),(.5*pi,.013),(-.5*pi,.013),(-.5*pi,-.025)])
    outer=np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b,n in zip(bound,np.roll(bound,-1,axis=0),[14,32,14,32])])
    phi=np.concatenate([np.linspace(a,b,n,endpoint=False) for a,b,n in zip([-.25*pi,.25*pi,.75*pi,1.25*pi],[.25*pi,.75*pi,1.25*pi,1.75*pi],[14,32,14,32])])
    y=.0111*np.cos(phi);z=.0111*np.sin(phi)
    for sg in (-1,1):
        seam=[]
        for outside,r in [(True,.03865),(False,.03225)]:
            radius=A([r-.0005 if outside else r+.0006,r])
            ring=A([np.arcsin(y/r),z]).T
            t=np.linspace(0,1,4)
            uv=(1-t[None,:,None])*ring[:,None,:]+t[None,:,None]*outer[:,None,:]
            rr=np.interp(uv[:,:,1],[-.025,.013],radius)
            xyz=S+np.stack([rr*np.cos(uv[:,:,0])*sg,rr*np.sin(uv[:,:,0])*sg,uv[:,:,1]],axis=-1)
            p.grid(xyz,M.alu if outside else M.alloy,True,rev=outside)
            seam.append(xyz[:,0])
        p.grid(A(seam).transpose(1,0,2),M.steel,True)
        p.tube(seam[0],.00054,M.bright,6,closed=True)
        p.ring(S+sg*.023*X,.0152,.011,.0175,M.alloy,X,24,.001)
        p.torus(S+sg*.0316*X,.0113,.00071,M.steel,X,24,5)
        p.box(S+sg*.021*X+.015*Z,(.012,.008,.019),M.alloy,.003,n=3)

def pistons(c):
    carbon=M.mat('Carbon • piston tops',(.078,.064,.051),.426,.462)
    bloom=M.noise(carbon,103,detail=4,distortion=.313)
    spots=M.noise(carbon,569,detail=3)
    grain=M.noise(carbon,2487,detail=2)
    acc=M.mathnode(carbon,'MULTIPLY_ADD',bloom,.65,M.mathnode(carbon,'MULTIPLY',spots,.35))
    shade=M.mathnode(carbon,'MULTIPLY_ADD',acc,.695,M.mathnode(carbon,'MULTIPLY',grain,.305))
    M.bump(carbon,shade,.000136,.538)
    M.wire(carbon,M.scalar(carbon,acc,.563,.298,(.309,.692)),M.surface(carbon),'Roughness')
    M.wire(carbon,M.colors(carbon,shade,[(.313,(.022,.018,.015)),(.481,(.121,.091,.072)),(.582,(.32,.26,.211)),(.75,(.504,.469,.427))]),M.surface(carbon),'Base Color')
    # The stagger is composed from the car's centre line to read separately
    # from the oblique camera. Crank angle is shared until the wrist-pins let go.
    rod_delta=[(.781,-.469,.288),(.744,-.514,.153),(.622,-.432,.214),(.517,-.432,.131),
               (.451,-.485,.177),(.362,-.486,.227),(.290,-.491,.109),(.251,-.489,.129)]
    rod_turn=[(15,-33,18),(33,-24,12),(-21,18,-21),(-8,-2,-12),(18,11,-36),(-5,-19,-32),(15,-19,13),(11,21,-16)]
    for j,(x,ph) in enumerate(zip(SITES,PHASES)):
        base=x*X
        def sling(ctx,j=j,base=base,ph=ph):
            a=ctx.theta+ph
            return engine_pose(base,pin(a),crank(asin(pin(a)[1]/LINK)),ctx,rod_delta[j],rod_turn[j],.232+.008*j,.941,.055+cos(j*4)*.022)
        rod=EnginePart(f'Connecting rod {j+1}',c.engine,fn=sling)
        for z,r,ir,h in [(0,.032,.023,.027),(LINK,.019,.0115,.026)]:
            ctr=base+Z*z
            rod.ring(ctr,r,ir,h,M.steel,X,29,.0011)
            rod.ring(ctr,ir+.0005,ir-.0012,h+.001,M.bronze,X,29,.00031)
        # I-section webs with tapered shoulders and two cap screws.
        outline=A([[-.019,.015],[.019,.015],[.011,.053],[.007,.124],[.014,.151],[-.014,.151],[-.007,.124],[-.011,.053]])
        rod.prism(base,outline,.011,M.steel,frame(X,Y),.001)
        for sg in [-1,1]:
            rod.bar(base+sg*.015*Y+.019*Z,base+sg*.008*Y+.146*Z,.0047,M.alu,9)
            rod.stud(base+sg*.026*Y-.013*Z,.0052,M.bright,-Z,M.alu,.029)
        S=base+Z*LINK
        def slug(ctx,j=j,base=base,S=S,ph=ph):
            a=ctx.theta+ph
            scatter=A([[.961,-.462,.492],[.796,-.608,.346],[.647,-.723,.357],[.631,-.596,.251],[.465,-.573,.298],[.307,-.644,.342],[.263,-.607,.29],[.183,-.704,.241]])[j]
            turn=(22*cos(j*11),(-1)**j*(12+4*j),j*13)
            return engine_pose(S,Z*(travel(a)-LINK),I,ctx,scatter,turn,.213+.015*j,.971,.132)
        p=EnginePart(f'Piston {j+1}',c.engine,fn=slug)
        shape=[(.013,.03865)]
        for z in [.014,.019,.024]:
            shape.extend([(z,.03864),(z+.0003,.0362),(z+.0028,.0362),(z+.0031,.03863)])
            p.ring(S+Z*(z+.0015),.03882,.0361,.00186,M.graphite,n=74,bevel=.00019)
        shape+=[(.030,.0386),(.032,.037),(.0325,.034),(.034,.032),(.034,.022),(.034,.002),(.025,.002),(.024,.028),(.014,.031),(.013,.03225)]
        p.lathe(S,shape,M.alu,Z,64,cap=False)
        p.lathe(S,[(-.025,.03285),(-.027,.0338),(-.027,.037),(-.026,.03814),(-.025,.03815)],M.alu,Z,64,cap=False)
        p.torus(S+.031*Z,.0376,.00053,M.bright,Z,40,6)
        # A shallow counterbore and a narrow bevel catch separate highlights.
        p.lathe(S,[(.0325,.0334),(.0345,.0321),(.0363,.0226),(.0366,.0215),(.034,.0211)],carbon,Z,68,True)
        drilled(p,S+.0353*Z,ellipse(.0217,.0217,68),[ellipse(.0085,.0085,48)+(q,0) for q in [-.011,.011]],.00262,carbon,I,M.iron)
        for x1 in [-.011,.011]:
            cup=S+x1*X
            p.cyl(cup+.03484*Z,.00755,.00043,carbon,Z,48)
            p.lathe(cup,[(.03502,.00739),(.03508,.00765),(.03534,.00793),(.03615,.00814),(.03658,.00848)],M.magnesium,Z,48,cap=False)
            p.torus(cup+.03659*Z,.00849,.00011,M.alu,Z,48,6)
            p.torus(cup+.03506*Z,.00716,.00008,M.lead,Z,48,5)
        for r,z in [(.023,.03627),(.0237,.03609),(.0274,.03544),(.0323,.03419)]:
            p.torus(S+z*Z,r,.000083,M.lead,Z,68,5)
        # The hand stamp lets a viewer follow this particular piston.
        emblem(p,str(j+1),S+v(.0001,.013,.036632),rot((0,0,.701)),.00486,M.gunmetal,.056)
        for k in range(3):
            p.cyl(S+v(-.002+k*.0018,-.0137,.036642),.000291,.000078,M.iron,Z,12)
        wrist_boss(p,S)
        wrist=EnginePart(f'Floating pin {j+1}',p,S,shift=(.076+cos(j*4)*.077,.074*(-1)**j,.036+.087*sin(5*j)),turn=(23,-11*j,21+3*j),start=.36,end=.889,lift=.092)
        wrist.ring(S,.0107,.0064,.067,M.bright,X,18,.00046)

def blocks(c):
    # Split magnesium crankcase and sump. The two Silumin groups are each
    # fabricated with four open bores and a flanged mounting face.
    bottom=EnginePart('Dry sump',c.engine,v(0,0,-.094),shift=(.699,-.142,-.245),turn=(-16,-7,-15),start=.208,end=.919,lift=.106)
    bottom.box((0,0,-.093),(.911,.169,.1),M.alloy,.028)
    bottom.box((0,0,-.121),(.81,.185,.045),M.roughcast,.017)
    bottom.box((0,0,-.067),(.932,.235,.019),M.alu,.011)
    for j,y in enumerate(np.linspace(-.072,.072,9)):
        bottom.box((0,y,-.141),(.786,.005,.013),M.alu,.002,n=3)
    bottom.stud(v(.227,0,-.148),.011,M.brass,-Z,M.alu)
    for sg in [-1,1]:
        for x in np.linspace(-.42,.42,19):
            bottom.stud(v(x,.098*sg,-.075),.0061,M.steel,-Z,M.alu)
    c.blocks=[]
    for idx,sg in enumerate([1,-1]):
        mid=.253*sg
        pair=v(mid,0,.159)
        # The open sides turn toward the lens at different rates in the arrest.
        shift=(1.076,.015,.667) if sg==1 else (.445,.103,.486)
        turn=(185,-19,-24) if sg==1 else (193,-8,-26)
        b=EnginePart(f'Silumin {idx+1} / four cylinder casting',c.engine,pair,shift=shift,turn=turn,start=.139+.037*idx,end=.90-.029*idx,lift=.126,wind=.071*sg)
        c.blocks.append(b)
        holes=[];studs=[]
        for x in [-.144,-.048,.048,.144]:holes.append(ellipse(BORE,BORE,38)+(x,0))
        for y in [-.056,.056]:
            for x in [-.186,-.098,.0,.098,.186]:
                holes.append(ellipse(.0047,.0047,10)+(x,y))
                studs.append((x,y))
        for x in [-.098,.0,.098]:
            for sign in [-1,1]:holes.append(ellipse(.0072,.0091,14)+(x,.028*sign))
        outline=rounded_xy(.2,.071,.015,6)
        drilled(b,v(mid,0,.156),outline,holes,.171,M.alloy,I,M.steel)
        drilled(b,v(mid,0,.071),rounded_xy(.204,.074,.009,4),holes,.008,M.magnesium,I,M.iron)
        for x,y in studs:
            ctr=v(mid+x,y,.066)
            b.torus(ctr,.0058,.00094,M.steel,Z,14,5)
            if (int(x*100)+idx)%2:b.stud(ctr,.00577,M.iron,-Z,M.bright,.03)
            else:
                p=EnginePart('Detached tie bolt',b,ctr,shift=(.049*sg+.059*sin(x*44),y*.85,.061+.071*cos(x*27)),turn=(39*x*7,27*idx,-19*y*7),start=.3,end=.91,lift=.052)
                lock(p,ctr,.00594,-Z,.067,M.bright,M.bronze)
        for j,x in enumerate(SITES[4*idx:4*idx+4]):
            for z in [.069,.242]:
                b.torus(v(x,0,z),.0402,.00145,M.alu,Z,37,6)
            b.ring(v(x,0,.112),.0394,.03856,.084,M.bright,Z,37,.00019)
            for sign in [-1,1]:
                b.box((x,sign*.073,.152),(.074,.022,.147),M.alloy,.009)
                b.box((x+.039,sign*.076,.15),(.004,.026,.146),M.lead,.001)
                b.box((x-.039,sign*.076,.15),(.004,.026,.146),M.lead,.001)
                caphead(b,v(x,.089*sign,.145),.009,sign*Y,0,M.lead)
                b.stud(v(x,.078*sign,.092),.00585,M.bronze,Y*sign,M.steel)
        # Boxed main-bearing skirt and V-struts. The split is clear at the centre gear.
        base=EnginePart(f'Upper crankcase {idx+1}',c.engine,v(mid,0,.03),shift=(.759+.201*sg,.295,-.023),turn=(-28+sg*16,18*sg,23*sg),start=.192,end=.863,lift=.154)
        for sign in [-1,1]:
            base.box((mid,sign*.097,0),(.422,.023,.137),M.alloy,.008)
            base.box((mid,sign*.092,.066),(.431,.053,.012),M.bright,.003)
            for x in np.linspace(mid-.193,mid+.193,9):
                base.stud(v(x,.103*sign,.07),.0068,M.iron,Z,M.alu)
                for s in [-1,1]:base.bar(v(x,sign*.109,.058),v(x+.023*s,sign*.109,-.054),.003,M.alu,6)
        for x in BEARINGS[idx*5:4+idx*5+1]:
            base.ring(v(x,0,0),.055,.045,.017,M.roughcast,X,24,.001)
            for sign in [-1,1]:
                base.bar(v(x,sign*.046,0),v(x,sign*.097,0),.014,M.alloy,10)
        b.bake();base.bake()

def cranktrain(c):
    # Centre drive rises between the two halves of the straight eight.
    p=c.engine
    carrier=EnginePart('Centre backing plate',p,v(0,0,.159),shift=(.721,.233,.487),turn=(-27,12,-57),start=.211,end=.956,lift=.162)
    cut=[(-.066,-.054),(.066,-.054),(.079,.111),(.156,.289),(.149,.36),(.097,.379),(-.097,.379),(-.149,.36),(-.156,.289),(-.079,.111)]
    holes=[ellipse(.043,.043,22)+(y,z) for y,z in [(0,.0),(0,.117),(0,.225),(-.092,.318),(.092,.318)]]
    drilled(carrier,.044*X,cut,holes,.018,M.alloy,frame(X,Y),M.iron)
    for y,z in cut:carrier.stud(v(.051,y*.89,z*.975),.008,M.alu,X,M.iron)
    for j,(y,z,r,n) in enumerate([(0,.119,.059,36),(0,.229,.057,31),(-.082,.317,.068,39),(.082,.317,.068,39),(-.139,.022,.079,47)]):
        ctr=v(0,y,z)
        def spin_gear(ctx,ctr=ctr,j=j,r=r):
            ratio=[-.996,1.,-.5,-.5,-.71][j]
            return engine_pose(ctr,O,crank(ctx.theta*ratio),ctx,v(.916+j*.114,-.477+.093*j,.433+.081*j),(-33+j*9,-21+j*13,-54+j*15),.222+.016*j,.927,.197)
        g=EnginePart('Positive drive gear',p,fn=spin_gear)
        cog(g,ctr,r,.021,6,X,n,M.bronze if j==0 or j==3 else M.steel)
        g.cyl(ctr,r*.216,.067,M.iron,X,22,.002)
        g.stud(ctr+.034*X,.011,M.chrome,X,M.brass)
        g.torus(ctr-.018*X,.019,.0025,M.bright,X,24,6)
    prop=EnginePart('Centre quill',p,v(-.181,-.139,.022),shift=(.537,-.226,-.09),turn=(6,-9,-5),start=.27,end=.896)
    prop.cyl(v(-.262,-.139,.022),.017,.51,M.steel,X,22,.002)
    prop.ring(v(-.49,-.139,.022),.056,.017,.069,M.alloy,X,40,.002)
    for y,z in cs(9):prop.stud(v(-.522,-.139+.041*y,.022+.041*z),.006,M.alu,-X)

def make(c):
    drive(c);pistons(c);blocks(c);cranktrain(c)
