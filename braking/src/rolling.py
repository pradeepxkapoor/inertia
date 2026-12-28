"""Period wire wheels and ribbed competition tyres.
Independent assemblies leave the brake drums inboard of the uprights.
"""
from workshop import *
import finish as M
GLYPH={
'C':[[(.94,.81),(.82,.96),(.54,1),(.23,.97),(.06,.78),(.03,.52),(.06,.24),(.17,.08),(.45,.00),(.76,.02),(.96,.14)]],
'O':[[(.5,1),(.22,.958),(.05,.75),(.025,.50),(.05,.25),(.22,.042),(.5,.00),(.78,.042),(.95,.25),(.975,.5),(.95,.75),(.78,.958),(.5,1)]],
'N':[[(0,0),(0,1),(.96,0),(.96,1)]],
'T':[[(0,1),(1,1)],[(.5,1),(.5,0)]],
'I':[[(.5,1),(.5,0)]],
'E':[[(1,1),(0,1),(0,0),(1,0)],[(0,.5),(.82,.5)]],
'A':[[(.02,0),(.5,1),(.98,0)],[(.24,.38),(.76,.38)]],
'L':[[(0,1),(0,0),(.97,0)]],
'6':[[(.86,.94),(.6,1),(.27,.95),(.09,.75),(.02,.39),(.09,.12),(.37,.0),(.65,.0),(.89,.08),(.98,.27),(.88,.51),(.61,.59),(.26,.55),(.03,.41)]],
'7':[[(0,1),(1,1),(.34,0)]],
'0':[[(.5,1),(.22,.96),(.07,.75),(.04,.5),(.07,.25),(.22,.04),(.5,0),(.78,.04),(.93,.25),(.96,.5),(.93,.75),(.78,.96),(.50,1)]],
'1':[[(.15,.76),(.55,1),(.55,0)],[(.13,0),(.91,0)]],
'5':[[(.94,1),(.1,1),(.04,.56),(.55,.6),(.89,.46),(.95,.24),(.79,.06),(.5,0),(.11,.01)]],
'3':[[(.1,.94),(.54,1),(.91,.89),(.91,.66),(.56,.5),(.91,.34),(.91,.11),(.54,0),(.1,.06)]],
'2':[[(.1,.82),(.26,.97),(.7,1),(.95,.82),(.93,.64),(.08,0),(1,0)]],
'4':[[(.92,.35),(.04,.35),(.65,1),(.65,0)]],
'8':[[(.5,.5),(.13,.61),(.05,.81),(.21,.96),(.49,1),(.8,.96),(.95,.81),(.87,.61),(.5,.5),(.13,.39),(.05,.19),(.21,.04),(.49,0),(.8,.04),(.95,.19),(.87,.39),(.5,.5)]],
'9':[[(.10,.07),(.41,.02),(.75,.1),(.94,.46),(.9,.81),(.7,.96),(.37,.99),(.14,.9),(.04,.71),(.16,.54),(.42,.49),(.71,.53),(.93,.69)]],
'.':[[(.35,.014),(.5,.014)]],
'-':[[(.05,.4),(.95,.4)]],
'R':[[(.03,0),(.03,1),(.699,1),(.87,.95),(.97,.803),(.97,.691),(.899,.597),(.706,.51),(.031,.51)],[(.46,.51),(.997,0)]],
'S':[[(.903,.852),(.772,.966),(.51,1.),(.261,.964),(.101,.893),(.036,.742),(.046,.611),(.171,.542),(.722,.443),(.906,.373),(.953,.255),(.921,.123),(.741,.027),(.487,.0),(.235,.041),(.044,.168)]],
'D':[[(.06,.0),(.06,1),(.514,1),(.752,.921),(.916,.753),(.952,.518),(.918,.241),(.752,.078),(.534,.0),(.06,.0)]],
' ':[]}
def star(p,c,r,basis=I,ma=M.chrome,band=.061):
    """Ridged three-point badge, dished rear reflector."""
    p.torus(c,r,r*band,ma,basis[:,2],64,8)
    for angle in [0,tau/3,-tau/3]:
        b=basis@rot((0,0,angle))
        xyz=A([[0,r,.02*r],[-.143*r,.025*r,0],[0,-.075*r,.139*r],[.143*r,.025*r,0],[0,-.155*r,0]])
        p.add(frompts(xyz,c,b),[(0,1,2),(2,3,0),(2,1,4),(3,2,4)],ma,False)
