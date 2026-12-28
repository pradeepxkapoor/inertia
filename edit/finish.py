"""Optically finish a Cycles sequence and lay back a 48 kHz mix.

Examples
    python edit/finish.py tangent
    python edit/finish.py braking --contact --folder work/braking/preview
    python edit/finish.py tangent --prints
"""
from pathlib import Path
import argparse, math, os, sys, subprocess, time, shutil, json
import imageio_ffmpeg as io
from optics import grade, load, small, np, cv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from production import scenes, ROOT, ART
def env_args():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('film',choices=['tangent','braking'])
    ap.add_argument('--contact',action='store_true')
    ap.add_argument('--prints',action='store_true')
    ap.add_argument('--arc',action='store_true')
    ap.add_argument('--also-prores',action='store_true')
    ap.add_argument('--hd',action='store_true',help='Write both wide 2560x1080 and standard 1920x1080 MP4 files.')
    ap.add_argument('--inside',action='store_true',help='Use the finished simulated X-ray sequence.')
    ap.add_argument('--raw',action='store_true')
    ap.add_argument('--no-fades',action='store_true')
    ap.add_argument('--cols',type=int,default=3)
    ap.add_argument('--cell',type=int,default=560)
    ap.add_argument('--crf',type=int,default=14)
    ap.add_argument('--preset',default='slow')
    ap.add_argument('--folder',type=Path)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--poster',type=int)
    ap.add_argument('--width',type=int)
    ap.add_argument('--first',type=int,default=0)
    ap.add_argument('--last',type=int)
    ap.add_argument('--every',type=int,default=1)
    return ap.parse_args()

def sheet(files,cols,cell,save,film,raw):
    h=round(cell*27/64)
    pad=9
    H=(h+32)*math.ceil(len(files)/cols)+pad
    canvas=np.zeros((H,cols*(cell+pad)+pad,3),np.uint8)+20
    for j,file in enumerate(files):
        row,col=divmod(j,cols)
        x=pad+col*(cell+pad)
        y=pad+row*(h+32)
        a=cv.resize(load(file),(cell,h),interpolation=cv.INTER_AREA)
        if not raw:a=grade(a,film,int(file.stem),grain=False)
        if a.dtype==np.uint16:a=(a/257.).astype('uint8')
        canvas[y:y+h,x:x+cell]=a[:h]
        cv.putText(canvas,f'{file.stem} / {int(file.stem)/24:.2f} s',(x+3,y+h+16),cv.FONT_HERSHEY_DUPLEX,.42,(180,187,193),1,cv.LINE_AA)
    save.parent.mkdir(exist_ok=True,parents=True)
    assert cv.imwrite(str(save),canvas,[cv.IMWRITE_JPEG_QUALITY,94])

def print_still(file,folder,film,title,raw):
    folder.mkdir(parents=True,exist_ok=True)
    image=load(file)
    if not raw:image=grade(image,film,int(file.stem),grain=False)
    elif image.dtype==np.uint8:image=image.astype(np.uint16)*257
    path=folder/f'{title}-{file.stem}.png'
    if not cv.imwrite(str(path),image,[cv.IMWRITE_PNG_COMPRESSION,4]):raise OSError(path)
    # A small proxy is used for the thumbnails in the local screening room.
    assert cv.imwrite(str(path.with_suffix('.jpg')),(small(image,1440)/257).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,95])
    print(path,image.shape,flush=True)
