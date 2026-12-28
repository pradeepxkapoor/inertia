"""Water, fuel, oil and electrical circuits. Braided leads use three strands.
Separate radiator fins, cast headers and couplings survive in close views."""
from tooling import *
from truss import hinge
import buck as B, finish as M

def clamp_band(p,q,a,r,metal=M.alu):
    t=frame(a)
    n=t[:,0]
    p.ring(q,r*1.092,r*.95,.0097,metal,a,20,.00045)
    p.box(q+n*r*1.09,(.006,.013,.013),M.steel,.001,t,n=2)
    p.cyl(q+n*r*1.17,.00353,.022,M.alu,t[:,1],12,.0006)
    p.screw(q+n*r*1.17+t[:,1]*.011,.00335,M.bright,M.iron,t[:,1],.4)
def hose(p,pts,r,metal=M.rubber,n=12,s=7,braided=False,terminal=M.alu):
    pts=A(pts)
    route=cat(pts,s)
    if braided:braid(p,pts,r,metal,3,s)
    else:p.tube(route,r,metal,n)
    for q,d in [(route[0],route[2]),(route[-1],route[-3])]:
        u=unit(d-q)
        p.ring(q,r*1.147,r*.693,r*1.043,terminal,u,17,min(.00062,.047*r))
        p.ring(q+u*.31*r,r*1.312,.73*r,r*.844,M.steel,u,6,shade=False)
        p.cyl(q+.614*r*u,.694*r,.001,M.black,u,10)
        clamp_band(p,q+1.071*r*u,u,r)
    return route

def radiator(c):
    # One wide water matrix with the smaller oil cooler alongside.
    c.coolers=[]
    for j,wide in enumerate([True,False]):
        w=.617 if wide else .221
        h=.317 if wide else .292
        aim=v(1.629,-.115 if wide else .324,.431 if wide else .405)
        motion=(2.143,-.176,.821) if wide else (2.344,.287,.482)
        angle=(-18,38,-46) if wide else (54,-21,-66)
        title='Water radiator' if wide else 'Oil cooler'
        p=Part(title,c.tub,aim,motion,angle,.157+j*.032,.938,lift=.271,wind=.157-1.12*j*.19,col='07 • Water, oil, fuel')
        c.coolers.append(p)
        p.box(aim,(.065,w-.013,h-.013),M.black,.004,n=3)
        for sg in [-1,1]:
            # Compressed upper and lower tanks with rolled flanges.
            focus=aim+sg*Z*h*.5
            header=Part(title+' • header tank',p,focus,shift=(.041*sg,.104*sg,.101*sg),turn=(-11,6*sg,14*sg),start=.315,end=.941,lift=.054) if wide else p
            header.box(focus,(.083,w+.012,.052),M.ebony,.012,n=5)
            header.box(focus-sg*Z*.016,(.09,w+.021,.011),M.graphite,.004,n=3)
            header.tube(focus+v(0,0,.019*sg)+rounded_xy(.03,w*.467,.024,8)@I[:,:2].T,.00294,M.iron,7,closed=True)
            for i,y in enumerate(np.linspace(-w/2+.022,w/2-.022,int(w/.051))):
                header.stud(focus+v(.0414,y,.002),.0048,M.steel,X,M.iron)
            port=focus+Y*w*.351*sg-.041*X
            header.cyl(port-X*.014,.023,.046,M.iron,X,21,.002)
            header.ring(port-X*.033,.024,.014,.013,M.steel,X,22,.001)
            header.ring(port-X*.042,.019,.014,.009,M.bronze,X,18,.0008)
            header.cyl(port-X*.035,.014,.003,M.black,X,20)
            flank=aim+sg*Y*w*.5
            p.box(flank,(.091,.015,h+.037),M.iron,.003,n=2)
            p.box(flank+.01*sg*Y,(.056,.0048,h-.04),M.graphite,.002,n=3)
            for z in np.linspace(-.44*h,.44*h,6):
                q=flank+Z*z
                p.screw(q+Y*.012*sg,.0048,M.bright,M.iron,Y*sg,z*112)
                p.stud(q+.045*X,.0044,M.steel,X,M.alu,phase=z*23)
            for k in [-1,1]:
                q=flank+.406*h*Z*k
                hinge(p,q-.046*X,Y,.047,.0126)
                p.box(q-.022*X,(.066,.014,.028),M.steel,.004)
            if wide:header.bake()
        # Held by top and bottom rails, each closely spaced tube is flanked
        # by a corrugated sheet of fins.
        for j,y in enumerate(np.linspace(-w*.477,w*.477,int(w/.0091))):
            p.box(aim+y*Y,(.074,.0034,h-.013),M.iron)
            for sg in [-1,1]:
                q=aim+y*Y+.036*X*sg
                p.bar(q-.454*h*Z,q+.454*h*Z,.00119,M.alu if j%9==1 else M.graphite,5,False)
        for j,z in enumerate(np.linspace(-h*.413,h*.413,41)):
            p.box(aim+z*Z,(.071,w-.012,.00115),M.bronze if j%11==0 else M.iron)
        if wide:
            ribbon=Part('Upper mounting rail',p,aim+Z*.196,(.094,.161,.211),(41,-21,21),.319,.926,lift=.12)
            ribbon.box(aim+.196*Z,(.044,w+.096,.007),M.alu,.002)
            for sg in [-1,1]:
                q=aim+.196*Z+Y*(w*.5+.024)*sg
                ribbon.ring(q,.021,.008,.013,M.steel,Z,16,.0007)
                ribbon.stud(q+.0075*Z,.0084,M.bright,Z,M.iron,.044)
            for y in np.linspace(-w*.44,w*.44,9):
                ribbon.box(aim+v(0,y,.196),(.031,.026,.008),M.iron,.001)
            ribbon.bake()
        p.bake()

