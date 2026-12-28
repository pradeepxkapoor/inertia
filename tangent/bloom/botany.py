"""Near-lens wildflowers. Petal samples are parameterised in radial
coordinates so veins, creases and the basal mark follow the folds.
"""
from metal import *
from finish import Finish
from cape import col,split,add,mul,sub,tint,ground
from meadow import axis,leaf

POPPY='Scarlet silk'
MARIGOLD='Calendula'
def surface(name,swatch,velvet):
    f=Finish(name,swatch[-1][1],.638)
    uv=col(f,'vein')
    length,width,phase=split(f,uv)
    rail=tint(f,uv,(.12,.97,.16))
    fibres=f.noise(rail,14.2,4,.59,.32)
    grain=f.noise(uv,112.,3,.62)
    trail=f.noise(uv,2.13,4,.69)
    blend=add(f,length,mul(f,sub(f,fibres,.51),.091))
    if velvet:
        scrim=mul(f,width,width)
        blend=add(f,blend,mul(f,scrim,.54))
    tinting=f.ramp(blend,swatch)
    speckle=f.ramp(f.mix(fibres,grain,.48),[(.189,.47),(.36,.829),(.526,1.06),(.731,1.21)])
    shade=tint(f,tinting,speckle)
    f.set('Base Color',shade)
    f.set('Specular IOR Level',.203)
    f.set('Sheen Weight',.033 if velvet else .051)
    f.set('Sheen Roughness',.473)
    f.relief(f.mix(fibres,grain,.34),.641,.000217 if velvet else .000168)
    transmit=f.node('BsdfTranslucent')
    f.link(shade,transmit,'Color')
    mx=f.node('MixShader')
    f.link(f.ramp(trail,[(.218,.166),(.72,.327)]),mx,0)
    f.link(f.bs.outputs[0],mx,1)
    f.link(transmit.outputs[0],mx,2)
    f.link(mx.outputs[0],f.nodes.get('Material Output'),'Surface')
def paint():
    surface(POPPY,[(.0,(.016,.0014,.008)),(.18,(.018,.003,.008)),(.229,(.198,.001,.003)),
                   (.37,(.418,.002,.001)),(.731,(.717,.009,.002)),(.99,(.63,.021,.007))],True)
    surface(MARIGOLD,[(.0,(.316,.036,.001)),(.249,(.773,.138,.003)),(.614,(.88,.296,.004)),
                       (.92,(.981,.519,.012)),(.997,(.831,.411,.006))],False)
    for key,c,r in [('Purple-black',(.018,.004,.011),.672),('Blue pollen',(.054,.024,.042),.527),
                    ('Opium green',(.137,.174,.027),.638),('Gold pollen',(.976,.426,.016),.636),
                    ('Floret',(.742,.194,.002),.647),('Tube shadow',(.397,.093,.013),.723),
                    ('Young leaf',(.169,.271,.047),.77),('Cut fibres',(.672,.618,.258),.78)]:
        f=Finish(key,c,r)
        f.set('Specular IOR Level',.22)
        f.relief(f.noise(f.coord(),2680.,3,.6),.29,.000081)

def petal(p,uv,o,u,v,n,reach,fan,rise,phase,dye,nu,nv):
    cloth=[]
    red=dye==POPPY
    for t in lin(0.,1.,nv):
        row=[]
        for w in lin(-1.,1.,nu):
            ripple=(.42*sin(w*13.2+phase+t*1.87)+.32*cos(w*26.4-phase)+.26*sin(w*43.1-1.63*phase))
            roll=(.78+.22*sqrt(t))*(1.-.13*t**7)
            close=(1.-.188*w*w*t**3) if red else (1.-.091*w*w*t**5)
            notch=(.051*ripple if red else -.088*sin(w*pi*1.47)**14)*t**8
            a=fan*w*roll+.083*sin(2.18*t+.18*phase)*t
            r=reach*(.090+.91*t)*(close+notch)
            ridge=(.117 if red else .038)*ripple*t**1.62
            flute=(.162 if red else .073)*(w*w-.32)*t
            h=reach*(rise*t**1.47+flute+ridge+.069*t*sin(phase+w*3.16))
            row.append(o+u*(r*cos(a))+v*(r*sin(a))+n*h)
            uv.append((t,w*(.457+.54*t),phase*.79))
        cloth.append(row)
    p.grid(cloth,dye,flip=True)
