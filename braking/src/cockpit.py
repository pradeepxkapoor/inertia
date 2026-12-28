"""Hand controls, radio-delete dash, the single aeroscreen and plaid upholstery."""
from workshop import *
from rolling import GLYPH, star
from coachwork import projected,pointnet,shaped,loop,hump
import buck as B, finish as M

def emblem(p,txt,c,basis,h,ma,r=.053):
    for i,letter in enumerate(txt):
        for line in GLYPH[letter]:
            chain=[A(c)+h*(basis[:,0]*((x-.5)*.62+(i-(len(txt)-1)*.5)*.83)+basis[:,1]*(y-.5)) for x,y in line]
            p.tube(chain,r*h,ma,n=5,cap=True)
def dial(p,pos,r,angle,main=True):
    b=frame(-X+.218*Z,-Y)
    n=b[:,2]
    p.cyl(pos,r,.031,M.iron,n,44,.002)
    cover=pos+.017*n
    p.torus(cover,r*.975,.041*r,M.chrome,n,44,6)
    p.ring(cover,r*.926,r*.89,.002,M.alu,n,40)
    p.cyl(cover,r*.883,.001,M.ebony,n,42)
    p.cyl(cover+.0052*n,.073*r,.002,M.alu,n,15)
    for ix in range(41 if main else 19):
        a=radians(216-254*ix/(40 if main else 18))
        u=cos(a)*b[:,0]+sin(a)*b[:,1]
        d=cover+n*.00082
        major=ix%(5 if main else 3)==0
        p.bar(d+u*r*.827,d+u*r*(.683 if major else .746),r*(.011 if major else .005),M.ivory if ix<36 else M.verm,5,False)
        if major and main:
            emblem(p,str(ix//5),d+u*r*.534,b,r*.132,M.ivory,.065)
    p.bar(cover+.003*n-r*.13*(b[:,0]*cos(angle)+b[:,1]*sin(angle)),cover+.003*n+r*.75*(b[:,0]*cos(angle)+b[:,1]*sin(angle)),r*.021,M.verm,7)
    p.cyl(cover+n*.0058,r*.893,.0004,M.glass,n,36)
    if main:
        logo=cover+.001*n-.341*r*b[:,1]
        star(p,logo,.124*r,b,M.bright)
def controls(c):
    p=Part('Instrument binnacle',c.tub,col='03 • Controls')
    b=frame(-X+.218*Z,-Y)
    ctr=v(.037,.322,.746)
    p.box(ctr,(.53,.192,.042),M.alu,.017,b)
    p.box(ctr+.016*b[:,2],(.507,.171,.018),M.bright,.008,b)
    dial(p,ctr+.025*b[:,2]+.006*b[:,1],.067,radians(46))
    for sg in [-1,1]:
        dial(p,ctr+.143*sg*b[:,0]+.024*b[:,2]-.004*b[:,1],.044,radians(66+44*sg),False)
        for y0 in [-.061,.062]:
            p.screw(ctr+.026*b[:,2]+.221*sg*b[:,0]+y0*b[:,1],.0048,M.alu,M.graphite,b[:,2],.28)
        s=ctr+.210*sg*b[:,0]+.023*b[:,2]-.024*b[:,1]
        p.cyl(s,.012,.019,M.alu,b[:,2],24,.0007)
        p.bar(s,s+.024*b[:,2]+.011*b[:,1],.0042,M.chrome)
        p.ball(s+.024*b[:,2]+.011*b[:,1],.0075,M.red if sg==1 else M.ebony,n=12,k=7)
    for k in range(13):
        u=ctr+.027*b[:,2]+b[:,0]*(k-6)*.021+.072*b[:,1]
        p.cyl(u,.00428,.002,M.black,b[:,2],12)
    # Wheel and demountable hub, slotted shift gate, ivory knob
    hub=Part('Walnut rim',c.tub,col='03 • Controls')
    wc=v(-.245,.318,.758)
    axis=unit(-X+.381*Z)
    basis=frame(axis,-Y)
    hub.bar(wc,wc-.57*axis,.0176,M.gunmetal,18)
    hub.cyl(wc-.057*axis,.029,.087,M.chrome,axis,28,.004)
    hub.torus(wc,.191,.0146,M.wood,axis,100,12)
    hub.torus(wc+.0129*axis,.191,.00165,M.heat,axis,100,6)
    for a in np.arange(4)*pi/2+pi/4:
        bs=basis@rot((0,0,a))
        hub.prism(wc,[(-.018,.018),(.018,.018),(.008,.164),(.016,.185),(-.016,.185),(-.008,.164)],.0063,M.alu,bs,.0014)
        hub.stud(wc+bs[:,1]*.175+.004*axis,.0044,M.chrome,axis,M.alu)
    hub.cyl(wc,.0375,.027,M.alu,axis,38,.004)
    hub.cyl(wc+.018*axis,.017,.022,M.bright,axis,28,.0023)
    hub.cyl(wc+.028*axis,.011,.004,M.brass,axis,20,.001)
    for i in range(6):
        q=wc+basis@v(.028*cos(tau*i/6),.028*sin(tau*i/6),.0139)
        hub.screw(q,.0034,M.alu,M.gunmetal,axis,.32*i)
    sg=Part('Selector gate',c.tub,col='03 • Controls')
    loc=v(-.333,.007,.524)
    sg.box(loc,(.187,.091,.119),M.oxblood,.022)
    sg.box(loc+.061*Z,(.165,.077,.006),M.bright,.002)
    for i in [-1,0,1]:
        sg.box(loc+.065*Z+i*.021*Y,(.137,.008,.001),M.ebony,.0005)
    sg.box(loc+.065*Z,(.007,.048,.0012),M.ebony)
    sg.bar(loc+.058*Z,loc+.151*Z+.034*X,.0065,M.chrome,12)
    sg.ball(loc+.165*Z+.035*X,.022,M.ivory)
    for a in [-1,1]:
        for b in [-1,1]:
            sg.screw(loc+.065*Z+.069*a*X+.032*b*Y,.0041,M.steel,M.iron)
def tartan():
    m=M.mat('Garnet plaid',(.137,.008,.006),.71)
    tc=M.xyz(m)
    sp=M.node(m,'SeparateXYZ');M.inp(m,tc,sp,0)
    def yarn(pos,hz,span):
        t=M.mathnode(m,'MULTIPLY',pos,hz)
        w=M.mathnode(m,'FRACT',t)
        d=M.mathnode(m,'ABSOLUTE',M.mathnode(m,'SUBTRACT',w,.5))
        return M.mathnode(m,'LESS_THAN',d,span)
    u=M.mathnode(m,'ADD',(sp,0),(sp,2))
    vv=(sp,1)
    fat=M.mathnode(m,'ADD',yarn(u,14,.17),yarn(vv,14,.17))
    thin=M.mathnode(m,'MAXIMUM',yarn(u,28,.019),yarn(vv,28,.019))
    mix=M.mathnode(m,'ADD',M.mathnode(m,'MULTIPLY',thin,.65),M.mathnode(m,'MULTIPLY',fat,.19))
    grad=M.colors(m,mix,[(0,(.213,.012,.014)),(.192,(.097,.008,.009)),(.372,(.035,.005,.006)),(.648,(.439,.235,.176)),(.994,(.776,.468,.287))])
    M.wire(m,grad,M.surface(m),'Base Color')
    M.bump(m,M.noise(m,1080),.00055)
    return m
def seat(c):
    p=Part('Bucket • garnet herringbone',c.tub,col='03 • Controls')
    # The pressed fibre shell behind the cockpit opening
    uv=c.cuts['cockpit']
    pp,nn=pointnet(uv)
    low=pp.copy()
    low[:,2]=.247
    p.grid(np.stack([pp,pp-.027*nn,low],axis=1),M.oxblood,True)
    p.add(low,[list(range(len(low)))],M.ebony,False)
    p.tube(pp-.015*Z,.009,M.oxblood,closed=True)
    for vtx in pp[::17]:
        p.screw(vtx+.0025*Z,.00398,M.bright,M.iron,Z,vtx[0]*7)
    plaid=tartan()
    # Slightly hourglass shaped seat, stitched bolsters and piping.
    base=A([[-.139,.409,.199],[-.211,.42,.216],[-.328,.38,.215],[-.465,.353,.203],[-.554,.355,.204],[-.606,.379,.212],[-.634,.432,.223],[-.663,.49,.224],[-.693,.571,.205],[-.751,.681,.212],[-.806,.789,.228],[-.823,.824,.233],[-.835,.826,.219]])
    base=cat(base,7)
    def surface(u):
        x,z,w=base.T
        y=.319+w*u
        dx=np.gradient(x);dz=np.gradient(z)
        rr=(np.abs(u)**3)*.031-.008*np.sin(z*26+x*33)*(1-u*u)**2
        norm=np.hypot(dx,dz)+.000001
        return np.column_stack([x+rr*dz/norm,y,z-rr*dx/norm])
    p.grid(np.stack([surface(u) for u in np.linspace(-1,1,37)]),plaid)
    for sg in [-1,1]:
        p.tube(surface(sg),.021,M.oxblood,n=12)
        p.tube(surface(sg*.909),.003,M.oxblood,n=6)
        p.tube(surface(sg*1.061)-.022*Z,.022,M.oxblood,n=9)
        p.tube(surface(sg*1.079)-.041*Z,.007,M.alu,n=7)
    p.tube([surface(u)[-1] for u in np.linspace(-1,1,20)],.012,M.oxblood)
def windscreen(c):
    p=Part('Screen • Brooklands pattern',c.tub,col='03 • Controls')
    side=cat([[-.116,.619],[-.051,.597],[.004,.555],[.045,.484],[.056,.319],[.049,.153],[.012,.078],[-.053,.001]],11)
    base=B.plan(*side.T)+.005*Z
    crest=base.copy()
    t=np.linspace(0,1,len(base))
    crest[:,0]-=.062*np.sin(t*pi)**.38
    crest[:,2]+=.158*(1-np.abs(2*t-1)**5)**.59+.049*np.exp(-((t-.491)/.111)**2)
    crest[:,1]=.326+(crest[:,1]-.326)*.926
    sheet=np.stack([base,.85*base+.15*crest,.45*base+.55*crest,crest],axis=1)
    p.grid(sheet,M.plexi)
    p.tube(crest,.0025,M.plexi,n=6)
    p.tube(base,.0098,M.chrome,n=8)
    p.tube(base+.0105*Z,.0037,M.ebony,n=8)
    for q in base[::4]:
        p.screw(q+.0096*Z,.004,M.chrome,M.iron,Z,q[0]*26)
    for i in [12,-11]:
        p.bar(base[i],crest[i],.0063,M.bright)
        p.bar(base[i]-.054*X-.004*Z,crest[i]-.026*Z,.0048,M.alu)
    # Eyebrow over the instruments, open ram mouth
    xx=np.linspace(.042,.233,34)
    yy=np.linspace(.142,.487,34)
    u,w=np.meshgrid(xx,yy)
    pp=B.plan(u,w)
    pp[:,:,2]+=np.maximum(0,1-((w-.3145)/.1725)**2)**.72*(.069-.029*(u-.042)/.191)
    p.grid(pp,M.silver,rev=True)
    p.tube(pp[:,-1],.00255,M.chrome,n=7)
    p.add(pp[:,-1]-.005*X,[list(range(len(yy)))],M.ebony,False)
    for line in [pp[0],pp[-1]]:
        p.tube(line,.004,M.chrome,n=6)
        for q in line[::5]:p.screw(q+.0043*Z,.00338,M.alu,M.iron)
    # Teardrop mirror pod on the passenger tonneau
    q=B.plan(.109,-.366)
    u=q-.054*X+.129*Z
    p.ball(q,[.043,.026,.013],M.silver)
    p.bar(q,u-.021*Z,.009,M.chrome)
    p.lathe(u,[(-.015,.041),(-.012,.051),(-.007,.052),(.008,.051),(.028,.044),(.046,.029),(.054,.014),(.056,.002)],M.chrome,X,42)
    p.ring(u-.012*X,.053,.048,.007,M.bright,X,40,.001)
    p.cyl(u-.017*X,.046,.002,M.chrome,X,40)
    # A lightweight cover clips above the otherwise empty second seat.
    panel=c.tonneau
    Xpos=np.linspace(-.771,-.082,56)
    for y in [-.45,-.19]:
        points=B.plan(Xpos,Xpos*0+y)-.007*Z
        panel.tube(points,.0086,M.paint,9)
        for q in points[::11]:panel.screw(q-.009*Z,.0044,M.bright,M.iron,-Z,q[0]*12)
    for x in [-.751,-.104]:
        edge=B.plan(x,np.linspace(-.453,-.167,23))-.006*Z
        panel.tube(edge,.0065,M.alu,7)
    for x in [-.623,-.289]:
        a=B.plan(x,-.339)-.081*Z
        p.box(a,(.041,.386,.031),M.ebony,.009,n=3)
        p.box(a+.053*Z,(.021,.161,.031),M.oxblood,.005,n=3)
        for side in [-1,1]:
            q=a+side*.163*Y+.016*Z
            p.stud(q,.0067,M.alu,Z,M.iron)
    for sg in [-1,1]:
        # Two stitched leather hold-downs with metal buckles, hooks and pins.
        y=sg*.427
        root=B.plan(.222,y)+Z*.007
        basis=frame(B.normals(.22,B.topq(.22,y)))
        z=basis[:,2]
        for owner,x0,x1 in [(p,.167,.246),(c.hood,.244,.378)]:
            xx=np.linspace(x0,x1,12)
            pts=B.plan(xx,xx*0+y)
            w=B.normals(xx,B.topq(xx,xx*0+y))
            arc=np.sin((xx-.167)*pi/.211)**2
            pts=pts+(.004+.008*arc[:,None])*w
            width=.0135*(1-.21*np.clip(np.abs(xx-.272)/.093,0,1)**5)
            loop=rounded_xy(.0124,.0034,.0025,4)
            path=pts[None,:,:]+Y*width[None,:,None]*(loop[:,0,None,None]/.0124)+loop[:,1,None,None]*w[None,:,:]
            owner.grid(path,M.oxblood,True)
            for k in [-1,1]:
                line=pts+Y*width[:,None]*k*.767+.00333*w
                for m in range(9):owner.bar(line[m],blend(line[m],line[m+1],.61),.00039,M.bronze,4)
            k=1 if x0<.21 else 10
            owner.cyl(pts[k]+.002*w[k],.0064,.005,M.steel,w[k],20,.001)
            owner.screw(pts[k]+.005*w[k],.00455,M.bright,M.iron,w[k],sg*.67)
        buckle=B.plan(.224,y)+.013*z
        clasp=Part('Strap • buckle',c.tub,buckle,shift=(.53,.187*sg,.637),turn=(113*sg,-31,-112),start=.002,end=.923,lift=.205)
        ring=rounded_xy(.023,.016,.004,5)
        clasp.tube(buckle+ring@basis[:,:2].T,.00234,M.bright,9,closed=True)
        clasp.bar(buckle+.017*basis[:,1],buckle-.017*basis[:,1],.0031,M.bright,11)
        clasp.bar(buckle+.001*Z,buckle+.026*basis[:,0]+.007*z,.00214,M.brass,9)
        clasp.ring(buckle,.00435,.0031,.0041,M.brass,basis[:,1],12,.00039)
        clasp.box(buckle-.009*X,(.013,.029,.004),M.alu,.0014,basis,n=3)
        for k in [-1,1]:
            clasp.screw(buckle-.011*X+k*.011*Y+.002*z,.0027,M.alu,M.graphite,z,k*.812)
    hatch=projected(shaped([(.029,-.087),(.188,-.087),(.188,-.245),(.029,-.245)],.027))
    p.tube(pointnet(hatch)[0],.00138,M.graphite,closed=True,n=6)
def make(c):
    controls(c);seat(c);windscreen(c)
