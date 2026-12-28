"""Make the silent preview in the project introduction from the finished minute."""
from pathlib import Path
import argparse
import subprocess
import imageio_ffmpeg
from PIL import Image

root=Path(__file__).resolve().parents[1]
# Frame numbers are zero-based. Each cut ends just before its second number.
cuts=[(287,347),(414,468),(668,722),(810,858),(1052,1112)]

def make(movie,out):
    count=sum(b-a for a,b in cuts)
    picks='+'.join(f'between(n,{a},{b-1})' for a,b in cuts)
    filters=(f"select='{picks}',setpts=N/(24*TB),crop=1920:810:0:135:exact=1,"
             "scale=768:324:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601,"
             "setsar=1,format=yuv420p")
    out.parent.mkdir(exist_ok=True,parents=True)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-threads','4',
                    '-i',str(movie),'-map','0:v:0','-an','-sn','-map_metadata','-1','-map_chapters','-1',
                    '-vf',filters,'-r','24','-c:v','libwebp_anim','-quality','71','-compression_level','4',
                    '-loop','0',str(out)],check=True)
    with Image.open(out) as im:
        assert im.is_animated and im.size==(768,324) and im.n_frames==count
        assert im.info['loop']==0
        im.seek(count-1)
        im.load()
        assert abs(im.info['timestamp']+im.info['duration']-count*1000/24)<3
    print(out.name,count,'frames',out.stat().st_size,'bytes')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--movie',type=Path,default=root/'deliverables'/'Inertia.mp4')
    p.add_argument('--out',type=Path,default=root/'story'/'preview.webp')
    args=p.parse_args()
    make(args.movie,args.out)
