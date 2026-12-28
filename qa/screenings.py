"""Inspect a full film from the six public cuts, including every audio sample.
Detect anomalous changes between the listed picture cuts. Inspect each flagged
frame pair before accepting delivery. Check chapter times, alignment and CRC.
"""
from pathlib import Path
import json,sys,os,argparse,subprocess,hashlib
import numpy as np,cv2 as cv
from validate import assert_audio,image,qa,ROOT,ART,fio
sys.path.insert(0,str(ROOT/'show'))
from names import reels,sections
from marque import cuts,T,B
from lab import studies,BTS,nextroll

def camera_changes(name):
    starts=[f for f,_ in sections[name]]
    if name in cuts:
        starts+=[j[0] for j in cuts[name]]
    else:
        film=BTS[name]
        for a,b,tag,action,roll in studies[film]+[nextroll[film]]:
            starts+=[int(a+k*(b-a)/len(roll)) for k in range(len(roll))]
            starts.append(b)
        starts+=([912+84,1068+82] if film==T else [240+92,900+60,900+108,1080+82])
    return sorted(set(starts))

def container(path,name):
    info=subprocess.run([fio.get_ffmpeg_exe(),'-v','error','-i',str(path),'-f','ffmetadata','pipe:1'],
                        capture_output=True,check=True)
    md=info.stdout.decode('utf8','replace')
    head,*chapters=md.split('[CHAPTER]')
    assert ('title='+reels[name][1]) in head,head
    if path.suffix=='.mp4':
        assert len(chapters)==len(sections[name]),md
        for (f,chapter),block in zip(sections[name],chapters):
            vals=dict(x.split('=',1) for x in block.splitlines() if '=' in x)
            a,b=map(int,vals['TIMEBASE'].split('/'))
            assert vals['title']==chapter,(vals,chapter)
            assert abs(int(vals['START'])*a/b-f/24)<.002,vals
    return len(chapters)

def scan(movie,name):
    file,title,count,cover=reels[name]
    report={'file':movie.name,'chapter_count':container(movie,name)}
    track=ROOT/'work/show'/(name+'.wav')
    audio=report['sound']=assert_audio(movie,track,count)
    assert all(x in audio['streams'][0] for x in ('1920x1080','24 fps','bt709'))
    assert audio['sync_correlation']>.98
    assert ('yuv422p10le' if movie.suffix=='.mov' else 'yuv420p') in audio['streams'][0]
    starts=camera_changes(name)
    change=[];value=[];flash=[]
    old=prev=None
    for i,v in enumerate(image(movie,480,270)):
        value.append(round(float(np.mean(v)),3))
        change.append(round(float(np.mean(cv.absdiff(prev,v))) if i else 0.,4))
        if old is not None:
            flash.append(min(change[-2:])-float(np.mean(cv.absdiff(old,v))))
        old,prev=prev,v
    assert len(change)==count,(len(change),count)
    assert max(value)>27 and value[-1]<2
    # Some closing titles follow a short optical dip to black.
    anomalies=[]
    for i in range(6,count-9):
        if min(abs(i-s) for s in starts)<=1:continue
        near=[change[k] for k in range(i-5,i+6) if k!=i and k not in starts]
        m=np.median(near)
        if change[i]>max(4+m,2.8*m):anomalies.append((i,'jump',change[i]))
        if flash[i-1]>max(2.5,.54*m):anomalies.append((i,'flash',round(flash[i-1],2)))
        if value[i]<1.4:anomalies.append((i,'black',value[i]))
        if change[i]==0 and change[i-1]==0 and m>.1:anomalies.append((i,'repeat',0))
    with movie.open('rb') as fd:report['sha256']=hashlib.file_digest(fd,'sha256').hexdigest()
    report.update(frames=count,luma=value,delta=change,cuts=starts,flags=anomalies)
    (qa/(file+'-'+movie.suffix[1:]+'-report.json')).write_text(json.dumps(report,indent=1),encoding='utf8')
    print(name,count,'frames checked.',len(anomalies),'points to review',anomalies[:12],flush=True)
    return report

def verify(name,folder,masters=None):
    title=reels[name][0]
    a=scan(folder/(title+'.mp4'),name)
    if masters:
        b=scan(masters/(title+'.mov'),name)
        diff=np.abs(np.array(a['luma'])-np.array(b['luma']))
        assert max(diff)<2.,max(diff)
        print('Maximum luma difference between prints',round(max(diff),2),flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('name',nargs='*')
    ap.add_argument('--out',type=Path,default=ART)
    ap.add_argument('--masters',type=Path)
    opt=ap.parse_intermixed_args()
    for name in opt.name or reels:verify(name,opt.out,opt.masters)
