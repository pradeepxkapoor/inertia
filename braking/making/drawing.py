"""Compile the fabrication drawings into a CPU triangle stream using Blender in background mode.

Invoked by bench.py. No blend file, external meshes, rendering or GPU are needed.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'src')]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.threads_mode='FIXED'
bpy.context.scene.render.threads=3

from workshop import Part, rig, tick, rounded_xy, O, Z
import blocking, buck, coachwork, fittings, cockpit, blade, rolling
import finish as M, brakes, truss, suspension, service, clips

def inside(x,y,poly):
    """Even-odd in the same unwrapped station coordinates used for the sheet."""
    if x.max()<poly[:,0].min() or x.min()>poly[:,0].max():return np.zeros_like(x,bool)
    if y.max()<poly[:,1].min() or y.min()>poly[:,1].max():return np.zeros_like(x,bool)
    out=np.zeros_like(x,bool)
    x0,y0=poly[-1]
    for x1,y1 in poly:
        if y1!=y0:
            out ^= ((y0>y)!=(y1>y)) & (x<(x1-x0)*(y-y0)/(y1-y0)+x0)
        x0,y0=x1,y1
    return out

def build_form(c):
    """Draw through the 25 defining stations and a family of constant-parameter rails.
    Break the pencils at actual apertures. The wind brake follows its crown.
    """
    ribs=Part('Stations',col='Buck')
    rails=Part('Rails',col='Buck')
    names=['nearfront','nearrear','farfront','farrear','cockpit','window',
           'nearlamp','farlamp','neartop','nearlow','fartop','farlow','scoop']
    def sweep(part,x,q,r):
        pp=buck.surface(x,q)
        hinge=inside(x,q,c.cuts['airbrake'])
        pp[hinge,2]+=coachwork.hump(pp)[hinge]
        use=np.ones(len(q),bool)
        for key in names:use &= ~inside(x,q,c.cuts[key])
        breaks=np.flatnonzero(np.diff(np.r_[False,use,False]))
        for a,b in breaks.reshape((-1,2)):
            if b-a>1: part.tube(pp[a:b],r,M.silver,n=7,cap=True)
    for x in buck.KNOT:
        q=np.linspace(-12,12,451)
        sweep(ribs,np.full_like(q,x),q,.0037)
    x=np.linspace(buck.REAR,buck.FRONT,441)
    for q in [0.,.94,1.79,2.94,4.14,5.25,6.53,7.7,8.79,10.15]:
        for s in ([-1,1] if q else [1]):
            sweep(rails,x,np.full_like(x,s*q),.0022)
    for key in names+['hood','airbrake','tonneau','nearpanel','farpanel']:
        p=buck.surface(*c.cuts[key].T)
        if key in ('airbrake','window'):p[:,2]+=coachwork.hump(p)
        if key[-5:]=='front' or key[-4:]=='rear':
            loop=np.flatnonzero(np.abs(c.cuts[key][:,1])<10.249)
            gaps=np.flatnonzero(np.diff(np.r_[loop,loop[0]+len(p)])>1)
            if len(gaps):loop=np.roll(loop,-gaps[0]-1)
            rails.tube(p[loop],.0034,M.silver,n=7,closed=key.endswith('rear'),cap=True)
        else:
            rails.tube(p,.0033,M.silver,n=7,closed=True)

# The camera can see into the two openings for the moving wind-brake rods.
# Trim only the lower, fixed deck. The raised blade remains a continuous sheet.
def slot_deck(original):
    def half(poly,axis,cut,side):
        out=[]
        a=poly[-1]
        for b in poly:
            u=side*(a[axis]-cut);v=side*(b[axis]-cut)
            if (u<0.)!=(v<0.):out.append(a+(b-a)*(u/(u-v)))
            if v>=0.:out.append(b)
            a=b
        return out

    def punched(p,pts,norm,faces,ma=M.silver,back=M.paint,h=.002):
        if not (p.name.startswith('01 / Scuttle') and ma==M.paint and h==0.):
            return original(p,pts,norm,faces,ma,back,h)
        q=pts[faces]
        candidates=((q[:,:,0].max(1)>-1.363)&(q[:,:,0].min(1)<-1.163)&
                    (np.abs(q[:,:,1]).max(1)>.437)&(np.abs(q[:,:,1]).min(1)<.497))
        original(p,pts,norm,faces[~candidates],ma,back,h)
        out=[]
        for tri in faces[candidates]:
            poly=list(np.column_stack((pts[tri],norm[tri])))
            yc=np.sign(pts[tri,1].mean())*.467
            for axis,cut,side in [(0,-1.363,1),(0,-1.163,-1),(1,yc-.03,1),(1,yc+.03,-1)]:
                exterior=half(poly,axis,cut,-side)
                for k in range(1,len(exterior)-1):
                    out.extend((exterior[0],exterior[k],exterior[k+1]))
                poly=half(poly,axis,cut,side)
                if len(poly)<3:break
        split=np.array(out)
        p.add(split[:,:3],np.arange(len(split)).reshape(-1,3),ma,True,split[:,3:])
    return punched

def closeup(c):
    """Recessed oil seals, slotted escutcheons and telescoping sleeves."""
    lands=rig.by_name['Wind brake • lands']
    def old_insert(cell):
        xyz=cell[0]
        return (np.abs(xyz[:,0]+1.286).max()<.072 and
                np.abs(np.abs(xyz[:,1])-.467).max()<.036)
    lands.cells[:]=[cell for cell in lands.cells if not old_insert(cell)]
    # Tuck both narrow stiffening flutes below the outer top coat.
    for xyz,_,_,_,_ in rig.by_name['Wind brake • rails'].cells:
        if len(xyz)==6*69 and np.abs(np.abs(xyz[:,1])-.578).max()<.014:
            ring=xyz.reshape(6,69,3)
            centers=ring.mean(axis=0,keepdims=True)
            ring[:]=centers+.736*(ring-centers)-.0034*Z
    for sg in (-1,1):
        def edge(rx,ry,rounding,height):
            xy=rounded_xy(rx,ry,rounding,9)+np.array([-1.263,.467*sg])
            return buck.plan(*xy.T)+height*Z
        rim=edge(.112,.041,.010,-.0104)
        lip=edge(.094,.023,.019,-.0093)
        inside=edge(.094,.023,.019,-.045)
        lands.grid(np.stack([rim-.003*Z,rim,lip],axis=1),M.gunmetal,True)
        lands.tube(rim,.00107,M.alu,closed=True,n=8)
        lands.tube(lip,.00169,M.rubber,closed=True,n=8)
        lands.grid(np.stack([lip,inside],axis=1),M.black,True)
        for i,dx in enumerate((-.103,.103)):
            for j,dy in enumerate((-.031,.031)):
                point=buck.plan(-1.263+dx,.467*sg+dy)-.0091*Z
                lands.screw(point,.00395,M.bright,M.iron,Z,.71+i-j*.39)
    for part in rig.all:
        if part.name=='Wind brake • oil cylinder':
            part.ring(.301*Z,.017,.0099,.061,M.verm,Z,40,.0012)
            part.ring(.325*Z,.0185,.0098,.013,M.verm,Z,40,.001)
            part.ring(.333*Z,.0178,.0098,.0045,M.brass,Z,40,.0008)
            part.ring(.336*Z,.0167,.0098,.0040,M.bright,Z,40,.0007)
            part.ring(.3385*Z,.0139,.0092,.0026,M.rubber,Z,40,.0004)
            part.torus(.316*Z,.017,.00107,M.graphite)
        elif part.name=='Wind brake • polished rod':
            part.ring(-.018*Z,.0114,.0088,.006,M.verm,Z,32,.0007)

# Families: exposed rolling chassis, top skin, intermediate fittings, ribs, rails.
def family(p):
    if p.collection=='Buck':return 3 if p.name=='Stations' else 4
    if p.name.startswith(('Scrolled firewall','Bosch terminal')):return 2
    if 'brake line' in p.name.lower():return 0
    if p.collection.startswith(('02','04 • Running','05')):return 0
    if p.collection.startswith(('03','07')):return 2
    if p.name.startswith(('Wind brake • polished','Wind brake • oil')):return 2
    return 1

def stock(p,m):
    """Palette for the model on the bench, independent of its racing livery."""
    name=m.name
    if 'lettering' in name:return -1
    if m in [M.plexi,M.glass]:return 14
    if p.name=='Stations':return 10
    if p.name=='Rails':return 11
    if p.name=='Wind brake • rails' and m==M.alu:return 6
    if p.name=='Wind brake • oil cylinder' and m==M.steel:return 6
    if p.name=='Wind brake • polished rod' and m==M.chrome:return 15
    if 'brake line' in p.name.lower() and m in [M.copper,M.steel,M.alu,M.bright]:return 6
    if 'damper' in p.name.lower() and m in [M.alu,M.alloy,M.steel,M.ebony]:return 6
    if p.collection.startswith('05') and m==M.ebony:return 12
    if m==M.silver:return 1
    if m==M.paint:return 2
    if m in [M.chrome,M.bright]:return 3
    if m in [M.alu,M.steel,M.alloy,M.lead,M.solder,M.roughcast,M.magnesium]:return 4
    if 'Rubber' in name or m==M.rubber:return 5
    if m in [M.red,M.verm,M.rubylens,M.taillamp]:return 6
    if m in [M.brass,M.copper,M.bronze,M.heat,M.wood,M.amber]:return 7
    if m==M.black:return 8
    if m in [M.oxblood,M.moss]:return 9
    if m==M.ebony:return 13
    if m in [M.ivory,M.white]:return 12
    return 0

def get(seq,key,dims,dtype):
    out=np.empty((len(seq),dims),dtype)
    seq.foreach_get(key,out.ravel())
    return out

def triangles(part,mesh):
    """Preserve split corner normals on the seams, polished cylinders and skin."""
    xyz=get(mesh.vertices,'co',3,'f')
    mm=get(mesh.polygons,'material_index',1,'i').ravel()
    poly=get(mesh.loop_triangles,'polygon_index',1,'i').ravel()
    lut=np.array([stock(part,m) for m in mesh.materials],'i1')
    material=lut[mm[poly]]
    keep=material>=0
    if not keep.any():return None
    corners=get(mesh.loop_triangles,'loops',3,'i')[keep]
    vl=get(mesh.loops,'vertex_index',1,'i').ravel()
    nc=get(mesh.corner_normals,'vector',3,'f')
    key=vl.astype('u8')
    for axis in nc.T:
        key=(key<<14)+np.rint(8191*(1.+axis)).astype('u8')
    _,ix,inv=np.unique(key,return_index=True,return_inverse=True)
    return xyz[vl[ix]],nc[ix],inv[corners].astype('i'),material[keep]

def draw(save_to):
    c=SimpleNamespace(frame=0.,release=0.,distance=0.,theta=.1,flap=0.)
    # Bare coachwork. Suppress the signwritten livery and stamped inscriptions.
    fittings.letters=cockpit.emblem=blade.emblem=lambda *args,**kwargs:None
    coachwork.punched=slot_deck(coachwork.punched)
    for stage in (coachwork,fittings,cockpit,blade,rolling,brakes,truss,suspension,service,clips):
        stage.make(c)
        tick(stage.__name__)
    closeup(c)
    build_form(c)
    rig.bake()
    groups=[p for p in rig.all if p.meshes]
    motion=np.empty((blocking.COUNT,len(groups),3,4),'f')
    for t in range(blocking.COUNT):
        c.frame=t
        c.flap=blocking.brake(t)
        rig.apply(c)
        motion[t]=np.array([p.T[:3] for p in groups])
    tick('Actuators')
    arrays={key:[] for key in ('pos','normal','tri','mat','joint','family')}
    total=0
    for j,p in enumerate(groups):
        for obj in p.meshes:
            result=triangles(p,obj.data)
            if result is None:continue
            pts,n,tri,m=result
            arrays['pos'].append(pts)
            arrays['normal'].append(n)
            arrays['tri'].append(tri+total)
            arrays['mat'].append(m)
            arrays['joint'].append(np.full(len(pts),j,'i2'))
            arrays['family'].append(np.full(len(tri),family(p),'i1'))
            total+=len(pts)
    data={key:np.concatenate(val) for key,val in arrays.items()}
    tick('Vertices',len(data['pos']),'triangles',len(data['tri']),'by family',np.bincount(data['family']))
    np.savez(save_to,motion=motion,**data)

if __name__=='__main__':
    draw(Path(sys.argv[sys.argv.index('--')+1]))
