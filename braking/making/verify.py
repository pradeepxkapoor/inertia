"""Check timing, colour tags, frame sequence and a silent 24 fps delivery.

    python verify.py bench.mp4
    python verify.py bench.mp4 --sheet sheet.jpg
    python verify.py bench.mp4 --linkage
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name]='1'
import numpy as np
from blocking import COUNT,RATE

def verify(path,sheet=None,width=1920,height=1080):
    ff=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not ff:
        from imageio_ffmpeg import get_ffmpeg_exe
        ff=get_ffmpeg_exe()
    # Decode every frame using one CPU worker. Sampling the same downscaled
    # raster on every exposure catches missing frames and accidental holds.
    cmd=[ff,'-nostdin','-hide_banner','-filter_threads','1','-threads','1','-i',str(path),
         '-map','0:v:0','-vf','scale=432:243:in_color_matrix=bt709:out_range=full:flags=lanczos',
         '-fps_mode','passthrough','-pix_fmt','rgb24','-c:v','rawvideo','-threads','1',
         '-f','rawvideo','pipe:1']
    run=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    log=run.stderr.decode('utf8',errors='replace').split('Stream mapping:')[0]
    streams=[l.strip() for l in log.splitlines() if 'Stream #' in l]
    assert len(streams)==1 and 'Video: h264' in streams[0],streams
    for tag in (f'{width}x{height}',f'{RATE} fps','yuv444p','bt709'):
        assert tag in streams[0],streams[0]
    assert '00:00:06.00' in log,log
    data=np.frombuffer(run.stdout,np.uint8).reshape(-1,243,432,3)
    assert len(data)==COUNT,len(data)
    changes=[float(np.mean(np.abs(a.astype(np.int16)-b))) for a,b in zip(data,data[1:])]
    assert min(changes)>.05,'Repeated or near-static frames'
    print(streams[0])
    print(f'{len(data)} consecutive frames. Change range {min(changes):.2f} to {max(changes):.2f} per channel.')
    if sheet:
        from PIL import Image
        mosaic=Image.new('RGB',(4*432,6*243))
        for i,k in enumerate([0,5,11,17,23,29,35,41,47,53,59,65,71,77,83,89,95,101,107,113,119,125,132,143]):
            mosaic.paste(Image.fromarray(data[k]),(i%4*432,i//4*243))
        mosaic.save(sheet,quality=96,subsampling=0)

def linkage(path):
    """Check both actuator axes and the clearance at the running lip."""
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'src'))
    from buck import plan
    with np.load(path) as d:
        transform=d['motion'].astype(float)
        assert transform.shape[0]==COUNT and np.isfinite(transform).all()
        # Stock 15 identifies the two sliding shafts. The ordered rig puts the
        # corresponding barrel immediately before each shaft.
        rods=np.unique(d['joint'][d['tri'][d['mat']==15].ravel()])
        assert len(rods)==2
        outer=transform[103:,rods-1]
        inner=transform[103:,rods]
    displacement=inner[:,:,:,3]-outer[:,:,:,3]
    length=np.linalg.norm(displacement,axis=-1)
    error=max(np.max(np.abs(displacement-M[:,:,:,2]*length[:,:,None])) for M in (outer,inner))
    # Intersect a conservative cylinder, the 37 mm collar continued in both
    # directions, with the curved deck at the height of the running lip.
    angle=np.arange(64)*np.pi/32.
    circle=np.stack((np.cos(angle),np.sin(angle)),axis=0)*.0185
    shell=outer[:,:,:,3,None]+np.einsum('tnij,jv->tniv',outer[:,:,:,:2],circle)
    direction=outer[:,:,:,2,None]
    z=.827
    for step in range(6):
        h=(z-shell[:,:,2,:])/direction[:,:,2,:]
        end=shell+direction*h[:,:,None,:]
        x=end[:,:,0,:]
        y=end[:,:,1,:]
        z=plan(x,y)[:,:,:,2]-.0093
    assert np.abs(z-end[:,:,2,:]).max()<1.e-5,'Deck height did not converge'
    # Rounded slot, 19 mm corner and 1.69 mm lip, in the deck's plan view.
    delta=np.stack((np.abs(x+1.263)-(.094-.019),np.abs(np.abs(y)-.467)-(.023-.019)),axis=-1)
    clearance=.019-np.linalg.norm(np.maximum(delta,0.),axis=-1)-.00169
    assert clearance.min()>0. and error<1.e-5,'Check ram registration'
    print(f'Minimum sampled clearance at the slot lip {1000*clearance.min():.2f} mm.')
    print(f'Maximum shaft axis deviation {1000*error:.5f} mm.')

def check_linkage():
    import tempfile
    from bench import HERE,build
    blender=os.environ.get('BLENDER') or shutil.which('blender') or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        path=Path(tmp)/'drawing.npz'
        build(blender,path)
        linkage(path)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('movie',type=Path,nargs='?',default=Path(__file__).with_name('bench.mp4'))
    parser.add_argument('--sheet',type=Path)
    parser.add_argument('--linkage',action='store_true',help='Rebuild the mechanical geometry and check the two actuator paths')
    args=parser.parse_args()
    verify(args.movie,args.sheet)
    if args.linkage:check_linkage()