def filaments(p,o,u,v,n,rng,red,scale,hero):
    if red:
        p.sphere(o+n*(2.94*scale),scale*5.49,'Opium green',18,9)
        center=o+n*(8.08*scale)
        p.sphere(center,scale*3.36,'Purple-black',13,6)
        for a in circle(13):
            x=u*cos(a)+v*sin(a)
            p.tube([center+n*2.23*scale,center+x*(3.03*scale)+n*1.84*scale,center+x*5.67*scale],.45*scale,'Blue pollen',5)
        for j,t in enumerate(circle(94 if hero else 46)):
            x=u*cos(t)+v*sin(t)
            edge=o+x*rng.uniform(7.52,12.53)*scale+n*rng.uniform(5.7,9.61)*scale
            stem=o+x*3.22*scale
            p.tube([stem,(stem+edge)*.5-x*1.33*scale,edge],rng.uniform(.11,.19)*scale,'Purple-black',4)
            p.rod(edge-x*.83*scale,edge+x*.83*scale,.42*scale,'Blue pollen' if j%3 else 'Purple-black',5)
    else:
        p.sphere(o+n*2.12*scale,scale*6.25,'Tube shadow',16,8)
        for i in range(138 if hero else 43):
            t=i*2.399963
            x=u*cos(t)+v*sin(t)
            r=sqrt(i/(138. if hero else 43.))*9.38*scale
            loc=o+x*r
            end=loc+n*(rng.uniform(6.85,9.64)*scale-r*.121)
            mat=rng.choice(('Floret','Tube shadow')) if i<84 else 'Gold pollen'
            p.rod(loc+x*.37*scale,end,.594*scale,mat,5)
            if hero:p.sphere(end,rng.uniform(.49,.78)*scale,rng.choice(('Gold pollen',mat)),5,3)
def head(p,uv,o,n,red,rng,hero=True,scale=1.):
    n=V(n).normalized()
    u,v,_=plane(n)
    o=V(o)
    size=scale*(41.9 if red else 34.84)
    # Calyx and short green bracts.
    p.sphere(o-n*3.97*scale,6.72*scale,'Opium green',14,8)
    for j,a in enumerate(circle(9 if red else 14)):
        x=u*cos(a)+v*sin(a);y=v*cos(a)-u*sin(a)
        pt=o-n*7.6*scale
        lip=pt+x*size*.47+n*5.3*scale
        p.geometry([pt,o-y*1.97*scale,o+y*1.97*scale,lip],[(0,1,3),(0,3,2)],'Young leaf' if j%3 else 'Vetch')
    pattern=((2,1.26,1.,.37),(2,1.13,.892,.59)) if red else ((23,.196,1.,.14),(18,.231,.904,.32),(13,.261,.748,.58))
    for k,(count,width,r,h) in enumerate(pattern):
        for i,t in enumerate(circle(count)):
            a=t+(k*(1.51 if red else .617))+rng.uniform(-.071,.082)
            x=u*cos(a)+v*sin(a);y=v*cos(a)-u*sin(a)
            loc=o+n*(.91*k*scale)
            rise=h+rng.uniform(-.043,.137)+(-.16 if red and k==0 and i==1 else 0.)
            nu,nv=((49,26) if hero else (21,8)) if red else ((11,13)if hero else (5,5))
            while len(uv)<len(p.v):uv.append((0.,0.,0.))
            petal(p,uv,loc,x,y,n,size*r*rng.uniform(.893,1.103),width,rise,1.73*i+.67*k,
                  POPPY if red else MARIGOLD,nu,nv)
    filaments(p,o,u,v,n,rng,red,scale,hero)

def make(p,uv):
    uv.extend([(0.,0.,0.)]*(len(p.v)-len(uv)))
    assert len(uv)==len(p.v)
    part=p.finish(O,sharp=81.)
    attr=part.obj.data.attributes.new('vein','FLOAT_VECTOR','POINT')
    attr.data.foreach_set('vector',np.ascontiguousarray(uv,'f').ravel())
    return part

def cut_flower(n):
    red=(n==0)
    p=Part('Picked • '+('poppy' if red else 'calendula'),'Flowers')
    rng=random.Random(55382+n)
    uv=[]
    # In the holder's coordinate frame, the two broken stems hook over
    # opposite sides of the retaining wire, clear of the instrument face.
    root=v3(-13.,37.,14.) if red else v3(14.,-34.,-31.)
    normal=V((.391,.89,.307) if red else (.83,-.294,.336)).normalized()
    mid=root*.5+v3(5.,-1.,-9.) if red else root*.46+v3(-7.,4.,2.)
    seam=V((-1.,-2.,3.) if red else (1.5,2.61,-.86))
    p.tube([seam,O,mid,root-normal*4.9],1.43 if red else 1.79,'Vetch',8,6)
    for i in range(6):
        d=axis(i*1.047)
        p.rod(seam+d*.89,seam*1.56+d*1.54,.197,'Cut fibres',4)
    head(p,uv,root,normal,red,rng,scale=.93 if red else .86)
    return make(p,uv)

