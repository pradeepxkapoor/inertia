"""Assemble the two-road scene from both original Blender rotations.
Use --bake for a fully editable lens and negative or pass picture numbers
to render just the specified samples without writing a .blend file.
"""
import os,sys,subprocess,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from production import ROOT,BLENDER,ART
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('frames',nargs='*')
p.add_argument('--bake',action='store_true')
p.add_argument('--width',type=int,default=800)
p.add_argument('--spp',type=int,default=5)
p.add_argument('--threads',type=int,default=6)
p.add_argument('--out',type=Path,default=ROOT/'qa/horizon/a')
p.add_argument('--blend',type=Path,default=ART/'Scenes/Inertia-Crossing.blend')
a=p.parse_intermixed_args()
args=a.frames or ['0','68','140','540','925','950','985','1045','1100','1142','1170','1210','1260','1294','1327']
env={**os.environ}
if a.bake:env['OUT_BLEND']=str(a.blend.resolve())
else:
    frames=[x for token in args for x in (list(range(*map(int,token.split(':')))) if ':' in token else [int(token)])]
    env['TEST_POSES']=','.join(map(str,frames))
    env.update(WIDTH=str(a.width),DEPTH='8',SPP=str(a.spp),DENOISE_GPU='0',DEVICE='CPU',FRAME_DIR=str(a.out.resolve()))
cmd=[BLENDER,'-b','--factory-startup','-t',str(a.threads),'--python-exit-code','1','-P',str(HERE/'junction.py'),'--']+args
subprocess.run(cmd,cwd=ROOT,env=env,check=True)
