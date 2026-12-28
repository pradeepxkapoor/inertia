"""Batch renderer for Inertia. Blender 5.3+, Python bundled with Blender.

One frame or slice per argument after --. Slices are end exclusive.
The Windows lock protects a single workstation's HIP device across lookdev jobs.
"""
import bpy
from pathlib import Path
import time, sys, os, json, contextlib, struct, shutil
env=os.environ

@contextlib.contextmanager
def gpu_turn():
    root=Path(__file__).resolve().parent
    with (root/'.device').open('a+b') as fp:
        if os.name=='nt':
            import msvcrt
            if fp.tell()==0:fp.write(b'0')
            fp.flush()
            fp.seek(0)
            n=0
            while True:
                try:
                    msvcrt.locking(fp.fileno(),msvcrt.LK_NBLCK,1)
                    break
                except OSError:
                    if n%30==0: print('HIP is busy -- waiting for renderer',flush=True)
                    n+=1
                    time.sleep(1)
        else:
            import fcntl
            fcntl.flock(fp,fcntl.LOCK_EX)
        try:yield
        finally:
            if os.name=='nt':
                fp.seek(0)
                msvcrt.locking(fp.fileno(),msvcrt.LK_UNLCK,1)
            else:fcntl.flock(fp,fcntl.LOCK_UN)

def frame_list(total):
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if not args:return range(total)
    frames=[]
    for arg in args:
        if ':' in arg:
            vals=[int(t) if t else None for t in arg.split(':')]
            frames.extend(range(*slice(*vals).indices(total)))
        else:frames.append(int(arg))
    if not frames or not all(0<=f<total for f in frames):raise ValueError(f'Invalid frames {args} for {total}')
    return frames

