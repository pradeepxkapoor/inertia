"""Small details at the edge of both roads, where speed is visible."""
from earth import *

def paint(name,color):
    m,n=mat(name,color,.49,0.,.182)
    mix=blend(m,.727,col(color),col(tuple(v*.352 for v in color)))
    var=noise(m,obj(m),13.1,2)
    connect(m,n,'Base Color',blend(m,remap(m,var,.36,.56),mix,col(color)))
    return m

def pebbles():
    m,n=mat('Basalt   /   salt bleached',(.196,.15,.12),.58)
    pos=rgb(m,'MULTIPLY',obj(m),(.497,.634,.685))
    c=tex(m,HERE/'assets/seaside_rock_diff_2k.jpg',pos,False,True)
    h=tex(m,HERE/'assets/seaside_rock_disp_2k.jpg',pos,True,True)
    stain=remap(m,noise(m,pos,1.99,4),.34,.74)
    tint=blend(m,stain,(.48,.449,.51,1.),(1.03,.763,.53,1.))
    connect(m,n,'Base Color',blend(m,.948,c,tint,'MULTIPLY'))
    bump=shader(m,'Bump')
    connect(m,bump,'Strength',.49)
    connect(m,bump,'Distance',.052)
    connect(m,bump,'Height',h)
    connect(m,n,'Normal',bump.outputs[0])
    return m

def aggregate(pivot,red,rng,rock):
    # Small volcanic blocks of irregular hexagonal cross-section support
    # the broken shoulder and catch highlights under the opposing sun.
    groups=[]
    for side in [-1,1]:
        for i in range(3):
            n=(2350,1370,493)[i]
            if i==0:x=rng.uniform(-73,88,n)
            else:x=np.linspace(-88.,109.,n)+rng.normal(0,.035,n)
            rad=rng.uniform(.38,1,n)**2*(.12,.211,.478)[i]
            y=side*(rng.uniform((2.706,2.85,2.94)[i],(3.148,3.108,3.161)[i],n)+.148*np.sin(x*.71)+.074*np.sin(x*1.19))
            h=rng.normal((-.023,-.044,-.687)[i],(.015,.076,.41)[i],n)
            if i==2:h-=.217*np.cos(x*.538)+.306*np.sin(x*1.206)
            h=np.minimum(h,.007+(y*side-2.51)*.145)
            groups.append((x,y,h,rad))
    x,y,h,a=map(np.concatenate,zip(*groups))
    count=len(x)
    n=7
    theta=(np.linspace(0,tau,n)[None,:]+rng.uniform(0,tau,(count,1)))[:,None,:]
    # A lip and a chamfer, with a seam to the wall below.
    radial=np.array([.953,1.,.86,.048])[None,:,None]*a[:,None,None]
    radial=radial*rng.uniform(.722,1.142,(count,1,n))
    tops=(.02+.237*a)[:,None]*rng.normal(0,.396,(count,n))
    z=h[:,None,None]+tops[:,None,:]+np.array([-1.67,-.551,-.012,.144])[None,:,None]*a[:,None,None]
    xx=x[:,None,None]+radial*np.cos(theta)+.131*(z-h[:,None,None])
    yy=y[:,None,None]+radial*.849*np.sin(theta)+np.sign(y)[:,None,None]*(z-h[:,None,None])*.428
    grid=np.stack((xx,yy,z),axis=-1);grid[:,:,-1]=grid[:,:,0]
    quads=(faces(4,n)[None,:,::-1]+np.arange(count)[:,None,None]*(4*n)).reshape(-1,4)
    blocks=geometry('Broken knuckles',grid,quads,[rock])
    put('Stone rivets',blocks,pivot,red)

def porcelain(pivot,red,rng):
    bare=paint('Pumice',(.719,.649,.531))
    top=paint('Umber cap' if not red else 'Salt cap',(.483,.048,.019) if not red else (.228,.311,.334))
    dot=paint('Catseye',(.834,.501,.217))
    # Low chipped ceramic markers at long intervals. Only the outside edge
    # is staked. At the crossing the sightline to the other car stays clear.
    ys=[-62.4,-49.5,-36.5,-23.3,-10.1,12.7,25.9,38.7,51.8,65.]
    grid=[];polys=[];labels=[]
    ring=np.array([[-1,-.641],[-.731,-1],[.731,-1],[1,-.641],[1,.641],[.731,1],[-.731,1],[-1,.641],[-1,-.641]])
    for i,x in enumerate(ys):
        h=rng.uniform(.311,.458)
        x+=1.54 if red else 0.
        y=2.927+.046*rng.normal()
        levels=[(-.11,.109),(.014,.109),(.023,.086),(h*.646,.081),(h*.74,.079),(h*.91,.078),(h*.976,.055),(h,.014)]
        cube=np.array([[[x+a*r+.041*z,y+b*r-.053*z,z] for a,b in ring] for z,r in levels])
        cube+=rng.uniform(-.0027,.0027,cube.shape);cube[:,-1,:]=cube[:,0,:]
        pts=faces(len(levels),len(ring))[:,::-1]+sum(p.shape[0]*p.shape[1] for p in grid)
        mat=np.zeros(len(pts),int)
        mat[24:]=1;mat[24:27]=2
        grid.append(cube);polys.append(pts);labels.append(mat)
    art=geometry('Ceramic kilometre stones',np.concatenate(grid),np.concatenate(polys),[bare,top,dot],np.concatenate(labels))
    put('Distance',art,pivot,red)

