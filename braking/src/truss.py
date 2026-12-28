"""Tubular load paths, firewall, controls and suspension.
Cross-members, rear end and longitudinal bars stay with the grounded chassis.
The forward clip first unpins at the firewall. Other pieces move independently.
"""
from tooling import *
import buck as B, finish as M
from brakes import F,R

def spine(c):
    c.framebody=Part('Rear trellis and cockpit rails',c.tub,col='05 • Space frame')
    p=c.framebody
    for sg in [-1,1]:
        s=Y*sg
        # Low sill is triangulated on both planes. The brace at the base of
        # the dashboard is a continuous bend through the cutback in the sill.
        low=[v(x,sg*y,z) for x,y,z in [(-1.628,.362,.297),(-1.186,.316,.268),(-.82,.455,.221),(-.519,.625,.198),(-.108,.648,.191),(.198,.548,.224)]]
        high=[v(x,sg*y,z) for x,y,z in [(-1.582,.428,.496),(-1.164,.394,.542),(-.848,.585,.601),(-.549,.686,.634),(-.141,.695,.637),(.198,.566,.693)]]
        for a,b in zip(low,high):
            p.bar(a,b,.0116,M.ebony,11)
            if sg>0:p.bar(a,a*(1,-1,1),.014,M.ebony,11)
        for i in range(5):
            p.bar(low[i],low[i+1],.0155,M.ebony,13)
            p.bar(high[i],high[i+1],.013,M.ebony,11)
            t=0 if i%2==0 else 1
            p.bar(low[i+t],high[i+1-t],.0093,M.ebony,10)
        p.bar(high[1],low[2],.0115,M.ebony,10)
        p.bar(low[-1],v(-.527,.21*sg,.197),.0115,M.ebony,10)
        p.bar(low[2],v(-.527,.21*sg,.197),.0115,M.ebony,10)
        p.bar(v(-.527,.21*sg,.197),v(-.736,.086*sg,.199),.0115,M.ebony,10)
    p.bake()

def flange(p,a,b,r=.016):
    u=unit(A(b)-a)
    p.cyl(a+u*.013,r*1.273,.025,M.steel,u,14,.001)
    p.cyl(a+u*.003,r*1.516,.004,M.alu,u,14)
    p.torus(a+u*.022,r*1.179,.002,M.iron,u,12,5)
def hinge(p,pt,u,w=.051,r=.016,metal=M.iron):
    p.cyl(pt,r,w,metal,u,16,.0015)
    p.cyl(pt,r*.56,w+.014,M.alu,u,14,.001)
    for sign in [-1,1]:
        p.cyl(pt+sign*w*.458*u,r*1.19,w*.107,M.steel,u,15,.0011)
        p.stud(pt+sign*(w*.5+.003)*u,r*.62,M.bright,u*sign,M.alu)