def blade(p,root,reach,w,color,seed):
    x=reach.normalized()
    g=x.cross(X if abs(x.x)<.7 else Y).normalized()
    g=Q(x,seed*2.38)@g
    n=x.cross(g)
    rows=[]
    for t in lin(0.,1.,15):
        bend=sin(pi*t)
        vein=root+reach*t+n*(reach.length*.164*bend)+g*(w*.83*sin(4.14*t+seed)*t)
        width=w*(.043+.957*max(.0,sin(pi*t**.74))**.71)*(.89+.11*cos(29.*t+seed))
        side=Q(x,t*.612)@g*width
        curl=width*.38
        rows.append([vein-side+n*curl,vein,vein+side+n*curl])
    p.grid(rows,color)

def verge():
    # Richer specimens under the second lens, planted in the identical
    # shoulder. The two taller flowers on the moving clip are separate.
    p=Part('Bank • close florets','Flowers')
    rng=random.Random(278125)
    uv=[]
    for j in range(38):
        x=rng.uniform(-.83,3.16)
        v=3.22+sqrt(max(.0,5.22**2-x*x))+rng.uniform(.039,1.07)
        y,z,t=ground(x,v)
        base=v3(x,y,z)*1000.
        q=Q(X,t)
        w=rng.uniform(.74,1.14)
        n=(Z+axis(rng.uniform(0.,tau))*.47).normalized()
        length=rng.uniform(103.,271.)
        end=base+q@(Z*length+axis(rng.random()*tau)*rng.uniform(7.,96.))
        bend=base.lerp(end,.5)+X*rng.uniform(-31.,38.)
        p.tube([base,bend,end],1.4,'Thyme',6,5)
        for k in range(10):
            center=base.lerp(bend,rng.uniform(.14,.97))
            d=q@(axis(k*2.27)*rng.uniform(38.,98.)+Z*rng.uniform(19.,74.))
            blade(p,center,d,rng.uniform(3.67,8.43),rng.choice(['Young leaf','Vetch','Dry olive']),rng.uniform(5.,36.))
        head(p,uv,end,q@n,rng.random()<.212,rng,False,w)
    for j in range(168):
        x=rng.uniform(-1.24,3.34)
        v=3.22+sqrt(max(.0,5.22**2-x*x))+rng.uniform(-.073,1.53)
        y,z,t=ground(x,v)
        base=v3(x,y,z)*1000.
        q=Q(X,t)
        for k in range(7):
            drift=q@(Z*rng.uniform(65.,238.)+axis(k*2.24+j)*rng.uniform(22.,121.))
            blade(p,base,drift,rng.uniform(.87,4.34),rng.choice(['Thyme','Vetch','Dry olive','Marram','Bleached rye']),j+.137*k)
    # Younger plants fill the crevices, below the height of the broken pair.
    for j in range(191):
        x=rng.uniform(.11,2.87)
        v=3.22+sqrt(max(0.,5.22**2-x*x))+rng.uniform(-.047,1.29)
        y,z,t=ground(x,v)
        q=Q(X,t)
        base=v3(x,y,z)*1000.
        top=base+q@(Z*rng.uniform(76.,184.)+axis(j*2.19)*rng.uniform(18.,72.))
        p.tube([base,base.lerp(top,.5)+Z*19.,top],1.24,'Vetch',4,3)
        for k in (0,1,2):
            reach=q@(axis(k*2.93+j)*rng.uniform(34.,81.)+Z*rng.uniform(18.,79.))
            blade(p,base.lerp(top,.163*k),reach,rng.uniform(3.1,6.24),'Thyme',k+.79*j)
        n=q@(Z+axis(j*2.837)*.522).normalized()
        u,w,_=plane(n)
        r=rng.uniform(16.,37.)
        for k,a in enumerate(circle(13)):
            h=rng.uniform(.11,.53)
            while len(uv)<len(p.v):uv.append((.0,.0,.0))
            petal(p,uv,top,u*cos(a)+w*sin(a),w*cos(a)-u*sin(a),n,r,.261,h,k*.87,MARIGOLD,5,5)
        p.sphere(top+n*r*.106,r*.217,'Floret',8,5)
    make(p,uv)
