"""Longitudinally mounted wheel-end equipment.
Inboard Alfin drum study with drilled bells, separate linings, opposed wheel
cylinders, retaining springs and finned shells. Axles with twin Hooke joints.
"""
from tooling import *
import finish as M
F=1.185
R=-1.185
def arc(ro,ri,a,b,n=14):
    th=np.linspace(a,b,n)
    unit=np.column_stack([np.cos(th),np.sin(th)])
    return np.concatenate([unit*ro,unit[::-1]*ri])

def shafts(c,sg,front):
    sign=sg*Y
    fc=F if front else R
    z=.346 if front else .368
    x=v(fc,0,z)
    outer=.557 if front else .584
    start=.226 if front else .251
    p=Part(('Front' if front else 'Rear')+' / drive yoke',c.tub,x+.393*sign,
           shift=(.155,.093*sg,.079) if front else O,turn=(sg*28,22,18*sg) if front else O,start=.39,end=.934,lift=.082 if front else 0,col='04 • Running gear')
    if front:
        p.lathe(x,[(start,.022),(start+.08,.023),(.345,.018),(.467,.018),(.472,.025),(outer,.025)],M.graphite,sign,22)
        for j in range(13):
            off=.026*(cos(j*tau/13)*Z+sin(j*tau/13)*X)
            p.bar(x+off+sign*.477,x+off+sign*.507,.00177,M.bright,5)
        for u in [start+.068,start+.083,outer-.05,outer-.031]:
            p.cyl(x+u*sign,.025,.0055,M.alu,sign,21,.0007)
        for u in [start,outer]:
            for d in [-1,1]:
                a=Z if d==1 else X
                b=np.cross(a,sign)
                point=x+sign*u
                p.cyl(point+.039*sign*d,.034,.012,M.steel,sign,26,.0015)
                for h in [-1,1]:
                    base=point+.028*h*a
                    p.box(base+sign*d*.016,(.012,.026,.044),M.iron,.0055,frame(sign,a),3)
                    p.cyl(base,.014,.0127,M.alu,a,16,.001)
                    p.cyl(base+.008*h*a,.0095,.004,M.steel,a,14,.0005)
                    p.cyl(base+.01*h*a,.0046,.001,M.graphite,a,12)
                    p.stud(point+.038*sign*d+.025*h*b,.0055,M.alu,sign*d)
                p.cyl(point,.0103,.072,M.graphite,a,14)
    else:
        p.lathe(x,[(.205,.047),(.238,.054),(.261,.048),(.263,.045),(.347,.041),(.419,.035),(.534,.028),(.604,.03)],M.roughcast,sign,21)
        boot(p,x+.249*sign,x+.33*sign,.052,n=6)
        for u in [.24,.49,.571]:p.ring(x+u*sign,.049,.036,.016,M.alu,sign,22,.001)
    p.bake()

