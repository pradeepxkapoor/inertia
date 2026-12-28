# Tide · the red 17

A 14-second camera pursuit on a flooded sandbar. The Mercedes-Benz 300 SLR study wears a fictional vermilion finish for this shot. Each displacement is built around the chassis in metres. A stationary sky and the curving water table make the advance visible through the slowest part of the move.

In the complete edition, open `Scenes/The-Braking-Distance-Tide.blend` in Blender 5.3. From the source archive, run `python horizon/assemble.py tide` at the project root to build the same scene in `deliverables/Scenes`. The local working copy is `Tide.blend`.

Both lenses, the airborne parts, the spill at each tyre and the sky are stored in the file. It plays without Python drivers. The native gate is 1920 × 810 at 24 fps. Audio and titles belong to the edit.

| Frames | Action |
| --- | --- |
| 0–67 | The camera drops towards the surface as the nose approaches. |
| 68–111 | The tail steps out. Opposite lock, the outside tyre plume and the rising brake blade mark the change in direction. |
| 112–211 | The wings peel clear of the wheels. The lamps and grille leave their mounts. The straight eight opens under the rising bonnet. |
| 212–264 | The camera swings along the suspended parts while the tyres and crank keep turning. |
| 265–282 | The power unit returns first. The shell follows and the last quarter-turn fasteners find their seats. |
| 283–335 | The car accelerates away past the second breaker. |

The active camera is **The pursuit**. Select **Insert** for an alternate four seconds, frames 168–263 inclusive. This camera starts at the crown of piston one. It passes the centre drive and changes focus to the fluted headlamp as a hot winding appears behind the glass. Both cameras refer to the same events on the timeline.

## Motion and surface

The centre of the chassis travels 146.05 m. Even the slowest frame advances by 26 mm. Each wheel integrates the local contact velocity projected onto its own rolling direction. Rear slip increases the tyre speed during the slide. The hub and tread share one bearing centre. Inboard brake drums turn at the rate of their corresponding tyre. The 0.231-frame shutter is sampled at opening, centre and close.

Each wet footprint carries a distance, lateral offset and slip term. Four overlapping fields disturb the water coating and persist behind the car. A pressure ridge and a torn upper sheet leave each tread. Ballistic spray uses a point cloud of release locations, launch vectors and droplet dimensions. At each exposure the shutter midpoint selects the live droplets. Their positions advance continuously through that exposure. This holds the mesh indices stable while preserving the motion of individual drops.

A cross-section through the sea rises from a trough into the underside of a curl. It folds over itself in a falling lip, then returns across the back of the wave. Its height, overhang, impact foam, rivulets and airborne spray vary along the shoal. The wave is a deliberately suspended sculpture. The water and slide are art-directed systems. The machinery is an interpretive model and the separation paths are choreographed for the lens. Some hidden connections and interfaces overlap in transit.

## Rebuilding

The scene file opens on its own. The procedural build uses the sibling `braking/src` geometry modules, `shared/negative.py` and `horizon/assets/industrial_sunset_puresky_2k.hdr`. Run from this directory with Blender on the executable path. The bake writes `Tide.blend` here.

```sh
blender -b --factory-startup --disable-autoexec -t 5 --python-exit-code 1 -P tide.py -- check
blender -b --factory-startup --disable-autoexec -t 5 --python-exit-code 1 -P tide.py -- bake
blender -b Tide.blend -t 5 --python-exit-code 1 -P verify.py -- check 96 225 i188 i263
```

The first check writes the framing, trajectory, axle and component tables into `proofs`. The playback check reopens the finished file and samples all 336 frames plus intermediate shutter positions. It checks packing, lens position, contact depth, hub agreement, wheel orientation and the two water clocks. A plain frame number renders the pursuit. Prefix a number with `i` to render the insert.

Optional `tide.py -- clearance` reports intersecting triangle pairs for review. `tide.py -- balance` searches for translations common to five airborne poses and writes a candidate list. The reviewed millimetre offsets used by the film are in `seats.py`.

## Water study

`chalk.mp4` in the production inputs is the silent, monochrome study. It follows the pursuit from frame 140 through frame 259, preserving the camera and all four contact curves. A dark surface treatment isolates the standing wave, the pressure sheets and the droplets. The study does not alter the saved scene.

Run the first command in Blender background mode and the second in a regular Python environment. The encoder looks for FFmpeg on the executable path, through an `FFMPEG` environment variable or via the Python package `imageio-ffmpeg`.

```sh
blender -b Tide.blend -t 5 --python-exit-code 1 -P chalk.py
python chalk_encode.py
```

This writes 120 RGB exposures under `proofs/chalk`, makes a 1280 × 540 H.264 file with 4:4:4 colour sampling and decodes it to confirm that all 120 frames are distinct.

## Credits

[Industrial Sunset Pure Sky](https://polyhaven.com/a/industrial_sunset_puresky) is a CC0 environment map from Poly Haven. The race numerals, coachwork, machinery, surface fields and spray are generated locally.
