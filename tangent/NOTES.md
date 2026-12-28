# TANGENT

A blue Grand Prix car reaches a hairpin alone. The car follows its steering. The eight pistons, the oil and the machinery around them keep the direction the car had on the straight. Watch the last turn of the crank and the line the sump leaves on the road.

## Reading the negative

The 24-second performance uses 576 frames at 24 fps. Each shot has a continuous camera move.

| Frames | Move | Detail |
| --- | --- | --- |
| 0–71 | Low pass across the nose | Look through the cast front wheel to the brake backplate and hollow axle. |
| 72–155 | Moving three-quarter portrait | The running speed eases down as the road enters the cut. |
| 156–227 | Buckle to bonnet | The small red inspection seal belongs to the forward strap. |
| 228–319 | Along the crank | The Roots casing slides away and the block lifts off the crowns. |
| 320–467 | Travelling three-quarter view | The opposite bonnet stays with the car. The released hood carries the numeral away. |
| 468–575 | Rising view | A dark line of oil continues across the inside of the composition while the two tyre marks bend. |

## Construction

The film uses a 2,400 mm wheelbase, a 1,200 mm track, a 60 mm bore and a 100 mm stroke. A single overhead camshaft operates three valves per cylinder. The firing sequence is 1–5–2–6–3–7–4–8. A Roots supercharger, carburettor, multi-plate clutch and separate gearbox complete the main chain of assemblies. The final drive uses 54/14 and the sidewall is marked 5.00 × 19.

The geometry includes hollow axles, eight cast alloy spokes per wheel, integral drums, removable rims, side levers and a small red seal on the front strap. The code builds the surfaces, lettering, numeral masks and exposed parts individually.

## Where the film invents

The body is lofted through a set of hand-shaped sections. The race number, scrutineering seal, chipped paint, reinforced crack, oiling, Sicilian scenery and empty cockpit belong to this imagined car and road. The chosen rod length, cam lift, spring and rocker profiles, pulley details, hidden castings, brake fittings, bearing details, fluid circuits, gear and fastener counts are approximations. No particular chassis number is claimed.

The path is derived from distance at the rear axle. Each wheel has its own roll distance and the fronts steer by Ackermann geometry, with a short turn-in transition. The visible rods solve the slider-crank equation with 50 mm throw and an assumed 180 mm pin spacing. Inlet and exhaust lifts have idealized timing. The cam turns once per two crank revolutions. The blower uses paired counter-rotating lobes. The drive coupling and bearing cages are visually simplified.

The release deliberately violates gravity. Frame 242 starts a polynomial coast matching the incoming angular speed. The crank turns exactly 360° more before stopping at frame 412. The split, spin, oil, printed traces and differing release delays are choreographed. The suggested tyrewall deflection uses a 352.5 mm contact radius beneath a 360 mm tread. Some mating and separating parts overlap. This is a cinematic study and has no manufacturing tolerances or crash-simulation validity.

## Source and reuse

Blender 5.3 and its bundled Python and NumPy build the geometry and set the poses. The common renderer handles Cycles, the optional animation bake and the final export. The model works in millimetres internally and the saved scene uses metres. The source origin is on the road halfway between axles. Positive X runs towards the radiator, positive Y to the left, and positive Z upward.

- Run the project's build instructions with film identifier `tangent`. The film entry point is `scene.py`.
- `code/motion.py` controls timing, routes and release. `code/camera.py` sets the rail moves. `code/sicilia.py` controls sun, shoulder and marks.
- From frame 468, `code/escarpment.py` swaps in a close study of the broken rock below the shoulder. It samples the sun through those ledges and the orchard in `code/valley.py`. A filtered copy of that light on the distant surfaces suggests air between the camera and the ground.
- `code/coach.py`, `code/cabin.py`, `code/radiator.py`, `code/wheels.py`, `code/frame.py` and `code/bay.py` define the body, running gear and engine bay.
- `code/power.py`, `code/motorcast.py`, `code/roots.py`, `code/plumbing.py` and `code/lubricant.py` define the exposed engine.
- All third-party scene material consists of the [Asphalt 01](https://polyhaven.com/a/asphalt_01), [Asphalt Track](https://polyhaven.com/a/asphalt_track), [Rock Face](https://polyhaven.com/a/rock_face) and [Rolling Hills](https://polyhaven.com/a/rolling_hills) assets from Poly Haven, released under [CC0](https://polyhaven.com/license). They are supplied in the shared asset directory or packed into the native scene. Automotive names and badges identify the depicted design. No sponsorship is implied.
