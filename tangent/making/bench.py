"""Rebuild the six-second insert on the CPU with 'python bench.py'.

Run this beside bench_scene.py, under tangent/making. The original power.py,
metal.py and finish.py are read directly. Set BLENDER to override the Blender
5.3 path. Python needs OpenCV, NumPy and imageio-ffmpeg. Only this directory
receives output and temporary plates. A single command also supports preview
grading, for example 'python bench.py --proof samples'.
"""
from pathlib import Path
import argparse, os, shutil, subprocess, sys, tempfile, time
from functools import lru_cache
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='3',MKL_NUM_THREADS='1')
import cv2 as cv
import numpy as np
import imageio_ffmpeg
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
HERE=Path(__file__).resolve().parent
BLENDER=os.getenv('BLENDER') or shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
FFMPEG=imageio_ffmpeg.get_ffmpeg_exe()
SAMPLES=12
SIZE=1920
HEIGHT=1080
FRAMES=144
FPS=24
BATCH=12

@lru_cache(maxsize=2)
def vignette(w,h):
    y,x=np.ogrid[-1:1:h*1j,-1:1:w*1j]
    return np.float32(.113*(x*x*.823+y*y*.464)**1.51)
def diffuse(l,width,sigma):
    h,w=l.shape
    small=cv.resize(l,(width,round(h*width/w)),interpolation=cv.INTER_AREA)
    blur=cv.GaussianBlur(small,(0,0),sigma)
    return cv.resize(blur,(w,h),interpolation=cv.INTER_LINEAR)
def grade(path):
    """Finish the metal and distant blacks in display space, retaining 16-bit precision."""
    raw=cv.imread(str(path),cv.IMREAD_UNCHANGED)
    if raw is None: raise FileNotFoundError(path)
    h,w=raw.shape[:2]
    x=raw[:,:,:3].astype('f')*(1./(65535. if raw.dtype==np.uint16 else 255.))
    l=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
    g=np.random.default_rng(int(path.stem)+3467).standard_normal(l.shape,dtype='f')
    # Modest midtone separation and a broad blue falloff over the black.
    soft=diffuse(l,min(760,w),4.5)
    relief=np.clip(l-soft,-.23,.23)*.088
    detail=np.clip(l-cv.GaussianBlur(l,(0,0),.873),-.146,.146)*.28
    delta=relief+detail-l*vignette(w,h)
    source=np.maximum(l-.652,0.)
    spread=diffuse(source,min(1120,w),2.1)*.083+diffuse(source,min(381,w),6.4)*.187
    delta+=spread*(1.-l)
    mids=(l-.49)*l*(1.-l)
    delta+=mids*.215
    delta+=g*(.00124+.014*l*(1.-l))
    delta+=.0064-l*.009
    toe=l*(1.-l)**3
    out=[]
    for c,q in enumerate(cv.split(x)):
        y=l+(q-l)*.968+delta+(.067,.026,-.037)[c]*toe
        y+=(-.122,-.022,.091)[c]*np.maximum(mids,0.)
        out.append((65535.*np.clip(y,0.,1.)+.5).astype('uint16'))
    return cv.merge(out)
def proof(folder):
    p=(HERE/folder).resolve()
    assert p.is_relative_to(HERE)
    for path in p.glob('*.png'):
        if path.stem.isnumeric():
            arr=(grade(path)/257.+.5).astype('uint8')
            cv.imwrite(str(path.with_suffix('.jpg')),arr,[cv.IMWRITE_JPEG_QUALITY,97,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
def render(start,temp):
    frames=range(start,min(FRAMES,start+BATCH))
    cmd=[BLENDER,'-b','--factory-startup','--threads','3','--python-exit-code','1',
         '-P',str(HERE/'bench_scene.py'),'--',str(temp),*map(str,frames),
         '--samples',str(SAMPLES),'--width',str(SIZE),'--bits','16']
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    subprocess.run(cmd,cwd=HERE,env=env,check=True)
    return [temp/f'{f:03d}.png' for f in frames]
def encode(paths,out):
    cmd=[FFMPEG,'-nostdin','-loglevel','error','-y','-threads','1','-filter_threads','1','-f','rawvideo',
         '-s',f'{SIZE}x{HEIGHT}','-framerate',str(FPS),'-pix_fmt','bgr48le','-i','-',
         '-an','-vf','scale=out_range=tv:out_color_matrix=bt709','-c:v','libx264',
         '-threads','2','-pix_fmt','yuv444p','-crf','9','-preset','medium',
         '-g',str(BATCH),'-bf','0','-sc_threshold','0','-colorspace','bt709',
         '-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','24000',str(out)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for path in paths:
            frame=grade(path)
            assert frame.shape==(HEIGHT,SIZE,3)
            enc.stdin.write(frame.tobytes())
        enc.stdin.close()
        if enc.wait(): raise RuntimeError('Intermediate encoding failed')
def verify(path,expected):
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    assert cap.isOpened(),path
    assert (round(cap.get(cv.CAP_PROP_FRAME_WIDTH)),round(cap.get(cv.CAP_PROP_FRAME_HEIGHT)))==(SIZE,HEIGHT)
    assert abs(cap.get(cv.CAP_PROP_FPS)-FPS)<.001
    i=0
    while cap.grab():i+=1
    cap.release()
    assert i==expected,(i,expected)
def build():
    t0=time.monotonic()
    # Each reel is independent, so an interrupted build can resume from its
    # last complete half second. Only twelve raw plates are on disk at once.
    reels=HERE/'_bench_reels'
    reels.mkdir(exist_ok=True)
    source_time=max((HERE/n).stat().st_mtime_ns for n in (
        'bench.py','bench_scene.py','../code/metal.py','../code/power.py','../code/finish.py'))
    files=[]
    for f in range(0,FRAMES,BATCH):
        part=reels/f'{f:03d}.mp4'
        files.append(part)
        if part.exists() and part.stat().st_mtime_ns>=source_time:
            verify(part,BATCH)
            continue
        with tempfile.TemporaryDirectory(prefix='plates_',dir=reels) as temp:
            folder=Path(temp)
            pngs=render(f,folder)
            out=folder/'encoded.mp4'
            encode(pngs,out)
            verify(out,len(pngs))
            out.replace(part)
        print(f'REEL {f}–{f+BATCH-1} | {time.monotonic()-t0:.1f}s',flush=True)
    listing=reels/'parts.txt'
    listing.write_text(''.join(f"file '{p.name}'\n" for p in files),encoding='ascii')
    joined=reels/'combined.mp4'
    subprocess.run([FFMPEG,'-nostdin','-loglevel','error','-y','-threads','1','-f','concat','-safe','1',
                    '-i',str(listing),'-map','0:v:0','-an','-c:v','copy',
                    '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
                    '-movflags','+faststart',str(joined)],check=True)
    verify(joined,FRAMES)
    joined.replace(HERE/'bench.mp4')
    listing.unlink()
    for path in files:path.unlink()
    if not any(reels.iterdir()):reels.rmdir()
    print('Verified 144 frames of 1920 × 1080 at 24 fps',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--proof')
    opt=ap.parse_args()
    if opt.proof:proof(opt.proof)
    else:build()
