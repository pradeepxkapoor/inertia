"""Twin desmodromic camshafts and mechanical injection, with individually
formed runners, ignition leads and oil lines. Choreography is in design space.
"""
from engine import *
from math import copysign
def valves(c):
    for s in [-1,1]:
        ctr=v(0,s*.086,.321)
        def drivecam(ctx,sg=s,ctr=ctr):
            return engine_pose(ctr,O,crank(-ctx.theta*.5),ctx,(.88+.35*sg,.125-.204*sg,.812+.263*sg),(-22+7*sg,-9-6*sg,-13+19*sg),.185,.976,.139,-.18*sg)
        cam=EnginePart('Desmodromic shaft',c.engine,fn=drivecam)
        for g in [-1,1]:
            cam.cyl(ctr+g*.26*X,.0128,.425,M.iron,X,22,.00064)
            cam.cyl(ctr+g*.399*X,.0138,.162,M.steel,X,21,.0008)
            cam.ring(ctr+g*.476*X,.017,.009,.012,M.alu,X,21,.0016)
            cam.ring(ctr+g*.062*X,.019,.009,.038,M.alu,X,21,.0015)
        cam.cyl(ctr,.014,.13,M.steel,X,18,.001)
        for x in BEARINGS:
            cam.cyl(ctr+x*X,.0184,.023,M.bright,X,20,.001)
            cam.torus(ctr+(x-.008)*X,.0185,.0018,M.bronze,X,20,5)
        for j,(x,ph) in enumerate(zip(SITES,PHASES)):
            for k in [-1,1]:
                q=ctr+X*(x+.014*k)
                def lobes(rise,offset):
                    xy=cs(24)
                    radius=.017+rise*np.maximum(0,xy[:,0])**3
                    path=xy*radius[:,None]
                    bs=crank(offset)@frame(X,Y)
                    cam.prism(q,path,.018,M.steel,bs,.00093)
                lobes(.009,-ph*.5+pi*k*.53+s*.82)
            origin=v(x,.017*s,.233)
            u=unit(v(0,s*.47,.86))
            bs=frame(u)
            def lift(ctx,x=x,j=j,ph=ph,s=s,q0=origin,axis=u):
                valve_angle=(-ctx.theta*.5-ph*.5+s*1.03)
                dh=max(0,cos(valve_angle))**5*.010
                shift=v(.656+.079*j+.166*abs(s+j-2),-.038+.121*s+.21*sin(j*2.157),.385+.177*abs(s+sin(j*2.64)))
                angles=(19+53*s+17*j,-37+73*cos(j+.21*s),69*ph)
                return engine_pose(q0,-axis*dh,I,ctx,shift,angles,.194+.011*j,.893+.054*cos(j*5+s),.147)
            p=EnginePart('Poppet %s %d'%('intake' if s>0 else 'exhaust',j+1),c.engine,fn=lift)
            p.lathe(origin,[(0,.015),(.0022,.0161),(.004,.0148),(.008,.007),(.014,.0041),(.086,.0041),(.09,.0055),(.096,.0055)],M.steel,u,22)
            p.ring(origin+u*.063,.0096,.00425,.012,M.bronze,u,17,.0006)
            p.ring(origin+u*.077,.0103,.0044,.007,M.alu,u,19,.00053)
            p.torus(origin+u*.087,.0046,.0015,M.bright,u,17,4)
            pivot=v(x,s*.112,.274)
            aux=EnginePart('Rocker fork',c.engine,pivot,shift=(.341+.088*(7-j)+.135*s,-.193*s-.132,.369+.283*(1+sin(j*3+s))),turn=(s*23*j,-52+j*14,45*s),start=.268+.012*j,end=.923,lift=.19)
            aux.ring(pivot,.013,.006,.019,M.iron,X,19,.0008)
            for i in [-1,1]:
                q=pivot+X*i*.008
                pt=origin+u*(.082+.006*i)+X*i*.007
                aux.bar(q,pt,.0049,M.alu,8)
                aux.cyl(pt,.007,.007,M.steel,X,15)
        cam.bake()
