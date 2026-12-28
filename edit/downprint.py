"""Reduce a completed higher-resolution opening to the wide HD negative."""
import argparse, os, shutil, json, time
from pathlib import Path
import cv2 as cv
import numpy as np

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('dest',type=Path)
    p.add_argument('end',type=int,help='First frame of the next shot, exclusive')
    args=p.parse_args()
    dest=args.dest
    dest.mkdir(exist_ok=True,parents=True)
    cv.setNumThreads(3)
    for f in range(args.end):
        source=args.source/f'{f:04d}.png'
        target=dest/source.name
        if target.is_file():continue
        if shutil.disk_usage(dest).free<7.2e9:raise OSError('Insufficient drive space')
        pic=cv.imread(str(source),cv.IMREAD_UNCHANGED)
        assert pic is not None and pic.dtype==np.uint16 and pic.shape==(1620,3840,3),source
        # Low-pass on the original 16-bit pixels. Do not change colour or
        # contrast here. Both sources go through the same finishing pass.
        image=cv.resize(pic,(2560,1080),interpolation=cv.INTER_AREA)
        scratch=target.with_suffix('.part.png')
        if not cv.imwrite(str(scratch),image,[cv.IMWRITE_PNG_COMPRESSION,1]):raise OSError(scratch)
        os.replace(scratch,target)
        if f%60==59:print('Downsampled through',f,flush=True)
    print('First',args.end,'frames complete',flush=True)
if __name__=='__main__':main()
