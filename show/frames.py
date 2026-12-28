"""Motion picture sources, framing, typography and mattes for the six edits.

Coordinates refer to the 1920 × 1080 projection. All pictures, tests and
lettering are local to this build. The proof path is only for rehearsals.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np, cv2 as cv
import sys, os, re, math
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path[:0]=[str(ROOT),str(ROOT/'edit')]
from production import scenes,ART
from optics import grade
from location import develop
cv.setNumThreads(3)
T='tangent';B='braking'
W,H,A,Y=1920,1080,810,135
IVORY=(215,231,238)
COLD=(225,179,103)
HEAT=(58,72,226)
INK=(14,13,12)
PAPER=(221,232,238)
COL={T:COLD,B:HEAT}
WHITE=(246,248,248)
NAMES={T:'TANGENT',B:'THE BRAKING DISTANCE'}
CARS={T:'BUGATTI TYPE 35B',B:'MERCEDES-BENZ 300 SLR'}
SERIAL={T:'08',B:'17'}
def clamp(v):return min(1.,max(0.,v))
def smooth(v):
    x=clamp(v);return x*x*(3.-2.*x)
def ease(v):return .5-.5*math.cos(math.pi*clamp(v))
def ink(col=INK,w=W,h=H):return np.full((h,w,3),col,'uint8')
def bgr(x):
    if x.dtype==np.uint8:return x
    return cv.convertScaleAbs(x,alpha=1./257.)
def mix(x,y,t):
    if t<=0:return x
    if t>=1:return y
    return cv.addWeighted(x,1.-t,y,t,0.)
def fit(a,w=W,h=A):
    if a.shape[:2]==(h,w):return a
    return cv.resize(a,(w,h),interpolation=cv.INTER_AREA if a.shape[1]>w else cv.INTER_LANCZOS4)
def put(a,b,x,y,opacity=1):
    x,y=int(x),int(y)
    u,v=max(0,x),max(0,y)
    m,n=min(a.shape[1],x+b.shape[1]),min(a.shape[0],y+b.shape[0])
    if m>u and n>v:a[v:n,u:m]=mix(a[v:n,u:m],b[v-y:n-y,u-x:m-x],opacity)
    return a
def screen(a,fill=(0,0,0)):
    if a.dtype==np.uint16:
        return cv.copyMakeBorder(fit(a),Y,Y,0,0,cv.BORDER_CONSTANT,
                                 value=tuple(int(x)*257 for x in fill))
    out=ink(fill);out[Y:Y+A]=fit(a);return out
def crop(a,x,y,width,w=W,h=A):
    """Centre and width are fractions of the original plate."""
    sy,sx=a.shape[:2]
    dx=min(sx*width,sy*w/h)
    dy=dx*h/w
    left=np.clip(x*sx-dx*.5,0,sx-dx);top=np.clip(y*sy-dy*.5,0,sy-dy)
    # Continuous subpixel tracking, with one anti-aliasing pass for
    # reductions of more than 2:1, keeps fine screens from shimmering.
    if dx>w*2.1:
        r=max(2,int(dx/w))
        a=cv.resize(a,(sx//r,sy//r),interpolation=cv.INTER_AREA)
        left/=r;top/=r;dx/=r;dy/=r
    return cv.warpAffine(a,np.array([[dx/w,0,left],[0,dy/h,top]],'f'),(w,h),
                         flags=cv.WARP_INVERSE_MAP|cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
def alpha(a,b,matte):
    return cv.blendLinear(a,b,(1.-matte),matte)
def veil(a,col=(7,7,6),t=.45):
    return cv.addWeighted(a,1.-t,np.full_like(a,col),t,0.)
def tint(ch,dark,light):
    lut=np.clip(np.linspace(dark,light,256)+.5,0,255).astype(np.uint8).reshape((256,1,3))
    return cv.LUT(cv.cvtColor(ch,cv.COLOR_GRAY2BGR),lut)
def line(pic,p,q,c=IVORY,w=1):
    return cv.line(pic,tuple(map(round,p)),tuple(map(round,q)),c,w,cv.LINE_AA)

@lru_cache(maxsize=48)
def font(size,weight,wd):
    f=ImageFont.truetype(str(ART/'type/Archivo.ttf'),size)
    f.set_variation_by_axes([weight,wd])
    return f

@lru_cache(maxsize=190)
def lettering(text,height,weight=600,wd=100,track=0,slant=0.,width=0):
    """Return a tightly cropped antialiased mask. Height is the ink height."""
    if not text:raise ValueError('Empty type')
    scale=3 if height<70 else 2
    f=font(round(height*1.4*scale),weight,wd)
    gap=track*scale
    adv=[f.getlength(c) for c in text]
    length=round(sum(adv)+gap*(len(text)-1))
    pad=round(.75*height*scale)
    m=Image.new('L',(length+pad*2,round(3.*scale*height)),0)
    draw=ImageDraw.Draw(m);x=pad
    if not track:draw.text((x,0),text,fill=255,font=f)
    else:
        for j,c in enumerate(text):
            draw.text((x,0),c,fill=255,font=f)
            x+=adv[j]+gap
    cut=m.getbbox()
    if cut is None:raise ValueError(text)
    a=np.asarray(m.crop(cut));hh,ww=a.shape
    if slant:
        extra=int(math.ceil(slant*hh))
        a=cv.warpAffine(a,np.array([[1,-slant,extra],[0,1,0]],'f'),(ww+extra,hh),flags=cv.INTER_LINEAR)
    nw=width or round(a.shape[1]*height/hh)
    return cv.resize(a,(int(nw),int(height)),interpolation=cv.INTER_AREA)

def stamp(img,mask,x,y,col=IVORY,align='left',opacity=1.):
    h,w=mask.shape
    if align=='right':x-=w
    if align=='center':x-=w/2
    x,y=round(x),round(y);u,v=max(x,0),max(y,0)
    right,bottom=min(x+w,img.shape[1]),min(y+h,img.shape[0])
    if u>=right or v>=bottom or opacity<=0:return img
    a=mask[v-y:bottom-y,u-x:right-x].astype('f')*(opacity/255.)
    region=img[v:bottom,u:right]
    if isinstance(col,np.ndarray):src=col[v:bottom,u:right]
    else:src=np.full_like(region,col)
    region[:]=cv.blendLinear(region,src,1.-a,a)
    return img
def typein(img,text,x,y,h,c=IVORY,weight=600,wd=100,track=0,slant=0.,width=0,align='left',opacity=1.):
    return stamp(img,lettering(text,h,weight,wd,track,slant,width),x,y,c,align,opacity)
def label(img,text,x,y,h=17,c=IVORY,align='left',opacity=1.,spacing=3.5):
    return typein(img,text,x,y,h,c,580,109,spacing,align=align,opacity=opacity)

def stroke(mask,size=2):
    return cv.subtract(mask,cv.erode(mask,np.ones((size*2+1,size*2+1),'uint8')))
def bars(img,x,y,s,c=IVORY):
    # Three independently cut slashes from the project mark.
    for n in range(3):
        a=x+n*.40*s
        cv.fillConvexPoly(img,np.array([(a,y+s),(a+.52*s,y),(a+.8*s,y),(a+.28*s,y+s)],'i'),c,cv.LINE_AA)
    return img

def read(p,full=False):
    a=cv.imread(str(p),cv.IMREAD_UNCHANGED if full else cv.IMREAD_COLOR)
    if a is None:raise FileNotFoundError(p)
    return a

class Plates:
    def __init__(self,cache,proof=False):
        self.root=Path(cache);self.proof=proof
        self.caps={};self.cursors={}
        self.stills={};self.docs={}
    def source(self,film,channel,n):
        return self.root/film/channel/f'{n:04d}.png'
    def picture(self,film,n,wide=W,grade_it=True,full=False):
        p=self.source(film,'hd',n)
        if self.proof and not p.is_file():p=ROOT/'work'/film/'rushes'/p.name
        x=read(p,True)
        if not self.proof:assert x.shape==(1080,2560,3) and x.dtype==np.uint16,p
        if grade_it:x=grade(x,film,n)
        x=fit(x,wide,round(wide*27/64))
        return x if full else bgr(x)
    def transmission(self,film,n,full=False):
        p=self.source(film,'transmission',n)
        if self.proof and not p.exists():
            return self.picture(film,n)
        return fit(read(p,full))
    def coast(self,unit,n,grade_it=True,full=False):
        file=f'{n:04d}.png'
        p=self.root/unit/file
        if self.proof and not p.is_file():
            p=self.root/'proof'/unit/file
        x=read(p,True)
        if not self.proof:
            assert x.shape==(810,1920,3) and x.dtype==np.uint16,p
        if grade_it:x=develop(x,unit,n)
        x=fit(x)
        return x if full else bgr(x)
    def stage(self,n,full=False):
        p=self.root/'stage'/f'{n:04d}.png'
        if self.proof and not p.is_file() and n>=360:
            p=min((ROOT/'qa/macro').glob('????.png'),key=lambda k:abs(int(k.stem)-n))
        elif self.proof and not p.is_file():
            closest=min((0,85,99,151,215,216,287,288,359),key=lambda t:abs(n-t) if (n<96)==(t<96) and (n<216)==(t<216) and (n<288)==(t<288) else 1000)
            p=ROOT/'qa'/'stage'/f'{closest:04d}.png'
        x=fit(grade(read(p,True),B,n))
        return x if full else bgr(x)
    def angle(self,film,n,full=False):
        if full:
            p=self.source(film,'arc',n)
            x=read(p,True)
            assert x.shape==(1080,2560,3) and x.dtype==np.uint16,p
            return fit(grade(x,film,n,grain=False))
        p=ART/'Angles'/scenes[film]['title']/f'{n:04d}.jpg'
        if self.proof and not p.is_file():return self.picture(film,scenes[film]['frozen'])
        return fit(read(p))
    def hold(self,film,n):
        # One full-size photographic plate held in memory at a time.
        key=film,n
        if key not in self.stills:
            self.stills.clear()
            p=ART/'Prints'/(scenes[film]['title']+f'-{n:04d}.png')
            self.stills[key]=read(p)
        return self.stills[key]
    def layers(self,film,n):
        p=self.source(film,'layers',n)
        if self.proof and not p.is_file():
            p=ROOT/'qa'/('layers-T' if film==T else 'layers-B')/('0351.png' if film==T else '0454.png')
        return cv.split(read(p,True))
    def take(self,film,k):
        existing=HERE/'plates'/film/f'{k:02}.png'
        if existing.is_file():return read(existing)
        if film not in self.docs:
            doc=(ROOT/film/'making/takes.md').read_text(encoding='utf8')
            self.docs[film]={int(n):ROOT/p for n,p in re.findall(r'^\|\s*(\d+)\s*\|[^\n]*?((?:braking/test|tangent)/[^\x60\]\)\n]+\.(?:png|jpg))',doc,re.M)}
        return read(self.docs[film][k])
    def chalk(self,film,n):
        unit='bloom' if film==T else 'tide'
        return self.study_clip(unit,ROOT/film/unit/'chalk.mp4',n,120)
    def study_clip(self,key,path,n,frames):
        if key not in self.caps:
            cap=self.caps[key]=cv.VideoCapture(str(path))
            self.cursors[key]=0
            assert cap.isOpened() and round(cap.get(cv.CAP_PROP_FRAME_COUNT))==frames,path
            assert abs(cap.get(cv.CAP_PROP_FPS)-24)<.001,path
        cap=self.caps[key]
        if self.cursors[key]!=n:cap.set(cv.CAP_PROP_POS_FRAMES,n)
        ret,pic=cap.read()
        self.cursors[key]=n+1
        assert ret and pic.shape[1]>=1280 and abs(pic.shape[0]/pic.shape[1]-27/64)<.002,(n,pic.shape)
        return fit(pic)
    def bench(self,film,n):
        path=ROOT/film/'making'/'bench.mp4'
        if self.proof and not path.is_file():
            return screen(self.picture(film,252 if film==T else 174))
        if film not in self.caps:
            cap=self.caps[film]=cv.VideoCapture(str(path));self.cursors[film]=0
            assert cap.isOpened() and round(cap.get(cv.CAP_PROP_FRAME_COUNT))==144,path
        cap=self.caps[film]
        if self.cursors[film]!=n:cap.set(cv.CAP_PROP_POS_FRAMES,n)
        ret,pic=cap.read();self.cursors[film]=n+1
        assert ret and pic.shape==(H,W,3),n
        return pic
