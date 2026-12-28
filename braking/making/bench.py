"""Rebuild a six-second technical motion study directly from the car drawings.

    python bench.py
    python bench.py --stills 0 34 53 79 114 143 --width 1280
    python bench.py --blender /path/to/blender --outfile bench.mp4

Uses Blender 5.3 in background mode for mesh construction, Python with NumPy
and Numba for all rendering, Pillow for stills and imageio-ffmpeg (or an
FFMPEG environment variable) for CPU-only H.264. No sound or graphics layers.
"""
import argparse, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
for pool in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[pool]='1'
os.environ['NUMBA_NUM_THREADS']='3'
os.environ['NUMBA_CACHE_DIR']=str(HERE/'.bench-cache')

import numpy as np
import numba
import blocking, projection as P, lamps as L, bounce, optics

def ffmpeg():
    if os.environ.get('FFMPEG'):return os.environ['FFMPEG']
    if shutil.which('ffmpeg'):return shutil.which('ffmpeg')
    from imageio_ffmpeg import get_ffmpeg_exe
    return get_ffmpeg_exe()

def build(blender,dest):
    subprocess.run([blender,'-b','--factory-startup','-t','3','--python-exit-code','1',
                    '-P',str(HERE/'drawing.py'),'--',str(dest)],check=True,cwd=HERE)

def pipe(width,height,outfile):
    cmd=[ffmpeg(),'-loglevel','error','-nostdin','-y','-filter_threads','1',
        '-f','rawvideo','-pix_fmt','rgb24','-video_size',f'{width}x{height}',
        '-framerate',str(blocking.RATE),'-i','pipe:0','-an',
        '-vf',('scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv444p,'
               'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'),
        '-c:v','libx264','-preset','fast','-crf','10','-threads','1',
        '-x264-params','threads=1:lookahead-threads=1:sync-lookahead=0:colorprim=bt709:transfer=bt709:colormatrix=bt709',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
        '-movflags','+faststart+write_colr',str(outfile)]
    return subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=HERE)

class Study:
    def __init__(self,file,opt):
        self.samples=opt.samples
        with np.load(file) as parts:
            for key in parts.files:setattr(self,key,np.ascontiguousarray(parts[key]))
        self.families=P.families(self.joint,self.tri,self.family,self.motion.shape[1])
        glass=self.mat==14
        self.glass_tri=self.tri[glass]
        self.glass_family=self.family[glass]
        self.tri=self.tri[~glass]
        self.mat=self.mat[~glass]
        self.family=self.family[~glass]
        if opt.bounce_cache and opt.bounce_cache.is_file():
            self.ao=np.load(opt.bounce_cache)
        else:
            self.ao=bounce.bake(self,opt.bounce,2048)
            if opt.bounce_cache:np.save(opt.bounce_cache,self.ao)

    def floor(self,t,width,height,world,eye,view,lens,key,edge):
        w,h=width//2,height//2
        virtual=eye*np.array((1.,1.,-1.))
        flipped=view.copy()
        flipped[:,2]*=-1.
        pts=P.place(world,virtual,flipped,lens*w,w,h,True)
        dep,face,uv=P.raster(pts,self.tri,self.family,w,h,False)
        rgb=L.illuminate(world,self.tri,self.mat,self.family,dep,face,uv,virtual,flipped,
                         lens*w,key,edge,int(round(t)),self.ao,blocking.exposure(t)[2],
                         blocking.smooth(105.,128.,t),True,(0.,0.))
        return optics.blur(optics.return_map(rgb,dep),.0087*w,.024*w,3)

    def exposure(self,t,width,height,aa,shadow,jitter):
        eye,view,lens,focus,fstop=blocking.optics(t)
        tf=min(blocking.COUNT-1.,max(0.,t))
        t0=min(blocking.COUNT-2,int(tf))
        k=tf-t0
        matrix=(1.-k)*self.motion[t0]+k*self.motion[t0+1]
        world=P.pose(self.pos,self.normal,self.joint,matrix,self.families,*blocking.exposure(t))
        key=P.shadow(world,self.tri,self.family,P.KEY,shadow)
        edge=P.shadow(world,self.tri,self.family,P.EDGE,shadow)
        lacquer=self.floor(t,width,height,world,eye,view,lens,key,edge)
        w,h=width*aa,height*aa
        pts=P.place(world,eye,view,lens*w,w,h,True)
        if self.samples>1:
            pts[:,0]+=jitter[0]
            pts[:,1]+=jitter[1]
        dep,face,uv=P.raster(pts,self.tri,self.family,w,h,False)
        rgb=L.illuminate(world,self.tri,self.mat,self.family,dep,face,uv,eye,view,
                         lens*w,key,edge,int(round(t)),self.ao,blocking.exposure(t)[2],
                         blocking.smooth(105.,128.,t),False,jitter)
        del face,uv
        if t>=57:
            gl,gf,guv=P.raster(pts,self.glass_tri,self.glass_family,w,h,False)
            optics.glazing(world,self.glass_tri,rgb,dep,gl,gf,guv,eye,view,lens*w,jitter)
            del gl,gf,guv
        optics.add_floor(rgb,dep,lacquer,optics.ground_shadow(key),eye,view,lens*w)
        focal_m=lens*.036
        scale=width*focus*focal_m*focal_m/(.072*fstop*(focus-focal_m))
        resolved=optics.resolve(rgb,dep,aa,focus,scale)
        return optics.lens(resolved)

    def frame(self,t,width,height,aa,shadow):
        start=time.perf_counter()
        image=None
        for i in range(self.samples):
            u=(i+.5)/self.samples-.5
            dt=u*blocking.shutter(t)
            jit=(u,((i*2+.5)%self.samples)/self.samples-.5)
            result=self.exposure(t+dt,width,height,aa,shadow,jit)
            if image is None:image=result
            else:image+=result
        final=optics.print_frame(image/self.samples,t)
        print(f'Bench {t:03} | {time.perf_counter()-start:.2f}s',flush=True)
        return final

