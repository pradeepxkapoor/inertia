"""Build a portable, native version of the studio cut's 120-frame pullback."""
from pathlib import Path
import sys,subprocess,os
import soundfile as sf
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from production import ROOT,ART,BLENDER
def main():
    sound=ROOT/'work/show/launch.wav'
    if not sound.exists():
        subprocess.run([sys.executable,str(HERE/'mix.py'),'launch'],check=True)
    audio,sr=sf.read(sound,start=1140*2000,frames=120*2000)
    assert len(audio)==240000 and sr==48000
    take=ROOT/'work/show/studio.wav'
    sf.write(take,audio,sr,subtype='PCM_24')
    output=ART/'Scenes/Inertia-Studio.blend'
    build=output.with_name('Inertia-Studio.build.blend')
    cmd=[BLENDER,'-b','--factory-startup','-t','3','--python-exit-code','1']
    subprocess.run(cmd+['-P',str(HERE/'stage.py'),'--',str(take),str(build)],env=dict(os.environ,EXPORT_DUET='1'),check=True)
    subprocess.run(cmd[:3]+[str(build)]+cmd[3:]+['-P',str(HERE/'studio_file.py'),'--',str(take)],check=True)
    os.replace(build,output)
    print(output,round(output.stat().st_size/1e6,1),'MB')
if __name__=='__main__':main()
