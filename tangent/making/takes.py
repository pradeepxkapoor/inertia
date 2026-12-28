"""Lay out the surviving development plates as one chronological contact sheet."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
# Folder, local frame, label, visible change.
TAKES=[
    ('wheels',0,'Eight spokes','The bare wheels show the cast spokes, raised tyre lettering and blue brake backplates.'),
    ('shell',2,'A hollow shell','The riveted shell and louvred bonnet sit between loose wheels. The cockpit and nose are open.'),
    ('cabin',2,'Fitting the cockpit','The leather seat, steering wheel, windscreen and numbered grille fill the openings. The front wheels still stand apart.'),
    ('cabin',10,'Number over the vents','The white numeral folds over the louvres. The buckle at the right edge is bare.'),
    ('axle',2,'Joining the wheels','The axle and frame now bridge the front wheels. A steering link runs down the side.'),
    ('machine',0,'The complete engine','The isolated engine shows the supercharger, plumbing, clutch and exhaust in one assembly.'),
    ('machine',4,'Bare metal','Removing the cylinder blocks reveals eight pale pistons and their connecting rods.'),
    ('machine',6,'Inside the blower','The casing comes off the paired rotors. Their drive gears remain at the left.'),
    ('wet',4,'Marks of travel','The same pose now shows amber staining at the rings and vertical oil streaks on the skirts.'),
    ('scars',10,'A red seal','A red cord and a small metal seal hang from the forward strap. Chips break the lower edge of the paint.'),
    ('flight',227,'First release','The straps lift but the two bonnet panels still crowd the cylinder head.'),
    ('flight',319,'The blocked view','The near panel crosses the lens and hides most of the pistons.'),
    ('flight',365,'The wide view','Both blue panels rise above the car. The mechanical parts collect over the cockpit.'),
    ('flight',468,'Two paths on the floor','From above, the car crowds the upper edge and the engine extends past the bottom of the frame.'),
    ('free',227,'More headroom','The raised panel clears the ignition leads, exposing the top of the engine at the same instant as take 11.'),
    ('free',308,'Eight pistons in view','The panel now passes behind the pistons. A loose spark plug crosses the opening.'),
    ('free',468,'Room for the engine','A wider overhead keeps the car and the main group of parts inside the frame. The floor is still unmarked.'),
    ('road',468,'The first road','The floor becomes a gravel shoulder and a road. Copper lines span the widening gap.'),
    ('curve',468,'Two tyre marks, one oil line','Two broad tracks follow the car. A thin line of oil continues straight from the sump.'),
    ('crest',575,'A valley below','The end view reveals the drop. A bright band of terrain runs behind the bonnet and the rock wall fills the lower right.'),
    ('seed',468,'Grass at the edge','The tyre marks soften. Dry stalks and loose stones pick up light beside the blue panel.'),
    ('lock',575,'A sense of height','The lower valley now shows trees and haze. The engine clears the dark wall into open air.'),
    ('test_edge/before',544,'Unbroken ledges','Long, planar faces run under the shoulder. Hard shadows pick out the trees far below.'),
    ('test_edge/air',544,'Fracture and distance','Small ledges break the silhouette and catch light under the road. The distant shadows soften behind the loose parts.'),
]
def source(folder,i):
    suffix='jpg' if folder.startswith('test_edge/') else 'png'
    return Path('tangent')/folder/f'{i:04d}.{suffix}'

def typeface(n,bold=False,mono=False):
    faces=(('consola.ttf','DejaVuSansMono.ttf') if mono else
           ('segoeuib.ttf','DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf','DejaVuSans.ttf'))
    for name in faces:
        try:return ImageFont.truetype(name,n)
        except OSError:pass
    return ImageFont.load_default(size=n)
def make():
    W=2460
    H=2052
    bg=(15,18,21)
    paper=(236,234,226)
    blue=(118,183,220)
    dim=(145,153,162)
    gap=18
    outer=51
    tw,th=576,243
    panel=Image.new('RGB',(W,H),bg)
    draw=ImageDraw.Draw(panel)
    draw.text((outer,26),'TANGENT',font=typeface(39,True),fill=paper)
    draw.text((outer+216,41),'DEVELOPMENT PLATES',font=typeface(19,mono=True),fill=blue)
    draw.text((W-outer,47),'01 – 24      /      IN RENDER ORDER',anchor='ra',font=typeface(17,mono=True),fill=dim)
    draw.line((outer,90,W-outer,90),fill=(59,68,76),width=1)
    rows=[]
    for i,(folder,frame,label,description) in enumerate(TAKES):
        path=source(folder,frame)
        with Image.open(ROOT/path) as im:
            source_size=f'{im.width} × {im.height}'
            plate=im.convert('RGB')
            plate.thumbnail((tw,th),Image.Resampling.LANCZOS)
        x=outer+(i%4)*(tw+gap)
        y=113+(i//4)*318
        panel.paste(plate,(x+(tw-plate.width)//2,y+(th-plate.height)//2))
        draw.text((x+1,y+252),f'{i+1:02d}',font=typeface(21,mono=True),fill=blue)
        draw.text((x+43,y+247),label,font=typeface(21,True),fill=paper)
        draw.text((x+43,y+276),'/'.join(path.parts[1:]),font=typeface(16,mono=True),fill=dim)
        rows.append(f'| {i+1:02d} | [{path.as_posix()}](../../{path.as_posix()}) | {source_size} | {description} |')
    panel.save(HERE/'takes.jpg',quality=96,subsampling=0)
    head="""# Tangent · Development plates

[View the contact sheet](takes.jpg)

These are saved renders from the successive builds. The sheet follows render order. The first ten images use local inspection numbers. The rest use the 24 fps film clock. The last two are matched, graded tests of the same frame. The other plates are the original working PNGs.

## Strong cuts

- **02 → 03 → 05** holds the same view while the seat, grille and front suspension appear. Match the front hub before cutting.
- **07 → 09** holds the crank angle while the ring deposits and oil streaks change.
- **04 → 10** lets the red cord appear against the blue vents. Keep the right edge of the picture.
- **11 → 15** is the same film frame with two different bonnet paths. **12 → 16** shows how that decision cleared the view of the pistons. Those two close views are eleven frames apart.
- **14 → 17 → 18 → 19 → 21** holds frame 468 through five builds. The tyre marks and oil line explain the split.
- **20 → 22** holds the final frame. **23 → 24** is the closest match for a wipe along the edge of the rock. Use the whole left half so the shadows below remain visible.

## Plates

| Take | Project path | Pixels | Visible change |
| --- | --- | --- | --- |
"""
    (HERE/'takes.md').write_text(head+'\n'.join(rows)+'\n',encoding='utf-8')

if __name__=='__main__':make()
