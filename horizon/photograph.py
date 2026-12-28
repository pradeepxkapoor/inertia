"""Run the three location units from packed Blender scenes. All frame ranges are end-exclusive.
For example, use python horizon/photograph.py crossing --cache work --resume
"""
from pathlib import Path
import os,sys,argparse,subprocess,struct,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from production import ROOT,ART,BLENDER

units={
    'crossing':('Inertia-Crossing.blend',((0,180),(516,564),(900,1356))),
    'return':('Inertia-Crossing.blend',((1256,1356),)),
    'bloom':('Tangent-Bloom.blend',((0,336),)),
    'tide':('The-Braking-Distance-Tide.blend',((0,336),)),
    'bloom-close':('Tangent-Bloom.blend',((168,264),)),
    'tide-close':('The-Braking-Distance-Tide.blend',((168,264),))}
def valid(path,w,h,depth):
    if not path.is_file() or path.stat().st_size<1024:return False
    with path.open('rb') as fp:
        b=fp.read(25)
        if b[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>IIB',b[16:25])!=(w,h,depth):return False
        fp.seek(-8,2)
        return fp.read(4)==b'IEND'
def targets(name,frames=()):
    usual=[i for a,b in units[name][1] for i in range(a,b)]
    if not frames:return usual
    chosen=list(dict.fromkeys(f for a in frames for f in (range(*map(int,a.split(':'))) if ':' in a else [int(a)])))
    if not set(chosen)<=set(usual):
        raise ValueError('Frame outside unit '+str(sorted(set(chosen)-set(usual))))
    return chosen
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('unit',choices=list(units))
    ap.add_argument('frames',nargs='*')
    ap.add_argument('--cache',type=Path,default=ROOT/'work')
    ap.add_argument('--output',type=Path)
    ap.add_argument('--source',type=Path)
    ap.add_argument('--cpu',action='store_true')
    ap.add_argument('--threads',type=int,default=8)
    ap.add_argument('--resume',action='store_true')
    ap.add_argument('--status',action='store_true')
    ap.add_argument('--freeze',action='store_true')
    ap.add_argument('--width',type=int,default=1920)
    ap.add_argument('--spp',type=int,default=84)
    ap.add_argument('--min-spp',type=int,default=16)
    ap.add_argument('--threshold',type=float,default=.013)
    ap.add_argument('--depth',type=int,choices=(8,16),default=16)
    ap.add_argument('--batch',type=int,default=84)
    opt=ap.parse_intermixed_args()
    name=opt.unit
    source=(opt.source or ART/'Scenes'/units[name][0]).resolve()
    dest=(opt.output or opt.cache/name).resolve()
    frames=targets(name,opt.frames)
    width,height=opt.width,round(opt.width*27/128)*2
    def done(f):
        return valid(dest/f'{f:04d}.png',width,height,opt.depth)
    missing=[f for f in frames if not done(f)]
    print(name,f'{len(frames)-len(missing)}/{len(frames)} verified',str(dest),flush=True)
    if opt.status or (opt.resume and not missing):return
    if opt.resume:frames=missing
    if not source.is_file():raise FileNotFoundError(source)
    tmp=dest/'.render_temp'
    tmp.mkdir(exist_ok=True,parents=True)
    env={**os.environ}
    settings=dict(FRAME_DIR=dest,WIDTH=width,SPP=opt.spp,THRESHOLD=opt.threshold,
        MINSPP=opt.min_spp,DEVICE='CPU' if opt.cpu else env.get('DEVICE','HIP'),DENOISE_GPU=int(not opt.cpu),
        SKIP_EXISTING=int(opt.resume),FREEZE=int(opt.freeze),HIP_RT=0,DEPTH=opt.depth,TEMP=tmp,TMP=tmp,TMPDIR=tmp)
    env.update({key:str(value) for key,value in settings.items()})
    if name=='return':env['PRINT_CAMERA']='Seventeen'
    if name.endswith('-close'):env['PRINT_CAMERA']='Insert'
    args=[str(BLENDER),'-b','--factory-startup',str(source),'--python-exit-code','1']
    if opt.cpu:args.extend(['-t',str(opt.threads)])
    args+=['-P',str(ROOT/'shared'/'printroll.py'),'--']
    for i in range(0,len(frames),opt.batch):
        bunch=frames[i:i+opt.batch]
        if (dest/'pause.after.frame').exists():
            print('Paused before',bunch[0]);return
        print(name, f'{i+1}–{i+len(bunch)} / {len(frames)}', 'first frame',bunch[0],flush=True)
        subprocess.run(args+list(map(str,bunch)),cwd=ROOT,env=env,check=True)
        if (dest/'pause.after.frame').exists():print('Paused');return
        failed=[j for j in bunch if not done(j)]
        if failed:raise IOError('Incomplete frames '+str(failed))
    print(name,'all frames verified',len(frames),flush=True)
if __name__=='__main__':main()
