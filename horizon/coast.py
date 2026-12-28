"""A carved headland and two further contours of the range. All irregularities
are in the geometry. The material supplies detail at scales below a handspan.
"""
from core import *

def noise2(x,y,seed):
    """Bounded cubic lattice noise on a pair of equal-shaped arrays."""
    p=np.random.default_rng(seed).uniform(-1.,1.,(256,256))
    i=np.floor(x).astype(np.int32)
    j=np.floor(y).astype(np.int32)
    a=x-i;b=y-j
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    i=i%255;j=j%255
    return (1-b)*((1-a)*p[i,j]+a*p[i+1,j])+b*((1-a)*p[i,j+1]+a*p[i+1,j+1])

def ridge(red,index,side,depth):
    """Sea stacks carved out of a single tilted sedimentary shelf."""
    random_seed=482+(672 if red else 1)+13*index+24*int(side>0)
    def n(s,t,j):return noise2(s,t,j+random_seed)
    if index==0:
        u=np.concatenate([np.linspace(2.,34.,416,endpoint=False),np.linspace(34.,61.,134,endpoint=False),np.linspace(61.,139.,163)])
        v=np.concatenate([np.linspace(-17.,-2.,37,endpoint=False),np.linspace(-2.,3.,77,endpoint=False),np.linspace(3.,34.,59)])
    elif index==1:
        u=np.linspace(6.6,199.,391);v=np.linspace(-16.,31.,117)
    else:
        u=np.linspace(14.,335.,327);v=np.linspace(-32.,51.,115)
    x,y=np.meshgrid(u,v,indexing='ij')
    scale=1.43**index
    # Bilateral negative space where the cars meet. Offshore rocks stand
    # in front of the second contour and divide the horizon unequally.
    branch=side*(-1 if red else 1)
    step=(5.66 if branch<0 else 7.72)*scale
    shore=np.tanh((x-step*1.01)/(.92*scale))*.5+.5
    inland=np.clip((x-step)/(scale*21.),0,1.)
    inland=inland*inland*(3-2*inland)
    falloff=np.clip((y+17)*.218,0,1.)
    r1=n(x*.063,y*.071,1)
    r2=n(x*.148,y*.257,2)
    yy=y+3.51*r1+1.127*r2+.45*n(x*.703,y*.745,3)+.144*n(x*1.713,y*2.02,4)
    warp=x+2.56*r2+.51*n(x*.672,y*.68,5)+.184*n(x*1.337,y*1.688,6)
    scale_x=(.144,.084,.039)[index]
    structure=1.19*n(warp*scale_x,y*.099,8)+.63*n(warp*.302,yy*.18,9)+.221*n(x*.977,y*.44,10)
    platform=np.tanh((structure*.452+yy*(.21/scale)+.5)*3.)*.5+.5
    spine=1.78*inland+structure
    channel=1.-.49*np.clip(3.12*np.exp(-np.square((x/scale-14.-2*branch)/2.328)),0,1.)
    if index>0:channel=.88
    h=(10.+7.8*inland+np.where(branch<0,2.8,1.2)+2.54*spine)*channel
    if index>0:h=(9.4+9.882*inland+3.66*spine)*scale
    bend=(1.-.78*np.clip((yy-18)/22,0,1))
    trim=.32*n(x*.82,y*.553,15)+.16*n(x*1.976,y*1.78,16)+.097*n(x*4.633,y*4.883,17)
    # Folded benches of dark and weathered strata.
    raw=-16.8+(h+2.84)*platform*falloff*shore*bend+trim
    raw+=r1*1.02+r2*.67+1.135*np.sin(.056*warp+.51*yy)*inland
    raw=np.minimum(raw,(-1.92+1.58*structure+scale*10.71*inland)*scale+index*.451)
    z=raw-.16*np.sin(raw*5.675+.21*x+.12*y)+.113*n(x*3.14,y*3.61,19)
    z=np.where(z<-11.3,-11.3+(z+11.3)*4,z)
    z[[0,-1],:]=-77.
    z[:,[0,-1]]=-77.
    # Physical overhang and the fine crackle of the lateral face.
    shear=(.164*n(y*.44,z*.618,20)+.108*n(x*1.6,z*1.27,21)+.044*n(x*3.92,z*3.17,22))
    lateral=.54*n(x*.551,z*.491,23)+.184*n(x*1.421,z*.722,24)+.104*n(x*4.4,z*2.92,25)
    bank=depth+1.17*r1+3.24*n(x*.102,y*.0021,26)+5.64*np.sin(x*.042+1.32*side)
    X=(x+.081*z+.08*y+shear)*side
    Y=y+bank+lateral
    # Keep distant rocks clear of the sightline to the duelling powertrains.
    # An open channel between worlds. Cut deeply through rock at
    # the horizon, roll back the distant cliffs to keep both valleys legible.
    az=(x+1.48*structure)/(Y+16.)
    outcrop=.5+.5*np.tanh((az-.48-.07*branch)*3.45)
    crags=1.52*n(x*.102,y*.106,63)+1.14*n(x*.22,y*.29,64)
    shoulder=-6.92+.013*Y+(14.1*scale+3.67*branch)*outcrop
    height=shoulder-.04*Y+2.24*structure+.47*crags+1.711*r1+.92*r2
    if index==0:
        height-=1.33
        height+=2.33*np.sin(x*.182+1.79*branch)
    surface=height-1.036*np.abs(n(x*.464,yy*.422,66))+.82*trim
    # Soft minimum and fractured terrace cuts.
    Z=np.minimum(z,surface)-.34*np.maximum(0.,1-np.abs(z-surface)/1.36)**2
    Z+=.167*np.sin(Z*3.285+.11*x-.073*y)+.21*trim
    # Drop the edge below the sea gradually. A sheer polygon at the
    # end of the grid would read as a straight curtain on a long lens.
    lip=np.minimum(x-u[0],u[-1]-x)
    lip=np.minimum(lip,np.minimum(y-v[0],v[-1]-y))
    setback=np.minimum(1.,np.maximum(0.,lip/(3.4+2.*index)))
    Z-=np.square(1.-setback)*(np.maximum(0.,Z+17.)+1.4)
    Z[0,:]=-64.;Z[-1,:]=-64.;Z[:,[0,-1]]=-64.
    grid=np.stack([X,Y,Z],-1)
    polys=faces(*x.shape)
    if side<0:polys=polys[:,::-1]
    return grid.reshape(-1,3),polys

