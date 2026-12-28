# Contributing

Pick a change you can show in one frame. For a camera move, include three frames with the same lens before and after. For a motion fix, tell us which part should stay still relative to which other part.

1. Work on a branch in your own copy. Keep generated files under `work/`.
2. Note the film, frame number, software versions and command that reproduce your change.
3. Try the quick frame in [README.md](README.md). For changes to a whole car, build and inspect that scene as described in [BUILD.md](BUILD.md).
4. For a change to the illustrated story, regenerate the JPEG pages and the text index with [these steps](story/README.md). Check a phone-sized view.
5. Describe the intended visible change and any trade-offs in your pull request. Include only code you can contribute under the project's code licence. Keep new textures, recordings and large render outputs out of patches unless their source and permissions have been agreed.

Existing scene coordinates use metres when the cars meet. The Bugatti builder works in millimetres internally. Each film second is 24 frames. Frame numbering starts at zero, and command-line slices exclude their end.
