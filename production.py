"""Build packed 3D films and render their shots, from the project folder.

    python production.py tangent bake
    python production.py braking preview 0:576:12
    python production.py tangent print 91 308 351 544
    python production.py braking roll --resume
    python production.py tangent status
"""
from pathlib import Path
import argparse, subprocess, os, sys, json, shutil, datetime, time, threading
from statistics import median
ROOT=Path(__file__).resolve().parent
ART=ROOT/'deliverables'
BLENDER=os.environ.get('BLENDER') or shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
scenes={
    'tangent':dict(title='Tangent',subframes=228,shutter=.27,total=576,hero=351,prints=[91,308,351,544],
        still_lens=.935,still_shift=.014,stops={308:7.8,351:11},frozen=351,arc=14,turns=81,pitch=3.5,pull=.11,
        marks={'Contact':0,'Pass':72,'First release':156,'Straight eight':228,'Separation':320,'The turn':468}),
    'braking':dict(title='The-Braking-Distance',subframes=251,shutter=.27,total=576,hero=454,prints=[84,322,454,534],
        still_lens=1.,still_shift=0.,stops={322:8.0,454:11,534:15.5},frozen=410,arc=14,turns=81,pitch=5,pull=.04,
        marks={'At speed':0,'Silver':60,'Air brake':132,'Inertia':180,'Piston No. 3':252,'Braking distance':340,'The washer':480})
}
presets={
    'bake':(3840,160,16,.009,24),
    'preview':(1280,16,8,.025,8),
    'roll':(3840,160,16,.009,24),
    'hd':(2560,80,16,.014,16),
    'print':(7680,288,16,.006,40),
    'arc':(2560,96,16,.012,16),
    'look':(1920,24,8,.024,8)}
def selected_frames(tokens,total):
    """Read frame numbers and end-exclusive slices using the renderer's rules."""
    selected=[]
    for token in tokens:
        if ':' in token:
            fields=[int(n) if n else None for n in token.split(':')]
            if len(fields)>3:
                raise ValueError(f'Use FROM:TO:STEP for a slice, got {token}')
            selected.extend(range(*slice(*fields).indices(total)))
        else:
            selected.append(int(token))
    if not selected or not all(0<=n<total for n in selected):
        raise ValueError(f'Select at least one frame between 0 and {total-1}.')
    return selected

def report(dest,total,expected=None):
    times=dest/'timings.jsonl'
    data=[]
    if times.exists():
        data=[json.loads(l) for l in times.read_text().splitlines() if l.strip().endswith('}')]
        if data:
            s=[r['seconds'] for r in data[-30:]]
            print(dest.name,'Latest',data[-1],'median',round(median(s),2),'s')
    imgs=[p for p in dest.glob('[0-9][0-9][0-9][0-9].png') if expected is None or int(p.stem) in expected]
    if expected is not None:total=len(expected)
    size=sum(f.stat().st_size for f in imgs)
    amount=f'{size/1e6:.2f} MB' if size<1e9 else f'{size/1e9:.2f} GB'
    print(len(imgs),'of',total,'frames,' if total!=1 else 'frame,',amount)
    if len(imgs)==1:print('Image',imgs[0])
    if imgs and data and total>len(imgs): print('ETA at this pace',datetime.timedelta(seconds=round((total-len(imgs))*median(s))))
    disk=next(p for p in (dest,*dest.parents) if p.is_dir())
    print('Space available',round(shutil.disk_usage(disk).free/1e9,2),'GB')

