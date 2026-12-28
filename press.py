"""Package just the reproducible production and the finished edition.

    python press.py --source
    python press.py
"""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
import os, json, argparse, shutil, struct, re
from production import ROOT,ART,scenes
from show.names import reels
from show.contact import outdoor,views
ZCODE=ART/'Inertia-Source.zip'
ZEDIT=ROOT/'Inertia.zip'
ZFILMS=ROOT/'Inertia-Films.zip'

def filespec(root,patterns):
    result=set()
    for pat in patterns:
        values=[p for p in root.glob(pat) if p.is_file() and not p.is_symlink()]
        if not values:raise FileNotFoundError(root/pat)
        for p in values:
            if any(c.startswith('.') or c=='__pycache__' for c in p.relative_to(root).parts):continue
            result.add(p)
    return sorted(result)

def source():
    files=filespec(ROOT,[
        'production.py','BUILD.md','requirements.txt','press.py','inputs.py','inputs.json',
        'README.md','LICENSE','NOTICE.md','CONTRIBUTING.md',
        'story/*.html','story/*.css','story/*.js','story/*.py','story/*.md','story/plates/*.jpg','story/preview.webp',
        'docs/*.md','docs/*.html','docs/*.js','docs/*.css','docs/story/*.jpg',
        'audio/dub.py','audio/braking.py','audio/tangent.py','audio/*.wav',
        'braking/scene.py','braking/src/*.py','tangent/scene.py','tangent/code/*.py','tangent/verify.py','tangent/validation.json',
        'shared/*.py','shared/assets/*.jpg','shared/assets/*.hdr','shared/assets/*.json',
        'edit/*.py','show/*.py','show/plates/*/index.json','show/plates/braking/bearing.json','show/plates/braking/bearing.mp4',
        'qa/validate.py','qa/viewer_check.py','qa/clearance.py','qa/studies.py','qa/pace.py',
        'qa/screenings.py','qa/edition_test.py','qa/register.py','qa/premiere_check.py','qa/hubs.py','qa/tide_rims.py',
        'deliverables/INERTIA.html','deliverables/Premiere.html','deliverables/*.js','deliverables/Credits.txt',
        'deliverables/type/Archivo.ttf','deliverables/type/OFL.txt'])
    for folder in ['braking','tangent']:
        for suffix in ['*.md','*.txt']:
            files.extend(x for x in sorted((ROOT/folder).glob(suffix)) if x.is_file())
        making=ROOT/folder/'making'
        files+=filespec(making,['takes.md','bench.md','*.py','bench.mp4','contact.jpg' if folder=='braking' else 'takes.jpg'])
        files+=sorted(making.glob('master.jpg'))
        doc=(making/'takes.md').read_text(encoding='utf8')
        original=re.findall(r'^\|\s*\d+\s*\|[^\n]*?((?:braking/test|tangent)/[^\x60\]\)\n]+\.(?:png|jpg))',doc,re.M)
        assert len(original)==(28 if folder=='braking' else 24)
        files+=filespec(ROOT,original)
    files+=filespec(ROOT,['show/plates/camera.json','horizon/Notes.md','horizon/*.py',
        'tangent/bloom/bake.ps1','tangent/bloom/layers.ps1','tangent/bloom/verified.json',
        'tangent/bloom/chalk.json','braking/tide/proofs/playback.json'])
    files=[p for p in files if p!=ROOT/'horizon/gate.py']
    for asset in ('the_sky_is_on_fire','industrial_sunset_puresky','cliff_side','seaside_rock','coast_land_rocks_01'):
        files+=filespec(ROOT/'horizon/assets',[asset+'.json',asset+'_*'])
    for film,folder in [('tangent','bloom'),('braking','tide')]:
        path=ROOT/film/folder
        doc=(path/'plates.md').read_text(encoding='utf8')
        photos=re.findall(r'\]\(([^()]+\.png)\)',doc)
        assert len(photos)==7
        files+=filespec(path,['*.py','*.md','chalk.mp4',*photos])
        files+=filespec(ROOT/film,outdoor[film].values())
    files=sorted(set(files))
    for p in files:
        assert p.name=='LICENSE' or p.suffix.lower() in {'.ps1','.py','.ttf','.txt','.md','.json','.jpg','.png','.mp4','.hdr','.wav','.js','.html','.css','.webp'},p
    assert not any('source' in p.relative_to(ROOT).parts for p in files)
    return files

