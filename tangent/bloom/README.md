# Bloom

A driverless Type 35B races between two walls of flowers. The front of the car follows the old hairpin into the hill while the bare chassis continues along a low cut. The thermometer clips two flowers on the way round. When the mechanism catches up with the car, the two heads fall free in the slipstream.

## The negative

In the complete edition, open `Scenes/Tangent-Bloom.blend` in Blender 5.3. From the source archive, run `python horizon/assemble.py bloom` at the project root to build the same scene in `deliverables/Scenes`. The local working copy is `master/Bloom.blend`.

The active camera, **Cooke • gate**, follows one continuous move. **Insert** is a second lens on the same live scene. Both cameras carry their own lens, focus and aperture curves.

| View | Frames, inclusive | Duration at 24 fps | Gate |
|---|---:|---:|---:|
| Main camera | 0–335 | 14 s | 1920 × 810 |
| Insert | 168–263 | 4 s | 1920 × 810 |
| `chalk.mp4` in the production inputs | 140–259 | 5 s | 1280 × 540 |

The saved file opens on frame 228. The source animation uses one set of geometry and one retiming curve for all three views. The baked file contains 1,996,424 native animation keys and eight packed images. It opens with no external files, add-ons, drivers or Python execution needed. All plates are silent.

## Timing

| Frames | Movement |
|---|---|
| 0–67 | The camera falls back from the grille to reveal the road folding into the bank. |
| 68–111 | The car crosses the bend. The leather straps and bonnet catches lift first. |
| 112–211 | Two wings of blue sheet metal open. The honeycomb screen, coolant core, blower, straight-eight and its fittings take the high line. |
| 212–264 | The grille leads the turn. A poppy catches on one nickel clip at 221 and a marigold catches on the other at 232. The car is still advancing on the lower road. |
| 265–282 | The clutch closes first. The train, its housing and the bonnet slide home in sequence. |
| 283–335 | The two flowers break loose at 283 and 286. The car accelerates towards the vaulted entrance. |

## Construction

* `bend.py` defines a road in metres before it folds in space. The front parts move along a curve of 3.22 m radius in this surface. The inner road carries the rear axle on a separate, strictly advancing path. Four rolling distances are integrated at the individual contact patches. The assumed rolling radius is 352.5 mm. A small part of the tread sits below the nominal surface to suggest compression.
* `scene.py` builds the car from the procedural workshops in `../code/`. Its 2.4 m wheelbase and 1.2 m track carry a straight-eight with 60 mm bores and a 100 mm stroke. The crank drives eight slider cranks, a half-speed overhead cam and 24 valves. The blower rotors and clutch continue to turn as the casings open.
* `choreo.py` gives each assembly an advance along the curve, a lateral offset, a clearance above the surface, a local tilt and an individual release time. Fasteners inherit the motion of their housing before leaving it. The whole scene uses a speed ramp. The paths, rotating mechanisms, gusts and flower catches are art-directed kinematics. The model is an interpretation of a period car, with approximate dimensions for many smaller fittings. Some concealed and transient meshes intersect during release and closure.
* `cape.py`, `coast.py`, `portal.py` and `grove.py` build the continuous road, striated cliff faces, coastal stacks, cut-stone vault and tree cover. Two pairs of worn tyre marks share the same coordinates as the rolled pavement. The coast is imaginary.
* `meadow.py` instances 25,703 clumps from 36 specimen meshes. The Geometry Nodes field reads both the chassis and the loose front as gust sources. `botany.py` builds the near-lens petals, creases and pollen. `wake.py` handles the severed flower heads, loose aggregate and 323 tumbling petal groups.
* `glass.py` and `loupe.py` carry the two lenses and travelling reflectors. Their common shutter spans 0.31 frame. The source samples the centre, opening and closing of the shutter on every frame. Outer endpoints are held within the edit.
* `chalk.py` changes the lights and surface materials in memory. Pressed graphite tracks and a blue ceramic front distinguish the two paths. Meshes, wind, geometry instances, shutter and camera tracks remain in place for a matching wipe.

## Rebuild

The following PowerShell commands run from the repository root. Both scripts accept `-Blender` with an absolute executable path. The source tree also needs `tangent/code`, `shared`, and the image folders below. The first two commands make and check a new copy in `tangent/bloom/rebuilt`. Omitting `-Folder` targets `master`.

```powershell
& .\tangent\bloom\bake.ps1 -Folder rebuilt
& .\tangent\bloom\layers.ps1 -Folder rebuilt -View Check
& .\tangent\bloom\layers.ps1 -View Hero -Frames 4,108,228,298,335 -Width 896 -Samples 8
& .\tangent\bloom\layers.ps1 -View Insert -Frames 168,218,225,232,254 -Width 896 -Samples 10
```

For the five-second study, run the next two commands. The encoder uses local Python with NumPy, OpenCV and imageio-ffmpeg. Supply `-Resume` to continue a partial print with the same settings. Omitting the flag redraws all frames. The silent AVC intermediate uses 4:4:4 chroma and CRF 10. Its colour tags specify a BT.709 matrix and primaries with the sRGB transfer of the printed frames. The encoder [checks every frame](chalk.json) against its source before replacing the previous file.

```powershell
& .\tangent\bloom\layers.ps1 -View Chalk
python -B .\tangent\bloom\encode.py
```

## Checks and source images

[The reopened-file check](verified.json) records every packed image, continuous forward travel and all 4,032 wheel pose comparisons. `check.py` samples mesh overlaps and ground clearances in the source scene. It reports potential intersections by extent, including normal mechanical fits. `composition.py` estimates the vehicle bounds at the gate. [Study frames](plates.md) show the working stages in build order.

The following CC0 material scans and sky came from [Poly Haven](https://polyhaven.com/). The number stencil is generated locally.

| Source folder | Files |
|---|---|
| `shared/assets` | `asphalt_01_diff_2k.jpg`, `asphalt_01_rough_2k.jpg`, `asphalt_track_diff_2k.jpg` |
| `horizon/assets` | `cliff_side_diff_2k.jpg`, `cliff_side_disp_2k.jpg`, `seaside_rock_diff_2k.jpg`, `industrial_sunset_puresky_2k.hdr` |
