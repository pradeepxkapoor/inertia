"""Exercise a clean extracted source build and validate the released archives."""
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from hashlib import sha256
import sys, os, json, subprocess
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from production import scenes,ART,BLENDER
from show.names import reels
from press import ZCODE,ZEDIT,ZFILMS
from show.contact import views
def verify(path):
    with ZipFile(path) as z:
        manifest='Inertia/SHA256SUMS.txt'
        names=set()
        for line in z.read(manifest).decode('utf8').splitlines():
            digest,f=line.split('  ',1)
            name='Inertia/'+f
            assert not f.startswith(('/', '\\')) and '..' not in Path(f).parts and name not in names
            names.add(name)
            h=sha256()
            with z.open(name) as stream:
                while block:=stream.read(1<<20):h.update(block)
            assert digest==h.hexdigest(),f
        assert sorted(z.namelist())==sorted([manifest,*names])
        print(path.name,len(names),'files pass checksum and CRC',flush=True)
        return names
def equal(a,b):
    assert a.is_file() and a.stat().st_size>0,a
    if b.is_file():
        if a.suffix in {'.json','.js'}:
            assert a.read_text(encoding='utf8')==b.read_text(encoding='utf8'),a
        else:assert sha256(a.read_bytes()).digest()==sha256(b.read_bytes()).digest(),a
