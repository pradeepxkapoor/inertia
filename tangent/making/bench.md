# Tangent · straight-eight bench study

Play the six-second insert in `bench.mp4` from the production inputs or follow the original iterations in the [contact sheet](takes.jpg) and [take list](takes.md).

The camera starts on the front bearing, crosses the piston skirts and passes between the crowns and valve heads. It follows the camshaft and then backs away until the whole mechanism fits. The bench reveals the same moving parts that emerge from the car on the road. The insert has its own light banks, lens and edge treatments.

The crank turns four times during six seconds. The cam turns twice. All eight pistons and 24 valves follow the engine rig in `../code/power.py`. The timing is simplified for this film. The travelling dials and sound appear in the finished breakdown. The insert itself is silent.

| Frames | Detail |
| --- | --- |
| 0–34 | Bearing, crank throws and connecting rods |
| 35–64 | Valve heads and piston crowns |
| 65–88 | Lobes, stems and springs |
| 89–143 | The two shafts and all eight cylinders in a single view |

## Rebuild

From tangent/making, use the project Python environment and Blender 5.3. Set the BLENDER environment variable if Blender is installed in a nonstandard location.

```powershell
python bench.py --proof samples
python bench.py
python check_bench.py
```

The first command prepares small selections. The second renders on the CPU and replaces bench.mp4 only after checking the complete sequence. A batch spans 12 frames. Completed batches can be reused after an interruption while the source stays the same. The third command decodes the master and checks every timestamp, adjacent picture and batch boundary.

The insert has 144 frames at 1920 × 1080, 24 fps. The intermediate is H.264 High 4:4:4 Predictive with Rec. 709 colour tags. Some browser decoders only play the 4:2:0 version in the finished breakdown.
