# INERTIA

If you cloned the repository, start with the [single-frame preview](README.md#make-your-first-frame). That shot uses the five included road maps. For the full production, run `python inputs.py Inertia-Inputs.zip` with the input pack from the same release, then `python inputs.py` to check the installation. The self-contained source archive already contains those files.

The project contains two separate readers. Open **docs/index.html** immediately for the illustrated story. **deliverables/Premiere.html** and **deliverables/INERTIA.html** are film players and need the film files and prints from a full build. The sections on playback below describe the completed film edition.

No. 8 carries on down the straight. Its engine takes the turn through a bank of poppies. No. 17 slides sideways across a sheet of water as a wave lifts over its bonnet. A brass washer hangs in the sunset between the two engines.

## Premiere

Extract the full edition and open **Premiere.html** in Chrome or Edge. **Play film** starts the main one-minute film. **Play all** runs six films in 6 minutes 8 seconds. The chapter menu jumps to a shot. Each programme file also plays independently. All six files are 1920 × 1080, 24 fps, with 48 kHz stereo sound. The 64∶27 image occupies the middle 810 lines.

| Programme | Length | MP4 | Build name |
| --- | --- | --- | --- |
| INERTIA | 60 s | Inertia.mp4 | confluence |
| Tangent | 40 s | Tangent-Showcase.mp4 | blue |
| The Braking Distance | 40 s | The-Braking-Distance-Showcase.mp4 | silver |
| Tangent · VFX breakdown | 84 s | Tangent-Breakdown.mp4 | making-blue |
| The Braking Distance · VFX breakdown | 84 s | The-Braking-Distance-Breakdown.mp4 | making-silver |
| INERTIA · Studio cut | 60 s | Inertia-Studio.mp4 | launch |

**Compare takes** lets you drag between two actual working renders. Choose **Detail** for a closer look. The workshop take numbers follow the lists in tangent/making and braking/making. The road and surf comparisons use two successive builds of the same camera frame. The images retain their original lighting, test resolution and sampling noise.

**Compare cameras** opens three short, silent loops. Choose the road, the surf or the two-car crossing. Click the picture or press C to change lenses without advancing the film. Keys 1, 2 and 3 select the first view, the second view or both. Use Space to play or pause. The arrow keys step one frame and Shift with an arrow moves 12 frames. The numbers refer to the frame in the active Blender scene.

In **Photographs**, click the area of a picture you want to inspect. Each 8K print has three details you can jump to. Move with the mouse or arrow keys. Scroll, pinch or press + and − to change magnification. Press 1 for actual pixels and 0 to fit the picture. **Watch shot** plays the corresponding scene from a few seconds before the detail appears. Both the print and the matching Blender scene can be downloaded. The interactive edition holds ten additional prints, including two simulated X-rays.

You can also go from the film to the photograph. Pause during the fork, the wave or the crossing, then select **8K print**. Pressing Z during a matching sequence opens the same view. To return, press Z or Escape. The film stays paused if you entered from a pause, or resumes if you entered during playback. The photographs are separate exposures with motion blur disabled. Each covers a selected instant in the shot.

## Inside the films

Open **INERTIA.html** to watch the original 24-second films with mechanical sound. Both start on frame 0 and end on 575. Space starts playback. Left and right arrows move one frame, Shift with an arrow moves a second. Press F for full screen and M for sound.

Press **X** or choose **X-ray** while playing to look inside the mechanism. Pause on any detail to compare the two renderings in the same frame. The sound always runs from the original film. **Open film** opens the selected version as a standard 1920 × 1080 MP4. Each file with **-Scope** in its name is the 2560 × 1080 picture used by the player. The standard version keeps the full width inside a 16∶9 frame with black bars above and below. ProRes masters use the original wide composition.

Open a print to explore three details selected for that frame. Choose the same detail again to see the whole picture. Use the wheel or pinch to zoom, or choose **100%** and drag. Keys 1 and 0 select actual pixels and fit.

**Move around the frame** opens a set of 81 views rendered at the same moment. Drag sideways or use the arrows. Double-click to reset and press Escape to return.

**See through the car** pairs the intact body with a simulated X-ray of the same model. Drag the dividing line. Use the slider or arrow keys to compare the two at any point. Choose **100%** to see fine detail and drag the picture to pan. **Bodywork** and **X-ray** show either layer on its own.

## Edit in Blender

Start with **Inertia-Crossing.blend** in **Scenes**. It opens on the two engines at frame 1092. The three outdoor scenes share the film clock as follows. Numbers in this table include both endpoints.

| Main edit | Scene in Scenes | Frames in scene |
| --- | --- | --- |
| 0–179 | Inertia-Crossing.blend | 0–179 |
| 180–515 | Tangent-Bloom.blend | 0–335 |
| 516–563 | Inertia-Crossing.blend | 516–563 |
| 564–899 | The-Braking-Distance-Tide.blend | 0–335 |
| 900–1355 | Inertia-Crossing.blend | 900–1355 |
| 1356–1439 | Title in show/marque.py | 84 frames |

In the crossing file, skip the gaps occupied by the flower road and the sandbar. Set the preview range to 900–1355 for the roll, washer and pass. The second camera, **Seventeen**, follows the Mercedes from 1256–1355. In the two 14-second scenes, choose **Insert** from 168–263 for the close-up. Select a camera in the outliner and press Ctrl–Numpad 0 to make it active. The solo films show the last second of the insert again from the wide camera to give the complete suspended assembly a moment before it returns.

The two original studies have their own endings. The blue car turns while the engine holds its line. The silver car stops and the last piece of hardware keeps moving. Open **Tangent.blend** or **The-Braking-Distance.blend** in **Scenes** with Blender 5.3. The geometry, shaders, texture images, shot markers, camera and native animation curves are all in the file. Choose a marker, look through the active camera and render a frame with F12. Use solid mode for the quickest navigation. Playback of the most detailed geometry can run slower than 24 fps in the viewport. Rendering through the command line is independent of viewport speed.

Motion was sampled on frame boundaries and at the shutter endpoints in the fast sections. This preserves wheel motion, short-lived gestures and hard edits. The baked files need no scripts, add-ons, network connections or external texture paths to play the action. Both original films and the crossing contain their 48 kHz stereo mixes in the Video Sequencer starting at frame zero. For playback, Blender can skip visual frames to keep time. Use F12 or the supplied offline player to inspect a single frame. The MP4s have a further colour pass.

For the five-second pullback, open **Inertia-Studio.blend**. Go to frame 360 and play through 479. The camera starts at the number on the bronze washer and ends on both cars. Move the playhead backwards to check the change of focus. Both cars are held in the air here. The camera, lens controls and washer have editable animation. The sound starts on frame 360, corresponding to 47.5 seconds in the studio cut. The two 14-second scenes are silent.

The high-level controls live in the Python source. Change the path or timing there and bake a new scene to move an entire assembly. Use a separate project folder so that the original is available for comparison. Adjustments made by hand to a .blend file do not feed back into the procedural builder.

## Build from the source

Unpack **Inertia-Source.zip** into its own folder. Open a terminal beside production.py. The build used Windows, Python 3.12 and Blender 5.3.1. The scene builders run in Blender's own Python. Post-production uses the packages in requirements.txt. The optional browser checks additionally use the Python package playwright and an installed copy of Chrome.

```powershell
python -m pip install -r requirements.txt
$env:BLENDER = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$env:DEVICE = "HIP"
python production.py tangent bake
python production.py tangent inspect
python production.py tangent preview
python edit/finish.py tangent --contact
```

Use **braking** in place of **tangent** for the silver car. The builder finds Blender on PATH or at the Windows path above. Set DEVICE to HIP, OPTIX, CUDA, METAL or ONEAPI as appropriate for the local Cycles installation. Use --cpu if no compatible device is available. Rendering in a single process shares scene data between pictures. The lock in shared/runshot.py prevents two sessions in one workspace from competing for the same GPU.

**bake** saves a compressed .blend in deliverables/Scenes. **inspect** opens it in a clean process, checks the packed images and camera transforms and writes a scene report under work. **look** renders directly from the script for rapid design checks, without the baked motion blur. **preview** renders the saved animation at reduced size.

```powershell
python production.py tangent look 110 280 355
python production.py tangent preview 100:150:5 --width 1536 --spp 32
python production.py tangent hd --batch 96 --resume
python production.py tangent status --output work/tangent/hd
python edit/finish.py tangent --hd --also-prores
python qa/validate.py tangent
python qa/validate.py tangent --movie deliverables/Tangent-Scope.mp4 --size 2560x1080
python qa/validate.py tangent --movie deliverables/Tangent.mov --size 2560x1080
```

The slice endpoint is exclusive. **hd** renders all 576 frames if no frame arguments are supplied. The batch size controls how many frames share one Blender process. Use --output to change the frame directory and --folder for the corresponding edit. Numbered frames are written atomically. To stop after the current frame, put an empty file named pause.after.frame in the output directory. Remove it before resuming. The --resume option checks dimensions, bit depth and the PNG end marker. It assumes the scene, samples and lighting are unchanged. Choose a new folder or omit --resume after changing those.

The render stops before writing if the drive would have less than 7 GB free. Allow at least 25 GB per film for intermediate images, audio and the optional ProRes master. The final grade, subtle optical diffusion, grain, fades and sound are applied once by edit/finish.py. The edit checks every frame for consistent size and bit depth. Omitting --also-prores skips the MOV.

For a separate render drive, give production.py an **--output** directory and point finish.py to the same directory with **--folder**. For example, you can use **D:/Renders/braking/hd** and keep the project itself on C. Run **python qa/pace.py --cache D:/Renders --hd -v** for per-shot estimates. These estimates cover the two film sequences. Allow more time for the prints and camera studies.

Film, print and camera renders use a .render_temp folder on the output drive for the temporary Cycles tiles. Each Blender process gets its own working directory there.

The optional **--frame-timeout** takes seconds. It stops a batch when an individual frame exceeds the limit. GPU queue time is excluded. Leave the timeout unset for very slow or very large renders. **--resume** continues at the next missing picture. If a frame repeatedly stalls, use **--profile** for a Cycles log, or try rendering that frame with **--cpu**.

## Simulated X-ray films

```powershell
python edit/radiograph.py tangent --resume
python edit/finish.py tangent --hd --inside
python qa/validate.py tangent --movie deliverables/Tangent-X-ray.mp4
python qa/validate.py tangent --movie deliverables/Tangent-X-ray-Scope.mp4 --size 2560x1080
```

The interior film uses the same 576 poses and the same edit as the exterior. The script runs Blender to record local mesh geometry, the animated cameras and all object transforms. In the faster shots it records two additional moments inside the shutter, away from the cuts. A CPU renderer projects the meshes and accumulates rays through the structure. The exposure varies with the material and distance from the plane of focus. The close examination of the third piston puts more emphasis on its wall and pin. The rear of the car drops out of the final washer shot. The setting disappears in these views so that the parts can be studied in isolation.

Each camera sample sees the full geometry at that instant. The colour treatment suggests a radiographic plate. The result uses artist-selected densities. It cannot be used to derive real penetration, mass or stress. The first frame of a shot uses one time sample to preserve hard cuts. Use **--out** on radiograph.py for an external frame directory. Supply the same directory to finish.py with **--folder**. The option **--reuse** reuses a local poses archive while the scene is unchanged.

## Stills and camera studies

```powershell
python production.py tangent print --resume
python edit/finish.py tangent --prints
python edit/transmission.py tangent
python production.py tangent arc --resume
python edit/finish.py tangent --arc
python qa/studies.py tangent
```

The print command renders four selected frames per film at 7680 × 3240. Pass a list of frame numbers to choose others. The still shutter removes motion blur and the wide separation study uses its own lens settings. To change the angle study, set the frozen frame and camera settings in production.py. Positive and negative views pivot on the camera focus plane unless --pivot supplies a distance in metres. Update deliverables/program.js if changing frames shown by the player. Its study coordinates use percentages from the upper left of the print, then a magnification relative to fit.

The X-ray study is a second rendering of the first print. The Blender script shared/transmit.py projects the actual model geometry into the same lens, including the surfaces behind the panels. A CPU rasterizer in edit/transmission.py accumulates the surfaces crossed by each ray at nine samples per pixel. Thin sheet, running gear, engine and small fittings have separate exposure weights. Metal walls appear denser on edge. The far side gets a lighter exposure so you can distinguish the two sets of wheels. The weights are artistic choices. This process has no diagnostic or measurement use. The CPU renderers use Numba. Use --width 1920 --out work/trial for a small test. Use --reuse after the first projection only when the geometry and camera are unchanged.

The **hd** preset renders at 2560 × 1080 with up to 80 samples and an adaptive threshold of 0.014. For this edition the first five shots of The Braking Distance, frames 0–339, were already rendered at the larger **roll** setting. We used the 16-bit originals for these shots and changed resolution on the cut to the wide view. To reproduce the exact source sequence, replace the standard braking render with these commands before finishing.

```powershell
python production.py braking roll 0:340 --batch 48 --resume
python edit/downprint.py work/braking/roll work/braking/hd 340
python production.py braking hd 340:576 --batch 96 --resume
```

The optional **roll** preset uses up to 160 samples per pixel at 3840 × 1620 with an adaptive threshold of 0.009. For the intact car and washer shots in The Braking Distance, frames 0–179 and 480–575, it uses 128 samples and 0.010. The retake of frames 0–251 keeps every rim and tyre on its own local bearing at the opening, middle and closing of the shutter. Its first 180 frames use the 128-sample ceiling, and the next 72 use 160. The packed scene opens with the higher preset. Passing an explicit --spp or --threshold disables the shot overrides. The stills use up to 288 samples, and the 2560 × 1080 angle views use up to 96.

On the mountain road, weak emissive surfaces supply the distant haze. Cycles sees them on camera and reflection paths. We excluded them from direct light sampling to concentrate samples on the light sources.

On our AMD card, Blender rebuilt the ray acceleration structures faster with HIP RT disabled for the silver car. The renderer uses that setting for its film frames and for quick previews of both cars. Set the environment variable HIP_RT to 0 or 1 to override it. This switch only applies to HIP devices. Results can vary slightly between rendering backends.

## Make the six premiere films

The source contains all 52 development images in the two workshop take books, seven location stills per car from the two plates.md files, two silent bench studies and two moving material studies. You can rebuild those inserts independently by following the bench notes in each making folder. To try the editorial tools before rendering a car, run the five commands below. Open qa/board.jpg to see the Bugatti assembly and bench sequence.

```powershell
python show/archive.py
python show/contact.py
python show/names.py
python show/keyart.py --cards
python show/board.py making-blue 81 155 240 292 365 426 --final
```

Finish the original films, X-rays, prints and camera views for **both** cars before making the full programme. Keep the ungraded frames in **hd**, **transmission** and **arc**. They supply the finished edits directly. The motion paths, surface normals, contours, part masks and coverage come from the same moving meshes.

```powershell
python show/paths.py
python show/layers.py tangent --resume
python show/layers.py braking --resume
python show/photograph.py 0:96 216:480 --resume
python show/photograph.py 482 489 --width 7680 --spp 240 --output work/posters --resume
python show/keyart.py
python show/mix.py
python show/duet.py
python horizon/assets.py
python horizon/assemble.py
python horizon/rolls.py --pilot
python horizon/rolls.py
python horizon/rolls.py --stills
python show/postcards.py
python show/paired.py
python show/cut.py --masters work/masters
python qa/screenings.py --masters work/masters
python qa/hubs.py --movie deliverables/The-Braking-Distance.mp4
python qa/tide_rims.py deliverables/Inertia.mp4
```

The last two checks fit the metal rims in the encoded pictures. They deduct the expected movement from the lens, chassis and steering, then report the remaining movement of the rim centre between successive frames at 1920 pixels wide. The sandbar test covers both near wheels from the start of the slide through the snap back into place. It excludes the head-on approach and the spray at the exit.

The studio uses four separate camera moves. Frames 0–95 show the starting grid, 216–287 the Bugatti, 288–359 the Mercedes and 360–479 the pullback. Frames 482 and 489 are the two wide prints. For an inexpensive test use **python show/photograph.py 360 479 --small --cpu**. This writes two small frames in qa/stage. The duet script creates a portable Blender file for the pullback and checks it in a fresh process.

To build only the main film, make the two original car scenes, run **python show/mix.py confluence**, **python horizon/assemble.py**, **python horizon/rolls.py tide bloom crossing**, then **python show/cut.py confluence** and **python qa/screenings.py confluence**. This route skips the extra cameras, studio, print and X-ray sequences. Allow at least 20 GB of free space to work on this cut.

The three sets can be built separately by passing **bloom**, **tide** or **crossing** to assemble.py. Use **--check-only** to inspect the packed scenes in fresh Blender processes. The original scene files and main mix must exist before the crossing is packed. Scripts for the individual locations are documented in tangent/bloom/README.md, braking/tide/TIDE.md and horizon/Notes.md. The two close-up cameras share the same models and clock as the wide exposure.

Run **python horizon/rolls.py --status** for the number of verified 16-bit frames in each outdoor unit. **--pilot** prints representative frames with the final sampling settings. The full run skips these and all other verified frames. To make a single test, run **python horizon/photograph.py crossing 1092 --cpu --width 768 --spp 5 --output qa/sky**. Use a separate folder for proofs. The feature uses the wide frames and the solo edits add the two close-ups. The Mercedes breakdown also uses the reverse camera. The camera comparison stores both views in one 1920 × 1620 frame so the views stay locked during a seek. Its assets in Cameras have no sound and the viewer plays them in a loop.

The six scores and effects are supplied in audio. The main mix places 2,000 stereo samples on each frame at 48 kHz. **show/marque.py** contains the cut lists and title treatments. **show/lab.py** sequences the passes and development takes. **show/names.py** gives the programme order, cover frames and chapter boundaries. To change just one cut, pass its build name to mix.py, cut.py and screenings.py. Omitting --masters on the last two commands skips the optional ProRes 422 HQ copies. The premiere masters use the 1920 × 1080 presentation frame.

In the main film the edit keeps all 1,356 frames of photography at 16 bits per colour channel through the fades and into the encoder. The solo and studio cuts use the same precision on their full-frame photography, including the moves around the frozen cars. The titles, graphic composites and breakdowns use 8-bit artwork. FFmpeg writes Rec. 709 video in 10-bit 4∶2∶2 for the masters and 8-bit 4∶2∶0 for the MP4s.

For the five colour prints, use frame 1092 from the crossing, frame 225 from each of the wide cameras and frames 232 and 224 from the flower and sandbar inserts respectively. By 224 the headlamp filament has come into focus. The list in **show/postcards.py** controls both the rendering and the print names.

For an external drive, pass --out to layers.py and --output to photograph.py. Add **--cache D:/Renders** to horizon/rolls.py, show/postcards.py and show/paired.py to use the same external drive for the outdoor pictures. The expected directory names under the cache for the original productions are **braking/hd**, **braking/transmission**, **braking/layers**, the corresponding **tangent** directories and **stage**. Pass that cache root to cut.py or board.py with --cache. Point keyart.py to the separate stills folder with --folder. Camera studies, prints, scene files and the supplied bench footage stay in the project. Intermediate poses, paths and mixes always go into work.

## Test and package

```powershell
python press.py
python qa/edition_test.py
python qa/edition_test.py --archives
python qa/premiere_check.py
python qa/viewer_check.py
```

The press script writes **Inertia-Films.zip** for screenings, **Inertia.zip** for the full offline release and **deliverables/Inertia-Source.zip** for rebuilding. Use **--output D:/Renders/Edition** on press.py and the archive test to put the two screening archives on a separate drive. The source archive stays beside the player. **--scratch** sets the parent directory for the temporary rebuild in edition_test.py. Each archive contains a list of SHA-256 checksums. ProRes masters remain outside the archives. Use **python press.py --source** to package only the source. The edition test makes a temporary clean build, checks scene motion and samples the renderers. The two browser checks exercise the menus, films, chapters, zoom tools, comparison and angle controls across several viewport sizes.

## How the project fits together

- tangent/code contains the blue car, its trajectory through the bend and the camera moves. Lengths for the vehicle builder use millimetres, converted to metres in Blender.
- braking/src builds the silver body from sections and separate mesh panels. The component hierarchy carries parts from their rest position to their staged final poses.
- horizon holds the two roads, cliff contours, weather, wheel spray, parts, alternate chase lens and camera checks. The sky and rock maps are in horizon/assets. Both independent coast scenes also use that library.
- tangent/bloom makes the flower road and second path for the engine. braking/tide makes the red finish, tidal water, spray, countersteer and return to speed. These motions are choreographed. The builders check ground clearance and wheel movement. Hidden fits and brief overlaps are present during separation.
- shared/negative.py converts scripted poses to editable F-curves. The frame markers also control sampling at cuts. Keep their numbers in sync with the shot script.
- shared/assets holds the surface maps and sky. Downloading them again is unnecessary. The source includes the Poly Haven metadata and a checksum check.
- audio/dub.py layers original effects and synthesized impulses with stereo placement and room reflections. Run python audio/tangent.py or python audio/braking.py to regenerate the 48 kHz stereo film mixes.
- edit/optics.py works in floating point and returns 16-bit channels. The motion picture uses a small amount of fine grain. The prints and camera study omit it.
- qa/validate.py decodes the complete film and compares the recorded audio track to the source. Its frame-change report flags abrupt changes for human review.

See deliverables/Credits.txt, tangent/NOTES.md and braking/THE_BRAKING_DISTANCE.md for credits, material licences and mechanical assumptions.
