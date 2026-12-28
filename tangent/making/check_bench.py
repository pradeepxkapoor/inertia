"""Check the frame clock and cadence of the assembled insert."""
from pathlib import Path
import sys,subprocess,re
import numpy as np
import imageio_ffmpeg
HERE=Path(__file__).resolve().parent
def check(path):
    ff=imageio_ffmpeg.get_ffmpeg_exe()
    # Decode with the software decoder and inspect actual presentation
    # timestamps, before any output resampling or frame duplication.
    cmd=[ff,'-hide_banner','-nostdin','-threads','1','-i',str(path),
         '-filter_threads','1','-vf','showinfo,scale=352:198:flags=area',
         '-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-threads','1','-']
    output=subprocess.run(cmd,capture_output=True,check=True)
    log=output.stderr.decode('utf-8',errors='replace')
    info=log.split('Stream mapping:')[0]
    assert info.count('Video:')==1 and 'Audio:' not in info
    assert all(s in info for s in ('h264','yuv444p','bt709','1920x1080','24 fps','00:00:06.00')),info
    lines=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:\s*([.0-9-]+)',log)
    assert len(lines)==144,len(lines)
    pts=np.array([[float(t) for t in row] for row in lines])
    assert np.all(pts[:,0]==np.arange(144))
    assert np.ptp(np.diff(pts[:,1]))==0
    assert np.abs(pts[:,2]-np.arange(144)/24.).max()<1.e-4
    frames=np.frombuffer(output.stdout,dtype=np.uint8).reshape(144,198,352).astype('f')
    change=np.abs(np.diff(frames,axis=0)).mean(axis=(1,2))
    assert change.min()>.15,change.argmin()
    boundaries=np.arange(11,143,12)
    scale=change[boundaries]/((change[boundaries-1]+change[boundaries+1])*.5)
    print(info)
    print('144 distinct consecutive frames at 24 fps')
    print('Mean absolute luma change at reel joins relative to neighbouring frames',np.round(scale,3))
    if np.any(scale>2.):raise RuntimeError('Review transitions near '+str(boundaries[scale>2.]))
if __name__=='__main__':
    check(HERE/'bench.mp4')
