"""Warm ceramic body, mineral greys and a single colour of marking dye.
Studio illumination is evaluated in world space. No textures or plates.
"""
import math
import numpy as np
from numba import njit, prange
from projection import KEY, EDGE, CENTRE

# Diffuse RGB, reflected light, reflected colour, highlight spread, fine grain
STOCK=np.array([
    (.026,.027,.029, .21,.72,.22,.037),  # dark steel
    (.094,.093,.082, .723,.39,.112,.026),# metallic shell
    (.046,.050,.057, .453,.36,.173,.038),# sheet reverse
    (.023,.028,.032, .97,.07,.039,.012), # forged chrome
    (.058,.061,.063, .76,.12,.115,.025), # turned or cast alloy
    (.0062,.0067,.0081,.033,.04,.38,.116),# rubber
    (.49,.018,.003,  .139,.83,.112,.012),# vermilion
    (.144,.071,.028, .63,.83,.12,.044),  # copper and wood
    (.001,.001,.001, .006,.0,.52,.03),   # black
    (.025,.004,.002, .076,.17,.239,.036),# worn leather
    (.342,.267,.211, .67,.43,.099,.015), # station pencils
    (.11,.125,.149,  .36,.1,.132,.015),  # long fairing lines
    (.175,.154,.127, .666,.39,.139,.02), # trellis
    (.005,.006,.007, .08,.12,.226,.029), # black enamel
    (.003,.004,.005, .05,.08,.07,.005),  # window
    (.087,.092,.096, .93,.09,.072,.01),  # sliding shaft
],np.float64)

def disc(n,power):
    a=np.arange(n,dtype=float)
    angle=2.399963229728653*a+.628
    r=((a+.5)/n)**power
    return np.stack((np.cos(angle)*r,np.sin(angle)*r),axis=1)
AO=disc(24,2.1)
TAPS=disc(13,.5)

@njit(cache=True,fastmath=True,inline='always')
def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3.-2.*x)


@njit(cache=True,fastmath=True,inline='always')
def falloff(x):return 1./(1.+x*x)

@njit(cache=True,fastmath=True,inline='always')
def cloud(x,y):
    v=1./(1.+x*x+y*y)
    return v*v

@njit(cache=True,fastmath=True,inline='always')
def frac_hash(x,y,time):
    a=(x*374761393+y*668265263+time*362973115)&0xffffffff
    a=((a^(a>>13))*1274126177)&0xffffffff
    return ((a^(a>>16))&0xffff)*(1./65536.)-.5

@njit(cache=True,fastmath=True)
def obscurance(dep,view,i,j,depth,xv,yv,focal,nx,ny,nz):
    """Two-scale horizon term for recesses and the hubs."""
    ax=nx*view[0,0]+ny*view[0,1]+nz*view[0,2]
    ay=nx*view[1,0]+ny*view[1,1]+nz*view[1,2]
    az=nx*view[2,0]+ny*view[2,1]+nz*view[2,2]
    h,w=dep.shape
    r=.097*focal/depth
    term=0.
    # A fixed low-discrepancy kernel, shared from frame to frame.
    for t in range(len(AO)):
        xx=i+round(AO[t,0]*r)
        yy=j+round(AO[t,1]*r)
        if xx<0 or xx>=w or yy<0 or yy>=h:continue
        value=dep[yy,xx]
        if value==0.:continue
        sd=1./value
        dz=sd-depth
        if abs(dz)>.16:continue
        dx=sd*(xx-i)/focal+xv*dz
        dy=sd*(yy-j)/focal+yv*dz
        l2=dx*dx+dy*dy+dz*dz
        if l2<1e-7:continue
        term+=max(0.,(ax*dx+ay*dy+az*dz-.00042)/math.sqrt(l2)-.07)/(1.+105.*l2)
    return max(.23,1.-term*.12)