def rubber():
    global gum,grip,stamp
    gum=M.mat('Rubber • sidewall',(.010,.011,.0125),.48)
    grip=M.mat('Rubber • tread',(.0115,.0115,.0125),.547)
    stamp=M.mat('Rubber • mould lettering',(.0215,.0217,.0225),.41)
    for ma,col,grain in [(gum,(.018,.018,.0187),.00021),(grip,(.019,.018,.018),.00032)]:
        bulk=M.noise(ma,39,detail=3)
        fine=M.noise(ma,1240,detail=2)
        M.bump(ma,fine,grain,.48)
        M.wire(ma,M.scalar(ma,bulk,.314,.574,(.24,.74)),M.surface(ma),'Roughness')
        M.wire(ma,M.colors(ma,bulk,[(.18,tuple(A(col)*.53)),(.73,tuple(A(col)*1.56))]),M.surface(ma),'Base Color')
def tyre(p,c,r,w,sg,front):
    # Tread crown to bead, dimensions referenced to actual wheel radius.
    a=w*.5
    side=[(0.,r-.007),(.53*a,r-.009),(.705*a,r-.013),(.79*a,r-.019),(.89*a,r-.034),
          (.96*a,r-.051),(.991*a,r-.065),(a,r-.084),(.982*a,r-.102),(.91*a,.236),
          (.89*a,.231),(.886*a,.228),(.852*a,.225),(.794*a,.22),(.748*a,.212),(.73*a,.204)]
    p.lathe(c,[(-x,y) for x,y in side[::-1][:-1]]+side,gum,Y,144,True)
    # An embossed band with variable pitch ribbing and a mould parting line.
    ref=np.array(side[::-1])
    def axial(h):return np.interp(h,ref[:,1],ref[:,0])
    for rad,d in [(r-.037,.00124),(r-.040,.00075),(r-.05,.00055),(r-.098,.00081),(.238,.00141),(.235,.00121),(.232,.00113),(.227,.0012)]:
        p.torus(c+Y*sg*axial(rad),rad,d,gum,Y,116,5)
    def polar(t,R,D):return c+Y*sg*D+np.array([R*cos(t),0,R*sin(t)])
    def label(text,angle,R,h,gap):
        step=h*gap/R
        for i,char in enumerate(text):
            aa=angle+sg*(i-.5*(len(text)-1))*step
            for line in GLYPH[char]:
                chain=[]
                for x,y in line:
                    rad=R+(y-.5)*h
                    chain.append(polar(aa+sg*(x-.5)*.693*h/R,rad,axial(rad)+.00016))
                p.tube(chain,h*.061,stamp,n=6,cap=True)
    label('CONTINENTAL',pi/2,r-.073,.021,.98)
    label(('6' if front else '7')+'.00 - 16',-pi/2,r-.073,.017,.96)
    label('155',.33,r-.073,.012,.94)
    label('1955',pi+.16,r-.073,.011,.88)
    for i in range(120):
        an=i*tau/120
        if abs(sin(an))>.81 or abs(sin(an))<.45:continue
        a1,a2=r-.062,r-.089
        p.bar(polar(an,a1,axial(a1)),polar(an+.01,a2,axial(a2)),.00046,gum,4,False)
    # Real raised zigzag tread blocks. Width is bent inwards at the shoulder.
    repeat=73 if front else 76
    base=np.array([[-.51,-.425],[.458,-.42],[.476,.395],[-.51,.418]])
    blocks=[]
    for j in range(6):
        crown=j in (0,5)
        for i in range(repeat):
            q=base.copy()
            q[:,1]*=1.-(.23 if crown else 0)
            q[:,0]*=.982 if crown else .937
            sign=1 if i%2 else -1
            if i==repeat-1:sign=0
            q[:,0]+=q[:,1]*.34*sign
            if crown:q[:,1]+=(q[:,0]-.4)*(.16 if j==5 else -.16)
            block=[]
            for k,(fall,shrink) in enumerate([(.019,1.),(.0013,1.),(.00001,.91)]):
                d=(j-2.5+q[:,0]*shrink)*a*.272
                angle=(i+q[:,1]*shrink+.38*(j%2))*tau/repeat
                rad=r-fall-(.006*(np.abs(d)/a)**2+.027*(np.abs(d)/a)**6)
                block.append(np.column_stack([rad*np.cos(angle),d,rad*np.sin(angle)])+c)
            blocks.append(np.stack(block,axis=1))
    tri=quadgrid(4,3,True,False,False)
    tri=np.concatenate([tri,np.array([[2,5,8,11]])])
    ff=(tri[None,:,:]+12*np.arange(len(blocks))[:,None,None]).reshape(-1,4)
    p.add(np.array(blocks),ff,grip,False)
