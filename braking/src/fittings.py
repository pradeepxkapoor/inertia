"""Coach trim, lamps, oil cooler mouths, exhaust and markings."""
from workshop import *
import buck as B, finish as M
from coachwork import projected, pointnet, loop, punched, shaped
from rolling import star
from mathutils.geometry import delaunay_2d_cdt

def rimfill(c):
    # Rolled intake screen. Each polished rib really sits below the cut edge.
    uv=c.cuts['scoop'];edge,normal=pointnet(uv)
    p=Part('Rolled intake',c.hood)
    p.tube(edge-.0005*normal,.0031,M.gunmetal,closed=True)
    p.tube(edge+.001*normal,.0017,M.chrome,closed=True)
    center=np.mean(edge,axis=0)
    e2=center+(edge-center)*.985-.01*normal
    p.grid(np.stack([edge,e2],axis=1),M.paint,True)
    p.add(e2-.005*normal,[list(range(len(edge)))],M.black,False)
    uvline=[];runs=[]
    for k,ct in [(1,30),(0,39)]:
        for a in np.linspace(min(edge[:,k])+.004,max(edge[:,k])-.004,ct):
            hits=crossings(edge,a,k)
            if len(hits)==2:
                runs.append(k)
                uvline.append(np.linspace(*hits,15)[:,:2])
    sample=np.array(uvline)
    line=B.plan(sample[:,:,0],sample[:,:,1],-.008)
    for pts,k in zip(line,runs):p.tube(pts,.00101,M.lead if k else M.alu,6)
    # Underbonnet formed brackets and rivet strips.
    for sg in [-1,1]:
        xx=np.linspace(.338,1.62,79)
        yy=sg*(.437-.089*(xx-.338)/1.282)
        vv=B.plan(xx,yy)-Z*.014
        p.tube(vv,.011,M.alu)
        for j in range(0,len(vv),5):
            p.stud(vv[j]-.012*Z,.0055,M.steel,-Z,M.chrome)
    for x in [.336,1.49]:
        yy=np.linspace(-.36,.36,40)
        vv=B.plan(yy*0+x,yy)-Z*.013
        p.tube(vv,.009,M.paint)
def crossings(xyz,t,axis):
    a=xyz;b=np.roll(a,-1,axis=0)
    mask=(a[:,axis]<t)!=(b[:,axis]<t)
    t=(t-a[mask,axis])/(b[mask,axis]-a[mask,axis])
    return a[mask]+t[:,None]*(b[mask]-a[mask])
def lens(p,ctr,r,sort,shade):
    # Stamped optical bowl, concentric reflector steps and prismatic front glass.
    rr=r
    def lat(path,ma):
        p.lathe(ctr,A(path)*r,ma,X,52,cap=False)
    lat([(0,1.054),(-.099,1.042),(-.233,1.001),(-.535,.783),(-.773,.464),(-.78,.085)],M.ebony)
    lat([(0,.966),(-.181,.916),(-.288,.82),(-.427,.627),(-.589,.32),(-.609,.145)],M.chrome)
    p.ring(ctr-.032*r*X,1.09*r,.967*r,.133*r,M.chrome,X,52,.0016)
    p.torus(ctr+.026*r*X,.968*r,.025*r,M.iron,X,52,6)
    p.ball(ctr-.338*r*X,r*A((.181,.119,.119)),shade,n=18,k=10)
    p.cyl(ctr-.566*r*X,.123*r,.33*r,M.brass,X,18,.001)
    p.torus(ctr-.412*r*X,.61*r,.027*r,M.bright,X,50,6)
    p.torus(ctr-.262*r*X,.821*r,.012*r,M.bright,X,44,6)
    # Glass pleats. A narrow band of reflected highlights across every rib.
    xx=np.linspace(-.959,.959,100)
    zz=np.linspace(-.97,.97,22)
    y=xx[:,None]+0*zz[None,:]
    z=zz[None,:]*np.sqrt(np.maximum(.02,.942-y*y))
    x=.147-.109*(y*y+z*z)+.009*np.cos(y*pi*32)
    p.grid(np.stack([x,y,z],axis=2)*r+ctr,M.glass)
    for a in np.linspace(-.84,.84,23):
        top=np.sqrt(.935-a*a)
        zs=np.linspace(-top,top,10)
        pts=np.column_stack([.148-.108*(a*a+zs*zs),zs*0+a,zs])
        p.tube(pts*r+ctr,.00072,M.bright,4)
    for a in [-.258,.0,.257]:
        side=np.sqrt(.94-a*a)
        ys=np.linspace(-side,side,15)
        pts=np.column_stack([.149-.107*(a*a+ys*ys),ys,ys*0+a])
        p.tube(pts*r+ctr,.00091,M.chrome,5)
    for a in [0,2.094,4.189]:
        p.screw(ctr+r*(.051*X+1.036*(Y*cos(a)+Z*sin(a))),.0028,M.bright,M.iron,X,a+.23)
    # Rear shell, rivets and bulb socket
    p.cyl(ctr-r*.786*X,.29*r,.16*r,M.iron,X,20,.002)
    p.cyl(ctr-r*.913*X,.201*r,.19*r,M.brass,X,9,.001,False)
    p.cyl(ctr-r*1.1*X,.142*r,.229*r,M.ebony,X,10)
