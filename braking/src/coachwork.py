"""Punched and rolled alloy panels. A common buck and constrained triangulation
give the shell, doors and removable maintenance covers matching curved edges."""
from workshop import *
import buck as B, finish as M
from mathutils.geometry import delaunay_2d_cdt
F=B.FRONT;R=B.REAR;Q=B.MAXQ
def projected(raw,mode='top',sg=1):
    x,y=A(raw).T
    if mode=='top':q=B.topq(x,y)
    elif mode=='side':q=sg*B.sideq(x,y)
    else:q=sg*y
    return np.column_stack([x,q])
def loop(raw,s=8):return cat(raw,s,True)
def shaped(corners,r,s=6):
    # rounded corners with explicit tangent sections, sampled along the straights
    corners=A(corners,dtype=float)
    ans=[]
    for i,p in enumerate(corners):
        a=corners[i-1];b=corners[(i+1)%len(corners)]
        r0=min(r,.46*np.linalg.norm(a-p))
        r1=min(r,.46*np.linalg.norm(b-p))
        b0=p+r0*unit(a-p)
        b1=p+r1*unit(b-p)
        u=np.linspace(0,1,s)[:,None]
        curve=b0*(1-u)**2+p*2*u*(1-u)+b1*u*u
        if ans:
            step=np.linalg.norm(ans[-1][-1]-b0)
            if step>.014:ans.append(np.linspace(ans[-1][-1],b0,max(3,int(step/.009)),endpoint=False)[1:])
        ans.append(curve)
    step=np.linalg.norm(ans[-1][-1]-ans[0][0])
    if step>.014:ans.append(np.linspace(ans[-1][-1],ans[0][0],max(3,int(step/.009)),endpoint=False)[1:])
    return np.concatenate(ans)
def arches(front):
    x=1.185 if front else -1.185
    rx=.379 if front else .398
    cz=.343 if front else .365
    rz=.352 if front else .396
    a=np.linspace(0,pi,93)
    dx=np.cos(a)*rx
    top=np.column_stack([x+dx,cz+rz*np.sin(a)])
    # Gentle flare at floor.
    side=np.linspace(cz-.009,.206,20)
    right=np.column_stack([x+rx+.036*(cz-side),side])
    left=np.column_stack([x-rx-.036*(cz-side),side])
    projectedArch=projected(np.concatenate([right[::-1],top,left]),'side')
    leftTip=projectedArch[-1];rightTip=projectedArch[0]
    curve=np.concatenate([projectedArch,np.linspace(leftTip,(x-rx-.01,10.385),14)[1:],np.linspace((x-rx-.01,10.385),(x+rx+.01,10.385),55)[1:],np.linspace((x+rx+.01,10.385),rightTip,14)[1:-1]])
    return curve
def fastener_sites():
    """Drill perpendicular to the local surface. Use the differential of
    the forming buck so that a circular hole does not distort on a flank."""
    sites=[]
    def add(name,coords,radius=.0056,sign=0):
        uv=projected(coords,'side' if sign else 'top',sign or 1)
        sites.extend((name,x,q,radius) for x,q in uv)
    for sg,ss in [(-1,'near'),(1,'far')]:
        add('hood',[(x,y*sg) for x,y in [(.273,.331),(.31,.484),(.542,.501),(.871,.459),(1.128,.427),(1.489,.408),(1.738,.398),(1.755,.138)]],.0052)
        add('airbrake',[(x,y*sg) for x,y in [(-1.543,.518),(-1.516,.671),(-1.321,.718),(-1.112,.712),(-.994,.667),(-.972,.483),(-.963,.262)]],.0044)
        add(ss+'panel',[(.312,.459),(.394,.6),(.573,.615),(.81,.63),(.732,.464),(.567,.46)],.0048,sg)
        add(ss+'wing',[(.471,.33),(.68,.274),(1.614,.383),(1.706,.42),(1.728,.297)],.00465,sg)
    add('tonneau',[(-.791,-.192),(-.787,-.418),(-.665,-.534),(-.478,-.582),(-.319,-.574),(-.134,-.527),(-.066,-.416),(-.056,-.213),(-.181,-.129),(-.403,-.126),(-.668,-.121)],.0051)
    add('tub',[(-1.711,-.602),(-1.884,-.529),(-2.047,-.528),(-2.196,-.443),(-2.252,-.292),(-2.263,-.105),(-2.263,.086),(-2.234,.367),(-2.12,.536),(-1.849,.557),(-1.711,.523)],.0043)
    x,q,r=np.asarray([s[1:] for s in sites]).T
    dx=(B.surface(x+.0003,q)-B.surface(x-.0003,q))/.0006
    dq=(B.surface(x,q+.0003)-B.surface(x,q-.0003))/.0006
    jac=np.stack([dx,dq],axis=-1)
    inv=np.linalg.inv(np.linalg.cholesky(jac.transpose(0,2,1)@jac))
    radii=r[:,None,None]*cs(14)[None,:,:]@inv
    return sites,radii+np.stack([x,q],axis=-1)[:,None,:]
