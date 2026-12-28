"""Progress on the two photo sequences with per-shot forecasts. For local use."""
from pathlib import Path
import sys, statistics as stats, json, shutil, datetime
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from production import ROOT,scenes
cache=Path(sys.argv[sys.argv.index('--cache')+1]) if '--cache' in sys.argv else ROOT/'work'
hd='--hd' in sys.argv
def facts(name,sc):
    work=cache/name/('hd' if hd else 'roll')
    log=work/'timings.jsonl'
    files={int(f.stem):f.stat().st_size/1e6 for f in work.glob('[0-9][0-9][0-9][0-9].png')}
    entries=[json.loads(s) for s in (log.read_text().splitlines() if log.exists() else []) if s.endswith('}')]
    times={row['frame']:row['seconds'] for row in entries if row['frame'] in files}
    fallback=stats.median(times.values()) if times else (13.5 if hd else 49)
    base=stats.mean(files.values()) if files else (11.5 if hd else 25.5)
    estimates=[]
    marks=list(sc['marks'].items())+[('',576)]
    for (shot,start),(_,end) in zip(marks,marks[1:]):
        cohort=[f for f in files if start<=f<end]
        values=[times[f] for f in cohort if f in times]
        average=stats.median(values) if values else fallback
        if hd and not values:
            # Prior estimates for each shot until the first time is logged.
            average=({'At speed':12.,'Silver':8.,'Air brake':7.,'Inertia':10.,
                      'Piston No. 3':17.,'Braking distance':9.,'The washer':19.,
                      'Contact':12.,'Pass':10.,'First release':12.,'Straight eight':18.,
                      'Separation':11.,'The turn':12.}).get(shot,fallback)
        size=stats.mean(files[f] for f in cohort) if cohort else base
        to_go=end-start-len(cohort)
        estimates.append((average*to_go,size*to_go))
        if '-v' in sys.argv:print(f'{start:03d} {shot:20} {len(cohort):>3}/{end-start:<3} {average:5.1f} s {size:4.1f} MB')
    seconds,MB=map(sum,zip(*estimates))
    latest=[r['seconds'] for r in entries[-15:]]
    trend=('recent %.1fs last %3d at %.1fs'%(stats.mean(latest),entries[-1]['frame'],latest[-1])) if latest else 'planned'
    print(f"{name:8} {len(files):3}/576 {seconds/3600:4.2f} h left {sum(files.values())/1000:4.1f} GB made {MB/1000:4.1f} GB left {trend}")
    return seconds,MB
s,m=map(sum,zip(*(facts(n,c) for n,c in scenes.items())))
free=shutil.disk_usage(cache).free/1e9
print('Film frames',round(s/3600,2),'h left. Free',round(free,1),'GB. After film frames',round(free-m/1000,2),'GB.')
print('Estimated end of rolls, before stills, cuts and angle views', (datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=s)).strftime('%d %b %H:%M UTC'))