def headlights(c):
    shade=M.mat('Filament bulb',(.98,.744,.48),.186,.16,.32,emission=1.04)
    for sg,ss in [(-1,'near'),(1,'far')]:
        ctr=v(1.761,sg*.645,.624)
        wing=c.wings[sg]
        rim,nn=pointnet(c.cuts[ss+'lamp'])
        tgt=rim-.133*X
        tgt[:,2]-=.056
        wing.grid(np.stack([rim,rim-.007*nn-.012*X,tgt],axis=1),M.graphite,True)
        wing.add(tgt,[list(range(len(tgt)))],M.black,False)
        p=Part('Main reflector',c.tub,pivot=ctr,shift=(2.702+.061*sg,sg*.88,.904-.173*sg),turn=(sg*19,-16,sg*25),start=.056,end=.936,lift=.327)
        lens(p,ctr,.088,'near',shade)
        p.tube([ctr-.086*X,ctr-.156*X-.031*Z,ctr-.165*X-.031*Z-.042*Y,ctr-.211*X-.126*Z],.00292,M.ebony,7,5,cap=True)
        ctr=v(1.909,.305*sg,.388)
        fog=Part('Long range lamp',c.tub,pivot=ctr,shift=(3.251+.227*sg,.44*sg,.394-.217*sg),turn=(sg*18,11,sg*37),start=.018,end=.968,lift=.47)
        lens(fog,ctr,.086,'fog',M.amber)
        # Gimbal support
        fog.box(ctr-.102*Z-.021*X,(.028,.032,.024),M.steel,.003)
        fog.stud(ctr-.102*Z-.021*X+.016*Y,.009,M.alu,Y,M.steel)
def grille(c):
    p=Part('Radiator screen',c.tub,shift=(2.35,.16,.497),turn=(12,-47,32),lift=.45,start=.045,end=.92)
    curve=c.port.copy()
    curve[:,0]-=.067
    p.tube(curve,.007,M.iron,closed=True)
    p.tube(curve+.004*X,.003,M.chrome,closed=True)
    for i,y in enumerate(np.arange(-.469,.469,.0065)):
        hit=crossings(curve,y,1)
        if len(hit)==2:p.bar(*hit,.00088,M.graphite,5,False)
    for z in np.arange(.267,.53,.0065):
        hit=crossings(curve,z,2)
        if len(hit)==2:
            ys=np.linspace(hit[0,1],hit[1,1],20)
            xx=1.899-.054*(ys/.474)**2
            p.tube(np.column_stack([xx,ys,ys*0+z]),.00091,M.gunmetal,5)
    for sg in [-1,1]:
        p.bar((1.891,sg*.198,.267),(1.891,sg*.198,.526),.0069,M.graphite)
        p.bar((1.891,sg*.304,.267),(1.891,sg*.304,.392),.0079,M.steel)
        p.stud((1.908,sg*.198,.278),.006,M.alu,X)
    # Varnished nose emblem, bent to the local curvature of the grille surround.
    u=1.846
    q=np.linspace(0,tau,105,endpoint=False)
    rr=.053
    def badge(x,y):return B.plan(u+x,-y,.0018)
    oval=badge(rr*np.cos(q),rr*np.sin(q))
    p=Part('Radiator emblem',c.nose)
    p.tube(oval,.00168,M.graphite,closed=True,n=8)
    p.tube(oval+.00053*Z,.0013,M.bright,closed=True,n=7)
    for j in range(3):
        a=j*tau/3+pi
        xy=A([[rr,0],[.002,.008],[-.01,0],[.002,-.008]])@A([[cos(a),sin(a)],[-sin(a),cos(a)]])
        tri=badge(*xy.T)
        tri[2]+=Z*.00237
        p.add(tri,[(0,1,2),(2,3,0)],M.ebony,False)
        p.bar(tri[2],tri[0],.00149,M.chrome,6)
