"""The air below the road. An orchard on the far side of the ravine."""
from metal import *
from finish import Finish
import sicilia as sc

# Same grid for the valley geometry and the distant light field.
GRID=((-187.,156.,313),(-170.,54.,236))

def air(f):
    # Distance haze confined to the valley. Approximate air with a blue-grey
    # in-scattered component in the distant material, leaving all foreground
    # surfaces and the airborne mechanism genuinely crisp.
    g=f.node('NewGeometry')
    h=f.node('SeparateXYZ')
    f.link(g.outputs['Position'],h,0)
    xyz=g.outputs['Position']
    z=h.outputs[2]
    depth=sc.mul(f,-.0064,z)
    cloud=f.noise(xyz,.029,5,.69,.213)
    val=sc.add(f,depth,sc.mul(f,.221,sc.sub(f,cloud,.43)))
    haze=f.ramp(val,[(0.,(.0,.0,.0)),(.31,(.033,.041,.065)),(.523,(.087,.107,.145)),(.722,(.223,.212,.206)),(1.,(.356,.316,.273))])
    f.set('Emission Color',haze)
    f.set('Emission Strength',.74)
    f.set('Specular IOR Level',.18)
def surface():
    f=Finish('Valley',(.24,.19,.17),.75)
    xyz=f.coord()
    stone=sc.tex(f,'rock_face','diff',sc.tint(f,xyz,.032),True)
    shelf=f.noise(xyz,.078,5,.67,.73)
    leaves=f.noise(xyz,.31,4,.64,1.18)
    value=f.noise(xyz,.0213,5,.68,.88)
    moss=f.ramp(shelf,[(.236,(.009,.017,.018)),(.425,(.034,.044,.036)),(.53,(.113,.107,.064)),(.611,(.167,.124,.069)),(.745,(.301,.221,.113))])
    grit=f.ramp(leaves,[(.33,(.37,.45,.57)),(.599,(1.,1.,1.)),(.731,(1.36,1.32,1.14))])
    soil=f.vec('MULTIPLY',moss,grit)
    f.set('Base Color',f.mix(soil,stone,f.ramp(value,[(.307,.06),(.731,.895)])))
    f.relief(leaves,.62,.16)
    air(f)
    f=Finish('Olives',(.059,.066,.038),.798).breakup(2.78,.122,.82,None,6.5,.116)
    air(f)

def z(x,y):
    ridge=12.*sin(.039*x+.027*y)+8.*sin(.053*x-.102*y+.2*sin(.3*y))
    cut=abs(y+.35*x+37+3.7*cos(x*.17))
    eroded=-23.*exp(-cut/8.4)
    return -74.+ridge+eroded+.126*y+1.43*cos(.298*x+.117*y)+.61*sin(.671*x-.21*y)

def build():
    surface()
    rng=random.Random(19277)
    p=Part('Olive terraces • ravine','Pass')
    rows=[]
    for y in lin(*GRID[1]):
        row=[]
        for x in lin(*GRID[0]):
            row.append(v3(x,y,z(x,y)+.51*rng.uniform(-1.,1.))*1000)
        rows.append(row)
    p.grid(rows,'Valley')
    for x in lin(-117.,132.,43):
        y=-17.-.31*x+5.1*cos(x*.127)+1.23*sin(x*.414)
        for j in range(-3,8):
            if rng.random()<.23:continue
            yy=y+4.1+j*4.6+rng.uniform(-.7,.7)
            xx=x+rng.uniform(-1.31,1.07)
            c=v3(xx,yy,z(xx,yy)+.53)*1e3
            r=rng.uniform(471.,1153.)
            if -68.<x<52.:
                p.sphere(c,(r*.83,r*.74,r*.943),'Olives',7,4)
                for i in range(rng.randint(5,8)):
                    a=rng.random()*tau
                    u=r*rng.uniform(.37,.76)
                    q=c+r*v3(cos(a)*.66,sin(a)*.66,rng.uniform(-.32,.63))
                    p.sphere(q,(u*.81,u,u*.86),'Olives',6,4)
            else:p.sphere(c,(r*.94,r,r*.91),'Olives',7,4)
    return p.finish(O).obj
