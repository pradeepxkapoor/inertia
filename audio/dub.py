"""Inertia • 48 kHz Foley editor, mechanical transients and acoustic reflections.

Stock here is original Sound-generated effects, kept separate from the scripts for
sound editing. Film WAVs are the input to the delivery encoder. Time in seconds.
"""
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal
from pathlib import Path
from functools import lru_cache

HERE=Path(__file__).resolve().parent
SR=48000
def db(value):return 10.**(value/20.)
def peak_db(x):return float(20.*np.log10(np.max(np.abs(x))+1.e-8))
def curve(t, points):
    if isinstance(points,(int,float,np.number)):return float(points)
    return np.interp(t,*zip(*points))
def filt(a,lo,hi,order=2):
    if lo>0:a=signal.sosfilt(signal.butter(order,lo,'high',fs=SR,output='sos'),a,axis=0)
    if hi<SR/2:a=signal.sosfilt(signal.butter(order,hi,'low',fs=SR,output='sos'),a,axis=0)
    return a
def gate(a,attack,release):
    n=len(a)
    for v,span in ((a,attack),(a[::-1],release)):
        k=min(n,int(span*SR))
        v[:k]*=(.5-.5*np.cos(np.linspace(0,np.pi,k))).reshape((-1,)+(1,)*(a.ndim-1))
    return a
@lru_cache(maxsize=12)
def wav(name):
    a,sr=sf.read(HERE/(name+'.wav'),dtype='float32')
    assert sr==SR
    return a

