# INERTIA   /   The crossing

A camera travels with a red car on a wet road. It pulls away far enough for us to see that the road is a ceiling. No. 8 approaches along the other face of the pass. A tiny brass washer engraved 17 hangs between the two sets of machinery.

## In Blender

The file opens at 1092. Use the active camera and Cycles to see the two independent coastlines, their reflections and the rack focus. Press Numpad 0 to move between lens and free view. The road separation measures 4.88 m. The chassis and assemblies have editable transform curves. The camera has separate curves for focal length, aperture and focus distance. The vehicles, vegetation, spray and landscapes are geometry. The optics and two horizon lines share one scene.

The clock runs at 24 frames per second and starts at zero. These inclusive ranges match the finished film.

| Frames | Action |
| --- | --- |
| 0–59 | Track the front wheel of No. 8 |
| 60–107 | Pass the flank of No. 17 |
| 108–179 | Move back across the Bugatti grille |
| 180–515 | Cut to Tangent-Bloom.blend, 0–335 |
| 516–563 | Move towards the left headlamp |
| 564–899 | Cut to The-Braking-Distance-Tide.blend, 0–335 |
| 900–1139 | Half-roll from the Mercedes to the two open cars |
| 1140–1259 | Cut to the engraved washer and pull focus through the engines |
| 1260–1355 | Follow No. 8 as the cars close and pass |
| 1356–1439 | End titles in the edit |

The second lens, Seventeen, follows the Mercedes on the upper road for frames 1256–1355. Select the camera in the outliner and use Ctrl–Numpad 0 to switch to it. This is the reverse angle seen at the end of The Braking Distance breakdown. Choose The other horizon to return to the main view.

Only the 684 frames of the chase are exposed here. Skip both intervals occupied by the other sets. To loop the final move, set a preview range of 900–1355. The sound strip carries the full mix on the same clock. The sequencer is disabled for rendering so the camera always supplies the picture. Scrub in solid mode for faster playback. The final contrast, subtle lens effects and 1080p framing belong to the edit.

## From code

From the project root run `python horizon/build.py --bake` after preparing the two original scenes and the confluence mix. `python horizon/photograph.py crossing --resume` develops only the ranges used by the film. Add picture numbers after the word crossing to take single exposures. Frame ranges on the command line exclude the upper bound. For example, `900:1356` selects the entire last move. Run `python horizon/photograph.py return --resume` to expose the opposite angle.

The wheel centres travel with their axles through each exposure. The shifts in gravity, time and the release and return of the metalwork are choreographed for the camera. See Credits.txt for cast, models and materials.
