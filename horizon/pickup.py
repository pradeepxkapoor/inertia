"""The wet contact behind each running wheel.

Use distance along the carriageway as the clock. Each short burst starts
in the contact patch and falls to the road under normal gravity. A burst
travels a little laterally to one side of the tread. The time ramp that
slows the wheels therefore also slows every drop.
"""
from earth import *

def scatter(rng,material,num):
    # Smooth rounded diamonds, each large enough to cast a highlight.
    tip=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)])
    faceset=np.array([[0,2,4],[0,4,3],[0,3,5],[0,5,2],[1,2,5],[1,5,3],[1,3,4],[1,4,2]])
    offs=np.stack((rng.normal(-.006,.067,num),rng.normal(0.,.022,num),
              rng.random(num)**2.37*.181),axis=1)
    dims=rng.lognormal(np.log(.00301),.54,size=(num,1,1)).clip(.00098,.00522)
    size=dims*(1.,.9,1.24)
    pos=offs[:,None,:]+size*tip
    # Forward momentum and turbulence stretch the spray at the top.
    pos[:,:,0]-=offs[:,None,2]*1.24
    return geometry('Road mist',pos.reshape(-1,3),
        (faceset[None,:,:]+np.arange(num)[:,None,None]*6).reshape(-1,3),[material],smooth=True)

def burst(red,cloud,rig,hub,phase,rng,col):
    x,y,z=hub
    w=.074 if not red else .095
    side=1 if y>0 else -1
    if rng.random()<.39:side=-side
    edge=side*w*rng.uniform(.63,.97)
    run=rng.uniform(2.31,4.83)
    lateral=side*rng.uniform(.07,.381)
    life=run*.728/18.95
    rise=rng.uniform(.54,1.05)
    tail=rng.uniform(.883,1.12)
    patch=add('Water off the tread',cloud,col,rig)
    patch.visible_shadow=False
    patch.visible_diffuse=False
    patch.visible_glossy=True
    visible(patch,lambda f:f>=900 or (live(f) and downward(f)==red))
    loc=[];scl=[]
    for f in T:
        d=race(f,red)
        cycle=(phase+d/run)%1.
        t=clamp((cycle-.129)/.728)
        # The first and last eighths of every orbit are spent under the
        # road, so the shutter cannot draw a line across the reset.
        fade=ease(0.,.14,t)*(1.-ease(.615,1.,t))
        wet=.67+.22*sin(d*.836+1.71)+.13*sin(d*2.352-.41)
        lift=t*(1.-t)*4
        h=.5*9.81*life*life*t*(1.-t)
        if cycle<.118 or cycle>.873:h-=.214
        loc.append((x-.091-run*.728*tail*t,y+edge+lateral*t,h+.003))
        scl.append((fade*(.56+2.41*t),fade*(.71+2.06*t),fade*rise*wet*lift))
    animate(patch,'location',T,loc)
    animate(patch,'scale',T,np.maximum(.00001,scl))

def add_spray(blue,scarlet):
    col=collection('06   /   Tread spray')
    m,n=mat('Water on wet stone',(.481,.631,.681),.119,.131,.852)
    connect(m,n,'Transmission Weight',.54)
    connect(m,n,'IOR',1.336)
    connect(m,n,'Emission Color',(.461,.621,.738,1.))
    connect(m,n,'Emission Strength',.654)
    rng=np.random.default_rng(52900)
    clouds=[scatter(rng,m,74) for i in range(25)]
    for red,parts in enumerate([blue,scarlet]):
        tyres=[o for o in parts if ' / race tyre' in o.name or '710 / 19 tyre' in o.name or '35B • wheel' in o.name]
        assert len(tyres)==4
        for o in tyres:
            for j,cloud in enumerate(clouds):
                burst(red,cloud,o.parent,o.location,(j+rng.random())/len(clouds),rng,col)
