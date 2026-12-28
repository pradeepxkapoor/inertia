"""Hydraulic wind brake. Its actuators aim at the moving lugs independently."""
from workshop import *
from cockpit import emblem
from rolling import star
import buck as B, finish as M
from coachwork import projected,pointnet,shaped,loop,hump
def blade(c):
    arm=c.air
    p=Part('Wind brake • lands',c.tub,col='04 • Wind brake')
    frameR=Part('Wind brake • rails',arm,col='04 • Wind brake')
    pp,nn=pointnet(c.cuts['airbrake'])
    p.tube(pp-.011*Z,.0045,M.ebony,closed=True,n=8)
    view,n=pointnet(c.cuts['window'])
    frameR.tube(view,.00355,M.alu,n=8,closed=True)
    frameR.tube(view-.003*Z,.00315,M.rubber,n=6,closed=True)
    # Understructure follows curved aperture, with a thin rolled shoulder and domed rivets.
    rail=pp*.99-.005*Z
    rail[:,2]+=hump(rail)
    frameR.tube(rail,.0053,M.alu,closed=True,n=8)
    for q in rail[::10]:
        frameR.cyl(q-.0025*Z,.00382,.011,M.bright,Z,9)
    for sg in [-1,1]:
        # hinge bar and pressed mounting tags
        y=.502*sg
        base=B.plan(-1.576,y)
        p.bar(base-.038*Y,base+.038*Y,.009,M.chrome)
        p.box(base-.031*X,(.043,.054,.007),M.bright,.002)
        for k in [-1,1]:p.screw(base-.038*X+.017*k*Y+.0043*Z,.004,M.chrome,M.iron)
        arm.box(base+.042*X+.005*Z,(.049,.026,.007),M.alu,.002)
        # Hydraulic rod eye and a receding circumferential section
        front=B.plan(-1.31,.467*sg)
        pivot=front-.016*Z+hump(front)*Z
        arm.box(pivot+.007*Z,(.069,.049,.008),M.alu,.003)
        for k in [-1,1]:
            arm.box(pivot+.012*k*Y,(.022,.005,.032),M.steel,.002)
            arm.stud(pivot+k*.015*Y,.008,M.bright,k*Y,M.alu)
        arm.bar(pivot-.011*Y,pivot+.011*Y,.005,M.brass)
        foot=v(-1.003,sg*.467,.626)
        def by(ctx,base=foot,pt=pivot,blade=arm):
            dest=blade.T[:3,:3]@pt+blade.T[:3,3]
            return around(O,frame(dest-base),base)
        def eye(ctx,base=foot,pt=pivot,blade=arm):
            dest=blade.T[:3,:3]@pt+blade.T[:3,3]
            return around(O,frame(dest-base),dest)
        outer=Part('Wind brake • oil cylinder',col='04 • Wind brake',fn=by)
        inner=Part('Wind brake • polished rod',col='04 • Wind brake',fn=eye)
        outer.lathe(O,[(.0,.018),(.013,.022),(.036,.023),(.038,.021),(.238,.021),(.241,.025),(.259,.025),(.26,.024),(.264,.017),(.269,.015)],M.steel,Z,24)
        outer.ring(.267*Z,.0158,.009,.012,M.brass,Z,20,.0005)
        outer.torus(.237*Z,.021,.002,M.ebony)
        inner.lathe(O,[(-.362,.008),(-.358,.009),(-.024,.009),(-.021,.01),(-.019,.01),(-.015,.009),(-.003,.009)],M.chrome,Z,20)
        inner.ball(O,.0138,M.alu,n=16,k=10)
        land=B.plan(-1.286,.467*sg)
        p.box(land-.011*Z,(.116,.048,.006),M.ebony,.003)
        p.box(land-.0085*Z,(.092,.026,.006),M.black,.003)
        for vtx in [land+.047*X,land-.047*X]:p.screw(vtx-.0075*Z,.0045,M.bright,M.iron)
        # Subtle stiffening flute
        xx=np.linspace(-1.508,-1.014,69)
        pts=B.plan(xx,xx*0+sg*.578)-.0034*Z
        pts[:,2]+=hump(pts)
        frameR.tube(pts,.00574,M.alu,n=6)
