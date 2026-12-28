"""Recreate Inertia material files given the Poly Haven manifests."""
from pathlib import Path
import json, hashlib, subprocess, concurrent.futures
out=Path(__file__).resolve().parent/'assets'
def download(d):
    url=d['url']
    assert url.startswith('https://dl.polyhaven.org/file/ph-assets/')
    dest=out/url.rsplit('/',1)[-1]
    if not dest.exists() or dest.stat().st_size!=d['size']:
        subprocess.run(['curl.exe','--retry','3','--proto','=https','-fsSL','-A','InertiaFilms/1.0 asset download',url,'-o',str(dest)],check=True)
    assert hashlib.md5(dest.read_bytes()).hexdigest()==d['md5']
    print(dest.name, 'verified',flush=True)
tasks=[]
for asset in ('asphalt_track','asphalt_01','rock_face','rolling_hills'):
    a=json.loads((out/(asset+'.json')).read_bytes())
    if asset=='rolling_hills':
        tasks.append(a['hdri']['4k']['hdr'])
    else:tasks.extend(a[k]['2k']['jpg'] for k in ('Diffuse','Rough','nor_gl','Displacement'))
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(download,tasks))
