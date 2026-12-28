"""Expose matched development frames to the premiere page with their real IDs."""
from pathlib import Path
import shutil,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/'deliverables'
# Label, first take, last take, earlier treatment, later treatment, centre.
views={
 'tangent':[
    ('Body',2,5,'Bare shell','Seat, grille and steering',[64,60]),
    ('Oil',7,9,'New pistons','Ring deposits and oil streaks',[54,27]),
    ('Bonnet',11,15,'First lift','More room above the leads',[56,35]),
    ('Valley',23,24,'Flat rock faces','Broken ledges and haze',[37,57]),
    ('Road','sight','current','Bare fork and first engine path','Wildflowers, sea and flying petals',[43,50])],
 'braking':[
    ('Frame',11,16,'Inboard drums','Space frame and hoses',[65,59]),
    ('Spokes',21,23,'Long exposure','Shorter shutter',[59,51]),
    ('Piston',26,27,'Pin across the skirt','Pin 23 mm lower',[46,68]),
    ('Hardware',15,19,'First chassis pass','Revised panels and clips',[52,38]),
    ('Surf','day','barrel','First pass over the shallows','Breaking surf and revised bonnet',[61,37])]}
outdoor={'tangent':{'sight':'bloom/sight/0225.png','current':'bloom/current/0225.png'},
         'braking':{'day':'tide/proofs/day225.png','barrel':'tide/proofs/barrel225.png'}}
def install():
    for key,table in views.items():
        origin=ROOT/'show'/'plates'/key
        dest=ART/'Takes'/key
        index=json.loads((origin/'index.json').read_text(encoding='utf8'))
        dest.mkdir(parents=True,exist_ok=True)
        for tag,one,two,*_ in table:
            for k in (one,two):
                if isinstance(k,str):
                    src=ROOT/key/outdoor[key][k]
                    shutil.copyfile(src,dest/(k+'.png'))
                    continue
                meta=index[str(k)]
                src=origin/meta['plate']
                assert hashlib.sha256(src.read_bytes()).hexdigest()==meta['sha256']
                shutil.copyfile(src,dest/src.name)
    file=ART/'takes.js'
    file.write_text('const studiesInProgress = '+json.dumps(views,indent=2)+';\n',encoding='utf8')
    print(file.name,'and',sum(len(pairs)*2 for pairs in views.values()),'development frames')
if __name__=='__main__':install()