def aperture_set(c):
    cuts={}
    cuts['nose']=np.array([(.426,-Q),(F,-Q),(F,Q),(.426,Q)])
    # The belly tray stays on the frame, unlike the mouth of the nose.
    for sg,ss in [(-1,'near'),(1,'far')]:
        cuts[ss+'floor']=A([(.426,10.25),(1.77,10.25),(1.77,Q),(.426,Q)])*(1,sg)
    # Angular boundaries tucked up under the bonnet.
    for sg,ss in [(-1,'near'),(1,'far')]:
        cuts[ss+'wing']=A([(.426,1.8),(1.70,1.77),(1.815,1.93),(1.851,2.09),(1.887,2.454),(1.911,2.74),(1.927,3.11),(1.935,3.66),(1.939,4.27),(1.924,5.83),(1.883,7.38),(1.797,8.655),(1.77,10.25),(.426,10.25)])*(1,sg)
    cuts['hood']=projected(loop([(.243,-.461),(.27,-.535),(.345,-.55),(.57,-.532),(.95,-.478),(1.34,-.438),(1.626,-.432),(1.761,-.425),(1.8,-.408),(1.806,-.33),(1.788,-.15),(1.784,0),(1.788,.15),(1.806,.33),(1.8,.408),(1.761,.425),(1.626,.432),(1.34,.438),(.95,.478),(.57,.532),(.345,.55),(.27,.535),(.243,.461),(.242,.27),(.242,0),(.242,-.27)],13))
    cuts['scoop']=projected(loop([(1.477,-.29),(1.527,-.245),(1.601,-.22),(1.68,-.219),(1.73,-.248),(1.759,-.291),(1.76,-.33),(1.734,-.365),(1.693,-.381),(1.625,-.382),(1.551,-.36),(1.501,-.333)],10))
    cuts['airbrake']=projected(loop([(-1.573,0),(-1.573,.4),(-1.55,.612),(-1.534,.697),(-1.483,.744),(-1.395,.749),(-1.134,.746),(-1.022,.737),(-.964,.683),(-.941,.525),(-.935,.257),(-.933,0),(-.935,-.257),(-.941,-.525),(-.964,-.683),(-1.022,-.737),(-1.134,-.746),(-1.395,-.749),(-1.483,-.744),(-1.534,-.697),(-1.55,-.612),(-1.573,-.4)],9))
    cuts['window']=projected(shaped([(-1.518,-.19),(-1.377,-.19),(-1.377,.124),(-1.518,.124)],.01))
    cuts['cockpit']=projected(loop([(-.84,.01),(-.766,-.058),(-.531,-.087),(-.27,-.087),(-.064,-.068),(.015,-.01),(.053,.174),(.048,.417),(.027,.529),(-.025,.596),(-.181,.654),(-.414,.673),(-.62,.653),(-.749,.604),(-.844,.48),(-.86,.26),(-.86,.11)],12))
    for sg,ss in [(-1,'near'),(1,'far')]:
        cuts[ss+'front']=arches(True)*(1,sg)
        cuts[ss+'rear']=arches(False)*(1,sg)
        cuts[ss+'lamp']=loop([(1.614,3.45),(1.624,2.986),(1.675,2.675),(1.755,2.547),(1.825,2.648),(1.868,2.94),(1.895,3.379),(1.906,3.902),(1.90,4.31),(1.873,4.654),(1.826,4.738),(1.751,4.635),(1.674,4.301),(1.634,3.95)],9)*(1,sg)
        cuts[ss+'top']=projected(shaped([(-.111,.435),(-.082,.695),(.253,.695),(.207,.435)],.04),'side',sg)
        cuts[ss+'low']=projected(shaped([(-.132,.246),(-.122,.357),(.185,.357),(.177,.246)],.03),'side',sg)
        cuts[ss+'panel']=projected(shaped([(.265,.435),(.343,.619),(.885,.655),(.767,.443)],.034),'side',sg)
    cuts['tonneau']=projected(loop([(-.83,-.125),(-.826,-.347),(-.81,-.497),(-.674,-.58),(-.454,-.613),(-.171,-.591),(-.066,-.529),(-.021,-.382),(-.027,-.156),(-.162,-.108),(-.423,-.107),(-.737,-.096)],11))
    c.dzus,disks=fastener_sites()
    for j,disk in enumerate(disks):cuts[f'opening {j}']=disk
    # Split every contour into short constraints before triangulating. A long
    # straight line in the buck's domain can be very curved on the finished panel.
    for name,loop_uv in cuts.items():
        pts=[]
        for a,b in zip(loop_uv,np.roll(loop_uv,-1,axis=0)):
            n=max(1,int(np.ceil(np.linalg.norm((b-a)*(1,.19))/.008)))
            pts.extend(np.linspace(a,b,n,endpoint=False))
        cuts[name]=np.array(pts)
    return cuts
