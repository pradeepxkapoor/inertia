"""Capers on the ledges and a few salt-pruned trees by the tunnel."""
from metal import *
from finish import Finish
from cape import ground

SHADES=('Bark','Cypress shade','Cypress sprays','Salt olive','Mastic','Laurel')
def leaves():
    for i,(name,c) in enumerate(zip(SHADES,[(.128,.061,.026),(.019,.036,.008),(.033,.072,.016),(.128,.167,.064),(.095,.134,.026),(.048,.073,.021)])):
        f=Finish(name,c,.759)
        xyz=f.coord()
        grain=f.noise(xyz,3.36 if i else 6.1,4,.63)
        tint=f.ramp(grain,[(.181,tuple(u*.38 for u in c)),(.576,tuple(u*1.14 for u in c)),(.742,tuple(u*2.68 for u in c))])
        f.set('Base Color',tint)
        f.set('Specular IOR Level',.133)
        f.relief(f.noise(xyz,21.3,3,.55),.51,.083)
def uv(a):return v3(cos(a),sin(a),.0)
def mound(p,origin,width,height,rng,dye,n=8):
    rows=[]
    for j,t in enumerate(lin(-.15*pi,.5*pi-.02,4)):
        row=[origin+uv(a)*(rng.uniform(.634,1.23)*width*cos(t))+Z*(rng.uniform(.797,1.15)*height*sin(t))for a in circle(n)]
        rows.append(row)
    p.grid(rows,dye,closed=True,caps=True)
def cypress(p,origin,height,rng):
    top=origin+Z*height+v3(rng.uniform(-.047,.047),rng.uniform(-.034,.034),0.)*height
    p.tube([origin-Z*86.,(origin+top)*.5,top-Z*height*.18],height*.0148,'Bark',8)
    spread=rng.uniform(.082,.142)
    rings=[]
    for i in range(18):
        t=.092+.908*(i/17.)
        row=[]
        for j,a in enumerate(circle(16)):
            radial=.31+.69*ease(t,.087,.21)
            radial*=1.-ease(t,.41,1.08)
            size=spread*radial*rng.uniform(.813,1.21)
            row.append(origin.lerp(top,t)+(uv(a)*size+Z*rng.uniform(-.012,.01))*height)
        rings.append(row)
    p.grid(rings,'Cypress shade',closed=True,caps=True)
    for i in range(15):
        for j in range(12):
            a=tau*(j*.08333+rng.uniform(-.08,.076))
            root=rings[1+i][round(a*16./tau)%16]
            length=rng.uniform(.028,.087)*height
            tip=root+(uv(a)*rng.uniform(.16,.49)+Z)*length
            u=uv(a+pi*.5)
            mat=rng.choice(('Cypress shade','Cypress sprays','Cypress sprays','Laurel'))
            p.geometry([root-u*length*.31,root+u*length*.29,tip,root+uv(a)*.278*length],[(0,3,2),(3,1,2),(0,2,1)],mat)
            for k in (-1,1):
                bud=tip+.16*k*u*length
                p.geometry([root,root+u*.096*k*length,bud],[(0,1,2)],mat)

def setup(ledges):
    leaves()
    rng=random.Random(1918076)
    banks=Part('Capers and mastic','Coast')
    for x,y,z,r in ledges:
        if z<-6. or rng.random()<.139:continue
        o=v3(x,y,z)*1000.
        size=rng.uniform(.46,1.11)*r*1000.
        dye=rng.choice(SHADES[3:])
        groups=rng.randint(2,5)
        for i in range(groups):
            a=o+uv(rng.uniform(0.,tau))*size*rng.uniform(.0,.47)-Z*(.083*size)
            w=size*rng.uniform(.45,.91)
            mound(banks,a,w,w*rng.uniform(.42,1.19),rng,dye,6)
        if rng.random()<.031 and -.42<z<4.83:cypress(banks,o,rng.uniform(1210.,2480.),rng)
    banks.finish(O,sharp=76)
    trees=Part('Tunnel approach • cypresses','Coast')
    positions=[
        (55.6,5.74,3.87),(57.3,5.32,3.09),(60.3,6.23,3.67),
        (63.1,6.04,2.89),(64.7,6.38,2.04),
        (60.2,-5.74,3.92),(61.11,-5.78,2.44),
        (-66.7,10.24,3.33),(-63.77,10.13,3.92),(-62.81,10.56,2.38)]
    for x,v,h in positions:
        y,z,t=ground(x,v)
        o=v3(x,y,z-.07)*1000.
        cypress(trees,o,h*1000.,rng)
        for j in range(9):
            a=o+uv(j*2.2267)*rng.uniform(120.,674.)
            mound(trees,a,rng.uniform(143.,399.),rng.uniform(213.,424.),rng,rng.choice(SHADES[3:]),8)
    trees.finish(O,sharp=69)