class Dub:
    def __init__(self,frames,seed):
        self.duration=frames/24.
        self.length=int(frames*(SR//24))
        self.rng=np.random.default_rng(seed)
        self.mix=np.zeros((self.length,2),np.float64)
        self.reflections=self.mix.copy()
    def place(self,x,at,level,pan=0,env=0,fi=.005,fo=.045,send=-14,lo=28,hi=20000):
        # The gain is specified as peak *before* the level envelope.
        x=filt(x,lo,hi)
        if x.ndim==1:x=x[:,None]
        x=gate(x,fi,fo)
        t=np.arange(len(x))/SR
        g=db(level-peak_db(x)+curve(t,env))
        p=curve(t,pan)
        theta=(np.clip(p,-1.,1.)+1.)*np.pi*.25
        x=x*np.column_stack((np.cos(theta)*g+0*t,np.sin(theta)*g+0*t))
        i=int(round(at*SR))
        du=min(len(x),self.length-i)
        if du<=max(0,-i):return
        seg=slice(max(i,0),i+du)
        portion=x[max(0,-i):du]
        self.mix[seg]+=portion
        self.reflections[seg]+=portion*db(send)
    def clip(self,name,at,begin,end,level,pan=0,speed=1,dur=None,reverse=False,**kwargs):
        source=wav(name)[int(begin*SR):int(end*SR)]
        if reverse:source=source[::-1]
        if dur is None:dur=(len(source)/SR)/float(speed)
        ts=np.arange(int(dur*SR))
        step=curve(ts/SR,speed)+0.*ts
        times=np.cumsum(step)-step[0]
        times=times[times<len(source)-1]
        dt=times.astype(int)
        fade=(times-dt)[:,None]
        y=source[dt]*(1-fade)+source[dt+1]*fade
        self.place(y,at,level,pan,**kwargs)
    def air(self,at,dur,level,l,h,pan=0,drive=0.,rate=9,**kwargs):
        n=int(dur*SR)
        raw=self.rng.standard_normal((n,2))
        if drive>0:
            r=np.linspace(0,1,n)
            fluctuations=np.interp(r,np.linspace(0,1,max(3,int(rate*dur))),self.rng.random(max(3,int(rate*dur))))
            raw*=((1-drive)+drive*fluctuations**1.75)[:,None]
        self.place(raw,at,level,pan,lo=l,hi=h,**kwargs)
    def pin(self,at,level,pan,size=1.,hard=.5,tail=1.,**opts):
        # Inharmonic steel/bronze bending modes excited by a struck edge.
        t=np.arange(int(SR*.36*tail*size))/SR
        r=self.rng
        y=0
        for k,(f,g,d) in enumerate(((763,.35,.016),(1340,.57,.054),(1832,.49,.021),(2442,.55,.036),(4970,.5,.031),(8550,.37,.029),(11010,.25,.012))):
            hz=f*r.uniform(.92,1.08)/size
            if hz<18000:
                y=y+g*(hard**(.15*k))*np.sin(t*2*np.pi*hz+r.uniform(-.8,.8))*np.exp(-t/(d*size*tail))
        y+=filt(r.normal(size=len(t)),491,12217)*np.exp(-t/(.0031*size))*.83
        self.place(y,at,level,pan,fi=.00018,fo=.07,**opts)
    def impacts(self,start,stop,count,level,dir=1):
        for t in np.sort(self.rng.uniform(start,stop,count)):
            u=(t-start)/(stop-start)
            volume=level+self.rng.uniform(-18,2)-9*abs(2*u-1)
            pan=dir*(u*1.4-.7)+self.rng.uniform(-.4,.4)
            self.pin(t,volume,pan,size=self.rng.uniform(.5,2.4),hard=.33,tail=self.rng.uniform(.6,1.9),send=-9)
    def exhaust(self,at,dur,rpm,level,pan,env,rough=.021,**kwargs):
        # Four exhaust pulses per revolution on a four-stroke straight eight.
        # Irregular pulse strengths and delays mimic independent exhaust paths.
        t=np.arange(round(SR*dur))/SR
        r=self.rng
        rate=curve(t,rpm)*4/60.
        a=rate*(1+np.interp(t,np.linspace(0,dur,117),r.normal(0,.004,117)))
        counts=np.cumsum(a)/SR
        hit=np.flatnonzero(np.diff(counts.astype(int))>0)
        hit=hit+np.round(r.normal(0,rough,len(hit))*SR/rate[hit]).astype(int)
        idx=np.arange(len(hit))%8
        gains=np.array([1,.81,.77,.86,.92,.69,.84,.88])[idx]*r.uniform(.77,1.23,len(hit))
        impulses=np.zeros_like(t)
        np.add.at(impulses,np.clip(hit,0,len(t)-1),gains)
        p=np.arange(4700)/SR
        # Exhaust reflection paths of unequal length. The second path is out of phase.
        pop=np.exp(-p*1220)-.085*np.exp(-p*103)
        pop+=.15*r.normal(size=len(p))*np.exp(-p*390)
        pop+=.19*np.exp(-p*113)*np.sin(2*np.pi*174*p)
        for delay,g in [(79,-.42),(131,.36),(277,-.29),(360,-.13),(595,.18)]:
            pop[delay:]+=pop[:-delay].copy()*g
        body=signal.oaconvolve(impulses,pop)[:len(t)]
        grit=filt(r.standard_normal(len(t)),930,4400)
        y=np.tanh(body*2.8)+.21*grit*np.abs(body)
        self.place(y,at,level,pan,env=env,fi=.055,fo=.27,lo=48,hi=5200,**kwargs)
    def finish(self,name,space=1.,lu=-16.0):
        # Early asymmetric reflections off track and walls with a diffuse tail.
        r=self.rng
        for ch in range(2):
            t=np.arange(int(SR*space*1.44))/SR
            h=(1-np.exp(-t*20))*r.normal(size=len(t))*np.exp(-t*6/space)
            h=filt(h,91,3810)
            h/=np.linalg.norm(h)*.87
            for s,amp in ((.033,.54),(.052,-.34),(.078,.31),(.168,.23),(.45,.21)):
                h[int(SR*(space*s+r.uniform(-.008,.008)))]+=amp
            v=filt(self.reflections[:,ch]*.61+self.reflections[:,1-ch]*.39,89,4900)
            self.mix[:,ch]+=signal.oaconvolve(v,h)[:self.length]
        y=filt(self.mix,30,19800)
        gate(y,.035,.31)
        meter=pyln.Meter(SR)
        y*=db(lu-meter.integrated_loudness(y))
        # Peak limiting for close-up impacts only. Preserve headroom for AAC.
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        highest=maximum_filter1d(np.max(abs(y),1),int(.008*SR),mode='nearest')
        gain=uniform_filter1d(np.minimum(1.,.825/(highest+1.e-12)),int(.006*SR))
        y*=gain[:,None]
        sf.write(HERE/(name+'.wav'),y,SR,subtype='PCM_24')
        print(name,round(meter.integrated_loudness(y),2),'LUFS',round(peak_db(y),2),'dB peak',len(y)/SR,'s')
