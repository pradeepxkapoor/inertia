"""Build the tidal-flat stunt. Blender background mode, 24 fps, 336 exposures."""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'src'),str(HERE.parents[1]/'shared')]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from workshop import *
import finish,coachwork,fittings,cockpit,blade,rolling,engine,head,brakes,truss,suspension,service,clips
import livery,light,drive,chase,wake,glazing,insert
SC.render.threads_mode='FIXED'
SC.render.threads=5
SC.cycles.device='CPU'

def create():
    c=SimpleNamespace()
    # Previous paper-thin numbers are superseded by paint within the lacquer.
    fittings.letters=lambda c:None
    glazing.prepare()
    for m in (coachwork,fittings,cockpit,blade,rolling,engine,head,brakes,truss,suspension,service,clips):
        m.make(c)
    rig.bake()
    glazing.finish()
    livery.apply(list(SC.objects))
    drive.table(c)
    tick('Car')
    light.stage(c)
    wake.build(c)
    insert.setup(c)
    tick('Water and sky')
    return c

def proofs(c,args):
    out=HERE/'proofs'
    out.mkdir(exist_ok=True)
    width=int(os.getenv('PROOF_WIDTH','800'))
    SC.render.use_motion_blur=False
    SC.render.resolution_x=width
    SC.render.resolution_y=round(width*27/128)*2
    SC.render.use_persistent_data=True
    SC.render.image_settings.file_format='PNG'
    SC.render.image_settings.color_mode='RGB'
    SC.render.image_settings.color_depth='8'
    SC.cycles.samples=int(os.getenv('PROOF_SPP','3'))
    SC.cycles.use_adaptive_sampling=False
    SC.cycles.use_denoising=True
    SC.cycles.denoising_use_gpu=False
    SC.cycles.max_bounces=4
    SC.cycles.device='CPU'
    prefix=os.getenv('PROOF_LABEL','look')
    for item in args:
        t=float(item)
        SC.frame_set(int(t))
        drive.update(c,t)
        if os.getenv('PROOF_INSERT'):
            insert.update(c,t)
            SC.camera=c.insert
        bpy.context.view_layer.update()
        SC.render.filepath=str(out/f'{prefix}{int(round(t)):03}.png')
        bpy.ops.render.render(write_still=True)
        tick('Proof',t)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    c=create()
    if args and args[0]=='bake':
        import capture
        capture.make(c,HERE)
    elif args and args[0]=='check':
        import audit
        audit.check(c,HERE)
    elif args and args[0]=='clearance':
        import clearance
        clearance.measure(c,HERE,args[1:])
    elif args and args[0]=='balance':
        import balance
        balance.solve(c,HERE)
    else:proofs(c,args or [87,225])
