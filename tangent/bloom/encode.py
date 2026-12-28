"""Encode and verify the five-second silent plate with matching frame numbers."""
import os, json, subprocess
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
from pathlib import Path
import cv2 as cv, numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

here=Path(__file__).resolve().parent
folder=here/'clay_roll'
work=here/'chalk.part.mp4'
out=here/'chalk.mp4'
first,count=140,120
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
def still(frame):
    path=folder/f'{frame:04d}.png'
    p=cv.imread(str(path),cv.IMREAD_COLOR)
    if p is None:raise FileNotFoundError(path)
    return p
h,w,_=still(first).shape
assert (w,h)==(1280,540)
for frame in range(first,first+count):
    assert (folder/f'{frame:04d}.png').is_file(),frame
subprocess.run([get_ffmpeg_exe(),'-nostdin','-loglevel','warning','-y',
    '-threads','2','-filter_threads','1','-framerate','24','-start_number',str(first),
    '-i',str(folder/'%04d.png'),'-frames:v',str(count),'-an',
    '-vf','scale=out_range=tv:out_color_matrix=bt709','-c:v','libx264',
    '-threads','3','-pix_fmt','yuv444p','-crf','10','-preset','slow',
    '-g','24','-bf','0','-colorspace','bt709','-color_trc','bt709',
    '-color_primaries','bt709','-video_track_timescale','24000',
    '-movflags','+faststart',str(work)],check=True)
cap=cv.VideoCapture(str(work),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
assert cap.isOpened() and abs(cap.get(cv.CAP_PROP_FPS)-24.)<.0001
quality=[]
deltas=[]
last=None
for index in range(count):
    ok,rgb=cap.read()
    assert ok and rgb.shape==(h,w,3)
    assert rgb.std()>9.,index
    quality.append(cv.PSNR(still(index+first),rgb))
    assert quality[-1]>27.,(index,quality[-1])
    if last is not None:
        delta=float(cv.absdiff(rgb,last).mean())
        assert delta>.02,(index,delta)
        deltas.append(delta)
    last=rgb
assert not cap.read()[0]
cap.release()
work.replace(out)
facts=dict(width=w,height=h,frames=count,fps=24,pixel_format='yuv444p',codec='h264',
           silent=True,source=[first,first+count-1],bytes=out.stat().st_size,
           psnr_min_db=min(quality),psnr_mean_db=float(np.mean(quality)),
           mean_delta_min=min(deltas),mean_delta_max=max(deltas))
(here/'chalk.json').write_text(json.dumps(facts,indent=2)+'\n',encoding='utf-8')
print(json.dumps(facts,indent=2))