def castings(c):
    for idx,sg in enumerate([1,-1]):
        cen=.253*sg
        for a in [-1,1]:
            vhead=v(cen,a*.086,.329)
            cap=EnginePart('Cam chest cover',c.engine,vhead,shift=(.467+idx*.45-.35*a,.204*a+.425,.477+.134*idx+.119*a),turn=(81*a+34*idx,-18+sg*14,48*a*sg),start=.147,end=.875,lift=.195)
            base=EnginePart('Rocker carrier',c.engine,vhead,shift=(1.042+.26*idx+.13*a,.179+.144*a,.481+.042*idx+.218*a),turn=(31*a,23+a*4,26*sg),start=.225,end=.91,lift=.134)
            cap.box(vhead+Z*.028,(.414,.086,.056),M.alloy,.016,n=5)
            cap.box(vhead+.007*Z,(.416,.096,.009),M.bright,.004)
            cap.box(vhead+.052*Z,(.387,.056,.01),M.magnesium,.004)
            for j in [-1,1]:
                cap.bar(vhead-.195*X+j*.023*Y+.056*Z,vhead+.195*X+j*.023*Y+.056*Z,.002,M.alu,10)
            for j,x in enumerate(np.linspace(-.187,.187,7)):
                q=vhead+x*X
                for sy in [-1,1]:
                    cap.stud(q+sy*.035*Y+.052*Z,.0059,M.iron,Z,M.bright)
            cap.cyl(vhead+sg*.206*X,.034,.018,M.alu,X,29,.001)
            cap.cyl(vhead+sg*.218*X,.021,.009,M.iron,X,24,.001)
            cap.stud(vhead+sg*.22*X,.006,M.bright,sg*X)
            # Bearing caps split down the middle of the carrier
            base.box(vhead-.026*Z,(.417,.093,.035),M.roughcast,.008)
            base.box(vhead-.045*Z,(.401,.075,.024),M.alloy,.004)
            for x in [-.187,-.094,0,.094,.187]:
                q=vhead+x*X-.006*Z
                base.ring(q,.028,.018,.017,M.alloy,X,22,.0014)
                for i in [-1,1]:
                    z=q+.035*i*Y
                    base.box(z,(.023,.016,.026),M.alloy,.0023)
                    base.stud(z+.013*Z,.0055,M.steel,Z,M.alu)
            for j,x in enumerate(SITES[idx*4:idx*4+4]):
                q=v(x,a*.055,.256)
                b=frame(unit(v(0,a*.337,.941)))
                base.cyl(q,.029,.046,M.alloy,b[:,2],18,.004)
                base.cyl(q+Y*a*.048-.023*Z,.026,.032,M.alloy,Y,20,.001)
                base.cyl(q+Z*.043,.0093,.033,M.bronze,Z,16)
            cap.bake();base.bake()
    cap=EnginePart('Centre timing case',c.engine,v(0,0,.31),shift=(1.381,.118,.568),turn=(34,53,-28),start=.192,end=.85,lift=.117)
    for y in [-.089,.089]:
        cap.cyl((0,y,.318),.076,.091,M.alloy,X,42,.009)
        cap.cyl((0,y,.318),.064,.097,M.alu,X,42,.003)
        for d in [-1,1]:
            for u in cs(10):
                pt=v(d*.05,y+u[0]*.054,.318+u[1]*.054)
                cap.stud(pt,.0058,M.steel,d*X,M.bright)
            cap.torus(v(d*.05,y,.318),.045,.0023,M.iron,X,31,6)
    cap.box((0,0,.279),(.061,.156,.146),M.alloy,.02)
def inlet(c):
    # Ram tube under the raised right-hand blister and forged runners.
    master=c.engine
    point=v(.012,.041,.437)
    p=EnginePart('Ram air plenum',master,point,shift=(.835,.307,.971),turn=(-58,1,17),start=.1,end=.925,lift=.16,wind=.197)
    p.lathe(point,[(-.469,.031),(-.468,.046),(-.456,.052),(-.039,.057),(.415,.06),(.471,.058),(.479,.058),(.479,.053),(.348,.054),(-.436,.047),(-.461,.024)],M.alu,X,36,True)
    p.bar(point-.457*X+.046*Y+.022*Z,point+.485*X+.053*Y+.027*Z,.00227,M.bright,8)
    p.cyl(point-.465*X,.039,.017,M.roughcast,X,30,.003)
    for j,x in enumerate([-.42,-.037,.048,.411,.475]):
        ctr=point+x*X
        p.ring(ctr,.064,.056,.014,M.iron if j in (1,2) else M.magnesium,X,35,.00091)
        p.box(ctr+.052*Y+.036*Z,(.029,.013,.015),M.bright,.003)
        p.stud(ctr+.052*Y+.044*Z,.005,M.brass)
    bend=EnginePart('Ram intake trumpet',master,point+.541*X,shift=(1.636,.291,.699),turn=(21,-17,-28),start=.114,end=.938,lift=.251)
    bend.lathe(point,[(.48,.053),(.508,.057),(.559,.054),(.639,.062),(.729,.088),(.78,.097),(.788,.095),(.791,.091),(.774,.087),(.716,.081),(.645,.057),(.576,.048),(.518,.049),(.48,.049)],M.alu,X,39,True)
    bend.ring(point+.501*X,.064,.055,.015,M.iron,X,34,.00082)
    bend.torus(point+.784*X,.095,.0041,M.bright,X,35,7)
    for j,x in enumerate(SITES):
        q=v(x,.079,.265)
        d=point+X*(x-point[0])-.018*Z
        pos=(q+d)*.5
        u=unit(d-q)
        p=EnginePart(f'Intake stack {j+1}',master,pos,shift=(.315+.079*j,.17*(-1)**j,.577+.239*sin(1.8*j)),turn=(-18+9*j,13+6*j,12*cos(j)),start=.123+.015*j,end=.938,lift=.241)
        p.ring(pos,.022,.0185,np.linalg.norm(d-q),M.alu,u,18,.0007)
        for i,ctr in enumerate([q+.013*u,q+.032*u,d-.029*u]):
            p.ring(ctr,.0267,.0217,.009,M.iron if i==1 else M.bright,u,20,.00065)
        p.ring(q,.034,.018,.009,M.magnesium,u,22,.00092)
        for sign in [-1,1]:
            p.stud(q+X*sign*.029+u*.004,.0043,M.iron,u,M.alu)
