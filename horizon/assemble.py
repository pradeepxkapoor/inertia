"""Build the two coastal sets and the crossing. Run after the original two
scene builds. Use --check-only to inspect existing copies in deliverables.
"""
from pathlib import Path
import argparse, os, sys, shutil, subprocess, hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from production import ROOT,ART,BLENDER
from photograph import units

def filehash(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').digest()

def copy_approved(src,dest):
    if not src.is_file():raise FileNotFoundError(src)
    if dest.exists() and filehash(dest)==filehash(src):return
    buf=dest.with_suffix('.building.blend')
    shutil.copyfile(src,buf)
    if filehash(src)!=filehash(buf):raise IOError('Incomplete copy')
    os.replace(buf,dest)

def prepare(which,check,threads):
    dest=ART/'Scenes'/units[which][0]
    print('Checking' if check else 'Building',dest.name,flush=True)
    dest.parent.mkdir(exist_ok=True,parents=True)
    env=dict(os.environ)
    for key in ['TEST_POSES','ANGLE_17','PRINT_CAMERA','FREEZE','SHOT_SAMPLING','OUT_BLEND',
                'BAKE_START','BAKE_END','MARKERS','CHECK_COMPOSITION','INSERT']:
        env.pop(key,None)
    env.update(DEVICE='CPU',DENOISE_GPU='0',OMP_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
    cmd=[str(BLENDER),'-b','--factory-startup','--disable-autoexec','-noaudio','-t',str(threads),'--python-exit-code','1']
    def run(args,more=None):
        subprocess.run([str(s) for s in args],cwd=ROOT,env={**env,**(more or {})},check=True)
    if which=='bloom':
        src=ROOT/'tangent/bloom'
        checker=src/'check_pack.py'
        if not check:
            run([*cmd,'-P',src/'scene.py','--','0'],dict(
                WIDTH='1920',SPP='72',MINSPP='16',THRESHOLD='.014',DEPTH='16',SHUTTER='.31',
                SUBFRAMES='335',FRAME_DIR='master',NEGATIVE='Bloom',BAKE='1',
                FAVORITE='228',CHECK_BAKE='1',INSERT='0',FLOWERS='1',PLANTING='1'))
            copy_approved(src/'master/Bloom.blend',dest)
    elif which=='tide':
        src=ROOT/'braking/tide'
        checker=src/'verify.py'
        if not check:
            run([*cmd,'-P',src/'tide.py','--','bake'])
            copy_approved(src/'Tide.blend',dest)
    elif which=='crossing':
        checker=here/'check.py'
        if not check:
            if not (ROOT/'work/show/confluence.wav').is_file():
                run([sys.executable,ROOT/'show/mix.py','confluence'])
            run([sys.executable,here/'build.py','--bake','--threads',threads])
    if not dest.is_file():raise FileNotFoundError(dest)
    run([*cmd,dest,'-P',checker,'--','check'])
    print('Inspected',dest.name,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sets',nargs='*',metavar='SET',help='bloom, tide or crossing. Default builds all three.')
    parser.add_argument('--threads',type=int,default=5)
    parser.add_argument('--check-only',action='store_true')
    opt=parser.parse_args()
    sequence=('bloom','tide','crossing')
    for which in opt.sets or sequence:
        if which not in sequence:parser.error('Unknown set '+which)
        prepare(which,opt.check_only,opt.threads)
