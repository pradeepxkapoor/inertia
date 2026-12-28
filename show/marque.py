"""Optical titles, composites and the cut lists for four theatrical films."""
from frames import *

@lru_cache(maxsize=4)
def base(dark=True):
    a,b=np.ogrid[-1:1:H*1j,-1:1:W*1j]
    v=np.maximum(0,1.-.54*a*a-.6*b*b)
    return tint((v*255).astype('uint8'),(4,3,3) if dark else (201,217,225),
                (18,17,15) if dark else (227,236,245))

def grain(pic,n,level=.0014):
    # The outer frame is held black. Stock has fine grain only on title cards.
    g=np.random.default_rng(n+1159).standard_normal(pic.shape[:2],dtype='f')*level*255.
    return np.clip(pic.astype('f')+g[:,:,None]+.5,0,255).astype('uint8')

def sweep(a,b,t,slope=-.19,feather=30.,guide=None):
    if t<=0:return a
    if t>=1:return b
    h,w=a.shape[:2]
    y,x=np.ogrid[-h*.5:h*.5:h*1j,0:w:w*1j]
    margin=abs(slope)*h*.5+feather
    d=x-slope*y-(t*(w+2*margin)-margin)
    ramp=np.clip(.5-d/feather,0,1).astype('f')
    pic=alpha(a,b,ramp)
    if guide:
        left=t*(w+2*margin)-margin
        line(pic,(left-h*slope*.5,0),(left+h*slope*.5,h),guide,3)
    return pic

def optical_title(art,mark,x,y,t,col=IVORY,end=1.):
    # A ruled travelling exposure, preceded by a narrow outline. No scaling.
    h,w=mark.shape
    pos=clamp(t)*(w+220)-60
    if t<1.:
        bias=np.linspace(-36,36,h,dtype='f')[:,None]
        beyond=pos-np.arange(w,dtype='f')[None,:]-bias
        matte=np.clip(beyond/55.,0.,1.)
        trace=np.clip((beyond+200)/108.,0.,1.)
        strokeMask=stroke(mark,max(1,round(h/135)))
        mark=np.maximum(mark*matte,strokeMask*trace*.93).astype('uint8')
    stamp(art,mark,x,y,col,align='center',opacity=end)
    return art

def crest(pic,x,y,w):
    bars(pic,x,y,w,(97,160,246))
    line(pic,(x-3,y+w+6),(x+w*1.6,y+w+6),IVORY,2)

def endcard(film,n,frames):
    page=base().copy()
    if film=='pair':
        m=lettering('INERTIA',189,880,125,-3,.193,1450)
        optical_title(page,m,960,419,smooth(n/16))
        e=smooth((n-9)/9)
        label(page,'TANGENT',604,686,20,IVORY,'center',e,7)
        label(page,'THE BRAKING DISTANCE',1175,686,20,IVORY,'center',e,7)
        if e>.05:
            col=tuple(round(193*e) for _ in range(3))
            line(page,(828,678),(815,712),col,2)
        crest(page,928,310,40)
    else:
        b=film==B
        m=lettering(NAMES[film],142 if b else 182,860,72 if b else 115,
                    -1 if b else -4,.157,1684 if b else 1480)
        optical_title(page,m,960,446 if b else 427,smooth(n/13))
        r=smooth((n-4)/12)
        label(page,CARS[film]+'   /   NO. '+SERIAL[film],960,676,20,IVORY,'center',r,6)
        bars(page,929,316,39,COL[film])
    return grain(cv.convertScaleAbs(page,alpha=smooth((frames-1-n)/14)*smooth((n+1)/4)),n,.0017)

def nameplate(P,film,f,n,length):
    # Slipping the title behind the car depends on its moving coverage pass.
    plate=P.picture(film,f)
    coverage=P.layers(film,f)[3].astype('f')/255.
    coverage=cv.GaussianBlur(coverage,(5,5),.76)
    b=film==B
    source=plate.copy()
    m=lettering(NAMES[film],176 if b else 256,875,69 if b else 108,-.8 if b else -5.6,.132,1784)
    p=smooth(n/12)
    opacity=.96*smooth((length-1-n)/8)
    y=(38 if b else 26)+round(30*(1.-ease(n/length)))
    optical_title(plate,m,960,y,p,IVORY,opacity)
    plate=alpha(plate,source,coverage)
    return screen(plate)

def number(P,film,n,length):
    b=film==B
    p=n/(length-1)
    photo=P.hold(film,84 if b else 91)
    if b:
        image=crop(photo,.399-.05*p,.525+.026*p,.403-.084*p,1920,1080)
    else:
        image=crop(photo,.565+.04*p,.455,.64-.095*p,1920,1080)
    img=base().copy()
    label(img,CARS[film],960,854,21,IVORY,'center',smooth(n/7),7)
    m=lettering(SERIAL[film],584,900,116,-32,.11,1240 if b else 1400)
    # Paint and specular reflections move inside the race number.
    image=cv.addWeighted(image,1.11,ink(IVORY),.055,0.)
    optical_title(img,m,960,187,smooth((n+3)/12),image)
    a=m.shape[1]
    stamp(img,stroke(m,1),960,187,IVORY,'center',.38*smooth(n/9))
    line(img,(952,796),(970,796),COL[film],5)
    return grain(img,n)