def injection(c):
    body=EnginePart('Eight element injection pump',c.engine,v(.012,.205,.159),shift=(.201,.081,.47),turn=(-8,-22,-15),start=.15,end=.889,lift=.146)
    ctr=v(-.048,.197,.16)
    body.box(ctr,(.318,.082,.096),M.alloy,.015)
    body.cyl(ctr-.027*Z,.051,.357,M.roughcast,X,27,.008)
    for sg in [-1,1]:
        finned_can(body,ctr+sg*.176*X-.027*Z,X,.054,.06,M.alu,4)
    body.box(ctr+.043*Z,(.277,.067,.029),M.iron,.006)
    mount=ctr+.051*Y
    body.box(mount,(.11,.004,.033),M.ebony,.002)
    for a in [-1,1]:
        for j in [-1,1]:
            body.screw(mount+.046*a*X+.011*j*Z+.0024*Y,.00246,M.chrome,M.iron,Y)
    for j,x in enumerate(SITES):
        hub=ctr+v((3.5-j)*.032,.0,.056)
        body.cyl(hub,.014,.016,M.bright,Z,12)
        body.cyl(hub+Z*.018,.011,.021,M.steel,Z,6,shade=False)
        body.cyl(hub+Z*.033,.008,.015,M.brass,Z,6,shade=False)
        inlet=v(x,.067,.193)
        pin=EnginePart(f'Bosch injector {j+1}',c.engine,inlet,shift=(.599+j*.129,-.003+.151*sin(j*7),.681+.147*cos(j*1.649)),turn=(34+31*j,-26-17*j,-23),start=.264,end=.924,lift=.168)
        pin.lathe(inlet,[(-.027,.004),(-.008,.005),(.0,.008),(.018,.012),(.024,.012),(.026,.009),(.055,.009),(.073,.005)],M.iron,Y,15)
        pin.cyl(inlet+.028*Y,.012,.014,M.bronze,Y,6,shade=False)
        pin.cyl(inlet+.045*Y,.0098,.016,M.bright,Y,14)
        # Parallel gently bending high-pressure injector pipes
        line=EnginePart(f'Injection pipe {j+1}',c.engine,hub,shift=(.243+.034*j,.088*i_sign(j),.562+.048*j),turn=(-37+2*j,-6+3*j,12-j),start=.117+.021*j,end=.922,lift=.118)
        a=hub+.038*Z
        b=inlet+.075*Y
        points=[a,a+Z*(.023+.004*j),v(a[0]+x*.179,.214,.31+.0041*j),v(x*.61,.196,.317+.0051*j),v(x,.181,.292+.003*j),v(x,.177,.21),b]
        elbow(line,points,.0032,M.alu,9,6,M.brass)
        for point in [points[2],points[4]]:line.cyl(point,.004,.014,M.steel,X,8)
