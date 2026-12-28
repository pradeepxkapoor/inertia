"""Type 35B cast alloys, block-pattern crossplies, drum backs and steering."""
from metal import *

RROLL=352.5
TRACK=1200.
BASE=2400.
CAMBER=rad(2.5)

def lettering(p,word,theta,r,depth,size,mat):
    # Embossed by the tyre mould. Individual strokes follow the sidewall arc.
    alphabet={
    'D':[[(0,0),(0,1),(.51,1),(.75,.82),(.75,.17),(.5,0),(0,0)]],
    'U':[[(0,1),(0,.2),(.15,0),(.56,0),(.73,.19),(.73,1)]],
    'N':[[(0,0),(0,1),(.73,0),(.73,1)]],
    'L':[[(0,1),(0,0),(.69,0)]],
    'O':[[(0,.2),(0,.8),(.18,1),(.53,1),(.72,.8),(.72,.2),(.53,0),(.18,0),(0,.2)]],
    'P':[[(0,0),(0,1),(.52,1),(.72,.84),(.72,.58),(.54,.46),(0,.46)]],
    '5':[[ (.71,1),(0,1),(0,.55),(.5,.55),(.72,.39),(.72,.13),(.52,0),(.13,0),(0,.12)]],
    '0':[[(0,.2),(0,.8),(.18,1),(.53,1),(.72,.8),(.72,.2),(.53,0),(.18,0),(0,.2)]],
    '1':[[(0,.82),(.33,1),(.33,0)],[(0,0),(.71,0)]],
    '9':[[(.7,.45),(.2,.45),(0,.59),(0,.86),(.18,1),(.52,1),(.7,.88),(.7,.18),(.53,0),(.12,0)]],
    '-':[[(0,.48),(.7,.48)]], '.':[[(.24,0),(.27,.02)]], ' ':[]}
    for i,k in enumerate(word):
        for stroke in alphabet[k]:
            pts=[]
            for x,y in stroke:
                a=theta-(i-len(word)*.5+x+.11)*size/r
                q=r+size*(y-.5)
                h=depth-max(0,(q-295)**2*.0028)
                pts.append(v3(q*cos(a),-h,q*sin(a)))
            p.tube(pts,size*.082,mat,5)
def tyre(w):
    # carcase section, moulding seams, bead and blocks formed separately.
    w.lathe(O,-Y,[
        (-43,238),(-48,247),(-52,257),(-57.7,278),(-59.85,295),(-59.0,310),
        (-55.4,327),(-48,342),(-39,350),(-26,353.1),(0,354.2),(26,353.1),
        (39,350),(48,342),(55.4,327),(59,310),(59.85,295),(57.7,278),
        (52,257),(48,247),(43,238)],'tyre',160,True)
    for s in (-1,1):
        for d,r,v in ((54,265,1.4),(55,269,.9),(56,272,.68),(57.4,278,.7),(59.3,310,.81),(58.7,314,1.1)):
            w.ring(Y*(s*d),Y,r,v,'bead',136,5)
    lettering(w,'DUNLOP',pi/2,294.6,60.0,23.5,'bead')
    lettering(w,'5.00 - 19',-pi/2,294.6,59.95,13,'bead')
    w.tube([v3(294*cos(a),-60,294*sin(a)) for a in lin(-.85,.85,42)],.67,'bead',5)
    # Tread blocks with shoulder wrap, siping and staggered intersections.
    blocks=106
    for j,t in enumerate(circle(blocks)):
        width=tau/blocks
        for r in range(4):
            s=1 if r<2 else -1
            middle=r%2==0
            section=[(1.25,357.8),(1.3,360),(20.4,359.35),(21,355)] if middle else [(24,354.9),(24.4,359),(34.5,357.9),(43,354.8),(50.5,348),(55.8,337),(57.9,327),(55.45,325)]
            if s<0:section=section[::-1]
            rows=[]
            for y,q in section:
                offset=s*(.16*(y/50.-.4)+.112*(j%2-.5))
                ext=.427-.0045*max(0,y-30)
                d=t+width*offset
                rows.append([v3(q*cos(a),-s*y,q*sin(a)) for a in (d-ext*width,d+ext*width)])
            # join upper and lower surfaces with radial end faces
            w.grid(rows,'tread',loop=True,sm=True)
            w.geometry([k[0] for k in rows],[tuple(range(len(rows)))],'tread',False)
            w.geometry([k[1] for k in rows],[tuple(reversed(range(len(rows))))],'tread',False)
    # tiny casting nibs, old chipped rubber
    rng=random.Random(310)
    for t in circle(39):
        a=t+rng.uniform(-.05,.05)
        pos=v3(317*cos(a),-57.,317*sin(a))
        w.rod(pos,pos+v3(cos(a)*1.9,-rng.uniform(1.55,3.65),sin(a)*1.6),.55,'bead',5)

