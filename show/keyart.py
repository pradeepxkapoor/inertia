"""Prepare the two joint studio prints and the offline premiere artwork."""
from frames import *
import argparse
from optics import small

def cards(dest):
    dest.mkdir(exist_ok=True,parents=True)
    p=Plates(ROOT/'work')
    for film,f in [(T,103),(B,73)]:
        pic=p.bench(film,f)
        name=dest/(scenes[film]['title']+'-Bench.jpg')
        assert cv.imwrite(str(name),pic,[cv.IMWRITE_JPEG_QUALITY,97])
        print(name.name,pic.shape)
    for cap in p.caps.values():cap.release()

def make(folder,dest,proof):
    dest.mkdir(exist_ok=True,parents=True)
    for k,frame in (('Grid',482),('Release',489)):
        plate=read(folder/f'{frame:04d}.png',True)
        if not proof:
            assert plate.shape==(3240,7680,3) and plate.dtype==np.uint16
        out=grade(plate,B,frame,grain=False)
        if not proof:
            save=dest/'Prints'/('Inertia-'+k+'.png')
            save.parent.mkdir(parents=True,exist_ok=True)
            assert cv.imwrite(str(save),out,[cv.IMWRITE_PNG_COMPRESSION,4])
            saved=cv.imread(str(save),cv.IMREAD_UNCHANGED)
            assert np.array_equal(out,saved)
            print(save.name,saved.shape,round(float(saved.mean()),1),flush=True)
            del saved
        art=small(out,2880 if not proof else 1536)
        assert cv.imwrite(str(dest/('Inertia-'+k+'.jpg')),bgr(art),[cv.IMWRITE_JPEG_QUALITY,97])
        del plate,out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=ROOT/'work/posters')
    p.add_argument('--out',type=Path,default=ART)
    p.add_argument('--proof',action='store_true')
    p.add_argument('--cards',action='store_true')
    a=p.parse_args()
    if a.proof and a.out==ART:raise ValueError('Specify a separate proof directory')
    if a.cards:cards(a.out)
    else:make(a.folder,a.out,a.proof)