def test(scratch):
    py=sys.executable
    names=verify(ZCODE)
    scratch.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=scratch) as td:
        source=Path(td)/'Inertia'
        with ZipFile(ART/'Inertia-Source.zip') as z:
            z.extractall(td)
        for line in (source/'SHA256SUMS.txt').read_text().splitlines():
            h,f=line.split('  ',1)
            assert h==sha256((source/f).read_bytes()).hexdigest(),f
        print('Sources match digest',flush=True)
        def run(*args):
            print('Testing',*args,flush=True)
            p=subprocess.run(args,cwd=source,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
            if p.returncode!=0:print(p.stdout[-3200:]);p.check_returncode()
        for step in ['story/check.py','show/archive.py','show/contact.py','show/names.py']:
            run(py,step)
        run(py,'show/keyart.py','--cards')
        for f in ['braking','tangent']:
            index=Path('show/plates')/f/'index.json'
            equal(source/index,root/index)
        for f in ['takes.js','reels.js','The-Braking-Distance-Bench.jpg','Tangent-Bench.jpg']:
            equal(source/'deliverables'/f,ART/f)
        takes=sorted((source/'deliverables/Takes').glob('*/*.png'))
        assert len(takes)==2*sum(len(v) for v in views.values())
        for p in takes:equal(p,root/p.relative_to(source))
        for film,keys in [('tangent',['81','155','240','292','365','426']),
                          ('braking',['88','180','295','375','557','633'])]:
            run(py,'show/board.py','making-'+('blue' if film=='tangent' else 'silver'),*keys,'--final')
            assert (source/'qa/board.jpg').stat().st_size>30000
        for film in ['tangent','braking']:
            name=scenes[film]['title']
            sound='Braking.wav' if film=='braking' else 'Tangent.wav'
            run(py,'audio/'+film+'.py')
            assert (source/'audio'/sound).read_bytes()==(root/'audio'/sound).read_bytes(),sound
            run(py,'production.py',film,'bake','--threads','4','--cpu')
            run(py,'production.py',film,'inspect')
            path=Path('work')/film/'inspect'/(name+'.json')
            b=json.loads((source/path).read_text())
            assert b['frames']==576 and b['fiducials']=={str(i):k for k,i in scenes[film]['marks'].items()}
            if (root/path).is_file():
                a=json.loads((root/path).read_text())
                print(name,'report differences',sorted(k for k in a if a[k]!=b[k]),flush=True)
                assert a['frames']==b['frames'] and a['fiducials']==b['fiducials']
            if film=='braking':
                run(BLENDER,'-b','--factory-startup','deliverables/Scenes/'+name+'.blend','-t','4','--python-exit-code','1','-P','braking/src/verify.py')
            else:
                run(BLENDER,'-b','--factory-startup','-t','4','--python-exit-code','1','-P','tangent/verify.py')
            run(py,'production.py',film,'preview','544' if film=='tangent' else '322','--cpu','--threads','4','--spp','5','--width','640')
            if film=='braking':run(py,'qa/hubs.py')
            run(py,'edit/transmission.py',film)
            image=Path('deliverables')/'Prints'/f"{name}-{scenes[film]['prints'][0]:04d}-inside.png"
            # Different thread counts can change the last bit of a matrix.
            import cv2 as cv
            test_im=cv.imread(str(source/image),cv.IMREAD_UNCHANGED)
            assert test_im.shape==(3240,7680,3) and test_im.dtype.name=='uint16' and test_im.std()>1000
            if (root/image).is_file():
                original=cv.imread(str(root/image),cv.IMREAD_UNCHANGED)
                assert test_im.shape==original.shape
                error=cv.absdiff(test_im,original).mean()
                print('X-ray mean error on 65535 levels',round(error,4),flush=True)
                assert error<12
                del original
            del test_im
            run(py,'show/layers.py',film,'351')
            layer=cv.imread(str(source/'work'/film/'layers/0351.png'),cv.IMREAD_UNCHANGED)
            assert layer.shape==(810,1920,4) and layer[...,3].max()==255 and layer[...,3].min()==0
        run(py,'show/mix.py')
        import soundfile
        for key in reels:
            mix=Path('work/show')/(key+'.wav')
            audio=soundfile.info(source/mix)
            assert (audio.samplerate,audio.channels,audio.frames)==(48000,2,2000*reels[key][2])
            equal(source/mix,root/mix)
        run(py,'show/paths.py')
        import numpy as np
        for key in ['tangent','braking']:
            path=Path('work')/key/'paths.npz'
            with np.load(source/path) as a:
                for k in ('pos','matrix'):
                    assert a[k].shape[0]==576 and np.isfinite(a[k]).all(),(key,k)
                if (root/path).is_file():
                    with np.load(root/path) as b:
                        assert set(a.files)==set(b.files)
                        for k in ('pos','matrix'):
                            assert np.max(np.abs(a[k]-b[k]))<.0001,(key,k)
        run(py,'show/duet.py')
        run(py,'show/photograph.py','360','479','--small','--cpu','--threads','4')
        for i in ('0360','0479'):
            p=cv.imread(str(source/'qa/stage'/(i+'.png')))
            assert p.shape[1]==800 and p.shape[0]>330 and p.max()>100 and p.std()>12,i
            original=root/'qa/macro'/(i+'.png')
            if original.exists():
                q=cv.imread(str(original))
                if p.shape==q.shape:
                    err=cv.absdiff(q,p).mean()
                    print('Studio',i,'mean difference',round(err,4),'of 255',flush=True)
                    assert err<5
        run(py,'horizon/assets.py')
        run(py,'horizon/assemble.py','--threads','4')
        cam=Path('show/plates/camera.json')
        a=json.loads((source/cam).read_text())
        b=json.loads((root/cam).read_text())
        assert len(a)==456 and set(a)==set(b)
        assert max(np.max(np.abs(np.array(a[k])-b[k])) for k in a)<.0001
        params=[('bloom',225),('tide',225),('bloom-close',232),('tide-close',216),('crossing',1092),('return',1299)]
        for unit,frame in params:
            run(py,'horizon/photograph.py',unit,str(frame),'--cpu','--threads','4','--spp','4','--width','512','--resume')
            file=source/'work'/unit/f'{frame:04d}.png'
            img=cv.imread(str(file),cv.IMREAD_UNCHANGED)
            assert img.shape==(216,512,3) and img.dtype==np.uint16 and img.std()>3500,file
            size=file.stat().st_size
            run(py,'horizon/photograph.py',unit,str(frame),'--width','512','--resume','--cpu')
            assert file.stat().st_size==size
        run(py,'show/board.py','making-blue','1340','1508','1588','--final')
        run(py,'show/board.py','making-silver','1340','1508','1588','--final')
        run(py,'press.py','--source')
        assert verify(source/'deliverables'/ZCODE.name)==names
        print('Clean source build passed for all six scenes, both alternative close-ups, motion and sound',flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archives',action='store_true')
    p.add_argument('--scratch',type=Path,default=root/'qa')
    p.add_argument('--output',type=Path,default=root)
    a=p.parse_args()
    if a.archives:
        ZFILMS=a.output/ZFILMS.name
        ZEDIT=a.output/ZEDIT.name
        verify(ZCODE)
        films=verify(ZFILMS)
        assert films=={'Inertia/'+v[0]+'.mp4' for v in reels.values()}
        full=verify(ZEDIT)
        assert films<=full
        with ZipFile(ZEDIT) as z:
            assert sha256(z.read('Inertia/'+ZCODE.name)).digest()==sha256(ZCODE.read_bytes()).digest()
    else:test(a.scratch.resolve())
