"""Print selected frames of an edit for review."""
from marque import *
import argparse
def proof(name,ids,output,cache,w,cols,final=False):
    p=Plates(cache,not final)
    h=round(w*9/16)
    pad=9
    canvas=ink((27,26,25),cols*(w+pad)+pad,(h+28)*math.ceil(len(ids)/cols)+pad)
    for j,f in enumerate(ids):
        x=pad+j%cols*(w+pad)
        y=pad+j//cols*(h+28)
        if name in cuts:im=shoot(p,name,f)
        else:
            from lab import show
            im=show(p,name,f)
        put(canvas,fit(im,w,h),x,y)
        typein(canvas,f'{f:04}   /   {f/24:.2f} S',x+2,y+h+6,10,IVORY,500,110,1.4)
    assert cv.imwrite(str(output),canvas,[cv.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('frames',nargs='+',type=int)
    ap.add_argument('--cols',type=int,default=3)
    ap.add_argument('--cell',type=int,default=480)
    ap.add_argument('--out',type=Path,default=ROOT/'qa/board.jpg')
    ap.add_argument('--cache',type=Path,default=ROOT/'work')
    ap.add_argument('--final',action='store_true')
    a=ap.parse_intermixed_args()
    proof(a.name,a.frames,a.out,a.cache,a.cell,a.cols,a.final)