def watch_render(blender,seconds,finished,last):
    """Optional stall cutoff. Never counts setup or time in the GPU queue."""
    while not finished.wait(1):
        if last[0] is None or time.monotonic()-last[0]<seconds:continue
        if blender.poll() is None:
            print('No completed frame within',seconds,'s. Ending this render batch.',flush=True)
            blender.terminate()
        return

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film',choices=list(scenes))
    parser.add_argument('task',choices=['status','inspect']+list(presets))
    parser.add_argument('frames',nargs='*',help='Frame numbers or FROM:TO:STEP slices')
    for k in ('width','spp','depth','min','first','last','subframes','hero','batch','threads'):
        parser.add_argument('--'+k,type=int)
    for k in ('shutter','threshold','arc','pitch','pull','pivot'):
        parser.add_argument('--'+k,type=float)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--blend',type=Path)
    parser.add_argument('--cpu',action='store_true')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--freeze',action='store_true')
    parser.add_argument('--verbose',action='store_true')
    parser.add_argument('--profile',action='store_true')
    parser.add_argument('--frame-timeout',type=int,default=0,
                        help='Stop just this batch if a frame takes longer than N seconds (default off).')
    args=parser.parse_intermixed_args()
    info=scenes[args.film]; task=args.task
    total=info['turns'] if task=='arc' else info['total']
    negative=args.blend or (ART/'Scenes'/(info['title']+'.blend'))
    directory=ROOT/'work'/args.film/('roll' if task=='status' else task)
    dest=(args.output or (negative.parent if task=='bake' else directory)).resolve()
    if task=='status':
        if dest.name.lower()=='arc':total=info['turns']
        expected=info['prints'] if dest.name.lower()=='print' else None
        if args.frames:
            try:expected=set(selected_frames(args.frames,total))
            except ValueError as e:parser.error(str(e))
        report(dest,total,expected)
        return
    if task=='inspect':
        if not negative.is_file():raise FileNotFoundError(negative)
        subprocess.run([str(BLENDER),'-b','--factory-startup',str(negative.resolve()),'--python-exit-code','1',
                        '-P',str(ROOT/'shared'/'check_scene.py'),'--',str(dest)],cwd=ROOT,check=True)
        return
    w,s,d,thr,minimum=presets[task]
    env={**os.environ}
    # The valley's atmospheric fill is deliberately sampled on reflection
    # and camera paths only. Concentrate direct samples on the actual lights.
    if args.film=='tangent':env.setdefault('BACKDROP_MIS','0')
    # On this HIP machine, the acceleration structures for the silver car's
    # moving assemblies rebuild more quickly with software ray traversal.
    if task in ('preview','look') or (args.film=='braking' and task in ('roll','hd')):
        env.setdefault('HIP_RT','0')
    def override(**kw):env.update({k:str(v) for k,v in kw.items()})
    override(DEVICE='CPU' if args.cpu else env.get('DEVICE','HIP'),DENOISE_GPU=int(not args.cpu),
             WIDTH=args.width or w,SPP=args.spp or s,DEPTH=args.depth or d,FRAME_DIR=dest,
             THRESHOLD=args.threshold or thr,MINSPP=args.min or minimum,
             SKIP_EXISTING=int(args.resume),FREEZE=int(args.freeze or task=='print'),
             MARKERS=json.dumps(info['marks']),BAKE=int(task=='bake'),CHECK_BAKE=1,
             NEGATIVE=negative.stem,BAKE_START=args.first or 0,BAKE_END=total-1 if args.last is None else args.last,
             SHUTTER=info['shutter'] if args.shutter is None else args.shutter,
             SUBFRAMES=info['subframes'] if args.subframes is None else args.subframes,
             FAVORITE=info['hero'] if args.hero is None else args.hero)
    if task=='bake' and args.last is not None and args.hero is None:override(FAVORITE=args.first or 0)
    if task=='roll' and args.film=='braking' and args.spp is None and args.threshold is None:
        # The fine moving metal occupies a larger part of the image from
        # the release until the end of the wide shot. Keep each shot uniform.
        override(SHOT_SAMPLING=json.dumps([[0,180,128,.010],[480,576,128,.010]]))
    if task=='print':
        override(STILL_LENS=info['still_lens'],STILL_SHIFT=info['still_shift'],PRINT_STOPS=json.dumps(info['stops']))
    if task=='arc':
        override(VIEWS=info['turns'],PIVOT=args.pivot or info.get('pivot',0),
                 FAVORITE=info['frozen'] if args.hero is None else args.hero)
        override(**{k.upper():info[k] if getattr(args,k) is None else getattr(args,k) for k in ('arc','pull','pitch')})
    dest.mkdir(parents=True,exist_ok=True)
    # Keep Cycles' large tiled EXRs on the same drive as the negatives.
    # Blender creates and disposes of a unique child folder per process.
    if task in ('roll','hd','print','arc'):
        scratch=dest/'.render_temp'
        scratch.mkdir(exist_ok=True)
        override(TMPDIR=scratch,TEMP=scratch,TMP=scratch)
    base=[str(BLENDER),'-b','--factory-startup']
    if args.profile:base.append('--debug-cycles')
    if task in ('bake','look'):
        script=ROOT/args.film/'scene.py'
    else:
        if not negative.is_file():raise FileNotFoundError(f'Bake {negative} first.')
        base.append(str(negative.resolve()))
        script=ROOT/'shared'/('arc.py' if task=='arc' else 'printroll.py')
    if args.threads:base+=['--threads',str(args.threads)]
    base+=['--python-exit-code','1','-P',str(script),'--']
    frames=args.frames
    if not frames:
        if task=='preview':frames=['0:576:12','575']
        elif task=='print':frames=[str(i) for i in info['prints']]
        elif task=='look':frames=[str(info['hero'])]
    rolls=[frames]
    try:queue=selected_frames(frames,total) if frames else list(range(total))
    except ValueError as e:parser.error(str(e))
    if args.batch is not None and task in ('roll','hd','arc'):
        if args.batch<1:parser.error('Batch size must be positive')
        rolls=[list(map(str,queue[i:i+args.batch])) for i in range(0,len(queue),args.batch)]
    logs=ROOT/'work'/args.film/'logs'
    logs.mkdir(parents=True,exist_ok=True)
    log=logs/(task+'-'+datetime.datetime.now().strftime('%y%m%d-%H%M%S')+'.log')
    print('Detailed log',log,'Output',dest,flush=True)
    with log.open('w',encoding='utf8',buffering=1) as out:
        for frames in rolls:
            if (dest/'pause.after.frame').exists():break
            start=time.monotonic()
            process=subprocess.Popen(base+frames,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
            finished=threading.Event()
            last=[None]
            if args.frame_timeout>0:
                threading.Thread(target=watch_render,args=(process,args.frame_timeout,finished,last),daemon=True).start()
            try:
                for line in process.stdout:
                    if line.startswith(('RENDER ','FRAME ')):last[0]=time.monotonic()
                    out.write(line)
                    if args.verbose or line.startswith(('Pose ','Parameter:','Ready ','FRAME ','Selected ','RENDER ','HIP is busy','Transform discrepancies','Animation keys','Baking ','Traceback','Error:','Paused')):
                        print(line.strip(),flush=True)
                result=process.wait()
            finally:
                finished.set()
            if result:raise SystemExit(f'Blender stopped ({result}). Inspect {log}')
            print('Finished batch in',round(time.monotonic()-start,2),'seconds',flush=True)
    if task!='bake':
        report(dest,total,set(queue))
if __name__=='__main__':main()