def terrain(red):
    co=[];ps=[];count=0
    for i,d in enumerate((33.+5.3*red,78.+14.*red,159.+7.4*red)):
        for side in (-1.,1.):
            grid,faceset=ridge(red,i,side,d)
            co.append(grid);ps.append(faceset+count)
            count+=len(grid)
    # Return the headland round both ends of the channel. These surfaces
    # break the skyline behind the long bonnet lens and final rear tracking.
    for direction in (-1.,1.):
        for side in (-1.,1.):
            grid,faceset=ridge(not red,1,side,63.)
            X,Y,Z=grid.T
            depth=np.abs(X);rise=np.tanh(np.maximum(0.,depth-9.)/37.)
            xx=direction*(Y*.922+46.+9.16*np.sin(X*.057+side))
            yy=-direction*(X*.812+direction*5.)
            # Recesses carved into a sequence of sea stacks. Closer
            # shelves stop before reaching the opposite lane.
            peak=noise2(X*.051,Y*.066,832+31*red+int(side))
            spine=noise2(X*.227,Y*.145,789+int(direction))
            zz=Z*(.67+.13*peak)+(10.7+6.3*peak)*rise-3.03+1.8*np.sin(X*.188)+1.03*spine
            xx+=peak+spine*.37
            co.append(np.stack([xx,yy,zz],axis=1))
            ps.append(faceset+count)
            count+=len(grid)
    return np.concatenate(co),np.concatenate(ps)