def run(opt,model):
    width=opt.width
    height=round(width*9/16)
    study=Study(model,opt)
    if opt.stills:
        from PIL import Image
        for t in opt.stills:
            image=study.frame(t,width,height,opt.aa,opt.shadow)
            Image.fromarray(image).save(HERE/f'{opt.prefix}{t:03}.png',compress_level=2)
    else:
        # Leave one of the three CPU workers to the encoder.
        numba.set_num_threads(2)
        proc=pipe(width,height,HERE/opt.outfile)
        try:
            for t in range(blocking.COUNT):
                image=study.frame(t,width,height,opt.aa,opt.shadow)
                proc.stdin.write(image.tobytes())
        finally:
            proc.stdin.close()
            code=proc.wait()
            if code:raise RuntimeError('The encoder exited with status '+str(code))

def main():
    default=os.environ.get('BLENDER') or shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender',default=default)
    p.add_argument('--mesh',type=Path,help='Optional compiled drawing for repeated previews')
    p.add_argument('--stills',nargs='+',type=int)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--aa',type=int,default=2)
    p.add_argument('--samples',type=int,default=3)
    p.add_argument('--bounce',type=int,default=56)
    p.add_argument('--bounce-cache',type=Path,help='Optional ambient bake for repeated previews')
    p.add_argument('--shadow',type=int,default=2560)
    p.add_argument('--prefix',default='proof')
    p.add_argument('--outfile',default='bench.mp4')
    opt=p.parse_args()
    if opt.width<128 or min(opt.aa,opt.samples)<1 or opt.shadow<128 or opt.bounce<0:
        p.error('width and shadow must be at least 128, samples and aa positive, bounce non-negative')
    if opt.stills and not all(0<=frame<blocking.COUNT for frame in opt.stills):
        p.error('still frames run from 0 through 143')
    if opt.mesh:run(opt,opt.mesh)
    else:
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            dest=Path(tmp)/'drawing.npz'
            build(opt.blender,dest)
            run(opt,dest)
if __name__=='__main__':main()
