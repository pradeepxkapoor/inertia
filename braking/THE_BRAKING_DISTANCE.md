# The Braking Distance

**Inertia · 24 seconds · 576 frames · 24 fps · 64∶27**

A driverless silver 300 SLR makes one stop on an empty test straight. As the hydraulic blade rises, the tyres surrender their speed to the road. The fasteners keep travelling. The camera follows the piston stamped **3** between its neighbours, then retreats far enough to see the entire front of the car hanging ahead of its wheels. One bronze washer outlasts everything else. Its **17** repeats the number painted on the door.

## Where to look

| Frames | Image | Control |
| --- | --- | --- |
| 0–59 | The moving contact patch and interlaced spokes | `rolling.py`, `shots.py` |
| 60–131 | A moving band of light crosses the intact body | `track.py`, `finish.py` |
| 132–179 | The rear blade rises and the nose dips | `blade.py`, `shots.py` |
| 180–251 | The spring clips leave before the panels | `clips.py`, `coachwork.py` |
| 252–339 | The lens crosses the engine beside piston 3 | `engine.py`, `head.py`, `shots.bore` |
| 340–479 | The view gradually settles into broadside | `packing.py`, `shots.LATERAL_TRAVEL` |
| 480–575 | Five contacts, a tightening wobble and a final hold | `coda.py` |

Useful stills are frames 84, 322, 454 and 534. The washer first touches down at 490, rebounds through 498, 503, 506 and 508, and rests by 552.

## Build and inspect

Use Blender 5.3 with its bundled Python and NumPy. These PowerShell commands assume the project root contains `braking` and `shared` and that `blender` is on the path. They build a separate master under `braking/work`, run the camera and mechanical checks, then render selected frame previews. The CPU setting is portable. On a supported AMD device, use `HIP` for `DEVICE` and set `HIP_RT` to `0`.

```powershell
$env:DEVICE = 'CPU'
$env:WIDTH = '1280'
$env:SPP = '12'
$env:FRAME_DIR = 'work'
$env:BAKE = '1'
$env:FAVORITE = '454'
blender -b --factory-startup --python-exit-code 1 -P braking/scene.py -- 0

$env:BAKE = '0'
$env:FRAME_DIR = 'previews'
blender -b braking/work/braking.blend --python-exit-code 1 -P braking/src/verify.py -- braking/work/review.json
blender -b braking/work/braking.blend --python-exit-code 1 -P shared/printroll.py -- 84 322 454 534
```

The previews go to `braking/work/previews`. Pass `0:576` for the full sequence. A width of 3840 gives 3840 × 1620. Increase `SPP` for cleaner metal and out-of-focus details. The shared bake stores animation curves, including camera, light, exposure and shutter changes. A direct single-pose render from `scene.py` is useful for modelling. Use the baked project for motion blur.

The full bake can include the stereo film mix when `audio/Braking.wav` is present. Geometry, material construction and motion do not require sound. Rebuilding the scene starts from an empty Blender file. Run the generator in a separate process, as above.

## Construction

The shell starts with interpolated cross-sections in `buck.py`. A constrained triangulation cuts the wheel arches, cockpit, lamp apertures, service panels, bonnet and air brake from one surface so mating edges share a contour. `workshop.py` and `tooling.py` fabricate the turned, punched, swept and bolted pieces. Each front and rear wheel has 72 individually modelled wire spokes. The engine uses a common crank phase and slider-crank geometry for the eight pistons. The conrods, floating pins and valve gear acquire independent paths as the engine comes apart.

The build log counts **688 transform groups** and **11,792 mesh construction operations**, producing 1,340,346 vertices and 1,412,001 faces in the assembly. Those numbers include details such as a machined lip and the road markings. Several details travel together on one rigid object. The counts describe how the scene was built.

Coordinates are in metres. Positive X points forward, negative Y is the exhaust side and positive Z is up. The road and its paint translate beneath the chase camera. Wheel rotation derives from the integrated road speed. The braking, engine and release clocks separate for the high-speed photography. Use `shots.py` to change timing. The small placement corrections in `packing.py` are in millimetres for the tabulated poses, with the final camera-specific offsets written in metres. If you rename mesh groups, update their keys there.

## The car in the film

The silver car is a geometric study of a **1955 Mercedes-Benz 300 SLR, W 196 S** with an open two-seat body. The livery, setting, event, release paths, stamps and bronze washer are fictional.

- The wheelbase measures 2,370 mm. The front track is 1,330 mm and the rear is 1,380 mm. Two sizes of inboard drum, 300 and 275 mm, sit inside the space frame.
- An eight-cylinder engine leans 57° to the right. The bore and stroke are 78 mm. The model includes two four-cylinder groups, ten bearing locations, a centre drive, twin ignition and positive valve actuation. The chosen firing sequence is 1–2–4–6–8–7–5–3.
- The hydraulic rams follow the hinge lugs of a moving air brake. In the film the raised blade holds at 76°.

The openings in the castings keep the bores visible. Internal dimensions, gear profiles, suspension motion, fittings and routing are approximate. Parts can cross or overlap during separation. The staged motion makes no prediction about a real car’s stopping distance or failure.

## Checks and assets

`src/verify.py` operates on a complete bake. It checks the seven cuts, shutter settings, four tyre contacts, blade travel, road arrest, washer impacts, packed texture maps and selected material assignments. The release version passed 792 camera rays across 88 piston frames and 946 pairwise clearance samples. Those samples cover the two collectors against the front tyre, both exhaust tips against the service hatch and three engine interfaces in the suspended view. They leave other contacts and intermediate subframes outside the test.

The code builds the vehicles and sets from scratch. The road shader combines the diffuse, roughness and normal maps of [Asphalt Track by Dimitrios Savva](https://polyhaven.com/a/asphalt_track) with the diffuse and displacement maps of [Asphalt 01 by Charlotte Baglioni and Dario Barresi](https://polyhaven.com/a/asphalt_01). Both texture sets are available under [Poly Haven’s CC0 licence](https://polyhaven.com/license).