def cast(w):
    axis=-Y
    radial=lambda a:X*cos(a)+Z*sin(a)
    # Single cast brake drum with four cooling reliefs behind the spokes.
    w.lathe(O,axis,[(-80,162),(-80,168),(-79,172),(-77,173),(-75,173),(-74,169),(-67,169),
        (-66,173),(-64,173),(-63,169),(-55,169),(-54,173),(-52,173),(-51,169),(-43,169),
        (-42,173),(-40,173),(-39,169),(-23,169),(-13,165),(-8,154),(-6,110),
        (-4,70),(4,55),(20,55),(24,65),(29,65),(30,47),(30,34),(-79,34),(-79,39),(-5,39),(-22,150),(-77,157)],
        'rim',104,True)
    w.lathe(O,axis,[(-53,241),(-52,247),(-51,252),(-48,254),(-46,253),(-45,246),
         (-40,238),(-35,234),(-18,230),(30,230),(37,233),(44,245),(49,253),(53,253),(55,251),
         (55,243),(53,241),(51,241),(51,237),(53,236),(54,215),(53,211),(52,209),(51,206),(47,204),(33,204),(27,206),(25,211),(24,219),(-36,221),(-45,224)],
         'rim',144,True)
    for a,r,v,mat in ((52,240,1.23,'gun'),(53,237,.73,'bright'),(46,205,1.42,'bright'),(51,248.5,1.04,'nickel'),(-49,248,1.6,'bright')):
        w.ring(axis*a,axis,r,v,mat,128,6)
    # Hub base drops towards spokes, eight radiused flat cast spokes
    w.lathe(O,axis,[(22,26),(22,76),(25,83),(29,90),(41,91),(47,90),(50,81),(51,65),
        (50,57),(54,53),(57,50),(57,33)],'rim',76,True)
    for a in circle(8):
        u=radial(a);v=axis.cross(u)
        # blend from circular hub land to shoulder at rim
        spoke=[(75,35),(79,31),(82,24),(87,21.6),(94,20),(100,19),(170,18.1),(189,18),
               (196,18.5),(199,20),(202,22.5),(204,26),(206,34),(211,38)]
        outline=[(r,-t) for r,t in spoke]+[(r,t) for r,t in spoke[::-1]]
        rows=[]
        for h,s in ((27,3.2),(28,1.2),(30,0.),(46,0.),(48,1.2),(49,3.2)):
            pts=[]
            for r,t in outline:
                pts.append(u*r+v*(t-m.copysign(s,t))+axis*(h+ease(r,122,202)*3))
            rows.append(pts)
        w.grid(rows,'rim',True,sm=True,caps=True)
    for j,a in enumerate(circle(24)):
        d=radial(a+.065)
        p=d*225.7+axis*53.4
        w.bolt(p,axis,4.97,'bright' if j%3 else 'bronze','gun',6,d)
        w.cyl(p+axis*4.4,axis,1.8,1,'gun',6)
    for a in circle(8):
        d=radial(a+.39)
        w.bolt(d*64+axis*50,axis,5.6,'rim','iron',orient=d)
        w.bolt(d*149-axis*9,axis,4.82,'iron','rim',orient=d)
    # Keyed centre and threaded locking race. Type 35 takes a hexagonal cap.
    w.cyl(axis*57,axis,48,9,'iron',60,1.85)
    w.cyl(axis*64,axis,41.7,9,'bright',60,1.15)
    w.lathe(O,axis,[(66,36),(68,40),(86,40),(89,35)],'bright',6,sm=False,caps=True,orient=radial(.22))
    w.cyl(axis*89,axis,26,1.88,'alu',42,.62)
    w.ring(axis*90,axis,25,.62,'gun',44)
    w.ring(axis*90,axis,22,.47,'nickel',44)
    w.box(axis*90.1,(24,.66,4),'iron',.23,R(.35,Y))
    a=radial(.42)
    w.rod(a*229+axis*51,a*215+axis*67,2.6,'bronze',10)
    w.cyl(a*215+axis*67,axis-a,3.8,7,'boot',10,.4)

