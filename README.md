# INERTIA

**What if a car went straight and its engine took the bend?** We built two vintage racers in code, took them apart in motion and put them back together before they ran out of road.

<a href="docs/README.md">
  <picture>
    <source media="(prefers-reduced-motion: no-preference)" type="image/webp" srcset="story/preview.webp">
    <img width="100%" alt="The two racers open at speed and meet on opposite roads, with their engines suspended between them. Open the illustrated story." src="story/plates/Inertia-Crossing.jpg">
  </picture>
</a>

[Watch the one-minute film](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Inertia.mp4) · [Read the illustrated story](docs/README.md) · [See the tools](docs/story/14-tools.jpg) · [Make your first frame](#make-your-first-frame) · [All downloads](https://github.com/pradeepxkapoor/inertia/releases/tag/v1.0.0)

## Start with the pictures

These are the actual takes, mistakes and fixes from the film. Try the three below or read the [14-page PDF](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Inertia-Notebook.pdf). The [single-file reader](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Inertia-Notebook.html) works offline. Open it in a browser to zoom in, read the text or save a picture. A local copy of the reader also lives in **docs/index.html**.

<a href="docs/story/04-bonnet.jpg"><img width="32%" alt="The bonnet blocked the camera. Two takes show how we cleared the shot." src="docs/story/04-bonnet.jpg"></a>
<a href="docs/story/05-wheel.jpg"><img width="32%" alt="The front wheel shook. Before and after, with a graph of the measured movement." src="docs/story/05-wheel.jpg"></a>
<a href="docs/story/07-wave.jpg"><img width="32%" alt="The wave hangs in the air while spray follows the tyres." src="docs/story/07-wave.jpg"></a>

In **Tangent**, the blue Bugatti's grille, pistons and clutch follow a hairpin lined with poppies. In **The Braking Distance**, a Mercedes slides across wet sand while a wave curls behind it. The red car wears silver in the studio tests. Both cars meet in **INERTIA**, the one-minute main film.

| Film | See the finished shot | See how it changed |
| --- | --- | --- |
| Tangent | [40-second showcase](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Tangent-Showcase.mp4) | [The engine and the flower road](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Tangent-Breakdown.mp4) |
| The Braking Distance | [40-second showcase](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/The-Braking-Distance-Showcase.mp4) | [The wheel, the slide and the wave](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/The-Braking-Distance-Breakdown.mp4) |

## How the tools fit together

Two Codex agents worked on the cars in parallel. Python described the shapes and decided how each part moved. Blender put the cars, roads and cameras in one world. Cycles followed the light across the metal and glass.

OpenCV helped measure the wobble in a wheel and grade the pictures. Sound supplied the score and effects. Python timed the sounds to the action, then FFmpeg joined picture and sound. HTML and JavaScript let you turn the pages and explore the finished scenes.

## Make your first frame

With Python 3.12 and Blender 5.3 installed, open a terminal in this folder. Put Blender on your PATH or set the BLENDER environment variable to the path of its executable. The Windows installation in the usual Blender 5.3 folder is detected automatically.

```sh
python production.py braking look 410 --cpu --threads 6 --width 960 --spp 6
```

Open **work/braking/look/0410.png**. The script builds the silver car, moves its parts and renders one frame. This preview uses the files in the repository, runs on a CPU and needs no additional Python packages. The progress report counts against all 576 frames in the scene even when you ask for just one.

Try replacing `410` with `90 210 410` to see three moments in the same build. To change the timing, start with [the shot script](braking/src/shots.py). To see how the wheels stay centred, open [the wheel builder](braking/src/rolling.py).

## Go further

The other car, landscapes, sound mixes and workshop edits use an additional pack of 44 files. Get [Inertia-Inputs.zip](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Inertia-Inputs.zip) and pass its local path to the installer. The pack holds sky and road maps, audio and five short production clips. The installer checks the archive and each file. It leaves different local files alone.

```sh
python inputs.py Inertia-Inputs.zip
python inputs.py
python -m pip install -r requirements.txt
python production.py tangent look 351 --cpu --threads 6 --width 960 --spp 6
```

[Inertia-Source.zip](https://github.com/pradeepxkapoor/inertia/releases/download/v1.0.0/Inertia-Source.zip) is the alternative all-in-one source package with those inputs already in place. Use a fresh folder for it. A complete render takes substantial time and disk space. [BUILD.md](BUILD.md) covers the full workflow, shot ranges, storage, resuming renders, film exports and checks. The project was built on Windows with Blender 5.3.1 and Python 3.12.

| If you're curious about… | Start here |
| --- | --- |
| Why the car and engine take different turns | [Flower road](tangent/bloom/README.md) and [the early tests](tangent/bloom/plates.md) |
| How the splash became lighter | [Seven versions of the wave](braking/tide/plates.md) |
| How one engine moves | [Pistons and valves](tangent/code/power.py) |
| Why the hub used to shake | [Measuring the axle](qa/hubs.py) |
| How both roads fit in one scene | [The crossing](horizon/Notes.md) |
| How to time a sound to a single frame | [The mix](show/mix.py) |
| How to edit these illustrated pages | [Layout and export](story/README.md) |
| How to contribute a shot or a fix | [Contributing](CONTRIBUTING.md) |

## What the models mean

These are cinematic interpretations of the Bugatti Type 35B and Mercedes-Benz 300 SLR. The release paths, vehicle finishes and settings are fictional. The engine timings and dimensions include approximations, and some hidden parts overlap in flight. The model cannot predict a real vehicle's stopping distance or failure.

## Reuse

The original source code is offered under [GPL-3.0-or-later](LICENSE). The rendered artwork, recordings and films have separate terms. See [NOTICE.md](NOTICE.md) for scope, the typeface and the material credits.