def angle_view(file,folder,film):
    folder.mkdir(parents=True,exist_ok=True)
    x=grade(load(file),film,int(file.stem),grain=False)
    path=folder/(file.stem+'.jpg')
    assert cv.imwrite(str(path),((x.astype(np.uint32)+128)//257).astype('uint8'),
                      [cv.IMWRITE_JPEG_QUALITY,95,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    if int(file.stem)%10==0:print(path.name,flush=True)
def clip(args,folder,save,info):
    f=args.film
    first=args.first
    last=info['total']-1 if args.last is None else args.last
    every=args.every
    ids=list(range(first,last+1,every))
    files=[folder/f'{fr:04d}.png' for fr in ids]
    missing=[path.name for path in files if not path.is_file()]
    if missing:raise FileNotFoundError(f'{len(missing)} required frames missing, starting with {missing[:6]}')
    im=load(files[0])
    H,W=im.shape[:2]
    w=args.width or W
    h=round(H*w/(W*2))*2
    mix=ROOT/'audio'/('Tangent.wav' if f=='tangent' else 'Braking.wav')
    if not mix.exists():raise FileNotFoundError(mix)
    save.parent.mkdir(parents=True,exist_ok=True)
    partial=save.with_name(save.stem+'.part.mp4')
    wide_name=save.with_name(save.stem+'-Scope.mp4')
    wide=save.with_name(save.stem+'-Scope.part.mp4')
    prores=partial.with_suffix('.mov')
    title=info['title'].replace('-',' ')
    if args.inside:title+=' / X-ray'
    if args.hd and (w,h)!=(2560,1080):raise ValueError('The HD print expects a 2560 x 1080 negative')
    dur=len(ids)*every/24
    fps=f'24/{every}'
    sources=[io.get_ffmpeg_exe(),'-v','warning','-hide_banner','-y','-f','rawvideo','-vcodec','rawvideo',
            '-pix_fmt','bgr48le','-s',f'{w}x{h}','-framerate',fps,'-i','-','-ss',str(first/24),'-t',str(dur),'-i',str(mix)]
    convert='scale=out_color_matrix=bt709:in_range=pc:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int'
    colour=',setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    common=['-map','0:v:0','-map','1:a:0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-metadata','title='+title,'-metadata','album=Inertia','-metadata','comment=Original procedural motion study']
    def web(filtergraph,path):
        return ['-c:v','libx264','-threads','5','-preset',args.preset,'-crf',str(args.crf),
                '-vf',filtergraph+',format=yuv420p'+colour,'-profile:v','high','-g','24' if args.hd else '48',
                '-tune','film','-c:a','aac','-b:a','320k','-movflags','+faststart',str(path)]
    master=['-vf',convert+',format=yuv422p10le'+colour,'-c:v','prores_ks','-threads','4','-profile:v','3','-vendor','apl0','-c:a','pcm_s24le',str(prores)]
    # Complete 64:27 image with 135 black lines above and below. Work in
    # 4:4:4 for the odd vertical offset, subsample only after padding.
    standard=convert.replace('scale=','scale=1920:810:')+',format=yuv444p,setsar=1,pad=1920:1080:0:135:black'
    command=sources+common+web(standard if args.hd else convert,partial)
    if args.hd:command+=common+web(convert,wide)
    if args.also_prores:command+=common+master
    t=time.perf_counter()
    poster=info['hero'] if args.poster is None else args.poster
    with subprocess.Popen(command,stdin=subprocess.PIPE) as job:
        for j,(frame,path) in enumerate(zip(ids,files)):
            source=im if j==0 else load(path)
            if source.shape!=im.shape or source.dtype!=im.dtype:raise ValueError(f'Inconsistent sequence at {path}')
            if args.raw:
                image=source.astype('uint16')*257 if source.dtype==np.uint8 else source
            else:
                image=grade(source,f,frame,grain=True)
            if frame==poster:
                proxy=small(image,min(1920,W))
                assert cv.imwrite(str(save.with_suffix('.jpg')),(proxy/257.).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,96])
            if not args.no_fades:
                fader=min(1.,(frame+2)/7,(info['total']-1-frame)/10)
                if fader<1.:image=cv.multiply(image,(fader*fader*(3.-2*fader),)*3)
            if w!=W:image=cv.resize(image,(w,h),interpolation=cv.INTER_AREA)
            job.stdin.write(memoryview(np.ascontiguousarray(image)).cast('B'))
            if j%24==0:print('Print',frame,'of',last,'elapsed',round(time.perf_counter()-t,1),flush=True)
        job.stdin.close()
        if job.wait():raise RuntimeError('Encoder exited without a complete file')
    os.replace(partial,save)
    if args.hd:os.replace(wide,wide_name)
    if args.also_prores:os.replace(prores,save.with_suffix('.mov'))
    print('Encoded',save,round(save.stat().st_size/1e6,2),'MB',round(time.perf_counter()-t,2),'s',flush=True)

def main():
    args=env_args()
    f=args.film
    info=scenes[f]
    if args.inside:args.raw=True
    folder=args.folder or ROOT/'work'/f/('arc' if args.arc else 'preview' if args.contact else 'print' if args.prints else 'transmission' if args.inside else 'hd' if args.hd else 'roll')
    if args.contact or args.prints or args.arc:
        files=[p for p in sorted(folder.glob('[0-9][0-9][0-9][0-9].png')) if args.first<=int(p.stem)<=(args.last if args.last is not None else info['total']-1)][::args.every]
        assert files,folder
        if args.contact:
            sheet(files,args.cols,args.cell,args.out or ROOT/'work'/f/'contact.jpg',f,args.raw)
        elif args.arc:
            for file in files:angle_view(file,args.out or ART/'Angles'/info['title'],f)
        else:
            for file in files:print_still(file,args.out or ART/'Prints',f,info['title'],args.raw)
    else:
        clip(args,folder,args.out or ART/(info['title']+('-X-ray' if args.inside else '')+'.mp4'),info)
if __name__=='__main__':main()