def outlet(p,z,i):
    # Oblique cut creates an oval aperture even from the front three-quarter.
    line=cat([[-.164,-.942,z],[-.091,-.923,z],[.033,-.88,z],[.107,-.857,z],[.171,-.821,z],[.264,-.764,z],[.398,-.672,z+.027]],8)
    tan=unit(np.gradient(line,axis=0))
    x=unit(np.cross(Z,tan))
    y=np.cross(tan,x)
    uv=cs(48)
    radial=uv[:,0,None,None]*x[None,:,:]+uv[:,1,None,None]*y[None,:,:]
    n=unit(-X*.486-Y*.921)
    cut=-(radial[:,0,:]@n)/(tan[0]@n)
    w=np.clip(1-np.arange(len(line))/10,0,1)
    shape=radial+cut[:,None,None]*w[None,:,None]*tan[0]
    outer=line+.03452*shape
    inner=line+.03173*shape
    p.grid(outer,M.tailmetal,True)
    p.grid(inner,M.cinders,True,rev=True)
    for k in [0,-1]:
        p.grid(np.stack([outer[:,k],inner[:,k]],axis=1),M.iron,True,rev=k==0)
        p.tube(outer[:,k],.00082,M.bright,7,closed=True)
    p.cyl(line[13],.03182,.002,M.black,tan[13],32)
    p.torus(line[21],.03458,.00138,M.heat,tan[21],42,7)
    p.torus(line[22],.03458,.00114,M.solder,tan[22],42,7)
    p.ring(line[32],.0368,.031,.023,M.steel,tan[32],28,.0011)
    p.ring(line[27],.0354,.033,.009,M.steel,tan[27],24,.00055)
    p.box(line[27]-.035*Y,(.021,.008,.013),M.alu,.002)
    p.screw(line[27]-.039*Y,.0042,M.alu,M.graphite,-Y,1.57*i+.31)
    p.ring(line[47],.0375,.031,.016,M.heat,tan[47],24,.00055)
def vents(c):
    M.tailmetal=M.mat('Exhaust • temper colours',(.299,.21,.17),.334,.942)
    m=M.tailmetal
    axis=M.node(m,'SeparateXYZ')
    M.wire(m,M.node(m,'TexCoord'),axis,0,'Object')
    burn=M.noise(m,117,detail=2)
    t=M.mathnode(m,'ADD',(axis,'X'),M.mathnode(m,'MULTIPLY',burn,.043))
    t=M.scalar(m,t,0,1,(-.18,.44))
    col=M.colors(m,t,[(0,(.061,.049,.044)),(.082,(.137,.105,.079)),(.143,(.235,.229,.253)),(.205,(.364,.343,.319)),(.392,(.548,.531,.509)),(.427,(.176,.134,.087)),(.491,(.291,.28,.315)),(.642,(.465,.435,.395)),(.82,(.189,.146,.111)),(1,(.327,.202,.114))])
    M.wire(m,col,M.surface(m),'Base Color')
    M.wire(m,M.scalar(m,burn,.141,.435,(.226,.681)),M.surface(m),'Roughness')
    M.bump(m,burn,.000047,.31)
    M.cinders=M.mat('Carbon in end-pipes',(.007,.0055,.005),.64,.17)
    M.bump(M.cinders,M.noise(M.cinders,511,detail=3),.00029,.53)
    trim=Part('Chrome rocker trim',c.tub)
    for sg in [-1,1]:
        u=np.linspace(-.762,.784,112)
        z=.409+.004*(u+.44)
        root=B.side(u,z,sg)
        def spline(q,n=63):return np.sin(np.linspace(0,pi,n))**q
        k=spline(.218,len(u))
        profile=np.array([(-.003,-.013),(.009,-.013),(.014,-.009),(.014,.009),(.009,.013),(-.003,.013)])
        xyz=root[:,None,:]+np.column_stack([profile[:,0]*0,profile[:,0]*sg,profile[:,1]])[None,:,:]*k[:,None,None]
        trim.grid(xyz,M.chrome,False,True,rev=sg<0)
        for j in range(3,len(u)-2,18):
            trim.screw(root[j]+sg*.0145*Y,.0025,M.chrome,M.iron,Y*sg,j*.7)
        # wing eyebrows, knife edged forward stems with a thick rolled trailing lip
        x=np.linspace(.469,1.688,112)
        d=(x-.469)/(1.688-.469)
        weight=np.sin(pi*d)**.81
        z=.664+.026*np.sin(pi*d)**.67+.014*d
        inside=B.side(x,z,sg)
        blade=np.array([[-.019,-.004],[.014,-.004],[.031,-.002],[.04,.002],[.035,.009],[.028,.016],[.018,.026],[.005,.038],[-.019,.048]])
        profile=np.column_stack([blade[:,0]*0,sg*blade[:,0],blade[:,1]])
        p=c.wings[sg]
        p.grid(inside[:,None,:]+weight[:,None,None]*profile[None,:,:],M.silver,False,True,rev=sg<0)
        p.tube(inside+.0377*sg*weight[:,None]*Y+.00117*Z,.00182,M.bright,n=6)
        # upper extract vent and polished strip
        strip=B.side(np.linspace(-.129,.258,24),.604,sg,.0031)
        p=Part('Brake duct bridge',c.tub,shift=(.83,sg*.28,.278),turn=(17,24,16*sg),start=.27,end=.78)
        p.tube(strip,.0068,M.chrome,n=10)
        point=B.side(-.035,.544,sg)-.036*Y*sg
        trim.ring(point,.021,.012,.013,M.alu,Y*sg,22,.00071)
        trim.cyl(point-.004*Y*sg,.012,.01,M.black,Y*sg,16)
        chassis=c.tub
        # twin side exhaust outlets, curved and hollow
        for i,z in enumerate((.302,.501)):
            duct=Part('Exhaust tip' if sg<0 else 'Cooling grille',chassis,shift=(.533+.618*i,sg*.391,.439+.344*i),turn=(sg*21,-43+67*i,16*sg),start=.117+.062*i,end=.936,lift=.177+.054*i)
            if sg==-1:
                outlet(duct,z,i)
            else:
                for j in range(10):
                    x=-.099+j*.028
                    q=B.side(x,z,sg)-Y*sg*.011
                    duct.bar(q-.038*Z,q+.034*Z,.00187,M.iron,6)
        # Real removable inspection panels are cut on the parent buck.
        if sg<0:
            # The second ring is the retaining plate on the independent pipe.
            trim.ring(point+.008*Y*sg,.0213,.0187,.003,M.bright,Y*sg,28,.00061)
