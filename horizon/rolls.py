"""Serial Cycles print run for the colour films. Skips complete frames.
Run from project root. All exposures use the models in deliverables/Scenes.
"""
from pathlib import Path
import sys,statistics,subprocess,argparse,json,time
from datetime import datetime,timezone,timedelta
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'show')]
from photograph import ROOT,targets,valid,units
from postcards import stills

# Maximum camera samples, adaptive floor, noise threshold, representative frames
settings={
 'tide':(96,16,.012,[0,51,88,110,157,225,270,284,335]),
 'bloom':(96,16,.012,[4,49,87,128,151,191,225,271,298,335]),
 'crossing':(96,16,.012,[4,48,78,139,549,902,948,997,1081,1092,1144,1187,1256,1280,1327]),
 'tide-close':(128,24,.010,[168,187,216,240,263]),
 'bloom-close':(128,24,.010,[168,195,221,232,255]),
 'return':(96,16,.012,[1256,1268,1276,1300,1337])}
posters={k:f for k,f,_ in stills.values()}

def inventory(which,folder,expected,width):
    times={}
    stamp=folder/'timings.jsonl'
    if stamp.exists():
        for s in stamp.read_text().splitlines():
            if s.endswith('}'):
                rec=json.loads(s)
                if rec['w']==width:times[rec['frame']]=rec['seconds']
    complete=[]
    for n in expected:
        path=folder/f'{n:04d}.png'
        if valid(path,width,round(width*27/128)*2,16):
            complete.append(n)
    values=[v for k,v in times.items() if k in complete]
    made=len(complete)
    left=len(expected)-made
    eta=0
    rate='unmeasured'
    if values:
        # Resuming the render has a one-off upload cost. Exclude the first
        # time once there are enough samples for a useful estimate.
        mean=statistics.mean(values[1:] if len(values)>4 else values)
        rate=f'{mean:.1f} s/frame'
        eta=left*mean
        recent=statistics.mean(values[-min(len(values),9):])
        if left:rate+=f', recently {recent:.1f} s'
        rate+=f', {eta/3600:.2f} h left'
    print(f'{which:13} {made:4d}/{len(expected):4d}   {rate}',flush=True)
    return eta if values or not left else None

def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('shots',nargs='*',metavar='UNIT',help=', '.join(settings))
    ap.add_argument('--cache',type=Path,default=ROOT/'work')
    g=ap.add_mutually_exclusive_group()
    g.add_argument('--pilot',action='store_true',help='Print representative frames into the master folders')
    g.add_argument('--stills',action='store_true',help='Expose the five single-frame 7680 pixel negatives')
    ap.add_argument('--status',action='store_true',help='List verified files and estimate rendering time')
    ap.add_argument('--cpu',action='store_true')
    ap.add_argument('--threads',type=int,default=6)
    ap.add_argument('--batch',type=int,default=84)
    opt=ap.parse_args()
    if opt.batch<1:ap.error('Use a positive batch size')
    shots=opt.shots or list(posters if opt.stills else settings)
    cache=opt.cache.resolve()
    est=0;unknown=[]
    for name in shots:
        if name not in settings or (opt.stills and name not in posters):ap.error('No such shot '+name)
        spp,floor,thr,some=settings[name]
        folder=cache/name
        width=1920
        extra=[]
        poses=some if opt.pilot else targets(name)
        if opt.stills:
            width=7680
            poses=[posters[name]]
            folder=cache/('posters-'+name)
            spp,floor,thr=208,32,.007
            extra+=['--freeze']
        if not opt.status:
            if opt.cpu:extra+=['--cpu','--threads',str(opt.threads)]
            if (cache/'pause.after.frame').exists() or (folder/'pause.after.frame').exists():
                print('Paused before',name,flush=True);return
            cmd=[sys.executable,'-u',str(here/'photograph.py'),name,*map(str,poses),
                 '--cache',str(cache),'--output',str(folder),'--resume','--width',str(width),
                 '--spp',str(spp),'--min-spp',str(floor),'--threshold',str(thr),
                 '--batch',str(opt.batch),*extra]
            subprocess.run(cmd,cwd=ROOT,check=True)
            if (folder/'pause.after.frame').exists():print('Paused on',name,flush=True);return
        seconds=inventory(name,folder,poses,width)
        if seconds is None:unknown.append(name)
        else:est+=seconds
    if opt.status and est>0:
        print(f'Estimated {est/3600:.2f} h for measured sequences')
        if not unknown:print('Estimated end', (datetime.now(timezone.utc)+timedelta(seconds=est)).strftime('%d %b %H:%M UTC'))
        else:print('Remaining time excludes',', '.join(unknown))
if __name__=='__main__':run()
