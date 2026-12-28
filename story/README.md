# The fourteen illustrated pages

Open [the gallery](../docs/README.md) or open `../docs/index.html` directly in a browser. Every picture comes from an INERTIA render, a production test or a measurement of the film. The reader needs no network connection.

## Change a page

1. Open `layout.html` in your browser. The long strip is the editable layout.
2. Edit the corresponding numbered section of `pages.js`. A vertical bar in a text string starts a new line. Each page uses a 720 × 1440 grid. The diagrams are SVG. Text is set in the included Archivo font.
3. Use `studio.css` for the shared type and colour rules. Each call to `spread` includes a title and visual description. Keep these in sync with the artwork.
4. Export from the project root. This is separate from making the films and does not require Blender or the production inputs.

```sh
python -m pip install playwright
python -m playwright install chromium
python story/render.py --index
python story/render.py --png --out work/prints
python story/book.py
```

To use an existing Chrome installation, omit the Chromium installation step and add `--channel chrome` to the render commands. The browser works offline during export. The first run writes the JPEGs to `docs/story` and refreshes the accessible text in `docs/pages.js`. The second writes PNG copies to a separate folder. Each page is 1440 × 2880 by default. Use `--width 2160` for a larger export. Some source frames are smaller than that.

The last command uses only the Python standard library. It bundles the JPEGs and controls into a single offline file, `work/Inertia-Notebook.html`. The original reader in `docs` also works on its own. Its short viewing notes live in `reader.js`. Update the gallery captions in `docs/README.md` when you change a page. Reopen the reader and check the text, framing and page sequence.

For a PDF with selectable type, add `--pdf work/Inertia-Notebook.pdf` to the JPEG command. This prints the original page layout, so small type and the diagrams stay sharp.

Run `python story/check.py` with Pillow installed to check the page numbers, proportions, descriptions and embedded pictures. Add `--browser` for an offline test of both readers at phone and desktop sizes with Playwright. Use `--channel chrome` to select a local copy of Chrome.

The short silent preview at the top of the project uses five excerpts from the main film. To remake it, install the packages in the project requirements and run `python story/preview.py --movie deliverables/Inertia.mp4` with a local copy of the 1080p film. It preserves all 24 pictures per second. Readers who prefer reduced motion get a still of the crossing.

## Where the details came from

| Pages | What you can check |
| --- | --- |
| 1–3 | Main film stills, the [silver body](../braking/making/bench.md) and the [eight-cylinder engine](../tangent/making/bench.md). The two dial marks show the relative speeds of the shafts. |
| 4 | [The camera test log](../tangent/making/takes.md) identifies the two views as takes 12 and 16. |
| 5 | [The rim tracker](../qa/hubs.py) fits a circle to the photographed wheel and subtracts the predicted position of its centre. The old comparison clip begins at frame 10, so its sixteenth zero-based frame, `old16.jpg`, is frame 26 in the scene. Both crops show the same instant. |
| 6–7 | [The fork](../tangent/bloom/plates.md) and [the sandbar](../braking/tide/plates.md) keep the early versions in order. Look at the wheel spray in the two tests of frame 107. |
| 8–10 | The [shot list](../horizon/Notes.md) locates both roads and the macro shots. Pictures 829, 838 and 846 in the main film are pictures 265, 274 and 282 in the red car sequence. The [motion check](../braking/tide/proofs/playback.json) records forward travel. |
| 11 | Two tests of frame 4 show the piston finish. The cutaway combines the colour and [transmission](../edit/transmission.py) views of frame 91. |
| 12 | [The mix](../show/mix.py) changes scale at picture 1140. The red line in the graph marks 47.5 seconds. |
| 13–14 | [The production credits](../deliverables/Credits.txt) and [the build guide](../BUILD.md) describe how the two cars came together. |

`readings.js` holds the numbers drawn on pages 5 and 12. Each wheel line is a series of 59 distances between successive corrected rim centres in the first 60 frames at the measurement resolution. The large numbers are the medians, in pixels. Both plots use the same scale. The sound plot shows the largest absolute sample across both channels in each of 240 equal parts of the two-second mix, divided by the largest value in that window. It represents peak amplitude, not perceived loudness.
