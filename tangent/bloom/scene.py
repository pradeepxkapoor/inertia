"""INERTIA • Bloom. Native Blender release and shutter sampling."""
import bpy as b, sys, os, time
from pathlib import Path
sys.dont_write_bytecode=True
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base),str(base.parent/'code'),str(base.parents[1]/'shared')]
t0=time.perf_counter()
b.ops.wm.read_factory_settings(use_empty=True)
from metal import *
import finish,wheels,coach,radiator,cabin,frame,eight,bay
import bend,glass,choreo,cape,loupe
from runshot import render

finish.make_finishes()
for key in ('bleu','bonnet','tail'):
    for node in materials[key].node_tree.nodes:
        if node.type=='VALTORGB':
            a,c=node.color_ramp.elements[0],node.color_ramp.elements[-1]
            if a.color[2]>a.color[0]*5:
                a.color=(.008,.092,.425,1.)
                c.color=(.013,.157,.579,1.)
rig=joint('Type 35 B • 8')
roadwheels=wheels.Running(rig)
skin=coach.Coach(rig)
grille=radiator.Radiator(rig)
driver=cabin.Cabin(rig)
chassis=frame.Frame(rig)
services=bay.Bridge(rig)
motor=eight.Eight(rig)
release=choreo.Release(motor,skin,grille,chassis,services)
eye=glass.Camera()
insert=loupe.Prime(grille)
if os.getenv('INSERT')=='1':b.context.scene.camera=insert.body
sky=glass.Daylight()
if os.environ.get('CHECK_COMPOSITION')!='1':cape.setup()
if os.environ.get('FLOWERS','1')=='1' and os.environ.get('CHECK_COMPOSITION')!='1':
    import meadow,wake
    wind=meadow.Meadow(rig)
    petals=wake.Leaves(release,grille.cap)
else:wind=None
print('Built',stats,len(b.data.objects),'objects in',time.perf_counter()-t0,flush=True)
def update(f):
    path=bend.Path(f)
    rig.pose(path.car*1000.,path.rot)
    roadwheels.set(path)
    driver.set(path)
    motor.set(path.angle)
    release.set(path)
    sky.set(path)
    eye.set(path)
    insert.set(path)
    if wind:
        wind.set(path)
        petals.set(path)
def label(*args):
    b.context.scene.name='Inertia • Bloom'
b.app.handlers.save_pre.append(label)
if __name__=='__main__':
    render(update,total=336,base=base)