@njit(cache=True,fastmath=True)
def shadow_test(tex,M,x,y,z,cosine):
    h,w=tex.shape
    s=w/5.16
    x-=CENTRE[0];y-=CENTRE[1];z-=CENTRE[2]
    u=.5*(w-1)+s*(x*M[0,0]+y*M[0,1]+z*M[0,2])
    v=.5*(h-1)+s*(x*M[1,0]+y*M[1,1]+z*M[1,2])
    if u<14 or v<14 or u>w-15 or v>h-15:return 1.
    d=3.+x*M[2,0]+y*M[2,1]+z*M[2,2]
    c=tex[round(v),round(u)]
    # Soft edge grows away from the blocker. No temporal jitter.
    rho=1.8+min(9.,max(0.,(c-d)*s*.086))
    bias=(.77+.86*(1.-cosine))*(1.+.94*rho)/s
    variance=0.
    for k in range(len(TAPS)):
        z1=tex[round(v+TAPS[k,1]*rho),round(u+TAPS[k,0]*rho)]
        variance+=smooth((z1-d-bias)*300.)
    return 1.-variance/len(TAPS)

@njit(cache=True,fastmath=True)
def reflectors(rx,ry,rz,x,y,z,spread):
    """Reflections of the long side silk, a narrow overhead, two kickers
    and negative fill. Black breaks between the sources describe curvature.
    """
    # Finite studio radius gives a long, slow parallax on the body.
    u=rx+.096*x
    v=ry+.093*y
    w=rz+.103*(z-.59)
    t=spread
    sky=.001+.043*smooth((w-.17)/.69)+.011*smooth((-w-.24)/.4)
    floor=(.006+.027*smooth((w+.85)/.7))*smooth((-w+.03)/(.16+t))
    wrap=1./(1.+7.*t)
    # Thin ivory strip stretching away at a slight rake on the exhaust side.
    side_gate=smooth((-v+.01)/(.27+t))
    width=.043+.67*t
    stroke=.31+.69*falloff((u-.11)/.53)
    side=((3.56*wrap)*falloff((w+.69*v-.073*u)/width)**2
          +.46*falloff((w+1.19*v-.067*u)/(.22+t))**2)*side_gate*stroke
    # A long black break, with a very low skimming source.
    eye_gate=smooth((-v+.15)/(.44+t))
    strip=1.46*wrap*falloff((w-.115*v+.042*u)/(.013+.44*t))**2*eye_gate*(.22+.78*falloff((u+.15)/.35))
    ceiling=1.11*falloff((v-.275*w+.14*u)/(.19+t))**2*smooth((w-.39)/(.44+t))*(.46+.54*falloff((u+.33)/.37))
    narrow=4.6*wrap*falloff((v-.944*w+.19*u)/(.037+.81*t))**2*smooth((w-.05)/(.35+t))
    far=(5.36*wrap*falloff((w-.28*v-.06*u)/(.034+.87*t))**2+.428*falloff((w-.61*v)/(.21+t))**2)*smooth((v-.11)/(.35+t))
    far*=.16+.84*falloff((u-.19)/.66)
    end_a=3.81*wrap*falloff((v-.16*u)/(.07+t))**2*smooth((u-.49)/.48)
    end_b=4.65*wrap*falloff((v+.42*u)/(.072+t))**2*smooth((-u-.29)/.56)*smooth((w+.525)/.42)
    # Narrow floor return, below the black flag.
    strip+=.44*wrap*falloff((w-.985*v+.13*u)/(.041+t))**2*eye_gate
    return (sky+floor+side+strip+ceiling+narrow+far+end_a+end_b,
            side+ceiling*.74+end_b,
            far+narrow+sky*.4+end_a)