def clip(c):
    # Five vertical stations keyed to control-arm pickup points.
    c.trellis={}
    for sg in [-1,1]:
        base=Part(('Right' if sg<0 else 'Left')+' / lower side truss',c.tub,v(.774,.428*sg,.289),(.111,.042*sg,.031),(-4*sg,-5*sg,4*sg),.22,.976,col='05 • Space frame')
        tray=Part('Raised wing carrier',base,v(.753,.465*sg,.544),(.481,.167*sg,.419-.151*sg),(7*sg,16*sg,-9*sg),.18,.934,lift=.109,wind=.041*sg)
        diag=Part('Diagonal tubes',base,v(.887,.464*sg,.489),(.206,.059*sg,.244),(7*sg,16,-3*sg),.124,.932,lift=.114)
        c.trellis[sg]=(base,tray,diag)
        low=[v(x,y*sg,z) for x,y,z in [(.198,.548,.224),(.668,.417,.224),(.963,.306,.232),(1.197,.259,.244),(1.393,.313,.238),(1.632,.376,.254)]]
        high=[v(x,y*sg,z) for x,y,z in [(.198,.566,.693),(.635,.501,.689),(.959,.359,.642),(1.197,.311,.582),(1.393,.348,.523),(1.637,.386,.517)]]
        inside=[v(x,y*sg,z) for x,y,z in [(.199,.24,.692),(.627,.277,.689),(.952,.276,.617),(1.194,.209,.563),(1.394,.251,.512),(1.632,.307,.507)]]
        for i,(a,b) in enumerate(zip(low,high)):
            if i<5:
                base.bar(a,low[i+1],.0151,M.ebony,12)
                tray.bar(b,high[i+1],.0128,M.ebony,12)
                if i<4:
                    tray.bar(inside[i],inside[i+1],.0102,M.ebony,10)
                else:
                    # Unsleeved front end. A thin turned lip catches the
                    # pin light as the camera passes inside the truss.
                    ctr,h,bs=beam(inside[i],inside[i+1])
                    axis=bs[:,2];tip=inside[i+1]
                    tray.ring(ctr,.0102,.0091,h,M.ebony,axis,24,.00018)
                    tray.ring(tip-.0013*axis,.01054,.009,.0028,M.steel,axis,24,.00021)
                    tray.ring(tip-.0162*axis,.01088,.0096,.012,M.lead,axis,24,.00038)
                    tray.torus(tip-.0227*axis,.01067,.000971,M.gunmetal,axis,22,5)
                if i>0:tray.bar(b,inside[i],.0094,M.ebony,10)
                t=(i+int(sg<0))%2
                diag.bar(low[i+t],high[i+1-t],.0119,M.ebony,11)
                if i<3:
                    diag.bar(inside[i],high[i+1],.0075,M.steel,9)
                    flange(diag,inside[i],high[i+1],.0075)
                flange(tray,high[i+1],b,.0119)
            if i!=3:
                diag.bar(a,b,.0134 if i==0 else .0113,M.ebony,10)
                flange(diag,a,b,.0114)
                flange(diag,b,a,.0114)
            if i in (0,2,4,5):
                for p,pos in [(base,a),(tray,b)]:
                    sgn=Y*sg
                    p.ball(pos,(.022,.0185,.0213),M.iron,n=13,k=8)
                    p.box(pos+.014*sgn,(.032,.008,.046),M.steel,.003,n=2)
                    lock(p,pos+.019*sgn,.0081,sgn,.016)
            if sg>0 and i in (0,2,4,5):base.bar(a,a*(1,-1,1),.0142,M.ebony,12)
            if sg>0 and i in (0,4):
                tray.bar(b,b*(1,-1,1),.0121,M.ebony,11)
                for j in np.linspace(-.8,.8,6):tray.cyl(b*(1,j,1),.0138,.014,M.alu,Y,14)
        # External rails carry the Dzus plates and quarter panel tangs.
        outrig=Part('Dzus outrigger',tray,v(.634,.679*sg,.543),(.563,.263*sg,.122),(31,-6*sg,-21*sg),.121,.906,lift=.149)
        rib=[v(.278,.681*sg,.647),v(.723,.653*sg,.625),v(1.05,.489*sg,.662),v(1.473,.472*sg,.617),v(1.679,.557*sg,.476)]
        for i,x in enumerate(rib):
            if i:
                outrig.bar(rib[i-1],x,.0095,M.ebony,10)
                outrig.bar(x,high[i],.0076,M.ebony,10)
            else:outrig.bar(x,high[0],.008,M.ebony,10)
            outrig.box(x+.013*Z,(.054,.035,.005),M.alu,.0015,n=2)
            outrig.stud(x+.016*Z,.0065,M.bright,Z,M.iron)
            flange(outrig,x,high[i],.0071)
        if sg==-1:
            # Hinged exhaust hangers and two springs per tail pipe.
            for z in [.302,.501]:
                a=v(.29,-.738,z)
                base.bar(a+.055*Z,v(.327,-.527,.506),.0072,M.iron,9)
                base.cyl(a+.037*Z,.011,.057,M.alu,Y,14)
                for k in [-1,1]:
                    spring(base,a+k*.015*Y+.043*Z,Z,.004,.043,.0009,M.alu,7,8)
        base.bake();tray.bake();diag.bake();outrig.bake()

