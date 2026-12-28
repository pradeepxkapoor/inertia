"""Suspension, dampers, steering box and torsion bars."""
from truss import *

def link(p,start,end,r,metal=M.steel):
    u=unit(end-start)
    p.bar(start,end,r,metal,11)
    for s,d in [(start,u),(end,-u)]:
        p.cyl(s+.021*d,r*1.27,.019,M.iron,d,13,.0013)
        p.cyl(s+.028*d,r*1.39,.01,M.alu,d,6,shade=False)

def front(c,sg):
    out=sg*Y
    z=.346
    center=v(F,.665*sg,z)
    side='Front right' if sg<0 else 'Front left'
    base,tray,diag=c.trellis[sg]
    knuckle=Part(side+' / upright',c.tub,center,(.133,.018*sg,.063),(8*sg,2,-26*sg),.315,.973,lift=.034,col='04 • Running gear')
    upright=center-out*.09
    knuckle.lathe(center,[(-.109,.036),(-.105,.046),(-.095,.054),(-.084,.07),(-.076,.07),(-.072,.043),(-.061,.042)],M.roughcast,out,27)
    knuckle.torus(center-.078*out,.065,.0034,M.alu,out,33,7)
    knuckle.cyl(center-.092*out,.038,.057,M.alu,out,24,.0012)
    knuckle.ring(center-.085*out,.063,.038,.009,M.graphite,out,27,.0013)
    upper=upright-.017*out+.107*Z-.021*X
    lower=upright+.009*out-.103*Z+.016*X
    axis=unit(upper-lower)
    for f in [-1,1]:
        a,b=lower+.043*X*f,upper+.033*X*f
        knuckle.box((a+b)*.5,(.026,.039,.214),M.iron,.009,frame(b-a),3)
        link(knuckle,a,b,.012,M.steel)
    for sign,point in [(1,upper),(-1,lower)]:
        knuckle.box(point,(.084,.041,.025),M.alloy,.007,n=3)
        hinge(knuckle,point,axis,.047,.023)
        knuckle.stud(point+sign*.026*axis,.012,M.chrome,axis*sign,M.steel)
        knuckle.cyl(point+sign*.037*axis,.0072,.01,M.graphite,axis,8)
    for j,(x0,x1,y,z,end) in enumerate([(1.006,1.363,.307,.241,lower),(.994,1.349,.323,.476,upper)]):
        # A-arm with a separate splined pivot for each leg.
        p=Part(side+(' / lower A-arm' if j==0 else ' / top link'),base,(F,.463*sg,z),
               shift=(.196+j*.156,.152*sg,.036+.299*j),turn=(j*28*sg,13*(-1)**j,35*sg),start=.26+j*.043,end=.925,lift=.048+.023*j)
        a=v(x0,sg*y,z)
        b=v(x1,sg*y,z)
        for u in [a,b]:
            hinge(p,u,X,.065,.021,M.iron)
            link(p,u,end,.0138 if j==0 else .0118,M.alu)
            # Bushed pick-up brackets joining the longitudinal torsion bars.
            for k in [-1,1]:
                plate=u+k*X*.041
                p.box(plate,(.009,.074,.044),M.steel,.003,n=2)
                p.stud(plate+k*X*.0046,.012,M.alu,k*X,M.iron)
            p.cyl(u-.019*Y*sg,.015,.065,M.alu,sg*Y,14,.0019)
        p.bar(blend(a,end,.49),blend(b,end,.49),.0081,M.iron,11)
        p.ball(end,(.025,.023,.022),M.iron,n=18,k=10)
        p.cyl(end,.025,.021,M.steel,Z,17,.002)
        boot(p,end-.032*Z,end-.008*Z,.024,M.rubber,4)
    pivot=v(1.073,.308*sg,.228)
    tie=Part(side+' / torsion tube',base,pivot,shift=(.071,-sg*.035,.069),turn=(12*sg,-5,11*sg),start=.226,end=.947,lift=.055)
    link(tie,v(-.272,.308*sg,.228),pivot,.0126,M.steel)
    for j,x in enumerate([.212,.428,.553,.762,.948,1.018]):
        u=v(x,.308*sg,.228)
        tie.cyl(u,.016,.022,M.graphite,X,12)
        if j%2==0:
            tie.box(u-.013*Z,(.039,.046,.015),M.alloy,.004,n=2)
            for k in [-1,1]:tie.stud(u+Y*k*.017,.0062,M.steel,Z,M.alu)
    # Damper body, exposed rod, upper eye, telescoping dust shield.
    foot=v(1.227,.532*sg,.256)
    top=v(1.292,.338*sg,.579)
    u=unit(top-foot)
    p=Part(side+' / hydraulic damper',base,foot,(.384,.234*sg,.251),(32*sg,-57,13*sg),.124,.885,lift=.106)
    hinge(p,foot,X,.038,.019)
    p.lathe(foot,[(.012,.014),(.032,.021),(.051,.022),(.132,.021),(.172,.023),(.186,.026),(.191,.018),(.194,.013)],M.graphite,u,24)
    p.cyl(foot+.105*u,.0215,.081,M.ebony,u,21,.001)
    p.cyl(foot+.139*u,.0219,.026,M.red,u,24)
    for d in [.037,.049,.175,.18,.186]:
        p.cyl(foot+d*u,.024,.0046,M.alu,u,21,.0007)
    p.cyl(foot+.226*u,.0099,.166,M.chrome,u,14)
    boot(p,foot+.184*u,foot+.218*u,.017,M.rubber,5)
    q=Part(side+' / damper rod',p,top,(.036,-.121*sg,.133),(-13,12,7*sg),.27,.937,lift=.063)
    hinge(q,top,X,.044,.019)
    q.cyl(top-u*.068,.026,.109,M.iron,u,19,.006)
    q.cyl(top-u*.117,.027,.014,M.steel,u,21,.001)
    q.cyl(top-u*.19,.008,.208,M.bright,u,16,.001)
    q.stud(top+.018*u,.0093,M.bright,u,M.alu)
    for part in [knuckle,tie,p,q]:part.bake()