@njit(cache=True,fastmath=True)
def slab(x,y,time):
    """A satin, dark floor. Four compact tyre contacts and the broader car shadow."""
    # The back wall is just outside the lens. A pool of light falls behind the car.
    rear=cloud((x+.48)*.235,(y-2.25)*.28)
    side=cloud((x-1.29)*.491,(y+.99)*.4)
    low=cloud((x+1.49)*.525,(y+1.27)*.41)
    key=.84+.28*smooth((x+.44*y+1.35)/2.18)
    ground=.00117+(.021*rear+.0067*side+.0045*low)*key
    ax=abs(x)-1.185
    ay=abs(y)-(.665 if x>0 else .69)
    c1=cloud(ax*5.6,ay*6.3)
    c2=cloud(ax*2.24,ay*2.8)
    c3=cloud(ax*8.6,max(0.,abs(ay)-.065)*34.)
    area=cloud((x+.13)*.473,y*.89)
    close=cloud((x+.08)*.617,y*1.28)
    body=smooth((time-53.)/49.)
    shadow=(1.-.41*c2)*(1.-.48*c1)*(1.-.94*c3)*(1.-(.382+.37*body)*area)*(1.-(.41+.25*body)*close)
    g=ground*shadow
    return .769*g,.93*g,1.103*g

@njit(cache=True,fastmath=True)
def enamel(material,group,x,y,z,d,nx,ny,nz,vx,vy,vz,ao,keymap,edgemap,visibility,grain):
    cosine=nx*vx+ny*vy+nz*vz
    if cosine<0.:
        nx=-nx;ny=-ny;nz=-nz;cosine=-cosine
    dk=nx*KEY[2,0]+ny*KEY[2,1]+nz*KEY[2,2]
    de=nx*EDGE[2,0]+ny*EDGE[2,1]+nz*EDGE[2,2]
    # The forming pencils are untarnished until they pass under the metal.
    key=shadow_test(keymap,KEY,x,y,z,max(0.,dk)) if dk>-.25 else .25
    edge=shadow_test(edgemap,EDGE,x,y,z,max(0.,de)) if de>-.25 else .25
    # Give polished suspension, the spoke wires and their splined nuts a
    # sliver of the low side card even deep inside the shadowed rim.
    if material==3 and group==0:
        visibility=.47+.53*visibility
        ao=.27+.73*ao
    fill=.13+.081*nz+.026*(1.-nz*nz)+.021*nx
    k=.91*max(0.,dk+.07)*(.12+.88*key)
    e=1.14*max(0.,de+.12)*(.16+.84*edge)
    level=max(.11,fill+k+e)
    direct=(fill*(.09+.91*visibility)+k*(.22+.78*visibility)+e*(.22+.78*visibility))*ao*(1.+grain*STOCK[material,6])
    rx,ry,rz=2.*cosine*nx-vx,2.*cosine*ny-vy,2.*cosine*nz-vz
    f=(1.-min(1.,cosine))**4
    all_light,warm,cold=reflectors(rx,ry,rz,x,y,z,STOCK[material,5])
    strength=STOCK[material,3]
    base=(strength*(.79+.21*cosine)+(1.-strength)*f*.56)
    mask=.46+.26*key+.28*edge
    if material in (1,2):
        bounce=smooth((z-.665)*4.)
        mask*=1.-bounce*(.15+.18*(1.-key)+.36*(1.-edge))
    spec=all_light*base*ao*mask
    spec*=.47+.53*smooth((z-.01)/.42)
    spec*=.077+.923*visibility
    spec*=1.+grain*STOCK[material,6]*.71
    red,green,blue=STOCK[material,0],STOCK[material,1],STOCK[material,2]
    chroma=STOCK[material,4]*(1.-.57*f)
    silk=(warm-cold)*base*.052*ao*(.067+.933*visibility)*mask
    delta=(k-e)*direct*.039/level
    R=red*(direct+delta)+spec+silk
    G=green*direct+spec*(1.-chroma+chroma*green/red)
    B=blue*(direct-1.27*delta)+spec*(1.-chroma+chroma*blue/red)-silk*1.44
    if material==3 and group==0:
        # The cast spinner is broader and needs a much darker relief than the wire.
        radius=(abs(x)-1.185)**2+(z-(.346 if x>0. else .368))**2
        contrast=.24+.76*smooth((radius-.0024)/.002)
        line=contrast*(.022+.103*smooth((nz+.46)/1.22))
        R+=line;G+=line*.988;B+=line*.93
    if material==15:
        stripe=.034+.137*falloff((rz-.22)*4.2)
        R+=stripe;G+=stripe*.97;B+=stripe*.89
    if group>=3:
        if group==3:R,G,B=R+.082,G+.072,B+.059
        else:R,G,B=R*.82,G*.84,B*.87
        dye=1.-smooth((d-.059)*29.)
    elif group==1:
        dye=1.-smooth((d-.0095)*215.)
    else:dye=0.
    if dye>0.:
        # A fresh stroke at the advancing edge; no emissive halo.
        R=R*(1.-dye)+dye*(.87+.23*max(0.,nz)+.11*spec)
        G=G*(1.-dye)+dye*(.036+.021*max(0.,nz)+.037*spec)
        B=B*(1.-dye)+dye*(.004+.007*max(0.,nz)+.029*spec)
    return R,G,B