def twin(P,n):
    # The two shots meet on a cut, each on the same forward wheel.
    t=n/35
    a=P.picture(T,411+n,2560);b=P.picture(B,430+n,2560)
    x=crop(a,.57,.44,.72,1920,405)
    y=crop(b,.48,.52,.72,1920,405)
    out=np.vstack((x,y))
    out[403:407]=0
    return screen(out)

def aperture(P,film,n,dur):
    t=ease(n/(dur-1))
    # At 8K these tracks remain above delivery pixel density throughout.
    if film==T:
        photo=P.hold(T,308)
        x,y,width=.337+.136*t,.30+.14*t,.312+.087*t
    else:
        photo=P.hold(B,454)
        x,y,width=.532+.058*t,.596-.083*t,.275+.09*t
    return screen(crop(photo,x,y,width))

def sequence(P,spec,at,full=False):
    start,stop,mode,film,first=spec
    n=at-start;f=first+n;length=stop-start
    if mode=='film':out=screen(P.picture(film,f,full=full))
    elif mode=='coast':out=screen(P.coast(film,f,full=full))
    elif mode=='title':out=nameplate(P,film,f,n,length)
    elif mode=='number':out=number(P,film,n,length)
    elif mode=='negative':
        a=P.transmission(film,f,full=full)
        out=screen(a)
    elif mode=='duet':
        x=P.stage(f,full=full and f>=96)
        if f<96:
            m=lettering('INERTIA',76,890,125,-2.5,.185,604)
            optical_title(x,m,960,113,smooth((n-20)/18),IVORY,smooth((n-12)/6)*smooth((length-1-n)/7))
        out=screen(x)
    elif mode=='studio':out=screen(P.stage(f,full=full))
    elif mode=='paired':out=twin(P,n)
    elif mode=='arc':out=screen(P.angle(film,f,full=full))
    elif mode=='detail':out=aperture(P,film,n,length)
    elif mode=='black':out=ink((0,0,0))
    elif mode=='end':out=endcard(film,n,length)
    else:raise ValueError(mode)
    # Fades must keep the source precision through the last light.
    fade=smooth((n+2)/7.) if start==0 else 1.
    if mode!='end' and stop in (912,1356):
        fade*=smooth((length-n)/(4.4 if mode=='coast' else 9.))
    if fade<1.:out=cv.addWeighted(out,fade,out,0.,0.)
    return out

# start and exclusive end, optical operation, unit, first source frame.
# All travelling pictures play at native speed. A pause in time is a real
# camera move around a held pose, rather than a retimed shot.
cuts={
 'confluence':[
   (0,60,'coast','crossing',0),(60,108,'coast','crossing',60),
   (108,180,'coast','crossing',108),(180,516,'coast','bloom',0),
   (516,564,'coast','crossing',516),(564,900,'coast','tide',0),
   (900,1140,'coast','crossing',900),(1140,1356,'coast','crossing',1140),
   (1356,1440,'end','pair',0)],
 'launch':[
   (0,96,'duet',T,0),(96,132,'studio',T,216),(132,180,'studio',B,312),
   (180,210,'film',T,3),(210,240,'film',B,8),
   (240,300,'title',T,80),(300,360,'title',B,64),
   (360,390,'film',T,157),(390,420,'film',B,136),
   (420,435,'film',T,187),(435,450,'film',B,165),
   (450,480,'film',T,198),(480,540,'film',B,192),
   (540,570,'film',T,230),(570,600,'film',B,252),
   (600,630,'film',T,260),(630,660,'film',B,282),
   (660,690,'film',T,290),(690,718,'film',B,312),
   (718,780,'negative',T,258),(780,840,'negative',B,280),
   (840,931,'film',T,320),(931,1021,'film',B,340),
   (1021,1057,'paired',B,0),(1057,1117,'film',T,471),
   (1117,1140,'film',B,457),(1140,1260,'duet',T,360),
   (1260,1356,'film',B,480),(1356,1440,'end','pair',0)],
 # The close views hold the instant of full separation open for one
 # extra second. The last second of each macro also appears wide.
 'blue':[
   (0,72,'studio',T,216),(72,120,'number',T,0),
   (120,192,'film',T,0),(192,276,'title',T,72),
   (276,348,'film',T,156),(348,414,'film',T,228),
   (414,462,'negative',T,263),(462,504,'film',T,320),
   (504,576,'arc',T,5),(576,720,'coast','bloom',24),
   (720,816,'coast','bloom-close',168),(816,912,'coast','bloom',240),
   (912,960,'end',T,0)],
 'silver':[
   (0,72,'studio',B,288),(72,120,'number',B,0),
   (120,180,'film',B,0),(180,252,'title',B,60),
   (252,300,'film',B,132),(300,372,'film',B,180),
   (372,424,'film',B,252),(424,473,'negative',B,291),
   (473,504,'film',B,365),(504,576,'arc',B,5),
   (576,720,'coast','tide',24),(720,816,'coast','tide-close',168),
   (816,912,'coast','tide',240),(912,960,'end',B,0)]}

def shoot(P,name,f,full=False):
    return sequence(P,next(shot for shot in cuts[name] if shot[0]<=f<shot[1]),f,full)