def triangulate(cuts):
    scale=.168
    pts=[];faces=[]
    for path in cuts.values():
        if np.sum((np.roll(path[:,0],-1)-path[:,0])*(path[:,1]+np.roll(path[:,1],-1)))>0:path=path[::-1]
        faces.append(list(range(len(pts),len(pts)+len(path))))
        pts.extend(path*(1,scale))
    sub=0.013
    u=np.linspace(R,F,int((F-R)/sub)+1)
    # Include additional stations where the metal bends rapidly.
    u=np.unique(np.concatenate([u,np.linspace(R,R+.17,24),np.linspace(1.60,F,68)]))
    q=np.linspace(-Q,Q,int(2*Q*scale/sub)+1)
    grid=np.stack(np.meshgrid(u,q),axis=2).reshape(-1,2)
    pts.extend(grid*(1,scale))
    tick('Cutting panel net',len(pts))
    vv,_,ff,_,_,ids=delaunay_2d_cdt([Vector(a) for a in pts],[],faces,0,1.e-6,True)
    uv=np.array(vv)/(1,scale)
    tri=A(ff,dtype=np.int32)
    bucket=A([max(choices)+1 if choices else 0 for choices in ids],np.int32)
    tick('Panels cut',len(tri),'triangles',np.bincount(bucket))
    return uv,tri,bucket

def pointnet(path,delta=0):
    n=B.normals(*path.T)
    return B.surface(*path.T)+delta*n,n
def punched(p,pts,norm,faces,ma=M.silver,back=M.paint,h=.002):
    ux,rem=np.unique(faces,return_inverse=True)
    vv=pts[ux];nn=norm[ux];ff=rem.reshape(faces.shape)
    p.add(vv,ff,ma,True,nn)
    if h:
        v2=vv-h*nn
        p.add(v2,ff[:,::-1],back,True,-nn)
        e=np.column_stack([ff.ravel(),ff[:,[1,2,0]].ravel()])
        vals=np.minimum(e[:,0],e[:,1])*len(vv)+np.maximum(e[:,0],e[:,1])
        _,idx,cnt=np.unique(vals,return_index=True,return_counts=True)
        edges=e[idx[cnt==1]]
        a,b=edges.T
        # Sheet thickness follows the normal.
        wall=np.stack([vv[b],vv[a],v2[a],v2[b]],axis=1)
        p.add(wall,np.arange(len(edges)*4).reshape(-1,4),M.alu,False)
def blank(p,uv,delta,ma):
    vv,nn=pointnet(uv,delta)
    p.add(vv,[list(range(len(vv)))],ma,False)
def hump(coords):
    x,y,z=A(coords).T
    w=np.clip((x+1.535)/.575,0,1)
    shape=np.exp(-np.abs((y-.32)/(.102+.047*w))**2.3)
    return .129*w**1.64*shape