def trackrods(c):
    shaft=Part('Worm box and centre link',c.tub,v(1.049,.354,.448),shift=(.744,.285,.502),turn=(-8,16,-23),start=.136,end=.903,lift=.13,col='04 • Running gear')
    col=Part('Steering shaft column',shaft,v(.622,.336,.539),shift=(-.162,.218,.262),turn=(-19,-23,22),start=.195,end=.827,lift=.155)
    a=v(.275,.318,.561);b=v(.944,.367,.539)
    link(col,a,b,.013,M.gunmetal)
    for q in [a,b]:
        u=unit(b-a)
        local=frame(u)
        for sg in [-1,1]:
            off=q+sg*.019*u
            col.cyl(off,.022,.012,M.iron,u,17,.002)
            ax=local[:,int(sg==1)]
            for k in [-1,1]:link(col,off+k*ax*.015,q+k*ax*.015,.006,M.alu)
            col.cyl(q,.008,.042,M.bright,ax,12)
        col.torus(q-.021*u,.017,.0016,M.bright,u,20,6)
    casing=v(1.012,.364,.526)
    shaft.box(casing,(.124,.09,.116),M.roughcast,.026,n=7)
    shaft.cyl(casing,.046,.166,M.alloy,X,24,.009)
    shaft.cyl(casing,.047,.119,M.iron,Y,24,.004)
    shaft.cyl(casing+.052*Y,.052,.024,M.alu,Y,26,.002)
    shaft.cyl(casing-.026*Z,.023,.181,M.alu,Z,18,.003)
    shaft.box(casing+v(.027,0,-.102),(.161,.038,.028),M.iron,.006,n=3)
    for x,z in cs(8):shaft.stud(casing+v(.043*x,.064,.043*z),.0055,M.steel,Y,M.bright)
    shaft.stud(casing+.062*Z,.012,M.brass,Z,M.alu)
    link(shaft,casing+v(.091,0,-.107),v(1.376,.271,.33),.013,M.steel)
    for sg in [-1,1]:
        outer=v(1.277,.553*sg,.356)
        inner=v(1.411,.265*sg,.33)
        link(shaft,inner,outer,.0088,M.alu)
        for u in [inner,outer]:
            shaft.ball(u,.018,M.iron,n=15,k=8)
            boot(shaft,u+.007*Z,u+.028*Z,.017,M.rubber,4)
            shaft.stud(u+.026*Z,.0082,M.alu,Z,M.steel,.056)
    link(shaft,v(1.411,-.265,.33),v(1.411,.265,.33),.0115,M.alu)
    shaft.bake();col.bake()

def rear(c,sg):
    p=Part('Swing axle, reaction stay and damper',c.tub,v(R,.517*sg,.368),col='04 • Running gear')
    hub=v(R,.589*sg,.368)
    carrier=hub+sg*.012*Y
    for d in [-1,1]:
        a=v(-1.18+d*.034,.562*sg,.328)
        b=v(-.796,.491*sg,.234)
        link(p,a,b,.014,M.alloy)
        hinge(p,a,sg*Y,.053,.021)
        hinge(p,b,sg*Y,.056,.023)
    p.cyl(carrier,.068,.069,M.iron,Y,24,.005)
    p.cyl(carrier+.036*sg*Y,.068,.013,M.alu,Y,24,.002)
    a=hub-.062*X-.037*Z
    b=v(-1.371,.418*sg,.638)
    hinge(p,a,X,.043,.017)
    hinge(p,b,X,.05,.021)
    q=unit(b-a)
    p.cyl((a+b)*.5,.0117,np.linalg.norm(b-a),M.bright,q,14)
    p.cyl(a+.109*q,.025,.169,M.graphite,q,17,.005)
    p.cyl(b-.082*q,.029,.139,M.iron,q,19,.006)
    p.cyl(b-.146*q,.031,.014,M.alu,q,19,.0014)
    link(p,v(-1.343,.285*sg,.261),v(-.362,.285*sg,.261),.0142,M.steel)
    link(p,v(-1.186,.547*sg,.345),v(-1.343,.285*sg,.261),.0131,M.graphite)
    p.bake()

def make(c):
    trackrods(c)
    for sg in [-1,1]:
        front(c,sg)
        rear(c,sg)