def wheel_model(rig):
    w=Part('Cast alloy • 710 / 19 tyre','Running gear')
    tyre(w);cast(w)
    return w.finish(O,rig)

def brake_plate(side,front,rig):
    # Inboard fixed brake plate, actuating cam, return spring & cable roller.
    c=V((1200 if front else -1200,600*side,RROLL))
    d=Y*side
    p=Part('Cable brake • '+('fore' if front else 'aft'),'Running gear')
    p.cyl(c-d*78,d,160,9,'blued',80,2)
    p.ring(c-d*83,d,154,2.5,'bleu',72,7)
    p.ring(c-d*84,d,49,3,'bleu',40,7)
    p.lathe(c,d,[(-133,28),(-129,31),(-102,33),(-99,42),(-90,44),(-86,52),(-83,53)],'blued',36,caps=True)
    for a in circle(5):
        q=X*cos(a)+Z*sin(a)
        p.bolt(c-d*82+q*128,-d,5,'bronze')
        p.bolt(c-d*86+q*47,-d,6,'bright')
    if front:
        p.cyl(c-d*105,Z,18,133,'blued',24,3)
        p.bolt(c-d*105+Z*66,Z,13,'bronze')
        p.bolt(c-d*105-Z*66,-Z,11,'bronze')
        p.cyl(c-d*106+Z*80,Z,28,4,'blued')
        p.cyl(c-d*106+Z*70,Z,21,11,'bronze')
        p.cyl(c-d*106+Z*60,Z,28,4,'blued')
        p.cyl(c-d*106+Z*84,Z,6,6,'bright',10)
        p.rod(c-d*102-X*59,c-d*108-X*127+Z*48,7.4,'bronze',15,1.25)
        p.cyl(c-d*94-X*57,d,12.48,32,'iron',20,1.4)
        p.bolt(c-d*111-X*57,-d,10,'bright')
        p.ring(c-d*110-X*128+Z*49,d,7,3.4,'bronze')
        p.tube([c-d*110-X*128+Z*49,c-d*125-X*24+Z*69,c-d*127+Z*70,c-d*126+X*18+Z*70],1.95,'bright',7,4)
    else:
        p.rod(c-d*94+X*65,c-d*105+X*100-Z*77,7.2,'iron')
        p.bolt(c-d*96+X*64,-d,11,'bright')
    return p.finish(c,rig)

class Running:
    def __init__(self,rig):
        self.units=[]
        model=None
        for front in (True,False):
            for side in (-1,1):
                c=V((1200 if front else -1200,600*side,RROLL))
                hub=joint(('F' if front else 'R')+('L' if side>0 else 'R')+' carrier',c,rig)
                if not model:
                    model=wheel_model(hub)
                    wheel=model
                    wheel.pivot=c
                    wheel.obj.location=O
                else:wheel=model.clone('Type 35B • wheel',c,hub)
                plate=brake_plate(side,front,hub)
                self.units.append((side,front,hub,wheel))
    def set(self,path):
        for side,front,hub,wheel in self.units:
            angle=path.lock(side) if front else 0.
            hub.pose(O,Q(Z,angle)@Q(X,-side*CAMBER if front else 0.))
            wheel.pose(O,Q(Y,path.roll(side,front))@Q(Z,pi if side>0 else 0.))
