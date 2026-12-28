"""File identification and cue points. Run directly to update the offline programme."""
import json
from pathlib import Path
reels={
 'confluence': ('Inertia','INERTIA',1440,1092),
 'blue': ('Tangent-Showcase','Tangent | Showcase',960,828),
 'silver': ('The-Braking-Distance-Showcase','The Braking Distance | Showcase',960,826),
 'making-blue': ('Tangent-Breakdown','Tangent | VFX breakdown',2016,34),
 'making-silver': ('The-Braking-Distance-Breakdown','The Braking Distance | VFX breakdown',2016,31),
 'launch': ('Inertia-Studio','INERTIA | Studio cut',1440,71)}
sections={
 'confluence':[(0,'At speed'),(180,'The fork'),(292,'Separation'),(445,'Return'),(516,'No. 17'),(564,'High water'),(676,'Air brake'),(829,'Reassembly'),(900,'The other side'),(990,'The crossing'),(1140,'Seventeen'),(1253,'The pass'),(1356,'Inertia')],
 'launch':[(0,'The pair'),(180,'Speed'),(420,'Release'),(718,'X-ray'),(840,'Separation'),(1140,'Inertia'),(1260,'The washer')],
 'blue':[(0,'No. 8'),(120,'Contact'),(276,'Release'),(348,'Eight'),(414,'Transmission'),(462,'The turn'),(576,'Field of flowers'),(720,'The catch'),(816,'Return')],
 'silver':[(0,'No. 17'),(120,'Contact'),(252,'Air brake'),(372,'Piston No. 3'),(424,'Transmission'),(473,'The drift'),(576,'Tidal red'),(720,'The headlamp'),(816,'Return')],
 'making-blue':[(0,'Tangent'),(72,'Coachwork'),(180,'Surface study'),(288,'Working train'),(432,'Bonnet travel'),(580,'Transmission'),(672,'The valley'),(912,'Render passes'),(1068,'Motion paths'),(1216,'The turn'),(1324,'Flower road'),(1608,'The two paths'),(1728,'Return'),(1804,'Camera roll'),(1920,'The crossing')],
 'making-silver':[(0,'The Braking Distance'),(75,'Running gear'),(240,'Body sections and air brake'),(384,'Axle test'),(480,'Piston No. 3'),(600,'Clearance'),(720,'Transmission'),(792,'Silhouette'),(900,'Render passes'),(1080,'Motion paths'),(1220,'Last contact'),(1316,'High water'),(1608,'Building the wake'),(1728,'Return'),(1804,'Focus distance'),(1920,'Reverse angle')]}

def program():
    listing=[dict(file=stem,title=title,frames=count,chapters=sections[key])
             for key,(stem,title,count,_) in reels.items()]
    return 'const reels = '+json.dumps(listing,ensure_ascii=False,separators=(',',':'))+';\n'

if __name__=='__main__':
    dest=Path(__file__).resolve().parents[1]/'deliverables'/'reels.js'
    dest.write_text(program(),encoding='utf8')
