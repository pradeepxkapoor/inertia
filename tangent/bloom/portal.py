"""The vaulted end of the road, built in station, width and height."""
from metal import *
from finish import Finish
from cape import grid,tex,scale,tint,grey,add,mul,sub

def walls():
    for i,c in enumerate(((.681,.571,.395),(.568,.414,.287),(.479,.397,.289),(.797,.719,.537),(.277,.214,.149),(.081,.072,.064))):
        f=Finish('Ashlar '+str(i),c,.747)
        xyz=f.coord()
        chalk=tex(f,'cliff_side','diff',scale(f,xyz,.373),True)
        patch=f.noise(xyz,1.23,5,.67,.18)
        water=f.noise(tint(f,xyz,(4.63,5.46,.18)),1.1,4,.72)
        vein=f.ramp(f.mix(patch,water,.49),[(.22,.69),(.39,1.37),(.67,2.12)])
        stone=tint(f,f.mix(grey(f,chalk),chalk,.25),c)
        f.set('Base Color',scale(f,tint(f,stone,vein),1.64 if i<4 else .82))
        f.set('Specular IOR Level',.196)
        f.relief(f.mix(chalk,water,.39),.39,.061)
def vault(origin,phi):
    walls()
    rng=random.Random(78411)
    d=v3(cos(phi),sin(phi),.0)
    n=Z.cross(d)
    import photo
    photo.lamp('Faded stone • return',origin-d*13.-n*6.+Z*9.,
               origin-d*6.+Z*2.6,2390.,(1.,.87,.684),7.3,3.6)
    photo.lamp('Reflected sea • tunnel',origin-d*7.67+Z*1.04,
               origin-d*3.+Z*2.9,344.,(.69,.78,1.),3.88,.962)
    def at(s,v,z):return (origin+d*s+n*v+Z*z)*1000.
    def block(s,v,z,l,w,h,key,b=.019):
        p.box(at(s,v,z),(l*1000.,w*1000.,h*1000.),'Ashlar '+str(key),b*1000.,R(phi))
    p=Part('The last tunnel • stonework','Coast')
    r=2.628
    ha=1.77
    a=-6.24
    def tunnel(s,t,h):return at(s,sin(t)*h,ha+cos(t)*h)
    # Visible stone voussoirs. A mortar backing closes the fine joints.
    back=[[tunnel(front,k,h) for k in lin(-pi*.5,pi*.5,105)] for front,h in (
       (a+.47,r+.084),(a+.081,r+.084),(a+.081,r+1.37),(a+.72,r+1.37))]
    p.grid(back,'Ashlar 4',loop=True)
    count=21
    for i in range(count):
        top=.617+rng.uniform(-.019,.023)
        face=a-rng.uniform(.0,.043)
        if i==count//2:face-=.121;top+=.192
        t0=-pi*.5+pi*(i+.033)/count
        t1=-pi*.5+pi*(i+.967)/count
        rows=[]
        for s,h in ((a+.727,r),(face+.032,r),(face,r+.037),(face,r+top-.034),(face+.047,r+top),(a+.727,r+top)):
            row=[tunnel(s,t,h) for t in lin(t0,t1,4)]
            rows.append(row)
        p.grid(rows,'Ashlar '+str(rng.choice([0,0,1,2,3])),loop=True,sm=False)
        for j,m in ((0,False),(-1,True)):
            p.geometry([q[j]for q in rows],[tuple(reversed(range(6))) if m else tuple(range(6))],'Ashlar 2',False)
    block(a+2.7,0.,-9.99,5.74,2.*r+2.78,19.89,2)
    for side in (-1,1):
        block(a+.426,(r+.414)*side,.87,.71,.697,1.85,4)
        for i in range(5):
            block(a+.191,(r+.373)*side,i*.329+.165,.58,.771,.318,rng.choice((0,2,3)))
        block(a+.17,(r+.418)*side,1.673,.684,1.02,.171,3)
        # A flared rubble abutment straight down to the waterline. Build
        # each exposed course up to the spring of the round arch.
        block(a+3.5,(r+1.80)*side,-7.20,6.4,3.48,24.61,4)
        for i in range(19):
            hi=(i-5)*.397
            lo=hi-.398
            if lo<ha:start=r+.714
            elif lo<ha+r+.59:
                start=sqrt(max(.0,(r+.59)**2-(lo-ha)**2))
            else:start=.0
            end=6.21-.109*lo
            while start<end-.034:
                width=min(rng.uniform(.67,1.524),end-start)
                block(a+.501+rng.uniform(.0,.061),(start+width*.5)*side,
                      .5*(lo+hi),.836,width-.016,.38,rng.choice((0,1,2,2,3)))
                start+=width
        # Thick piers recede in shallow steps with each course.
        for j in range(15):
            block(a+.087,(r+1.129)*side,.372*j-.334,.89-j*.026,
                  1.06-.021*j,.352,rng.choice((0,0,1,2,3)))
        block(a+.073,(r+1.129)*side,1.668,1.01,1.19,.211,3)
        block(a+.056,(r+1.129)*side,4.946,.85,1.14,.204,3)
        # Receding curbs and lining.
        block(a+7.91,(r+.241)*side,.75,16.1,.52,2.13,5)
        block(a+7.94,(r-.107)*side,.093,16.13,.213,.191,1)
    p.grid([[tunnel(s,t,r+.013) for t in lin(-pi*.5,pi*.5,72)]for s in lin(a+.57,a+19.,7)],'Ashlar 5')
    for j in range(2):
        frac=j*.37
        block(a+.91,.0,5.34+frac,1.58,11.06,.37,2)
    block(a+.37,.0,5.19,1.11,11.39,.163,3)
    block(a+.37,.0,5.34,.99,11.27,.16,1)
    block(a+.44,.0,5.833,.89,11.19,.146,0)
    # Obscured elbow well past the entrance.
    block(a+15.16,.0,2.63,.73,7.14,7.77,5)
    p.finish(O)
