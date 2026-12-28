"""THE BRAKING DISTANCE / procedural shot."""
import sys, os
from pathlib import Path
from types import SimpleNamespace
base=Path(__file__).resolve().parent
sys.path[:0]=[str(base/'src'),str(base.parent/'shared')]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from workshop import *
import finish as M, coachwork, track, rolling, fittings, cockpit, blade, engine
from runshot import render
c=SimpleNamespace()
import head, brakes, truss, suspension, service, clips, shots, packing, json
coachwork.make(c)
tick('Shell')
fittings.make(c)
cockpit.make(c)
blade.make(c)
tick('Fittings')
rolling.make(c)
tick('Wheels')
engine.make(c)
head.make(c)
tick('Powerplant')
brakes.make(c)
tick('Brakes')
truss.make(c)
suspension.make(c)
service.make(c)
tick('Chassis')
clips.make(c)
tick('Hardware')
track.stage(c)
shots.prepare(c)
rig.bake()
packing.prepare(c)
os.environ.setdefault('MARKERS',json.dumps(shots.CUTS))
os.environ.setdefault('SUBFRAMES','251')
def update(f):shots.update(c,f)
render(update,total=576,base=base)