def i_sign(j):return 1 if j%2 else -1
def ignition(c):
    for i,sg in enumerate([-1,1]):
        loc=v(sg*.285,.199,.066)
        body=EnginePart('Twin magneto',c.engine,loc,shift=(.853+.138*sg,.198*sg,.188+.329*i),turn=(-9+78*i,27,77*sg),start=.203,end=.859,lift=.201)
        body.cyl(loc,.053,.164,M.iron,X,28,.006)
        for d in [-1,1]:
            body.ring(loc+d*.051*X,.056,.048,.016,M.alu,X,26,.001)
            body.cyl(loc+d*.084*X,.049,.022,M.gunmetal,X,22,.003)
        head=loc+X*.096*sg
        body.cyl(head,.049,.041,M.ebony,X,31,.004)
        for j,x in enumerate(SITES):
            lead=head+X*sg*.017+v(0,cos(j*pi/4),sin(j*pi/4))*.037
            body.cyl(lead,.009,.03,M.ebony,X,13,.001)
            tip=v(x+.015*sg,sg*.031,.271)
            # Twin firing leads with ribs and insulating porcelain.
            plug=EnginePart('Spark plug',c.engine,tip,shift=(.248+.162*j-.051*sg,-.403+.194*sg,.476+.411*sin(j*2.82+i)),turn=(33+68*j,13+23*j,34*sg),start=.109+.009*j,end=.971,lift=.206)
            plug.cyl(tip,.007,.028,M.steel,Z,12,.0006)
            plug.cyl(tip+.015*Z,.0107,.014,M.alu,Z,6,shade=False)
            plug.cyl(tip+.036*Z,.007,.032,M.ivory,Z,13,.002)
            for k in range(4):plug.torus(tip+(.031+.004*k)*Z,.0069,.0009,M.ivory,Z,14,5)
            plug.cyl(tip+.054*Z,.0046,.009,M.brass,Z,11,.00055)
            start=lead+sg*.014*X
            cable=EnginePart('High tension lead',c.engine,(tip+lead)*.5,shift=(.365+.051*j,.153*sg,.533+.087*cos(j*4)),turn=(sg*(6+3*j),j*4-16,sg*(34-6*j)),start=.113+.021*j,end=.981,lift=.133)
            destination=tip+.071*Z
            line=[start,start+sg*.046*X, v(sg*(.504+j*.004),.186+.005*j,.153),v(sg*(.39+.009*j),.117+.005*j,.287),v(x*.72+.016*sg,.003*j,.404+.003*j),v(x+.019*sg,.026*sg,.389),destination]
            cable.tube(line,.0041,M.ebony,n=8,s=7)
            cable.cyl(destination,.0095,.036,M.rubber,Z,12,.001)
            cable.ring(destination+.017*Z,.008,.005,.004,M.bronze,Z,13)
def exhaust(c):
    for idx,sg in enumerate([1,-1]):
        gate=v(.403,-.66,.346+.173*(1-idx))
        manifold=Part('Collector',c.tub,gate,shift=(1.342+.231*sg,-.103,.118+.248*idx),turn=(-19,-11-21*idx,-18*sg),start=.131,end=.895,lift=.121)
        axis=unit(v(.21,.91,.03*sg))
        manifold.ring(gate,.039,.032,.143,M.heat,axis,26,.001)
        manifold.ring(gate+.064*axis,.049,.032,.017,M.alu,axis,18,.001)
        manifold.ring(gate-.054*axis,.043,.036,.016,M.gunmetal,axis,18,.0004)
        for j,x in enumerate(SITES[4*idx:4*idx+4]):
            q=world(v(x,-.091,.249))
            u=unit(TILT@(-Y-.026*Z))
            rt=gate+axis*.11+v((.034 if j in (0,1) else -.018),0,(-.024 if j%2 else .022))
            over=gate[2]+.059+.051*j
            run=Part('Individual exhaust header',c.tub,(q+rt)*.5,shift=(1.164+.095*j+.324*sg,-.223+.071*j,.181+.133*idx+.053*j),turn=(17+9*j,-9*idx+3*j,-18*sg-j*4),start=.153+.006*j,end=.914,lift=.137)
            points=[q,q+u*.034,v(q[0]+.009,-.354,q[2]-.049),v(q[0]+.018,-.448,over-.078),v(q[0]*.72+.105,-.486,over-.036),rt+axis*.077,rt]
            route=cat(points,7)
            run.tube(route,.021,M.heat,16)
            run.torus(route[14],.021,.00145,M.bronze,unit(route[15]-route[13]),21,6)
            run.ring(q,.029,.018,.012,M.bright,u,24,.001)
            run.cyl(q-.001*u,.0176,.001,M.black,u,16)
            run.ring(rt,.0224,.016,.026,M.steel,axis,16,.0005)
            for i in [-1,1]:
                run.stud(q+u*.006+.026*i*X,.005,M.iron,u,M.bright)
def make(c):
    valves(c);castings(c);inlet(c);injection(c);ignition(c);exhaust(c)