def expansion(c):
    # Circular pressure cap with castellated edge and bail.
    q=v(1.134,.061,.655)
    p=Part('Expansion tank',c.tub,q,shift=(2.137,.253,.981),turn=(-26,13,-23),start=.153,end=.931,lift=.172,col='07 • Water, oil, fuel')
    p.box(q,(.214,.18,.096),M.alloy,.031,n=8)
    p.box(q-.009*Z,(.224,.191,.008),M.alu,.004,n=5)
    for j in [-1,1]:
        p.box(q+.071*X*j,(.013,.179,.101),M.graphite,.005)
        p.box(q+.071*X*j-.061*Z,(.026,.198,.016),M.steel,.003)
        for k in [-1,1]:
            p.stud(q+v(.071*j,.084*k,-.066),.0067,M.alu,-Z,M.steel)
        p.cyl(q+v(.115*j,.031,.009),.021,.052,M.roughcast,X,20,.006)
        p.ring(q+v(.139*j,.031,.009),.02,.012,.014,M.alu,X,20,.001)
    q=q+.056*Z
    p.ring(q,.038,.031,.051,M.magnesium,Z,31,.003)
    p.cyl(q-.014*Z,.031,.002,M.black,Z,28)
    p.torus(q+.025*Z,.035,.002,M.bright,Z,29,6)
    cap=Part('Vermilion pressure cap',p,q,(.144,.063,.213),(28,-38,241),.053,.897,lift=.137)
    cap.cyl(q+.031*Z,.043,.018,M.red,Z,36,.003)
    cap.torus(q+.038*Z,.037,.0021,M.verm,Z,31,6)
    cap.ring(q+.02*Z,.034,.029,.01,M.bright,Z,24,.001)
    cap.cyl(q+.041*Z,.025,.003,M.chrome,Z,26,.001)
    for i,(x,y) in enumerate(cs(22)):
        cap.cyl(q+v(x*.042,y*.042,.031),.0029,.013,M.red,Z,6)
    for sg in [-1,1]:cap.box(q+v(.045*sg,0,.029),(.026,.019,.012),M.red,.004)
    spring(cap,q+.011*Z,Z,.019,.018,.0023,M.alu,5,15)
    p.bake();cap.bake()

