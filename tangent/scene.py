"""TANGENT • a mechanical negative for Blender and Cycles."""
import bpy as b, sys, os, time
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base/'code'),str(base.parent/'shared')]
t0=time.perf_counter()
b.ops.wm.read_factory_settings(use_empty=True)
if os.environ.get('HIPRT')=='0':
    b.context.preferences.addons['cycles'].preferences.use_hiprt=False
if os.environ.get('DYNAMIC_BVH')=='1':
    b.context.scene.cycles.debug_bvh_type='DYNAMIC_BVH'
from metal import *
import finish, wheels, coach, radiator, cabin, frame, eight, motion, camera, bay, lubricant
from runshot import render

finish.make_finishes()
rig=joint('Type 35 B • 8')
roadwheels=wheels.Running(rig)
skin=coach.Coach(rig)
rad=radiator.Radiator(rig)
driver=cabin.Cabin(rig)
chassis=frame.Frame(rig)
services=bay.Bridge(rig)
motor=eight.Eight(rig)
oil=lubricant.Oil(motor.train.cradle)
flights=motion.Ballistics(motor)
bonnet=motion.Bonnet(skin,rad)
eye=camera.Camera()
if os.environ.get('STUDIO')=='1':stage=camera.Studio()
else:
    import sicilia
    stage=sicilia.Pass()
print('Built',stats,len(b.data.objects),'objects in',time.perf_counter()-t0,flush=True)
def update(f):
    path=motion.Path(f)
    rig.pose(path.car,path.rot)
    roadwheels.set(path)
    driver.set(path)
    motor.set(path.angle)
    bonnet.set(path)
    flights.set(path)
    services.set(path)
    oil.set(path)
    stage.set(path)
    eye.set(path)
if __name__=='__main__':render(update,total=24*24,base=base)