def firewall(c):
    # Full bulkhead with rolled outer seam, Z-shaped folded lower edge,
    # grommets for column and prop shaft, battery insulation and toe boards.
    p=c.firewall=Part('Scrolled firewall',c.tub,v(.254,0,.506),col='05 • Space frame')
    origin=v(.213,0,.475)
    b=frame(X,Y)
    path=rounded_xy(.581,.276,.094,13)
    path[:,1]+=.076*(1-(np.minimum(1,np.abs(path[:,0]/.581)))**1.8)*np.clip(path[:,1]/.276,0,1)**2
    holes=[ellipse(.057,.057,28)+(0,-.155),ellipse(.025,.025,24)+(.319,.105),ellipse(.026,.026,21)+(-.442,-.077)]
    drilled(p,origin,path,holes,.012,M.lead,b,M.graphite,.0012)
    p.tube(origin+.007*X+path@b[:,:2].T,.0068,M.gunmetal,11,closed=True)
    for q in holes:
        p.tube(origin+.008*X+q@b[:,:2].T,.007,M.rubber,9,closed=True)
    for j in np.linspace(-.44,.44,21):
        p.screw(origin+v(.008,j,-.26),.00471,M.alu,M.iron,X,j*17)
        p.screw(origin+v(.008,j,.26+.076*(1-(abs(j)/.581)**1.8)),.00471,M.alu,M.iron,X,-j*21)
    for sg in [-1,1]:
        for h in np.linspace(-.161,.19,9):p.screw(origin+v(.008,.56*sg,h),.0046,M.alu,M.iron,X,h*13)
        p.box(origin+v(.016,.421*sg,.012),(.034,.019,.482),M.alu,.005)
        p.box(origin+v(.017,.211*sg,-.126),(.031,.196,.226),M.graphite,.019)
        for h in np.linspace(-.212,-.038,8):
            p.box(origin+v(.033,.211*sg,h),(.009,.148,.0072),M.iron,.003,n=2)
        for y in [.164,.49]:
            p.stud(origin+v(.021,y*sg,.076),.0084,M.steel,X,M.bright)
        p.box(origin+v(.028,.469*sg,.174),(.041,.114,.118),M.iron,.008)
        p.box(origin+v(.049,.469*sg,.174),(.011,.109,.111),M.alu,.004)
        for x in range(3):
            pt=origin+v(.065,.444*sg,.14+x*.033)
            p.cyl(pt,.0144,.03,M.ebony,X,14,.0015)
            p.cyl(pt+X*.013,.0101,.014,M.bright,X,14,.001)
            p.cyl(pt+X*.024,.0081,.009,M.brass,X,6,shade=False)
        for y in [-1,1]:
            for z in [-1,1]:p.screw(origin+v(.055,.469*sg+.045*y,.174+.047*z),.0045,M.chrome,M.iron,X,y*.33)
    # Side collectors, copper feed lines and isolators above the bulkhead.
    for i,y in enumerate([-.315,-.226,.17,.258]):
        a=v(.264,y,.694+.022*(i%2))
        housing=Part('Bosch terminal',p,a,shift=(.227-.04*i,.14*sin(4*i),.271+.091*cos(i)),turn=(4*i+6,26,-8*i),start=.197+i*.041,end=.937,lift=.156)
        housing.cyl(a,.033,.086,M.ebony,Z,24,.005)
        housing.cyl(a+Z*.038,.034,.018,M.alu,Z,21,.002)
        housing.cyl(a+Z*.054,.017,.023,M.graphite,Z,15)
        housing.stud(a+Z*.065,.009,M.brass,Z,M.alu)
        housing.ring(a-.016*Z,.037,.032,.019,M.alu,Z,22,.001)
        housing.box(a-.033*X,(.034,.046,.051),M.iron,.004,n=3)
        housing.tube([a+.057*Z,a+.072*Z+.026*X,a+.036*Z+.094*X,a+.122*X-.039*Z,a+.042*X-.093*Z,a-.093*Z],.0048,M.ebony,9,s=6,cap=True)
    p.bake()

def transmission(c):
    # Propeller tube, clutch bell and the enclosed rear transaxle.
    p=Part('Drive to rear axle',c.tub,v(-.565,0,.306),col='04 • Running gear')
    p.bar(v(.531,.052,.34),v(-1.22,0,.31),.029,M.graphite,23)
    p.lathe(v(-.146,.034,.328),[(-.268,.048),(-.24,.063),(.314,.067),(.329,.053)],M.lead,X,29)
    for x in [-.762,-.206,.087,.276,.557]:
        p.cyl(v(x,.022+.027*x,.332),.046,.026,M.steel,X,24,.002)
    p.lathe(v(-1.112,0,.333),[(-.222,.048),(-.198,.087),(-.09,.111),(-.034,.104),(.131,.12),(.175,.122),(.193,.088),(.367,.083),(.386,.061)],M.roughcast,X,31)
    for j,x in enumerate([-.097,-.033,.057,.13,.158,.211,.292,.351]):
        r=.124 if j<5 else .091
        p.cyl(v(-1.112+x,0,.333),r,.013,M.alloy,X,24,.002)
        for y,z in cs(8):p.stud(v(-1.107+x,r*y*.93,.333+r*z*.93),.0067,M.steel,X)
    p.cyl(v(R,0,.367),.083,.254,M.iron,Y,24,.005)
    for sg in [-1,1]:p.cyl(v(R,.117*sg,.367),.095,.041,M.alloy,Y,24,.005)
    p.bake()

def make(c):
    spine(c)
    clip(c)
    firewall(c)
    transmission(c)