def make(c):
    cuts=aperture_set(c)
    c.cuts=cuts
    uv,tri,bucket=triangulate(cuts)
    pts=B.surface(*uv.T)
    norm=B.normals(*uv.T)
    t=c.tub=Part('01 / Scuttle, sill, rear quarters',col='01 • Sheet metal')
    tray=c.floor=Part('Belly pan',t,pivot=(1.053,0,.22),shift=(.368,-.021,.026),turn=(-4,-3,-5),start=.151,end=.914,lift=.016)
    hood=c.hood=Part('02 / Bonnet',t,shift=(1.23,.266,1.30),turn=(-14,-24,3),lift=.13,start=.036,end=.93)
    nose=c.nose=Part('03 / Nose fairing',t,shift=(2.79,.14,.24),turn=(-19,8,-32),lift=.48,start=.034,end=.92)
    wings=c.wings={-1:Part('04 / Exhaust side wing',t,shift=(2.24,-.86,.286),turn=(29,-26,-22),start=.043,end=.95,lift=.20),
                    1:Part('05 / Nearside wing',t,shift=(2.146,1.10,.741),turn=(-25,-58,26),lift=.24,start=.064,end=.95)}
    arm=c.air=Part('06 / Air brake blade',t,fn=lambda s:around(v(-1.55,0,.82),rot((0,-s.flap,0))))
    glaz=c.lenses={sg:Part('07 / Headlight fairing',t,shift=(2.929+.24*sg,sg*.32,.626+.19*sg),turn=(-38*sg,-19,21*sg),lift=.38,start=.043,end=.96) for sg in (-1,1)}
    cover=c.tonneau=Part('Tonneau',t,shift=(.693,-.137,.577),turn=(-8,-19,-14),lift=.114,start=.091,end=.956)
    c.panels={sg:Part('Oil service flap',t,shift=(1.266+.747*sg,.332*sg,.617+.197*sg),turn=(27*sg,-38,-16*sg),lift=.138,start=.077,end=.948) for sg in (-1,1)}
    pieces=c.skin={'tub':t,'nose':nose,'hood':hood,'airbrake':arm,'nearwing':wings[-1],'farwing':wings[1],'nearfloor':tray,'farfloor':tray,'nearpanel':c.panels[-1],'farpanel':c.panels[1],'tonneau':cover}
    for k,name in enumerate(['tub',*cuts]):
        if name in pieces:
            p=pieces[name]
            if name=='airbrake':
                # Short faired headrest riveted to the moving blade.
                sv=pts.copy()
                sv[:,2]+=hump(sv)
                nn=norm.copy()
                nn[:,0]-=(hump(pts+.0005*X)-hump(pts-.0005*X))/.001
                nn[:,1]-=(hump(pts+.0005*Y)-hump(pts-.0005*Y))/.001
                punched(p,sv,unit(nn),tri[bucket==k])
                punched(t,pts-.012*Z,norm,tri[(bucket==k)|(bucket==k+1)],M.paint,M.paint,.0)
                punched(p,sv,unit(nn),tri[bucket==k+1],M.plexi,h=.0)
            else:
                punched(p,pts,norm,tri[bucket==k])
                if name.endswith('panel') or name=='tonneau':
                    vv,nn=pointnet(cuts[name],-.00062)
                    p.tube(vv,.00192,M.graphite,n=7,closed=True)
                    p.tube(vv-.0026*nn,.00262,M.alu,n=7,closed=True)
                    if name=='tonneau':
                        t.grid(np.stack([vv-.002*Z,vv-.083*Z,vv-.204*Z],axis=1),M.iron,True)
                        t.add(vv-.201*Z,[list(range(len(vv)))],M.ebony,False)
        elif name.endswith('lamp'):
            sg=-1 if name.startswith('near') else 1
            punched(glaz[sg],pts,norm,tri[bucket==k],M.glass,h=0)
    trim=Part('08 / Rolled joints',t)
    for key,ma,r,p,delta in [('hood',M.rubber,.00245,hood,-.00015),('airbrake',M.rubber,.0017,arm,.0001),('cockpit',M.oxblood,.007,trim,0)]:
        pp,nn=pointnet(cuts[key],delta)
        if key=='airbrake':
            h=hump(pp)
            p.grid(np.stack([pp,pp+h[:,None]*Z],axis=1),M.silver,True)
            pp=pp+h[:,None]*Z
        p.tube(pp,r,ma,closed=True)
    for sg,ss in [(-1,'near'),(1,'far')]:
        w=wings[sg]
        for k,p in [('front',w),('rear',t)]:
            pp,nn=pointnet(cuts[ss+k])
            edge=np.flatnonzero(np.abs(cuts[ss+k][:,1])<10.249)
            # The opening has no false bridge across its lower edge.
            if k=='front':
                gap=(np.diff(np.r_[edge,edge[0]+len(pp)])>1).nonzero()[0]
                if len(gap):edge=np.roll(edge,-gap[0]-1)
                pp=pp[edge];nn=nn[edge]
            p.tube(pp,.003,M.silver,closed=k=='rear')
            p.grid(np.stack([pp,pp-.012*nn],axis=1),M.paint,k=='rear')
        pp,nn=pointnet(cuts[ss+'lamp'])
        w.tube(pp,.0042,M.gunmetal,closed=True)
        w.tube(pp+.0021*nn,.0021,M.chrome,closed=True)
        for k in ['top','low']:
            pp,nn=pointnet(cuts[ss+k])
            t.tube(pp,.003,M.silver,closed=True)
            dest=pp-nn*.048
            t.grid(np.stack([pp,dest],axis=1),M.paint,True)
            t.add(dest,[list(range(len(pp)))],M.graphite if k=='top' else M.black,False)
    # End stampings and radiator mouth
    q=np.linspace(-Q,Q,241,endpoint=False)
    pp=B.surface(F,q)
    nose.tube(pp,.0045,M.silver,closed=True)
    nose.grid(np.stack([pp,pp-.004*X,pp-.019*X,pp-.076*X],axis=1),M.gunmetal,True)
    a=B.surface(R,q)
    t.add(a,[list(range(len(q)))],M.silver,False)
    t.tube(a,.005,M.chrome,closed=True)
    c.port=pp
    return c
