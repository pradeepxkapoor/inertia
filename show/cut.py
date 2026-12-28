"""Cut and print the 24 fps main film, studio cut, portraits and breakdowns.

    python show/cut.py confluence launch
    python show/cut.py making-blue making-silver --masters work/masters

No proxy or rehearsal image can be used in a release render. A missing
piece stops the conform. Only a completed reel replaces the last print.
"""
from marque import *
from names import reels,sections
import lab
import subprocess,time,argparse,sys
import imageio_ffmpeg as ff
from pathlib import Path
import soundfile as sf

def metadata(name):
    chapter=sections[name]
    doc=';FFMETADATA1\n'
    for i,(first,title) in enumerate(chapter):
        end=chapter[i+1][0] if i+1<len(chapter) else reels[name][2]
        doc+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={first}\nEND={end}\ntitle={title}\n'
    path=ROOT/'work'/'show'/(name+'.txt')
    path.write_text(doc,encoding='utf8')
    return path

def print_reel(name,cache,out,masters=None,preset='slow',crf=14):
    base,display,total,hero=reels[name]
    out.mkdir(exist_ok=True,parents=True)
    wav=ROOT/'work'/'show'/(name+'.wav')
    audio=sf.info(wav)
    assert audio.frames==total*2000 and audio.channels==2 and audio.samplerate==48000
    save=out/(base+'.mp4')
    partial=out/(base+'.part.mp4')
    # Carry the camera negative through the grade, resize and fades in
    # 16 bits per channel. Lettering and breakdown composites use 8 bits.
    full=name in cuts
    source=[ff.get_ffmpeg_exe(),'-hide_banner','-loglevel','warning','-y','-xerror',
        '-f','rawvideo','-pix_fmt','bgr48le' if full else 'bgr24','-s','1920x1080','-framerate','24','-i','pipe:0',
        '-i',str(wav),'-f','ffmetadata','-i',str(metadata(name))]
    convert='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int'
    stamp=',setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    common=['-map','0:v:0','-map','1:a:0','-map_metadata','2','-metadata','title='+display,
            '-metadata','album=Inertia','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
    times=','.join(f'{f/24:.8f}' for f,_ in sections[name])
    command=source+common+['-map_chapters','2','-vf',convert+',format=yuv420p'+stamp,
        '-c:v','libx264','-threads','6','-tune','film','-profile:v','high','-crf',str(crf),
        '-preset',preset,'-g','24','-force_key_frames',times,'-c:a','aac','-b:a','320k','-movflags','+faststart',str(partial)]
    if masters:
        masters.mkdir(exist_ok=True,parents=True)
        master=masters/(base+'.mov')
        interim=masters/(base+'.part.mov')
        command+=common+['-map_chapters','-1','-vf',convert+',format=yuv422p10le'+stamp,
             '-c:v','prores_ks','-profile:v','3','-threads','4','-vendor','apl0','-c:a','pcm_s24le',str(interim)]
    clock=time.monotonic()
    p=Plates(cache,proof=False)
    poster=None
    with subprocess.Popen(command,stdin=subprocess.PIPE,bufsize=1024*1024*8) as job:
        try:
            for f in range(total):
                img=shoot(p,name,f,full=True) if full else lab.show(p,name,f)
                if full and img.dtype==np.uint8:img=img.astype('<u2')*257
                assert img.dtype==('<u2' if full else 'uint8') and img.shape==(1080,1920,3),f
                if f==hero:poster=bgr(img).copy()
                job.stdin.write(memoryview(np.ascontiguousarray(img)).cast('B'))
                if f%96==95 or f==total-1:
                    print(name,f+1,'/',total,round(time.monotonic()-clock,1),'s',flush=True)
        finally:
            job.stdin.close()
            for cap in p.caps.values():cap.release()
        if job.wait():raise RuntimeError('Interrupted encoder')
    assert poster is not None
    assert cv.imwrite(str(save.with_suffix('.jpg')),poster,[cv.IMWRITE_JPEG_QUALITY,97])
    if masters:os.replace(interim,master)
    os.replace(partial,save)
    print('Printed',save.name,round(save.stat().st_size/1e6,2),'MB',flush=True)
    lab.archive.cache_clear()
    lab.motion.cache_clear()
    lettering.cache_clear()
    font.cache_clear()
    return save

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name',nargs='*')
    parser.add_argument('--cache',type=Path,default=ROOT/'work')
    parser.add_argument('--out',type=Path,default=ART)
    parser.add_argument('--masters',type=Path)
    parser.add_argument('--crf',type=int,default=14)
    parser.add_argument('--preset',default='slow')
    args=parser.parse_intermixed_args()
    for name in args.name or reels:
        if name not in reels:raise ValueError(name)
        print_reel(name,args.cache,args.out,args.masters,args.preset,args.crf)