def reservoirs(c):
    # The side-mounted dry sump oil tank and lightweight rear fuel cell.
    p=Part('Fuel cell',c.tub,col='07 • Water, oil, fuel')
    point=v(-1.713,.056,.437)
    p.box(point,(.58,.896,.32),M.alu,.123,n=8)
    p.box(point-.079*X,(.44,1.113,.214),M.magnesium,.076,n=7)
    for sg in [-1,1]:
        p.box(point+sg*.347*Y,(.601,.041,.334),M.graphite,.018,n=6)
        a=point+v(.099,.315*sg,.134)
        p.stud(a+.027*Z,.0131,M.brass,Z,M.steel)
        hose(p,[a,a+.04*Z,a+v(-.135,0,.03),point+v(-.292,.265*sg,.103),point+v(-.326,.266*sg,-.014)],.006,M.ebony,n=9)
    neck=B.plan(-1.844,.265)-.074*Z
    p.cyl(neck,.052,.156,M.alu,Z,24,.003)
    p.bake()
    pt=v(.423,.679,.437)
    tank=Part('Oil reservoir',c.tub,pt,shift=(.236,.269,.349),turn=(-13,26,16),start=.153,end=.918,lift=.075,col='07 • Water, oil, fuel')
    tank.box(pt,(.506,.228,.362),M.magnesium,.083,n=7)
    for j,z in enumerate([-.102,-.016,.016,.102]):
        path=rounded_xy(.251,.114,.081,10)
        tank.tube(pt+Z*z+path@I[:,:2].T,.0057,M.alloy,7,closed=True)
    tank.box(pt+Z*.001,(.517,.233,.013),M.alu,.0057,n=8)
    for dx in [-1,1]:
        p0=pt+v(dx*.181,0,-.047)
        strap=rounded_xy(.108,.161,.073,9)
        b=frame(X,Y)
        tank.tube(p0+.046*Z+strap@b[:,:2].T,.008,M.steel,9,closed=True)
        tank.box(p0-.09*Y,(.031,.03,.106),M.alu,.004,n=3)
        for z in [-.031,.031]:tank.stud(p0+v(0,-.107,z),.0084,M.steel,-Y,M.alu)
    neck=pt+v(.103,0,.176)
    tank.ring(neck,.033,.025,.053,M.alloy,Z,26,.002)
    tank.ring(neck+.032*Z,.036,.026,.018,M.bright,Z,24,.002)
    lid=Part('Oil filler cap',tank,neck,(.117,.092,.101),(-64,16,88),.144,.924,lift=.093)
    lid.cyl(neck+.042*Z,.037,.013,M.alu,Z,26,.002)
    lid.cyl(neck+.05*Z,.027,.005,M.iron,Z,18,.001)
    lid.stud(neck+.054*Z,.013,M.brass,Z,M.alu,.053)
    tank.bake();lid.bake()
    filter=Part('Oil filters',c.tub,v(.43,.374,.48),(.378,-.294,.539),(36,-13,11),.115,.892,lift=.137,col='07 • Water, oil, fuel')
    for k in [-1,1]:
        ctr=v(.447+.114*k,.325,.501)
        filter.lathe(ctr,[(-.123,.034),(-.121,.041),(-.117,.044),(.056,.044),(.063,.046),(.068,.045),(.071,.034)],M.moss,Z,28)
        filter.ring(ctr+.061*Z,.046,.041,.027,M.alu,Z,26,.0025)
        filter.cyl(ctr+.081*Z,.047,.028,M.alloy,Z,26,.003)
        filter.stud(ctr+.098*Z,.011,M.bright,Z,M.alu)
        for u in [X,-Y]:
            filter.cyl(ctr+.077*Z+.048*u,.011,.027,M.steel,u,12)
            filter.stud(ctr+.077*Z+.061*u,.0136,M.brass,u)
        for h in [-.092,.037]:filter.ring(ctr+Z*h,.0458,.043,.009,M.steel,Z,22)
    filter.bake()

