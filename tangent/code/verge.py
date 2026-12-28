"""Fine, dry seed heads on the verge catch the first light."""
from metal import *
from finish import Finish
from motion import road
from sicilia import side

def grasses():
    for name,color in (('Stipa',(.236,.139,.041)),('Stipa • dark',(.069,.068,.024)),('Stipa • straw',(.441,.289,.108))):
        f=Finish(name,color,.672)
        f.set('Sheen Weight',.18).set('Sheen Roughness',.57)
    rng=random.Random(807)
    p=Part('Stipa • seeds in the verge','Pass')
    def clump(d,s,r,width,h):
        center=road(d,r*s)
        for k in range(rng.randint(22,41)):
            a=rng.uniform(-pi,pi)
            v=v3(cos(a),sin(a),0)
            q=v.cross(Z)
            origin=center+v*(width*rng.random()**.67)-Z*51
            scale=h*rng.uniform(.51,1.1)
            leaning=X*(-.17*scale)+v*(scale*rng.uniform(.01,.697))
            thin=rng.uniform(1.31,3.16)
            leaf=[]
            c=rng.uniform(-.39,.56)
            m=origin+Z*scale
            bend=rng.uniform(-.46,-.12)
            for u in (0,.36,.62,.83,.97,1.):
                spine=origin+Z*scale*(u+bend*u**3)+leaning*u*u
                edge=(q+v*(u-.53)*c)*thin*(1-u**2.57)
                leaf.append([spine-edge,spine+edge])
            p.grid(leaf,rng.choice(('Stipa','Stipa • dark','Stipa • dark','Stipa • straw')))
        for k in range(rng.randint(4,11)):
            q=rng.uniform(-pi,pi)
            v=v3(cos(q),sin(q),0)
            origin=center+v*(width*rng.random()*.823)-Z*52
            head=origin+v*rng.uniform(14.,68.)+Z*h*rng.uniform(.84,1.39)-X*h*.16
            knee=origin.lerp(head,.61)+X*18+v*9.
            vec=(head-knee).normalized()
            p.tube([origin,knee,head],[1.01,.821,.69],'Stipa',4,caps=False)
            c=head+vec*rng.uniform(42.,72.)
            mid=head.lerp(c,.56)
            p.tube([head,mid,c],[1.31,3.6,.21],'Stipa • straw',5,caps=False)
            n=v.cross(vec)
            for sideIndex in (-1,1):
                a=head.lerp(mid,.51)
                e=c+n*sideIndex*rng.uniform(3.,11.7)+vec*rng.uniform(3.41,25.41)
                p.grid([[a,a+n*1.21],[mid,e],[e-vec*3.9,e]],'Stipa • straw')
    for s in (-1,1):
        for _ in range(97 if s==1 else 48):
            d=rng.uniform((-45800 if s==1 else -5311),16200)
            size=rng.uniform(.51,1.24)
            for j in range(rng.randint(1,3)):
                x=d+rng.uniform(-318,310)
                y=side(x,s)+rng.uniform(41,385 if s==1 else 196)
                clump(x,s,y,rng.uniform(34.,101.)*size,rng.uniform(127.,353.)*size)
    p.finish(O,sharp=0)