def shoots(pivot,red,rng):
    """Swept clumps of grass, flowering sea thrift on the lower verge."""
    colors=[(.046,.054,.020),(.128,.126,.029),(.29,.195,.034),(.214,.31,.124),
            (.753,.334,.037),(.952,.239,.034),(.941,.047,.008),(.86,.574,.123)]
    if red:colors=[(.022,.049,.039),(.060,.081,.067),(.08,.18,.129),(.154,.25,.184),
                   (.412,.35,.219),(.297,.161,.262),(.45,.297,.214),(.62,.552,.432)]
    mats=[]
    for j,c in enumerate(colors):
        m,n=mat(('Wild   /   ' if not red else 'Sea   /   ')+str(j+1),c,.672)
        connect(m,n,'Sheen Weight',.081)
        fill=shader(m,'BsdfTranslucent');connect(m,fill,0,col(c))
        mix=plug(m,shader(m,'MixShader'),.284,n.outputs[0],fill.outputs[0])
        connect(m,m.node_tree.nodes.get('Material Output'),0,mix)
        mats.append(m)
    clumps=[]
    for side in [-1,1]:
        centres=np.linspace(-60.,77.,312)
        yy=rng.uniform(2.824,3.232,len(centres))*side
        for t,y in zip(centres,yy):
            p=np.clip(.46+.41*sin(t*.746+.436*y)+.251*sin(2.271*t+.68)+.301*cos(.417*t+.44),0.,1.)
            if p<.13:continue
            # Local speed changes the pitch, not the phase, of each patch.
            clumps.append((t,y,p))
    clumps=np.array(clumps)
    n=len(clumps)
    def plot(count):
        t,y,p=np.repeat(clumps,count,axis=0).T
        k=len(t)
        a=rng.uniform(-pi,pi,k);r=rng.uniform(.0,.18,k)
        x=t+r*np.sin(a)
        yy=y+r*np.cos(a)
        z=np.clip(-.009-(np.abs(yy)-2.939)*.219,-.059,-.009)
        return x,yy,z,a,p
    x,y,z,a,p=plot(35)
    k=len(x)
    h=p**.683*rng.uniform(.073,.313,k)*(.72 if red else 1.)
    w=rng.uniform(.0021,.0079,k)
    xx=-h*(.35+.428*np.sin(a))-.017
    yy=h*.64*np.cos(a)
    rows=[]
    for t,r in [(0.,1.),(.53,.691),(.936,.273),(1.,.003)]:
        spread=w*r
        base=np.stack((x+t**1.77*xx,y+t**1.92*yy,z+t*h),1)
        norm=np.stack((spread*np.cos(a),spread*np.sin(a),spread*.164),1)
        rows.extend((base+norm,base-norm))
    grid=np.stack(rows,axis=1)
    quads=(faces(4,2)[None,:,:]+8*np.arange(k)[:,None,None]).reshape(-1,4)
    index=rng.integers(0,4,k)
    blade=geometry('Sea grass',grid,quads,mats,np.repeat(index,3))
    put('Salt grass',blade,pivot,red)
    # Tiny clusters of irregular four-petal heads. The bent needle of the
    # stalk goes continuously into the face of the flower.
    x,y,z,a,p=plot(5 if red else 10)
    h=p**.892*rng.uniform(.141,.342,len(p))*(.616 if red else 1.)
    w=.0025
    base=np.stack((x,y,z),1)
    top=base+np.stack((-h*(.339+.288*np.sin(a)),h*.363*np.cos(a),h),1)
    stem=np.array([w,.0,.0])
    stalk=np.stack([base-stem,base+stem,top+stem,top-stem],1)
    rows=[stalk.reshape(-1,3)]
    ind=[np.ones(len(x),np.int32)]
    bloom=rng.integers(4,8,len(x))
    for j in range(5):
        th=a+tau*j/5
        r=rng.uniform(.0101,.027,len(x))
        dy=np.stack([.74*np.cos(th),np.sin(th),.599*np.cos(th)+rng.uniform(.13,.48,len(x))],1)*r[:,None]
        dx=np.stack([.346*np.sin(th),-.59*np.cos(th),.31*np.sin(th)],1)*r[:,None]
        shape=np.stack([top-.071*dx,top+dy-dx,top+1.214*dy+.41*dx,top+dx+.632*dy],1)
        rows.append(shape.reshape(-1,3))
        ind.append(bloom)
    grid=np.vstack(rows)
    heads=geometry('Five petals',grid,np.arange(len(grid)).reshape(-1,4),mats,np.concatenate(ind))
    put('Thrift',heads,pivot,red)

def borders(pivot,red):
    rng=np.random.default_rng(9924+red)
    aggregate(pivot,red,rng,pebbles())
    porcelain(pivot,red,rng)
    shoots(pivot,red,rng)
