"""Print the five location photographs from the full-resolution still negatives.
Use --proof and a separate output folder for location scout frames.
"""
from pathlib import Path
import argparse,sys
from frames import ROOT,ART,read,develop,bgr,cv,np
# Keep the files in one relationship with their .blend, camera and frame.
stills={
 'Crossing':('crossing',1092,'qa/horizon/j/1092.png'),
 'Bloom':('bloom',225,'tangent/bloom/current/0225.png'),
 'Tide':('tide',225,'braking/tide/proofs/barrel225.png'),
 'Poppy':('bloom-close',232,'tangent/bloom/corolla/0232.png'),
 'Filament':('tide-close',224,'braking/tide/proofs/tungsten224.png')}

def print_one(name,cache,out,proof):
    unit,f,draft=stills[name]
    src=cache/('posters-'+unit)/f'{f:04d}.png'
    if proof:src=ROOT/draft
    frame=read(src,True)
    slug='Inertia-'+name
    if not proof:
        assert frame.shape==(3240,7680,3) and frame.dtype==np.uint16,src
    art=develop(frame,unit,f,grain=False)
    if not proof:
        dest=out/'Prints'/(slug+'.png')
        dest.parent.mkdir(exist_ok=True,parents=True)
        assert cv.imwrite(str(dest),art,[cv.IMWRITE_PNG_COMPRESSION,4])
        assert np.array_equal(art,read(dest,True))
        art=cv.resize(art,(2880,1215),interpolation=cv.INTER_AREA)
        print('Verified',dest.name,flush=True)
    out.mkdir(exist_ok=True,parents=True)
    assert cv.imwrite(str(out/(slug+'.jpg')),bgr(art),[cv.IMWRITE_JPEG_QUALITY,97])
    print('Plate',slug,unit,f,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*')
    parser.add_argument('--cache',type=Path,default=ROOT/'work')
    parser.add_argument('--out',type=Path,default=ART)
    parser.add_argument('--proof',action='store_true')
    a=parser.parse_intermixed_args()
    if a.proof and a.out.resolve()==ART.resolve():parser.error('Specify a separate folder for test frames')
    for name in (a.names or list(stills)):
        print_one(name,a.cache,a.out,a.proof)
