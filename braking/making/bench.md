# The Braking Distance · bench study

Watch the silent six-second shot in `bench.mp4` from the production inputs or [inspect 24 frames from the finished shot](master.jpg). The [development contact sheet](contact.jpg) and [take list](takes.md) follow the original film tests in chronological order.

The lens starts on a front hub, moves out along the exhaust side and settles on the two sliding rods. Each wheel has 72 individual spokes. The thin curves follow the same 25 transverse stations that define the panels. The curves stop at the wheel arches, cockpit and other openings. A vermilion edge follows the sheet as it covers the frame.

The final move shows the air brake from below. Its two cylinders pivot independently towards lugs on the panel. The close view adds recessed slots, collars and wiper seals. These details and the 76° resting angle describe the mechanism in this film. The dimensions are an artistic interpretation.

## Cut points

Frame numbers begin at zero. At 24 fps, frame 144 is the exclusive end.

| Frames | Visible action |
| --- | --- |
| 000–014 | The near hub, suspension and tubular frame pass through focus. |
| 015–025 | The first transverse sections rise around the nose. |
| 026–051 | The long curves join the sections and follow the cut-outs. |
| 052–057 | The entire form is visible around the rolling chassis. |
| 058–097 | Fittings arrive at the nose. The sheet begins at frame 60 and rolls back over the frame. |
| 098–103 | The completed car holds in profile as the camera moves towards the tail. |
| 104–136 | The two rods lift the panel. |
| 137–143 | The brake settles after a small overshoot. |

## Rebuild

Keep this folder beside the car's `src` folder. From this folder, use a Python environment with NumPy, Numba and a version of FFmpeg that includes libx264. The script can also find FFmpeg through `imageio-ffmpeg`. Blender 5.3 builds the meshes in background mode. Set the `BLENDER` or `FFMPEG` environment variable to the executable path if needed.

```text
python bench.py
python verify.py
```

The first command writes `bench.mp4`. The second decodes all 144 frames, checks the single silent stream, colour tags, timing and resolution, and looks for duplicate frames.

Use `python verify.py --linkage` to rebuild the mechanical drawing and check both actuator paths at each frame of the lift. The test projects a 37 mm collar through each curved opening. The smallest sampled gap at the lip is 2.81 mm. This check covers the digital linkage only.

To render a few frames for inspection and make a contact sheet of the encoded shot, add Pillow and run the following commands.

```text
python bench.py --stills 0 52 73 98 120 143 --width 1280
python verify.py bench.mp4 --sheet review.jpg
```

## How the image is made

- `drawing.py` builds the rolling chassis, bodywork and controls from the film's procedural drawings. It preserves the split normals on the metal, samples the linkage and compiles 2,136,590 triangles for this shot.
- `blocking.py` controls the lens, focus pull, progress of the fitted panels and angle of the brake.
- `projection.py` projects the meshes and clips them against the moving sheet. It also renders the two studio light depth maps.
- `bounce.py` computes ambient visibility at each vertex for the bare, fitted and open states.
- `lamps.py` shades the finishes under finite strips of light. `optics.py` handles the thin glazing, floor return, defocus and final tonal response.
- `bench.py` integrates a 2 × 2 pixel grid at three shutter times and feeds the frames directly to the CPU encoder. The master is 1920 × 1080, 24 fps, H.264 High 4:4:4 Predictive, CRF 10, Rec. 709.

The renderer uses at most three CPU workers. The mesh stream lives in a temporary directory during a rebuild. Numba's local `.bench-cache` can be discarded after rendering.