def drum(c,sg,front):
    # Local Z is the outboard normal. The two sides have different drift
    # lengths and faces to avoid a flattened double-exposure silhouette.
    r=.15 if front else .1375
    title=('Front' if front else 'Rear')+(' right' if sg<0 else ' left')
    b=frame(sg*Y)
    origin=v(F if front else R,sg*(.142 if front else .175),.346 if front else .368)
    local=lambda name,parent=None,**kw:Piece(title+' / '+name,parent or pack,origin=origin,basis=b,**kw)
    if front:
        delta=(1.615,-.049,.463) if sg==-1 else (1.799,.597,.722)
        angle=(12,-17,-8) if sg==-1 else (-33,14,27)
    else:delta=angle=O
    pack=Part(title+' / back plate',c.tub,origin,delta,angle,start=.165 if sg<0 else .095,end=.924,lift=.11 if front else 0,col='04 • Running gear')
    c.brakes[front,sg]=pack
    holes=[ellipse(r*.21,r*.21,32)]
    for a in np.arange(6)*tau/6:
        holes.append(arc(.697*r,.478*r,a-.26,a+.26,7))
        holes.append(ellipse(.0053,.0053,9)+r*.795*v(cos(a),sin(a)))
    rear=local('Pressed steel web',pivot=O,shift=(.085,.103*sg,.049) if front else O,
               turn=(-12*sg,31,-9) if front else O,start=.324,end=.892,lift=.042 if front else 0)
    drilled(rear,-Z*.058,ellipse(.991*r,.991*r,56),holes,.008,M.iron,I,M.alu)
    rear.torus(-.061*Z,.967*r,.005,M.steel,Z,64,6)
    rear.ring(-.064*Z,.423*r,.194*r,.012,M.roughcast,Z,39,.0013)
    rear.torus(-.066*Z,.415*r,.0024,M.alu,Z,36,6)
    for j,(x,y) in enumerate(cs(8)):
        u=x*X+y*Y
        rear.stud(-Z*.07+.328*r*u,.0074,M.alu,-Z,M.steel,phase=j)
    if front:
        # Bosses and hydraulic adjusters on the back-plate.
        for j,side in enumerate([-1,1]):
            p0=Y*side*.759*r
            shoe=local('Opposed pressure cylinders',pivot=p0,
                       shift=(.138+j*.117,-sg*.019,.103*side),turn=(20,j*17,16*sg),start=.25,end=.88,lift=.093)
            shoe.box(p0-.029*Z,(.049,.034,.051),M.iron,.005)
            shoe.cyl(p0,.019,.053,M.alloy,X,25,.0019)
            shoe.cyl(p0-Z*.045,.012,.087,M.graphite,Z,15)
            shoe.stud(p0-Z*.088,.0123,M.brass,-Z,M.steel)
            for k in [-1,1]:
                shoe.cyl(p0+X*.033*k,.014,.028,M.bright,X,18,.002)
                boot(shoe,p0+X*k*.024,p0+X*k*.041,.0174,n=4)
                shoe.stud(p0+X*k*.017-Z*.065,.006,M.alu,-Z,M.iron)
            spring(shoe,v(-.076,.084*side,.032),X,.0056,.148,.0014,M.steel,16,9)
            shoe.bar(v(-.088,.081*side,.032),v(-.076,.089*side,.032),.0015,M.alu,5)
            shoe.bar(v(.072,.089*side,.032),v(.085,.084*side,.032),.0015,M.alu,5)
            ang=pi*j
            pin=side*X*r*.8
            sh=local('Brake shoe and lining',pivot=pin,shift=(.112-.248*side,.226*sg,.195+.095*side),
                     turn=(17*side,12*sg,24*side),start=.201+.076*j,end=.93,lift=.068)
            shoe_blank=arc(r-.012,r-.041,ang-1.306,ang+1.306,30)
            lines=[.115,.544,.886]
            openings=[ellipse(.0067,.0067,12)+(r-.026)*v(cos(ang+k*sgn),sin(ang+k*sgn)) for k in lines for sgn in [-1,1]]
            drilled(sh,-Z*.012,shoe_blank,openings,.009,M.magnesium,I,M.iron)
            sh.prism(O,arc(r-.002,r-.015,ang-1.17,ang+1.17,40),.062,M.graphite,I,.0014)
            sh.prism(.0*Z,arc(r-.012,r-.017,ang-1.22,ang+1.22,36),.066,M.roughcast,I,.00072)
            for a in np.linspace(ang-1.08,ang+1.08,8):
                for s in [-1,1]:
                    u=X*cos(a)+Y*sin(a)
                    sh.cyl((r-.0024)*u+s*.021*Z,.003,.0016,M.solder,u,9)
            sh.tube([(r-.03)*(cos(a)*X+sin(a)*Y)+.003*Z for a in np.linspace(ang-1.21,ang+1.21,36)],.0028,M.alu,7)
        bearing(rear,O,.054,.074,Z,15)
    # Tick the rotating bell separately. The lighter pins and lining remain
    # stationary in wheel coordinates, independent of drum rotation.
    def rotate(ctx):
        theta=ctx.distance/(.348 if front else .37)
        return around(origin,rot((0,theta,0)))
    if front:
        turn=(-16,-7,34) if sg==-1 else (14,8,-27)
        shift=(.263,-.538,.402) if sg==-1 else (.076,.229,.064)
    else:turn=shift=O
    carrier=local('Drum offset',pivot=O,shift=shift,turn=turn,start=.179 if sg<0 else .11,end=.956,lift=.114 if front else 0)
    drum=local('Alfin brake drum',carrier,fn=rotate)
    drum.lathe(O,[(-.049,r+.003),(-.046,r+.01),(-.038,r+.013),(.042,r+.013),(.05,r+.008),(.055,r),(.041,r),(.034,r-.001),(-.047,r-.001)],M.alloy,Z,64,True)
    for i,d in enumerate(np.linspace(-.044,.042,10 if front else 6)):
        drum.ring(d*Z,r+.0225-.002*abs(d/.044),r+.0105,.0035,M.alu if i%3 else M.magnesium,Z,54)
    drum.ring(-.003*Z,r+.002,r-.0003,.085,M.steel,Z,62,.0007)
    drum.torus(-.048*Z,r+.003,.00247,M.bright,Z,62,6)
    if front:
        # True axial openings and raised strengthening fins in the locking face.
        slots=[ellipse(.037,.037,24)]
        for a in np.arange(12)*tau/12:
            slots.append(arc(.905*r,.715*r,a-.137,a+.137,6))
        drilled(drum,Z*.051,ellipse(r+.003,r+.003,62),slots,.012,M.magnesium,I,M.iron)
        for i,(x,y) in enumerate(cs(12)):
            u=x*X+y*Y
            cb=frame(Z,u)
            drum.prism(u*.093+Z*.059,[(-.047,-.006),(.046,-.002),(.046,.002),(-.047,.006)],.009,M.alu,cb,.001)
            drum.stud(.556*r*u+.057*Z,.0063,M.steel,Z,M.alu,phase=i)
            drum.stud(.954*r*u+.056*Z,.0041,M.iron,Z,phase=i)
        drum.ring(.064*Z,.067,.025,.019,M.roughcast,Z,34,.0018)
        drum.ring(.078*Z,.044,.021,.012,M.alu,Z,34,.001)
        drum.ring(.083*Z,.035,.024,.015,M.graphite,Z,24,.0011)
        drum.torus(.056*Z,.915*r,.00285,M.bright,Z,62,6)
        drum.torus(.074*Z,.053,.00287,M.steel,Z,38,6)
        for j,(x,y) in enumerate(cs(6)):
            point=v(.057*x,.057*y,.073)
            bolt=local('Hub bolt',carrier, pivot=point,shift=(.089+.141*cos(j),.285*sg,.217+.134*sin(j)),turn=(10*j,21*j,17*sg),start=.232+.017*j,end=.85,lift=.11)
            lock(bolt,point,.0091,Z,.029)
    else:
        drum.ring(.051*Z,r+.003,.033,.012,M.magnesium,Z,42,.00061)
        drum.cyl(.068*Z,.063,.036,M.iron,Z,23,.003)
    rear.bake();drum.bake()

def make(c):
    c.brakes={}
    for front in [True,False]:
        for sg in [-1,1]:
            shafts(c,sg,front)
            drum(c,sg,front)
