"""Keep the two frames of a stereo-height negative on a single clock.

The picture is one H.264 stream. The offline theatre can switch cameras or
show both by changing the crop without seeking a second media element.
"""
from frames import *
import imageio_ffmpeg as ff
import subprocess,argparse

SETS={'Bloom':('bloom','bloom-close',168,264),
      'Tide':('tide','tide-close',168,264),
      'Crossing':('crossing','return',1256,1356)}

def sync(P,key,out):
    a,b,start,stop=SETS[key]
    out.mkdir(exist_ok=True,parents=True)
    dest=out/(key+'.mp4')
    pending=out/(key+'.partial.mp4')
    cmd=[ff.get_ffmpeg_exe(),'-loglevel','error','-y','-xerror','-f','rawvideo',
         '-pixel_format','bgr24','-video_size','1920x1620','-framerate','24','-i','pipe:0',
         '-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p',
         '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
         '-c:v','libx264','-preset','medium','-threads','4','-crf','13','-bf','0','-g','6',
         '-movflags','+faststart','-metadata','title=INERTIA | Two cameras | '+key,str(pending)]
    thumbs=[]
    def thumb(x):return cv.cvtColor(cv.resize(x,(480,405),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as job:
        for i in range(start,stop):
            stack=np.vstack((P.coast(a,i),P.coast(b,i)))
            assert stack.shape==(1620,1920,3) and stack.dtype==np.uint8
            thumbs.append(thumb(stack))
            job.stdin.write(memoryview(stack).cast('B'))
        job.stdin.close()
        if job.wait():raise IOError(key)
    cap=cv.VideoCapture(str(pending))
    assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS)-24.)<.001
    errors=[]
    for i,t in enumerate(thumbs):
        ok,pic=cap.read()
        assert ok and pic.shape==(1620,1920,3),(key,i)
        u=thumb(pic)
        for sl in (slice(0,201),slice(204,405)):
            errors.append(cv.absdiff(u[sl],t[sl]).mean())
    assert not cap.read()[0]
    cap.release()
    # OpenCV may convert the HD matrix to RGB using a BT.601 default.
    # The tolerance allows for this small systematic difference.
    assert max(errors)<6.,(key,max(errors))
    os.replace(pending,dest)
    print(key,len(thumbs),'paired frames, max mean luma difference',round(max(errors),2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('sets',nargs='*',help='Bloom, Tide, Crossing or omit to make all')
    p.add_argument('--cache',type=Path,default=ROOT/'work')
    p.add_argument('--out',type=Path,default=ART/'Cameras')
    opt=p.parse_args()
    P=Plates(opt.cache)
    for k in opt.sets or SETS:sync(P,k,opt.out)
