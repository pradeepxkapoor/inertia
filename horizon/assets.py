"""Check the supplied landscape maps or recover them from their Poly Haven manifests."""
from pathlib import Path
import hashlib,json,subprocess,sys,concurrent.futures
here=Path(__file__).resolve().parent
def get(item):
    u=item['url']
    assert u.startswith('https://dl.polyhaven.org/file/ph-assets/')
    save=here/'assets'/u.rsplit('/',1)[1]
    if not save.is_file() or save.stat().st_size!=item['size']:
        subprocess.run(['curl.exe','--retry','3','--max-time','95','--proto','=https','-fsSL','-A','InertiaFilms/2.0 CC0 landscape',u,'-o',str(save)],check=True)
    assert hashlib.md5(save.read_bytes()).hexdigest()==item['md5']
    print('Verified',save.name,save.stat().st_size,flush=True)
def main():
    files=[]
    for name in sys.argv[1:] or ['the_sky_is_on_fire','industrial_sunset_puresky/2k','cliff_side','seaside_rock','coast_land_rocks_01']:
        asset,_,size=name.partition('/')
        index=json.loads((here/'assets'/(asset+'.json')).read_text())
        if 'hdri' in index:
            files.append(index['hdri'][size or '4k']['hdr'])
        else:
            files.extend(index[k][size or '2k']['jpg'] for k in ('Diffuse','Rough','nor_gl','Displacement'))
    with concurrent.futures.ThreadPoolExecutor(3) as jobs:list(jobs.map(get,files))
if __name__=='__main__':main()