def stern(c):
    t=Part('Stern • filler and boot trim',c.tub,col='04 • Wind brake')
    # Hinge line and flush rear lid
    path=projected(loop([(-2.297,0),(-2.293,-.25),(-2.278,-.467),(-2.244,-.518),(-2.023,-.562),(-1.827,-.526),(-1.633,-.466),(-1.597,-.382),(-1.605,0),(-1.597,.382),(-1.633,.466),(-1.827,.526),(-2.023,.562),(-2.244,.518),(-2.278,.467),(-2.293,.25)],20))
    edge,n=pointnet(path)
    t.tube(edge,.00236,M.graphite,n=6,closed=True)
    t.tube(edge+.0036*Y-.0012*n,.00129,M.alu,n=6,closed=True)
    # Two over-centre catches follow the tail curvature.
    for sg in [-1,1]:
        for x,y in [(-2.267,.406),(-1.638,.426)]:
            y*=sg
            anchor=B.plan(x,y,.004)
            axis=B.normals(x,B.topq(x,y))
            bs=frame(axis)
            t.box(anchor,(.043,.029,.007),M.steel,.0025,bs)
            t.bar(anchor-.019*bs[:,1],anchor+.019*bs[:,1],.005,M.bright,11)
            t.screw(anchor+.012*bs[:,0]+.0045*axis,.0045,M.alu,M.iron,axis,.73*sg)
            t.screw(anchor-.015*bs[:,0]+.0045*axis,.0038,M.alu,M.iron,axis,.54*sg)
            if x<-2.:
                mixed=Part('Boot / over-centre catch',c.tub,anchor,shift=(.914+.201*sg,.184*sg,.944+.163*sg),turn=(-71*sg,133,17*sg),start=.193,end=.954,lift=.179,col='08 • Free hardware')
                springpts=cat([anchor-.011*bs[:,1],anchor-.023*bs[:,0]-.012*bs[:,1]+.008*axis,anchor-.057*bs[:,0]-.008*bs[:,1]+.009*axis,anchor-.063*bs[:,0]+.009*axis,anchor-.057*bs[:,0]+.008*bs[:,1]+.009*axis,anchor-.024*bs[:,0]+.012*bs[:,1]+.009*axis,anchor+.011*bs[:,1]],4)
                mixed.tube(springpts,.00245,M.alu,6,cap=True)
                mixed.box(anchor-.052*bs[:,0]+.008*axis,(.023,.017,.008),M.oxblood,.003,bs)
    pt=B.plan(-1.844,.265)
    t.lathe(pt,[(-.056,.058),(.013,.063),(.026,.047),(.078,.047),(.082,.051),(.084,.046),(.082,.037),(.068,.035),(.014,.038),(-.046,.039)],M.alu,Z,44,True)
    t.torus(pt+.081*Z,.051,.003,M.iron)
    t.torus(pt+.068*Z,.047,.0024,M.steel)
    t.cyl(pt+.003*Z,.038,.005,M.black,Z,24)
    cap=Part('Petrol • wing cap',c.tub,pt+.101*Z,(.917,-.472,.531),(112,-41,-131),.009,.942,lift=.187,col='04 • Wind brake')
    cap.lathe(pt,[(.08,.041),(.086,.058),(.099,.061),(.109,.048),(.112,.041),(.114,.021)],M.alu,Z,42)
    cap.ring(pt+.076*Z,.043,.035,.011,M.iron,Z,32,.002)
    cap.torus(pt+.086*Z,.058,.0019,M.bright,Z,32,6)
    cap.box(pt+.112*Z,(.012,.105,.012),M.chrome,.004)
    cap.stud(pt+.12*Z,.009,M.brass,Z,M.alu)
    for j,(x,y) in enumerate(cs(13)):
        cap.cyl(pt+v(x*.058,y*.058,.093),.0038,.014,M.steel,Z,8,.0012)
    for j,(x,y) in enumerate(cs(8)):
        t.screw(pt+v(x*.056,y*.056,.017),.004,M.alu,M.iron,Z,j*.41)
    pt=B.plan(-1.975,0,.006)
    axis=B.normals(-1.975,0)
    t.torus(pt-.0017*axis,.059,.0037,M.graphite,axis,62)
    star(t,pt,.059,frame(axis,-Y),M.chrome,.054)
    # The engine designation sits in individual raised metal letters.
    yy=np.linspace(-.172,.172,44)
    stripe=B.plan(yy*0-2.109,yy,.0035)
    t.tube(stripe,.00297,M.chrome,n=8)
    for i,l in enumerate('300 SLR'):
        x=-2.078
        y=(3-i)*.046
        pos=B.plan(x,y,.0056)
        bs=frame(B.normals(x,B.topq(x,y)),-Y)
        emblem(t,l,pos-bs[:,2]*.00151,bs,.037,M.iron,.078)
        emblem(t,l,pos,bs,.037,M.bright,.071)
    q=B.plan(-2.211,0,.005)
    emblem(t,'D',q,frame(B.normals(-2.211,0),-Y),.047,M.chrome,.072)
    # Combined number plate and stop lamps
    plate=v(-2.329,0,.344)
    b=frame(-X+.171*Z,-Y)
    t.box(plate,(.491,.112,.019),M.chrome,.008,b)
    t.box(plate+.009*b[:,2],(.48,.102,.008),M.ebony,.004,b)
    emblem(t,'17 - 1955',plate+.014*b[:,2],b,.056,M.ivory,.071)
    for s in [-1,1]:
        for side in [-1,1]:
            at=plate+.218*side*b[:,0]+.035*s*b[:,1]+.015*b[:,2]
            t.screw(at,.0053,M.alu,M.graphite,b[:,2],s*.441+side*.77)
    for sg in [-1,1]:
        q=plate+.288*Y*sg+.025*X
        t.box(q,(.047,.059,.108),M.bright,.016)
        t.box(q-.028*X+.009*Z,(.017,.039,.032),M.chrome,.006)
        t.box(q-.025*X-.012*Z,(.009,.036,.01),M.amber,.003)
        x0=-2.276
        y=.588*sg
        q=v(x0,y,.331)
        b=frame(-X+.252*sg*Y+.053*Z,-Y)
        # streamlined protrusions for the rectangular rear light units
        profile=[]
        for z,w,h in [(-.185,.136,.068),(-.101,.153,.059),(-.041,.159,.051),(.011,.159,.044),(.025,.158,.041),(.031,.155,.039),(.032,.149,.033)]:
            edge=rounded_xy(w,h,.0111,8)
            profile.append(q+z*b[:,2]+edge@b[:,:2].T)
        t.grid(np.stack(profile,axis=1),M.silver,True)
        t.tube(profile[-1],.0033,M.bright,7,closed=True)
        t.box(q+.034*b[:,2],(.303,.065,.017),M.iron,.007,b)
        for j in range(-1,2):
            lamp=q+.045*b[:,2]+j*.098*b[:,0]
            edge=lamp+.006*b[:,2]+rounded_xy(.0475,.0267,.006,5)@b[:,:2].T
            t.tube(edge,.00142,M.chrome,6,closed=True)
            t.box(lamp,(.093,.052,.015),M.taillamp if j==sg else M.rubylens,.005,b)
            for k in range(11):
                g=lamp+b[:,0]*(k-5)*.0078+.007*b[:,2]
                t.bar(g-.02*b[:,1],g+.02*b[:,1],.00166,M.rubylens,n=5)
        z=B.side(-.688,.667,sg)
        t.box(z+.003*Y*sg,(.063,.019,.024),M.chrome,.006)
        t.box(z+.013*Y*sg,(.057,.013,.017),M.rubylens,.004)
        # Narrow sill of the driver's cut-down door
        if sg==1:
            arc=projected(cat([(.095,.71),(-.135,.602),(-.323,.553),(-.622,.534),(-.732,.581),(-.777,.701),(-.782,.816)],12),'side',sg)
            t.tube(pointnet(arc)[0],.00216,M.graphite,n=7)
def make(c):
    blade(c);stern(c)
