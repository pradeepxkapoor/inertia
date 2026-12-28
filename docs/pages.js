const pages = [
  {
    "key": "01-inertia",
    "title": "The film",
    "alt": "A red Mercedes opens up in front of a breaking wave. On a road lined with poppies, a blue Bugatti is already pulling away from its own engine.",
    "tool": "MAKING A ONE-MINUTE FILM WITH CODE",
    "details": [
      "INERTIA",
      "Two vintage cars come apart at speed. How do you make that feel real?",
      "17 / THE BRAKING DISTANCE",
      "08 / TANGENT",
      "We built both cars in 3D, right down to the screws. Then we chose which rules of motion to break."
    ]
  },
  {
    "key": "02-body",
    "title": "Building the body",
    "alt": "Three views of the Mercedes show the ribs of the body, the silver skin sweeping over them and the finished car.",
    "tool": "PYTHON / BLENDER",
    "details": [
      "A car made of 25 slices.",
      "We drew 25 outlines across the Mercedes, from nose to tail. A Python script joined the curves into one smooth body in Blender.",
      "01 THE CURVES",
      "02 FITTING THE SKIN",
      "03 THE SILVER BODY",
      "The wheel arches and cockpit share those curves."
    ]
  },
  {
    "key": "03-engine",
    "title": "Setting the rhythm",
    "alt": "The Bugatti’s camshaft sits above the valves. Eight exposed pistons and the crankshaft line up underneath. The cutaway makes the timing visible.",
    "tool": "BLENDER / PYTHON",
    "details": [
      "Eight pistons. One rhythm.",
      "The pistons move up and down as the lower shaft turns. The upper shaft opens the valves to let gases in and out.",
      "Two turns of the crankshaft for every turn of the camshaft.",
      "We linked the two shafts in code. That kept all 24 valves in time, even as the engine came apart."
    ]
  },
  {
    "key": "04-bonnet",
    "title": "Finding the shot",
    "alt": "In the early view, blue bodywork fills the left side. In a later take the panel lifts higher and a loose spark plug appears above the pistons.",
    "tool": "BLENDER / CAMERA TESTS",
    "details": [
      "The bonnet blocked the shot.",
      "We wanted to fly the camera through the engine. The first time, we filmed a sheet of blue metal instead.",
      "TAKE 12",
      "The panel hides most of the pistons.",
      "TAKE 16",
      "A higher lift opens up the view.",
      "Changing how the bonnet moved gave the camera room to pass. Look for the spark plug floating above the pistons."
    ]
  },
  {
    "key": "05-wheel",
    "title": "Fixing the wheel",
    "alt": "Two pictures of the front wheel at frame 26 show the original wobble and the corrected wheel. Underneath, equal-scale graphs trace the remaining movement between pictures.",
    "tool": "PYTHON / OPENCV",
    "details": [
      "Why did the wheel keep shaking?",
      "Between frames, the wheel swung off its axle. We centred the tyre and rim on the hub and slowed the opening shot.",
      "Before  14.03 px",
      "After  0.19 px",
      "TYPICAL JUMP IN PIXELS, FRAME TO FRAME",
      "We tracked the front rim over 60 frames and took out the camera’s movement. The jump fell to less than a fifth of a pixel."
    ]
  },
  {
    "key": "06-fork",
    "title": "Two paths",
    "alt": "The early scene shows the tyre tracks turning as the oil goes straight. In the main film, the chassis takes the straight branch and the loose engine follows the flowers around the bend.",
    "tool": "BLENDER / MOTION AND SCENERY",
    "details": [
      "We gave the engine its own road.",
      "FIRST IDEA",
      "The Bugatti turned. Its engine carried on straight. Two tyre marks and a thin line of oil had to explain the split.",
      "FINAL FILM",
      "We reversed the idea. Now the car goes straight and the engine follows the flowers. Both paths meet again while the car is still moving."
    ]
  },
  {
    "key": "07-wave",
    "title": "The sandbar",
    "alt": "A monochrome study reveals the lip of a wave. Two versions of the sliding Mercedes show the change from a heavy splash to a finer sheet. Vermilion bodywork hangs in front of the final wave.",
    "tool": "BLENDER / WATER AND SPRAY",
    "details": [
      "The wave waits. The water moves.",
      "WATER STUDY",
      "We held the wave just before it broke. Foam fell from the lip, but the curl stayed open long enough to frame the flying bonnet.",
      "HEAVY SPLASH",
      "FINER SPRAY"
    ]
  },
  {
    "key": "08-crossing",
    "title": "The crossing",
    "alt": "A red car seems to sit on the ground. During a half roll the road turns into a ceiling. A blue car appears beneath it on a second road in the same scene.",
    "tool": "BLENDER / CAMERA MOVEMENT",
    "details": [
      "Which way is up?",
      "Start close to the red car. Pull back as the camera rolls half a turn. What looked like the ground is now the ceiling.",
      "Three views of the roll. The two roads are 4.88 metres apart.",
      "Both roads share one 3D scene. We could follow either car and still see the other one pass overhead."
    ]
  },
  {
    "key": "09-return",
    "title": "The return",
    "alt": "Three exposures show the red car with its engine in the air, its wings closing around the wheels and its body restored. Water continues to trail from the tyres.",
    "tool": "PYTHON / TIMING THE MOTION",
    "details": [
      "Back together in ¾ of a second.",
      "We gave the engine a head start. Once it was home, the panels could close around it. The fasteners came in last.",
      "Frames 1, 10 and 18. Smallest step of 26 mm.",
      "Even at its slowest, the car moved forward by 26 mm between pictures. Watch the spray follow the rear wheel."
    ]
  },
  {
    "key": "10-close",
    "title": "Small details",
    "alt": "A marigold and a poppy catch on a radiator thermometer. A hot filament is visible behind the glass of the Mercedes headlamp. These close views share their clocks with the wider scenes.",
    "tool": "BLENDER / TWO CAMERAS",
    "details": [
      "Four seconds up close.",
      "08 / THE THERMOMETER",
      "We planted 25,703 clumps of flowers in the scene. Look for the two blooms that hitch a ride on the Bugatti’s thermometer.",
      "17 / THE HEADLAMP",
      "The second camera leaves a piston to follow a bulb that still glows behind the fluted glass."
    ]
  },
  {
    "key": "11-metal",
    "title": "Surface and light",
    "alt": "Two early renders show the change from clean aluminium to stained piston rings. The blue Bugatti shares its silhouette with a see-through study of the same model.",
    "tool": "CYCLES / LIGHT AND MATERIALS",
    "details": [
      "What makes metal look used?",
      "CLEAN ALUMINIUM",
      "OIL AT THE RINGS",
      "We added dark rings and streaks to the pistons. Cycles, the light simulator in Blender, follows the light as it bounces between the parts.",
      "INSIDE THE SAME MODEL",
      "For the X-ray effect we let hidden parts show through. More layers make a brighter mark."
    ]
  },
  {
    "key": "12-sound",
    "title": "Sound design",
    "alt": "A brass washer engraved with 17 fills the screen. The graph shows the level of the final stereo mix on either side of the cut to the washer.",
    "tool": "SOUND / PYTHON",
    "details": [
      "A coin gave the washer its voice.",
      "At 47½ seconds we cut from two engines to one brass washer. A slowed coin sound and a tiny metallic tick bring it close to your ear.",
      "TWO SECONDS OF THE FINAL MIX",
      "The graph runs from 46.5 to 48.5 seconds. The cut falls halfway through.",
      "Sound supplied the music and effects. Python placed the little impacts against the pictures and moved the engines between your ears."
    ]
  },
  {
    "key": "13-team",
    "title": "The crew",
    "alt": "The Bugatti and the Mercedes were built separately, at the same scale. They come together on a single black stage before their outdoor scenes.",
    "tool": "CODEX / PARALLEL PRODUCTION",
    "details": [
      "Two cars built in parallel.",
      "We gave two Codex agents a car each. One worked on the Bugatti and its flower road. The other built the Mercedes and the surf.",
      "08 / BUGATTI",
      "17 / MERCEDES",
      "We agreed on metres and 24 pictures a second. That let us bring both cars into one Blender scene and move a single camera between them."
    ]
  },
  {
    "key": "14-tools",
    "title": "The tools",
    "alt": "The blue and silver cars share a stage. Six short entries explain how the code, models, lighting, sound, edit and interactive player fit together.",
    "tool": "INERTIA / PRODUCTION NOTEBOOK",
    "details": [
      "One minute. 1,440 pictures.",
      "Codex + Python",
      "Two coding agents each built a car. Python set the parts in motion.",
      "Blender",
      "We staged the cars, roads and cameras in a shared three-dimensional world.",
      "Cycles",
      "It traced light and reflections to turn each moment into a picture.",
      "Sound + Python",
      "We layered music, engine sounds and small metal clicks against the action.",
      "OpenCV + FFmpeg",
      "We adjusted the colour and joined the pictures and sound into a film.",
      "HTML + JavaScript",
      "The browser lets you stop the film, switch views and explore the parts."
    ]
  }
];
