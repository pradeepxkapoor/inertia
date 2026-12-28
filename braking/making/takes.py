"""Build the editorial contact sheet from the project's untouched test renders."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parent
PARENT=ROOT.parent
TABLE=[
('0003', 'The shell', 'An overhead view shows the cockpit and lamp cut-outs.'),
('0001', 'On its wheels', 'The wire wheels, side outlets and painted 17 establish the silhouette.'),
('0440', 'First separation', 'The nose and wings move ahead of the wheels. The engine bay is still empty.'),
('0011', 'The cockpit', 'Plaid upholstery, the timber rim and a gated shift give the car scale.'),
('0159', 'The air brake', 'Twin rams lift the rear panel above the cockpit.'),
('0021', 'Twin castings', 'Four cylinders on either side of the centre drive make up the straight eight.'),
('0020', 'The exhaust', 'The individual headers bend into two collectors.'),
('0024', 'Inside the eight', 'Rods and bearing races leave the crank between the banks of pipes.'),
('0410', 'Engine in flight', 'The open space above the front axle now holds the engine.'),
('runway0/0412', 'The horizon', 'A narrow blue falloff replaces the hard grey band at the top of the frame.'),
('drums/0031', 'Inboard drums', 'A short shaft meets the finned brake drum.'),
('drums/0036', 'Brake release', 'The bell and brake shoes separate in an empty frame.'),
('frame/0031', 'The frame', 'Triangulated tubes surround the same brake assembly.'),
('frame/0036', 'Load paths', 'The upper rails and diagonal braces now travel behind the shoes.'),
('chassis/0415', 'First chassis pass', 'The frame connects the cockpit to the suspended engine.'),
('water/0031', 'Service lines', 'The radiator, reservoirs and narrow hoses fill out the frame.'),
('water/0036', 'Plumbing in flight', 'The lines stay legible as the rails separate.'),
('cuts/0415', 'The held pose', 'One raised blade anchors the tail as the nose moves clear.'),
('clips/0415', 'The fasteners', 'The same view now carries an arc of small clips and washers.'),
('rough1/proof/0275', 'The blocked view', 'The first moving close-up loses the engine behind a panel.'),
('rough2/proof/0027', 'Long exposure', 'Wheel motion merges the spokes into a silver band.'),
('rough3/proof/0284', 'Through the frame', 'The lens finds a piston, but a rail still cuts across its crown.'),
('rough4/proof/0027', 'Short exposure', 'A shorter shutter separates the spokes at the same film frame.'),
('rough4/proof/0285', 'A clear path', 'Repositioning the rail opens a line of sight to the piston.'),
('rough5/proof/0252', 'Number three', 'A small stamp and a darker carbon finish identify the moving piston.'),
('rough5/proof/0322', 'A tangent', 'A loose pin still crosses the bottom edge of the piston skirt.'),
('rough6/proof/0322', 'The last adjustment', 'A 23 mm drop in the pin path frees the silhouette.'),
('rough6/proof/0454', 'Broadside', 'The final camera move settles low and almost parallel to the car.'),
]
def face(size):
    for font in ['C:/Windows/Fonts/segoeui.ttf','DejaVuSans.ttf']:
        try:return ImageFont.truetype(font,size)
        except OSError:pass
    return ImageFont.load_default(size=size)
def build():
    labels=face(24);small=face(18);title=face(40)
    rows=['# The Braking Distance','', 'Development renders in chronological order. The early numbers identify camera tests. From the first rough cut onward they identify frames within the 24 fps film. All paths are relative to the project root.', '', '![Development contact sheet](contact.jpg)','', '## Frame list','', '| No. | Original image | Pixels | Visible change |','| --- | --- | --- | --- |']
    w=617;h=260;step=660;vstep=354
    board=Image.new('RGB',(4*step+76,7*vstep+172),(15,17,21))
    draw=ImageDraw.Draw(board)
    draw.text((60,34),'The Braking Distance',fill=(241,239,234),font=title)
    draw.text((board.width-61,57),'DEVELOPMENT    /    28 RENDERS',fill=(175,178,184),font=small,anchor='rm')
    draw.line((60,114,board.width-60,114),fill=(65,65,66),width=1)
    stamp=0
    for i,(path,head,body) in enumerate(TABLE):
        file=PARENT/'test'/(path+'.png')
        assert file.stem.isdigit() and len(file.stem)==4
        assert file.stat().st_mtime_ns>stamp,(path,stamp)
        stamp=file.stat().st_mtime_ns
        full='braking/test/'+path+'.png'
        label=f'{i+1:02}'
        with Image.open(file) as im:
            iw,ih=im.size
            rows.append(f'| {label} | [{head}](../test/{path}.png) · `{full}` | {iw} × {ih} | {body} |')
            thumb=im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        x=60+(i%4)*step;y=164+(i//4)*vstep
        board.paste(thumb,(x,y))
        draw.text((x,y+h+14),label,fill=(238,86,65),font=labels)
        draw.text((x+47,y+h+14),head,fill=(235,234,229),font=labels)
        draw.text((x+w,y+h+20),path,fill=(142,146,154),font=small,anchor='rt')
    rows.extend(['','## Matched cuts','',
      '- **11 → 13 → 16** holds the brake angle as the trellis and plumbing arrive.',
      '- **12 → 14 → 17** repeats the progression with the parts in flight.',
      '- **15 → 18 → 19** holds the wide view as the component count grows.',
      '- **21 → 23** compares wheel photographs at frame 27.',
      '- **22 → 24** compares the near-matched piston views one frame apart.',
      '- **26 → 27** holds frame 322 to show a single pin moving off the piston skirt.',
      '','The early images are wide. Keep both ends in frame for the build comparisons. The dark top bands in 03 and 09 belong to the original lighting tests.'])
    board.save(ROOT/'contact.jpg',quality=94,subsampling=0,optimize=True)
    (ROOT/'takes.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
if __name__=='__main__':build()
