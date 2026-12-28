"""Decode and inspect completed reels. Flag possible flashes or dropped frames.

Usage
    python qa/validate.py tangent
    python qa/validate.py braking --movie work/braking/proxy.mp4 --step 2
"""
from pathlib import Path
import sys, argparse, json, re, subprocess, time
import numpy as np
import cv2 as cv
import imageio_ffmpeg as fio
import soundfile as sf
import pyloudnorm as loud
from scipy.signal import resample_poly
qa=Path(__file__).resolve().parent
sys.path.insert(0,str(qa.parent))
from production import ROOT, ART, scenes

def assert_audio(movie, track, frames):
    ff=fio.get_ffmpeg_exe()
    p=subprocess.run([ff,'-hide_banner','-xerror','-i',str(movie),'-vn','-f','f32le','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    info=p.stderr.decode('utf8','replace')
    specs=[l.strip() for l in info.splitlines() if 'Stream #' in l and ('Video:' in l or 'Audio:' in l)]
    assert '48000 Hz, stereo' in specs[1],specs
    print('\n'.join(specs[:2]))
    raw=np.frombuffer(p.stdout,'<f4').reshape(-1,2)
    ref,sr=sf.read(str(track))
    assert sr==48000
    n=frames*(sr//24)
    assert abs(len(raw)-n)<=1024,(n,len(raw))
    x=raw[:n].copy()
    assert np.all(np.isfinite(x))
    peak=float(20*np.log10(np.max(np.abs(resample_poly(x,4,1,axis=0)))))
    integrated=loud.Meter(48000).integrated_loudness(x)
    active=np.corrcoef(x.ravel(),ref[:len(x)].ravel())[0,1]
    print('True peak',round(peak,2),'dBTP /',round(integrated,2),'LUFS / correlation',round(active,4))
    assert peak<-.05 and -20<integrated<-13 and active>.90
    return dict(samples=len(raw),peak_dbtp=round(peak,3),loudness_lufs=round(integrated,3),sync_correlation=round(float(active),5),streams=specs[:2])

def image(path,w=512,h=216):
    args=[fio.get_ffmpeg_exe(),'-hide_banner','-xerror','-v','error','-i',str(path),'-an',
          '-vf',f'scale={w}:{h}:flags=area','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-']
    with subprocess.Popen(args,stdout=subprocess.PIPE,bufsize=8*w*h) as p:
        while chunk:=p.stdout.read(w*h):
            assert len(chunk)==w*h
            yield np.frombuffer(chunk,'u1').reshape(h,w)
        if p.wait():raise RuntimeError(f'Decode error {path}')

def visuals(path, film, step, stream, check_size=True,expected='3840x1620'):
    sc=scenes[film]
    assert (f'{24/step:g} fps' in stream and (expected in stream or not check_size)),stream
    sep=[round(t/step) for t in sc['marks'].values()]
    end=sc['total']//step
    means=[];deltas=[];blur=[];flash=[]
    last=None;before=None
    for i,y in enumerate(image(path)):
        means.append(float(np.mean(y)))
        blur.append(float(np.mean(cv.absdiff(y,cv.GaussianBlur(y,(5,5),1.2)))))
        deltas.append(0. if last is None else float(np.mean(cv.absdiff(last,y))))
        if before is not None:
            # An isolated step into the wrong view shows up as a local pair
            # of jumps much larger than the distance between its neighbors.
            flash.append(round(min(deltas[-1],deltas[-2])-float(np.mean(cv.absdiff(before,y))),3))
        before,last=last,y
    assert len(means)==end,(len(means),end)
    print('Frames decoded',len(means),'last frame luma',means[-1])
    assert max(means)>30 and min(means[3:-10])>1
    flags=[]
    for i in range(2,end-1):
        if i in sep or i<6 or i>=end-10:continue
        near=np.array([deltas[j] for j in range(max(1,i-5),min(end,i+6)) if j not in sep and j!=i])
        med=np.median(near)
        if deltas[i]>max(med*2.65,med+3.1):flags.append((i*step,'jump',round(deltas[i],2)))
        if flash[i-1]>max(2,med*.38):flags.append((i*step,'flash',round(flash[i-1],2)))
        if deltas[i]==0:flags.append((i*step,'same',0))
    summaries={}
    cuts=list(sc['marks'])
    for j,(a,b) in enumerate(zip(sep,sep[1:]+[end])):
        q=np.asarray(means[a:b])
        mode=np.median(deltas[a+1:b])
        summaries[cuts[j]]=dict(frame=a*step,cut=round(deltas[a],3),mean=round(float(q.mean()),2),
                                 delta=round(float(mode),3),sharpness=round(float(np.median(blur[a:b])),3))
        print(cuts[j],summaries[cuts[j]])
    print('Review',flags[:24],'of',len(flags))
    return dict(count=end,stride=step,shots=summaries,flags=flags,
                luma=[round(t,3) for t in means],delta=[round(t,3) for t in deltas])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film',choices=list(scenes))
    parser.add_argument('--movie',type=Path)
    parser.add_argument('--step',type=int,default=1)
    parser.add_argument('--proxy',action='store_true')
    parser.add_argument('--size',choices=['1920x1080','2560x1080','3840x1620'],default='1920x1080')
    args=parser.parse_args()
    film=args.film
    movie=args.movie or ART/(scenes[film]['title']+'.mp4')
    mix=ROOT/'audio'/('Braking.wav' if film=='braking' else 'Tangent.wav')
    sound=assert_audio(movie,mix,scenes[film]['total'])
    video=visuals(movie,film,args.step,sound['streams'][0],check_size=not args.proxy,expected=args.size)
    out=qa/(movie.stem+'-'+movie.suffix[1:]+'-report.json')
    out.write_text(json.dumps(dict(movie=movie.name,sound=sound,video=video),indent=2),encoding='utf8')
if __name__=='__main__':main()
