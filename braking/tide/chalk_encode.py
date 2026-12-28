"""Assemble and verify the 120 registered water exposures, without audio."""
from pathlib import Path
import os,struct,subprocess,shutil

HERE=Path(__file__).resolve().parent
SRC=HERE/'proofs'/'chalk'
MOVIE=HERE/'chalk.mp4'
COUNT=120
def ffmpeg():
    if os.getenv('FFMPEG'):return os.environ['FFMPEG']
    if shutil.which('ffmpeg'):return shutil.which('ffmpeg')
    from imageio_ffmpeg import get_ffmpeg_exe
    return get_ffmpeg_exe()
def encode():
    for f in range(140,260):
        file=SRC/f'water{f:03}.png'
        with file.open('rb') as stream:
            head=stream.read(24)
        assert head[:8]==b'\x89PNG\r\n\x1a\n'
        assert struct.unpack('>II',head[16:24])==(1280,540),file.name
    common=[ffmpeg(),'-hide_banner','-loglevel','error','-nostdin','-threads','1','-filter_threads','1']
    cmd=common+['-y','-framerate','24','-start_number','140','-i',str(SRC/'water%03d.png'),
        '-map','0:v:0','-frames:v',str(COUNT),'-an',
        '-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int',
        '-c:v','libx264','-profile:v','high444','-preset','slow','-crf','10','-threads','3',
        '-x264-params','threads=3:lookahead-threads=1:sync-lookahead=0:colorprim=bt709:transfer=bt709:colormatrix=bt709',
        '-pix_fmt','yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-movflags','+faststart',str(MOVIE)]
    subprocess.run(cmd,check=True)
    probe=common+['-i',str(MOVIE),'-map','0:v:0','-an','-vf','scale=256:108',
                  '-f','rawvideo','-pix_fmt','gray','-threads','1','pipe:1']
    packet=subprocess.run(probe,check=True,stdout=subprocess.PIPE).stdout
    size=256*108
    assert len(packet)==COUNT*size
    frames=[packet[i:i+size] for i in range(0,len(packet),size)]
    assert len(set(frames))==COUNT
    luminance=[sum(f)/size for f in frames]
    print('Decoded',len(frames),'distinct frames, mean luminance',round(min(luminance),2),'to',round(max(luminance),2))
    print(MOVIE,round(MOVIE.stat().st_size/1048576,2),'MiB')
if __name__=='__main__':encode()