def launch():
    names=[item[0] for item in reels.values()]
    return filespec(ART,[name+'.mp4' for name in names])

def edition():
    group=filespec(ART,['INERTIA.html','Premiere.html','Credits.txt','program.js','angles.js','type/Archivo.ttf','type/OFL.txt',ZCODE.name])
    group+=launch()
    group+=filespec(ART,[d[0]+'.jpg' for d in reels.values()])
    group+=filespec(ART,['Tangent-Bench.jpg','The-Braking-Distance-Bench.jpg'])
    takes=filespec(ART,['Takes/*/*.png'])
    assert len(takes)==2*sum(len(x) for x in views.values())
    group+=takes
    group+=filespec(ART,['takes.js','reels.js','premiere.js','cameras.js','glass.js'])
    group+=filespec(ART,['Scenes/'+p+'.blend' for p in ('Inertia-Studio','Inertia-Crossing','Tangent-Bloom','The-Braking-Distance-Tide')])
    group+=filespec(ART,['Cameras/'+p+'.mp4' for p in ('Bloom','Tide','Crossing')])
    for label in ('Grid','Release','Crossing','Bloom','Tide','Poppy','Filament'):
        group+=filespec(ART,['Inertia-'+label+'.jpg','Prints/Inertia-'+label+'.png'])
        with (ART/'Prints'/('Inertia-'+label+'.png')).open('rb') as fp:
            assert struct.unpack('>IIB',fp.read(25)[16:])==(7680,3240,16)
            fp.seek(-8,2)
            assert fp.read(4)==b'IEND'
    for film,d in scenes.items():
        name=d['title']
        group+=filespec(ART,['Scenes/'+name+'.blend'])
        for suffix in ['', '-X-ray']:
            group+=filespec(ART,[name+suffix+'.jpg',name+suffix+'.mp4',name+suffix+'-Scope.mp4'])
        detail=filespec(ART,['Prints/'+name+'-????.png'])
        assert [p.name for p in detail]==[f'{name}-{i:04d}.png' for i in sorted(d['prints'])],detail
        detail+=filespec(ART,[f"Prints/{name}-{d['prints'][0]:04d}-inside.png"])
        for p in detail:
            assert p.with_suffix('.jpg').is_file()
            with p.open('rb') as fp:
                sig=fp.read(25)
                w,h,depth=struct.unpack('>IIB',sig[16:])
                assert w==7680 and h==3240 and depth==16
                fp.seek(-8,2)
                assert fp.read(4)==b'IEND'
            group.extend([p,p.with_suffix('.jpg')])
        turns=filespec(ART,['Angles/'+name+'/*.jpg'])
        assert [p.name for p in turns]==[f'{i:04d}.jpg' for i in range(d['turns'])]
        group+=turns
    return group

def compress(path,base,files):
    size=sum(p.stat().st_size for p in files)
    if shutil.disk_usage(path.parent).free<size+1.1e9:raise OSError('Not enough disk space to package this edition')
    partial=path.with_suffix('.partial.zip')
    sums=[]
    with ZipFile(partial,'w',compression=ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for p in sorted(files):
            name=p.relative_to(base).as_posix()
            assert not name.startswith('.') and 'Inertia/'+name not in z.namelist()
            kind=ZIP_STORED if p.suffix.lower() in {'.blend','.png','.jpg','.mp4','.zip','.hdr','.wav'} else ZIP_DEFLATED
            z.write(p,'Inertia/'+name,compress_type=kind)
            with p.open('rb') as f:
                h=sha256()
                while block:=f.read(1<<20):h.update(block)
            sums.append(h.hexdigest()+'  '+name)
        z.writestr('Inertia/SHA256SUMS.txt','\n'.join(sums)+'\n')
    with ZipFile(partial) as z:
        assert len(z.namelist())==len(files)+1
        assert len(set(z.namelist()))==len(z.namelist())
        assert z.testzip() is None
    os.replace(partial,path)
    print(path.name,len(files),'files,',round(path.stat().st_size/1e6,2),'MB, archive verified',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',action='store_true')
    p.add_argument('--output',type=Path,default=ROOT,help='Folder for the two screening archives')
    args=p.parse_args()
    if not args.source:args.output.mkdir(exist_ok=True,parents=True)
    compress(ZCODE,ROOT,source())
    if not args.source:
        compress(args.output/ZFILMS.name,ART,launch())
        compress(args.output/ZEDIT.name,ART,edition())