@njit(cache=True,fastmath=True,nogil=True,parallel=True)
def illuminate(world,tri,material,family,dep,face,uv,eye,view,focal,key,edge,time,atlas,sheet,blade,mirror,jitter):
    h,w=dep.shape
    rgb=np.empty((h,w,3),np.float32)
    for j in prange(h):
        yv=(j-.5*(h-1)-jitter[1])/focal
        for i in range(w):
            xv=(i-.5*(w-1)-jitter[0])/focal
            dx=xv*view[0,0]+yv*view[1,0]+view[2,0]
            dy=xv*view[0,1]+yv*view[1,1]+view[2,1]
            dz=xv*view[0,2]+yv*view[1,2]+view[2,2]
            fdep=1./max(1.e-7,dep[j,i])
            floor=eye[2]/max(.000001,-dz)
            if mirror and (fdep>60. or dz<0. or fdep*dz+eye[2]<.0):
                r,g,b=0.,0.,0.
            elif not mirror and fdep>=floor:
                r,g,b=slab(eye[0]+floor*dx,eye[1]+floor*dy,time)
                # Leave the shared depth map read-only during obscurance sampling.
            else:
                x,y,z=eye[0]+fdep*dx,eye[1]+fdep*dy,eye[2]+fdep*dz
                t=face[j,i]
                a,c,e=tri[t,0],tri[t,1],tri[t,2]
                wc,we=uv[j,i,0],uv[j,i,1]
                wa=1.-wc-we
                nx=wa*world[a,3]+wc*world[c,3]+we*world[e,3]
                ny=wa*world[a,4]+wc*world[c,4]+we*world[e,4]
                nz=wa*world[a,5]+wc*world[c,5]+we*world[e,5]
                d=wa*world[a,6]+wc*world[c,6]+we*world[e,6]
                k=1./math.sqrt(max(.0000001,nx*nx+ny*ny+nz*nz))
                side=1 if nx*dx+ny*dy+nz*dz>0. else 0
                if side:k=-k
                nx*=k;ny*=k;nz*=k
                inv=-1./math.sqrt(1.+xv*xv+yv*yv)
                ao=obscurance(dep,view,i,j,fdep,xv,yv,focal,nx,ny,nz)
                grain=frac_hash(i,j,time)
                group=family[t]
                vis=1.
                if group<3:
                    fitted=wa*atlas[a,1,side]+wc*atlas[c,1,side]+we*atlas[e,1,side]
                    opened=wa*atlas[a,2,side]+wc*atlas[c,2,side]+we*atlas[e,2,side]
                    vis=fitted*(1.-blade)+opened*blade
                    if group==0:
                        present=smooth((x+.32*(z-.45)-.11*y-sheet+.12)*2.75)
                        bare=wa*atlas[a,0,side]+wc*atlas[c,0,side]+we*atlas[e,0,side]
                        vis=bare*(1.-present)+vis*present
                    vis=min(1.,vis*.00425)
                r,g,b=enamel(material[t],group,x,y,z,d,nx,ny,nz,dx*inv,dy*inv,dz*inv,ao,key,edge,vis,grain)
            rgb[j,i,0]=r
            rgb[j,i,1]=g
            rgb[j,i,2]=b
    return rgb