def feeds(c):
    # Distinct hardware on each run, with cold-formed bends and reducing
    # ferrules. All paths describe the assembled car before decoupling.
    routes=[
        ('Upper coolant hose',.022,M.rubber,(2.373,.161,1.021),(-31,29,41),[(1.487,.103,.597),(1.424,.104,.609),(1.366,.088,.67),(1.291,.088,.671),(1.278,.09,.666)]),
        ('Lower coolant hose',.019,M.rubber,(1.947,-.377,.549),(-14,26,13),[(1.488,-.333,.275),(1.364,-.339,.261),(1.201,-.323,.279),(1.124,-.26,.282),(1.058,-.188,.342)]),
        ('Cooling return',.019,M.ebony,(1.713,.287,.846),(12,-8,-23),[(.994,.092,.664),(.96,.093,.663),(.926,.112,.619),(.852,.097,.557),(.793,.039,.528)]),
        ('Oil cooler feed',.0096,M.rubber,(1.269,.493,.897),(-26,-11,26),[(1.487,.39,.556),(1.413,.395,.549),(1.186,.362,.619),(.843,.456,.68),(.656,.545,.654),(.653,.636,.554)]),
        ('Oil cooler return',.0091,M.iron,(1.419,.086,.589),(44,14,31),[(1.487,.364,.302),(1.417,.363,.301),(1.276,.339,.265),(1.03,.359,.242),(.853,.416,.271),(.67,.627,.342)]),
        ('Breather',.009,M.gunmetal,(.732,-.316,.759),(-14,-29,25),[(.59,.618,.572),(.563,.496,.672),(.511,.38,.699),(.302,.191,.685),(.173,.209,.538)]),
        ('Injection feed',.0063,M.heat,(.732,-.464,.721),(33,-12,-27),[(.315,.324,.574),(.349,.249,.585),(.512,.213,.634),(.6,.178,.642),(.611,.093,.624)]),
        ('Return rail',.0068,M.bronze,(.821,-.063,.425),(-16,-18,21),[(.547,.329,.577),(.577,.44,.593),(.524,.497,.641),(.393,.544,.601),(.312,.564,.534)]),
        ('Sump drain',.0084,M.lead,(.671,-.441,.271),(-22,-15,-12),[(.269,.353,.266),(.28,.182,.253),(.466,.104,.235),(.681,.069,.254),(.791,.037,.282)]),
        ('Near brake line',.0047,M.copper,(.697,-.301,.382),(26,-16,-21),[(.286,.34,.67),(.318,.289,.686),(.545,.268,.674),(.989,.29,.595),(1.046,.11,.57),(1.013,-.122,.49),(1.117,-.123,.414)]),
        ('Off brake line',.0047,M.copper,(.941,.163,.549),(-24,24,18),[(.243,.364,.651),(.353,.445,.677),(.598,.463,.649),(.926,.342,.621),(1.106,.181,.529),(1.08,.118,.479),(1.116,.113,.431)]),
        ('Thermometer',.0039,M.ebony,(.628,-.492,.865),(-18,11,27),[(.236,.317,.746),(.347,.324,.781),(.479,.356,.781),(.704,.264,.739),(1.013,.135,.7),(1.068,.114,.686)]),
        ('Battery ground',.0076,M.ebony,(.337,-.084,.284),(33,12,-11),[(.231,.409,.545),(.382,.396,.522),(.391,.481,.435),(.375,.487,.352),(.231,.424,.318)]),
        ('Starter',.0092,M.oxblood,(.54,-.31,.496),(13,-17,8),[(.253,.411,.512),(.318,.406,.481),(.348,.346,.354),(.313,.182,.325),(.273,.081,.337)])]
    for j,(name,r,metal,shift,turn,points) in enumerate(routes):
        p=Part(name,c.tub,np.mean(points,axis=0),shift,turn,.094+j*.008,.959-.011*(j%6),lift=.172+.071*sin(j*112),wind=.146*sin(j*21),col='07 • Water, oil, fuel')
        path=hose(p,points,r,metal,n=15,s=8,braided=(j in [3,4,5,6,9,10,11]),terminal=M.brass if j%3==1 else M.alu)
        if j%2==0:
            for k in [len(path)//3,len(path)*2//3]:
                clamp_band(p,path[k],unit(path[k+1]-path[k-1]),r,M.solder)
        p.bake()
    # High-tension harness and braided lamp cables.
    for sg in [-1,1]:
        for k in range(3):
            q=v(1.582+.151*k,(.629-k*.121)*sg,.535-.071*k)
            seed=sg*5+k
            p=Part('Armoured lighting lead',c.tub,q,(2.184+.327*k,.091*sg,.544+.149*k),(17*sg-4*k,-25+16*k,21*sg-8*k),.117+.042*k,.966,lift=.167,wind=.09*sg,col='07 • Water, oil, fuel')
            pts=[q,q-.087*X-.023*Z,v(1.39,(.471-.051*k)*sg,.501),v(1.26,.387*sg,.591),v(1.069,.385*sg,.611-.021*k),v(.99,.319*sg,.568)]
            line=hose(p,pts,.0045+.0013*k,M.ebony,n=7,s=6,braided=k==1)
            for d in [12,21]:
                u=unit(line[d+1]-line[d])
                p.cyl(line[d],.009,.0117,M.alu,u,9)
                p.box(line[d]+.009*Z,(.008,.009,.014),M.steel)
            p.bake()
def loom(c):
    # Two detachable beaded lamp leads pull clear under the nose, describing
    # a lower, flatter trajectory than the headers and scuttle clips.
    for j,sg in enumerate([-1,1]):
        start=v(1.816,.308*sg,.338)
        path=[start,start-.063*X-.009*Z,v(1.648,.447*sg,.322),v(1.536,.461*sg,.264),
              v(1.379,.39*sg,.241),v(1.162,.351*sg,.254),v(1.076,.328*sg,.307),v(.996,.306*sg,.363)]
        mid=v(1.397,.387*sg,.301)
        p=Part('Lower lamp cable',c.tub,mid,(2.526+.346*j,.327*sg,.164+.131*j),(-33+49*j,12-35*j,16*sg),.176,.953,lift=.282,wind=.171*sg,col='07 • Water, oil, fuel')
        line=hose(p,path,.0056,M.ebony,n=8,s=9,terminal=M.brass)
        for k in list(range(5,16))+list(range(41,51)):
            a=unit(line[k+1]-line[k-1])
            r=.00841-.00071*(k%2)
            p.cyl(line[k],r,.0096,M.iron if k%3 else M.alu,a,9,.00065)
            if k%4==0:p.torus(line[k],r,.00112,M.solder,a,10,5)
        for k in [22,37]:
            n=unit(line[k+1]-line[k-1])
            clamp_band(p,line[k],n,.0082,M.bright)
            p.box(line[k]+.014*Z,(.012,.008,.026),M.alu,.0019,n=2)
            p.stud(line[k]+.027*Z,.0058,M.steel,Z,M.alu)
        p.bake()
        # Retaining straps around the rubber coolant lines.
        for i in range(5):
            q=v(1.489-.047*i,.257*sg,.289+.048*i)
            R=.0195+.0031*(i%4)
            target=v(3.17+.41*i+.213*sg,.224*sg+.51*sin(i*3.22+sg),.653+1.097*(.5+.5*sin(4*i*sg+1.1)))
            p=Part('Worm drive hose clamp',c.tub,q,target-q,(94*i+71*sg,41*i+51,14-79*i),.163+.021*i,.946,lift=.219,wind=.057*sg,col='08 • Free hardware')
            p.ring(q,R,R-.00185,.0091,M.alu,X,25,.00064)
            p.box(q+R*Z,(.014,.017,.006),M.steel,.0017,n=3)
            p.cyl(q+(R+.003)*Z,.0041,.023,M.steel,Y,13,.00045)
            p.screw(q+(R+.003)*Z+.012*Y,.0047,M.alu,M.iron,Y,.43)
            for a in np.arange(6)*.229:
                v1=sin(a)*Z+cos(a)*Y
                p.box(q+R*v1,(.005,.002,.0003),M.iron,basis=frame(v1))
            p.bake()
def make(c):
    radiator(c);expansion(c);reservoirs(c);feeds(c);loom(c)
