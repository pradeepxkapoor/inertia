"""Render the joint studio photography with Blender Cycles."""
import os, sys, argparse, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from production import BLENDER,ROOT
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('frames',nargs='*')
ap.add_argument('--small',action='store_true')
ap.add_argument('--output',type=Path)
ap.add_argument('--resume',action='store_true')
ap.add_argument('--cpu',action='store_true')
ap.add_argument('--width',type=int)
ap.add_argument('--spp',type=int)
ap.add_argument('--threads',type=int,default=3)
a=ap.parse_intermixed_args()
dest=(a.output or ROOT/('qa/stage' if a.small else 'work/stage')).resolve()
tmp=dest/'.render_temp'
tmp.mkdir(exist_ok=True,parents=True)
env={**os.environ}
for key,value in dict(PROOF=int(a.small),FRAME_DIR=dest,WIDTH=a.width or (800 if a.small else 1920),
    SPP=a.spp or (4 if a.small else 64),THRESHOLD=.007 if (a.width or 0)>=3840 else .015,
    MINSPP=40 if (a.width or 0)>=3840 else 16,DEVICE='CPU' if a.cpu else env.get('DEVICE','HIP'),
    DENOISE_GPU=int(not a.cpu),DEPTH=8 if a.small else 16,SKIP_EXISTING=int(a.resume),HIP_RT=0,
    TEMP=tmp,TMP=tmp,TMPDIR=tmp).items():env[key]=str(value)
args=[str(BLENDER),'-b','--factory-startup','--python-exit-code','1']
if a.cpu:args.extend(['-t',str(a.threads)])
args+=['-P',str(ROOT/'show'/'stage.py'),'--']+a.frames
subprocess.run(args,cwd=ROOT,env=env,check=True)