def letters(c):
    ink=M.enamel('Vermilion race paint',(.361,.006,.0038),.264,.124)
    edging=M.mat('Lining brush',(.012,.004,.003),.32,.14)
    # Two narrow numerals drawn with a single quill and a short leftward beak.
    one=np.array([[.021,.804],[.194,1],[.403,1],[.403,0],[.19,0],[.19,.766],[.021,.616]])
    seven=np.array([[.541,1],[1.147,1],[1.147,.79],[.826,0],[.592,0],[.918,.798],[.541,.798]])
    def letter(body,contour,fn):
        for j,ma in enumerate([edging,ink]):
            path=contour.copy()
            path[:,0]+=.114*(path[:,1]-.5)
            if not j:
                side=unit(path-np.roll(path,1,axis=0))
                norm=np.stack([-side[:,1],side[:,0]],axis=1)
                avg=(norm+np.roll(norm,-1,axis=0))/(1+(side*np.roll(side,-1,axis=0)).sum(axis=1,keepdims=True))
                path+=avg*.012
            path=shaped(path,.012,4)
            p=np.stack(np.meshgrid(np.arange(path[:,0].min(),path[:,0].max(),.027),np.arange(.002,.999,.022)),axis=2).reshape(-1,2)
            verts=np.concatenate([path,p])
            vv,_,ff,_,_,ids=delaunay_2d_cdt([Vector(x) for x in verts],[],[list(range(len(path)-1,-1,-1))],0,.000013,True)
            ids=A([bool(x) for x in ids])
            fs=A(ff)[ids]
            xy=A(vv)
            xy=xy-A([.583,.5])
            u,q=fn(*xy.T)
            pos=B.surface(u,q)
            normal=B.normals(u,q)
            pos+=(.00040+.00048*j)*normal
            if np.dot(np.cross(pos[fs[0,1]]-pos[fs[0,0]],pos[fs[0,2]]-pos[fs[0,0]]),normal[fs[0,0]])<0:fs=fs[:,::-1]
            body.add(pos,fs,ma,True,normal)
    for path in [one,seven]:
        for sg in [-1,1]:
            def flank(x,y):
                u=-.433-sg*x*.324
                q=sg*B.sideq(u,.606+y*.318)
                return u,q
            letter(c.tub,path,flank)
        def bonnet(x,y):
            u=1.391-.357*y
            return u,B.topq(u,.038+.357*x)
        letter(c.hood,path,bonnet)
def make(c):
    rimfill(c);headlights(c);grille(c);vents(c);letters(c)