def check_frame(path,w,h,depth):
    if not path.exists() or path.stat().st_size<1024: return False
    with path.open('rb') as fp:
        buf=fp.read(25)
        if buf[0:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>IIB',buf[16:])!=(w,h,depth):return False
        fp.seek(-8,2)
        return fp.read(4)==b'IEND'

def render(update,total,base,*,hold_time=False):
    start=time.perf_counter()
    base=Path(base).resolve()
    out=base/env.get('FRAME_DIR','looks')
    out.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    w=int(env.get('WIDTH',1280))
    h=round(w*27/128)*2
    spp=int(env.get('SPP',12))
    depth=int(env.get('DEPTH',8))
    if not hold_time:
        sc.frame_start=0
        sc.frame_end=total-1
    sc.render.engine='CYCLES'
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.fps=24
    sc.render.fps_base=1.
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth=str(depth)
    sc.render.image_settings.compression=15
    sc.render.use_file_extension=True
    sc.render.use_persistent_data=env.get('PERSISTENT','1')=='1'
    sc.cycles.samples=spp
    if env.get('BACKDROP_MIS')=='0':
        # The distant silhouettes use an emissive colour to suggest haze.
        # Keep them visible to all rays, but out of the direct-light tree.
        for name in ('Valley','Olives','Escarpment','SAE'):
            mat=bpy.data.materials.get(name)
            if mat:mat.cycles.emission_sampling='NONE'
    if 'TILE' in env:
        tile=int(env['TILE'])
        sc.cycles.use_auto_tile=tile>0
        if tile>0:sc.cycles.tile_size=tile
    sc.cycles.use_denoising=env.get('DENOISE','1')=='1'
    sc.cycles.use_adaptive_sampling=env.get('ADAPTIVE',str(int(spp>=24)))=='1'
    if sc.cycles.use_adaptive_sampling:
        sc.cycles.adaptive_threshold=float(env.get('THRESHOLD','.015'))
        sc.cycles.adaptive_min_samples=min(spp,int(env.get('MINSPP',12)))
    if 'BOUNCES' in env: sc.cycles.max_bounces=int(env['BOUNCES'])
    sc.cycles.denoising_use_gpu=env.get('DENOISE_GPU','1' if env.get('DEVICE','HIP')!='CPU' else '0')=='1'
    sc.cycles.use_animated_seed=False
    sampling=json.loads(env.get('SHOT_SAMPLING','[]'))
    default_threshold=sc.cycles.adaptive_threshold
    frames=frame_list(total)
    if env.get('SKIP_EXISTING')=='1':
        frames=[i for i in frames if not check_frame(out/f'{i:04d}.png',w,h,depth)]
    if not frames:return
    if env.get('BAKE','0')=='1':
        from negative import cache
        sc.cycles.device='GPU' if env.get('DEVICE','HIP')!='CPU' else 'CPU'
        return cache(update,total,base,out,sc)
    gpu=env.get('DEVICE','HIP').upper()!='CPU'
    with gpu_turn() if gpu else contextlib.nullcontext():
        if gpu:
            prefs=bpy.context.preferences.addons['cycles'].preferences
            try:
                backend=env.get('DEVICE','HIP').upper()
                prefs.compute_device_type=backend
                if backend=='HIP' and 'HIP_RT' in env:
                    prefs.use_hiprt=env['HIP_RT']=='1'
                prefs.refresh_devices()
                choices=[d for d in prefs.devices if d.type==backend]
                mask=env.get('GPU_NAME','9070' if any('9070' in d.name for d in choices) else '')
                for d in prefs.devices:d.use=(d.type==backend and mask in d.name)
                gpu=any(d.use for d in choices)
                print('Selected',[(d.name,d.type) for d in choices if d.use],flush=True)
            except Exception as e:
                print('GPU selection failed',e,flush=True)
                gpu=False
        sc.cycles.device='GPU' if gpu else 'CPU'
        print('RENDER',base.name,w,h,spp,sc.cycles.device,len(frames),str(out),flush=True)
        for k,i in enumerate(frames):
            if (out/'pause.after.frame').exists(): print('Paused before',i,flush=True);break
            if shutil.disk_usage(out).free<1e9*float(env.get('FREE_GB','7'))+w*h*3*(depth//8):
                raise RuntimeError('Paused at minimum free disk space. Free space or choose another output and resume.')
            dest=out/f'{i:04d}.png'
            scratch=out/f'part.{os.getpid()}.{i:04d}.png'
            before=time.perf_counter()
            if not hold_time:sc.frame_set(i)
            update(i)
            if sampling:
                samples,quality=next(((s,t) for lo,hi,s,t in sampling if lo<=i<hi),(spp,default_threshold))
                if sc.cycles.samples!=samples:sc.cycles.samples=samples
                if abs(sc.cycles.adaptive_threshold-quality)>1.e-7:
                    sc.cycles.adaptive_threshold=quality
            bpy.context.view_layer.update()
            if env.get('SAVE_BLEND','0')=='1' and k==0:
                if env.get('PACK','1')=='1':bpy.ops.file.pack_all()
                sc.render.filepath='//still.png'
                bpy.ops.wm.save_as_mainfile(filepath=str(out/f'{base.name}-{i:04d}.blend'),copy=True,compress=True,relative_remap=True)
            sc.render.filepath=str(scratch)
            # During long waits an OS cleanup can remove the empty folder
            # Blender opened at startup. Restore only this instance's folder.
            tmp=Path(bpy.app.tempdir)
            if tmp.name.startswith('blender_') and tmp.parent.is_dir():
                tmp.mkdir(exist_ok=True)
            updated=time.perf_counter()
            bpy.ops.render.render(write_still=True)
            if not check_frame(scratch,w,h,depth):raise RuntimeError(f'Incomplete image at {scratch}')
            os.replace(scratch,dest)
            now=time.perf_counter()
            row=dict(frame=i,seconds=round(now-before,3),update=round(updated-before,3),wall=round(now-start,3),w=w,h=h,depth=depth,samples=spp,device=sc.cycles.device,threshold=sc.cycles.adaptive_threshold if sc.cycles.use_adaptive_sampling else 0,minimum=sc.cycles.adaptive_min_samples,tile=sc.cycles.tile_size if sc.cycles.use_auto_tile else 0,hip_rt=bool(getattr(prefs,'use_hiprt',False)) if gpu else False)
            row['samples']=sc.cycles.samples
            row['backdrop_mis']=env.get('BACKDROP_MIS','1')!='0'
            print('FRAME',base.name,json.dumps(row),flush=True)
            with (out/'timings.jsonl').open('a',encoding='utf-8') as fp:fp.write(json.dumps(row)+'\n')