def spokes(p,c,sg):
    # Drop-centre rim. Separate stainless bead strip and weight recess.
    rim=[(-.078,.199),(-.079,.207),(-.078,.217),(-.074,.22),(-.068,.216),(-.067,.204),
         (-.056,.199),(-.035,.198),(-.031,.197),(-.027,.189),(-.019,.182),(.008,.182),
         (.015,.184),(.019,.192),(.025,.196),(.043,.197),(.058,.202),(.066,.209),(.067,.216),
         (.072,.219),(.076,.218),(.078,.214),(.075,.208),(.072,.201),(.07,.190),(.068,.188),
         (.064,.185),(.061,.185),(.052,.191),(.042,.193),(.024,.191),(.021,.185),
         (.016,.178),(.009,.176),(-.022,.176),(-.031,.18),(-.038,.193),(-.068,.196)]
    axis=Y*sg
    p.lathe(c,rim,M.alu,axis,96,True)
    p.torus(c+axis*.075,.207,.00205,M.bright,axis,112,6)
    p.torus(c+axis*.063,.187,.00166,M.chrome,axis,112,6)
    p.torus(c+axis*.068,.198,.00102,M.gunmetal,axis,112,6)
    # Valve base and cap
    a=.63
    q=X*cos(a)+Z*sin(a)
    p.bar(c+q*.195+axis*.055,c+q*.191+axis*.088,.0047,M.gum if hasattr(M,'gum') else gum,10)
    p.cyl(c+q*.191+axis*.087,.0053,.012,M.brass,axis,8,.00055,False)
    # Two hub flanges and the spokes, clocked in interleaved sets
    p.lathe(c,[(-.068,.037),(-.063,.047),(-.059,.063),(-.054,.066),(-.047,.063),(-.041,.046),(-.035,.044),(.011,.04),(.016,.04),(.023,.053),(.026,.056),(.031,.056),(.034,.05),(.038,.043),(.063,.042),(.066,.038)],M.alu,axis,66)
    p.torus(c+axis*.032,.054,.00135,M.bright,axis,72,7)
    p.torus(c-axis*.053,.065,.00165,M.bright,axis,72,7)
    for i in range(72):
        a=tau*i/72
        off=i%3
        hubside=-.052 if off==2 else .029
        rimside=[-.017,.001,.053][off]
        r0=.059 if off==2 else .049
        r1=.179 if off<2 else .192
        lead=[.586,-.586,.445][off]
        angle=a+.13*((-1)**i)+lead
        pt0=c+axis*hubside+(X*cos(angle)+Z*sin(angle))*r0
        pt1=c+axis*rimside+(X*cos(a)+Z*sin(a))*r1
        p.bar(pt0,pt1,.00176,M.bright,7,False)
        u=unit(pt1-pt0)
        p.cyl(pt1-.008*u,.00352,.017,M.alu,u,7)
        p.cyl(pt1-.003*u,.00438,.006,M.steel,u,8)
        p.cyl(pt0+axis*.0035,.00342,.0042,M.steel,axis,8)
    # Cross-drilled spinner, two hammered ears
    p.lathe(c,[(.049,.048),(.055,.053),(.059,.058),(.067,.061),(.073,.059),(.077,.053),(.082,.051),(.087,.046),(.089,.042),(.091,.03),(.0915,.012)],M.bright,axis,56)
    p.torus(c+.086*axis,.043,.0014,M.alu,axis,56)
    p.ring(c+.093*axis,.033,.029,.005,M.chrome,axis,56,.0005)
    star(p,c+.094*axis,.028,frame(axis),M.chrome,.047)
    for angle in [0,pi]:
        bs=frame(axis)@rot((0,0,.55+angle))
        p.prism(c+.061*axis,[(-.025,.025),(.011,.027),(.015,.055),(.04,.082),(.036,.091),(.023,.096),(-.005,.087),(-.021,.068)],.02,M.bright,bs,.004)
def make(c):
    rubber()
    c.tyres=[];c.rims=[]
    for front in (True,False):
        for sg in (-1,1):
            radius=.352 if front else .374
            width=.172 if front else .191
            point=v(1.185 if front else -1.185,sg*(.665 if front else .69),radius-.006)
            def motion(ctx,point=point,r=radius):
                # Use the axle as the object origin. Interpolation throughout
                # the shutter can then only spin the wheel about its bearing.
                return around(O,rot((0,ctx.distance/(r-.004),0)),point)
            name=('Front' if front else 'Rear')+(' • exhaust' if sg<0 else ' • driver')
            p=Part(name+' / race tyre',pivot=O,fn=motion,col='02 • Contact')
            tyre(p,O,radius,width,sg,front)
            c.tyres.append(p)
            p.bake()
            hub=Part(name+' / wire wheel',p,pivot=O)
            spokes(hub,O,sg)
            hub.bake()
            c.rims.append(hub)
