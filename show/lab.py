"""Two workshop films. Every saved plate is an actual build.
Paths are measured from the same 3D scene used for the original photography.
"""
from marque import *
import json

BTS={'making-blue':T,'making-silver':B}
units={T:'bloom',B:'tide'}
# The first 55 s deal with the coachwork and the original controlled study.
# The last 29 s move outside the studio, from the first field tests to
# the moving two-camera setup in the pass.
nextroll={
 T:(1324,1608,'FLOWER ROAD','Two paths through one corner',[
    (101,'Laying out the fork'),
    (102,'Clearing the engine mounts'),
    (103,'Bending the stems in the slipstream'),
    (104,'Separating the screen from the grille'),
    (105,'Folding the road over the flowers'),
    (106,'Letting the engine follow the curve'),
    (107,'Catching a poppy on the thermometer')]),
 B:(1316,1608,'HIGH WATER','The Mercedes on the tide',[
    (101,'Setting the countersteer on still water'),
    (102,'The wing still hides the engine'),
    (103,'Rolling the painted side towards the light'),
    (104,'The first drops are too large'),
    (105,'A heavy sheet of water at the tyre'),
    (106,'A finer wake on the rear wheel'),
    (107,'Breaking the wave into foam and spray')])}
# Source plate, subject and selected build notes for the working contact strip.
# The numbers are the indexes in each unit's original take sheet.
studies={
 T:[
   (72,180,'COACHWORK','Fitting the body and running gear',
       [(2,'Riveted shell'),(3,'Seat, screen and grille'),(5,'Front axle and steering link')]),
   (180,288,'SURFACE STUDY','The marks of a running engine',
       [(7,'Machined aluminium'),(9,'Ring deposits and oil streaks')]),
   (432,528,'BONNET TRAVEL','Opening a path for the lens',
       [(11,'The panel crowds the ignition leads'),(15,'A higher lift clears the cylinder head')]),
   (528,580,'LINE OF SIGHT','From inside the car',
       [(12,'The first pass'),(16,'The revised pass')]),
   (672,852,'CAMERA AND TERRAIN','Five versions of frame 468',
       [(14,'First framing'),(17,'A wider view'),(18,'A gravel shoulder'),(19,'Tyre marks and oil'),(21,'Loose stones and grass')]),
   (852,912,'THE VALLEY','Shaping the drop',
       [(23,'First ledge'),(24,'Broken rock and softer shadows')])
 ],
 B:[
   (75,165,'RUNNING GEAR','Building from the brake drums out',
       [(11,'Inboard drums'),(13,'Tubular frame'),(16,'Radiator and lines')]),
   (165,240,'RELEASE TEST','Separating the same assembly',
       [(12,'Brake shoes'),(14,'Rails and braces'),(17,'Plumbing in flight')]),
   (384,480,'SHUTTER TEST','Keeping 72 spokes in view',
       [(21,'Long exposure'),(23,'Shorter exposure')]),
   (480,600,'PISTON NO. 3','Finding a path through the frame',
       [(20,'Behind the panel'),(22,'A rail still crosses the crown'),(24,'The rail moves clear')]),
   (600,720,'CLEARANCE','Moving a pin by 23 mm',
       [(26,'The pin crosses the piston skirt'),(27,'The gap opens')]),
   (792,900,'SILHOUETTE','Three versions of frame 415',
       [(15,'First chassis pass'),(18,'Panel positions'),(19,'Clips and washers')])
 ]}

def ids(film):
    return sorted({k for a,b,title,action,roll in studies[film] for k,_ in roll})

@lru_cache(maxsize=2)
def motion(film):
    file=ROOT/'work'/film/'paths.npz'
    with np.load(file) as x:return dict(x.items())

def project(d,f,xyz):
    pts=xyz@d['matrix'][f,:,:3].T+d['matrix'][f,:,3]
    return ((pts[...,:2]/np.maximum(.001,pts[...,3:]))*(960.,-405.))+(960,405)

def dot(a,p,color,r=6):
    cv.circle(a,tuple(map(round,p)),r,color,-1,cv.LINE_AA)

def poly(a,points,col,width=2,closed=False):
    cv.polylines(a,[np.rint(points*16).astype(np.int32)],closed,col,width,cv.LINE_AA,4)

def caption(img,text,x,y,h=36,col=IVORY,align='left',op=1):
    return typein(img,text,x,y,h,col,560,99,-.5,align=align,opacity=op)

def sheet_header(page,film,chapter,number=0,dark=False):
    c,red=(IVORY,COL[film]) if dark else (INK,((151,76,21) if film==T else (32,46,188)))
    bars(page,86,58,27,red)
    label(page,NAMES[film],158,62,19,c,spacing=4.8)
    label(page,chapter,W-86,62,19,c,'right',spacing=4.8)
    return c,red

def marker(page,x,y,length=22,col=INK):
    line(page,(x-length,y),(x+length,y),col)
    line(page,(x,y-length),(x,y+length),col)

def frame_corners(page,x,y,w,h,col):
    for a,b in [(x,y),(x+w,y),(x,y+h),(x+w,y+h)]:
        sx=(1 if a==x else -1);sy=(1 if b==y else -1)
        line(page,(a-10*sx,b),(a-32*sx,b),col,2)
        line(page,(a,b-10*sy),(a,b-32*sy),col,2)

def lineart(layers,reverse=False):
    code,clay,edges,coverage=layers
    # Surface tone is much lighter than the contour in either treatment.
    channel=cv.addWeighted(clay,.27,edges,.99,0)
    return tint(channel,(15,14,13),(233,236,237)) if reverse else tint(channel,PAPER,(18,18,19))

def plaster(layers):
    code,value,edge,mask=layers
    z=cv.addWeighted(value,1.06,edge,-.083,0.)
    clay=tint(z,(12,10,8),(237,244,250))
    return cv.add(clay,tint(255-mask,(0,0,0),(16,14,13)))

def colors(layers,film):
    code,light,edge,mask=layers
    colors=[(18,17,16),COL[film],(185,194,205),(79,177,238),(157,127,114),(107,201,238)]
    lut=np.array([np.array(colors[0 if i==0 else 1+min(4,(i-1)//48)])*
               (.86+.14*math.cos(i*345.34)) for i in range(256)],'uint8').reshape((256,1,3))
    result=cv.LUT(cv.cvtColor(code,cv.COLOR_GRAY2BGR),lut)
    return cv.addWeighted(result,.78,plaster(layers),.24,0)

def open_titles(P,film,n):
    f=(320 if film==T else 340)+n
    b=film==B
    main=P.picture(film,f)
    edge=lineart(P.layers(film,f),True)
    s=ease((n-9)/43.)
    page=screen(sweep(edge,main,s,-.29,12,guide=COL[film]),INK)
    # Top and tail of the aperture are always kept clear of the image.
    q=smooth((n-4)/13)
    m=lettering(NAMES[film],68 if b else 76,849,78 if b else 115,-1.5,.147,
               1108 if b else 663)
    optical_title(page,m,85+m.shape[1]*.5,33 if b else 29,q)
    bars(page,1784,51,31,COL[film])
    label(page,'VFX BREAKDOWN',86,995,28,IVORY,opacity=smooth((n-7)/9.),spacing=6.)
    label(page,CARS[film],1834,1000,22,COL[film],'right',smooth((n-11)/8),4.6)
    return cv.convertScaleAbs(page,alpha=smooth((n+1)/8))

@lru_cache(maxsize=8)
def archive(P,film,k):
    if k>=101:
        unit=ROOT/film/units[film]
        text=(unit/'plates.md').read_text(encoding='utf8')
        plates=re.findall(r'\]\(([^()]+\.png)\)',text)
        assert len(plates)==7,plates
        return read(unit/plates[k-101])
    return P.take(film,k)

def filmstrip(P,film,f,spec):
    start,stop,tag,title,roll=spec
    w,h=1552,655
    x=(W-w)//2;y=190
    page=base(False).copy()
    c,hot=sheet_header(page,film,tag)
    n=f-start;duration=stop-start
    rate=duration/len(roll)
    j=min(len(roll)-1,int(n/rate))
    offset=n-j*rate
    u=n/(duration-1)
    key,note=roll[j]
    # A very small continuous track keeps the compared images registered.
    factor=1.-.038*ease(u)
    px=.5;py=.5
    if film==B and start==600:
        factor=1.-.33*ease(n/41)
        px=.50-.012*ease(n/41)
        py=.5+.102*ease(n/41)
    def plate(k):
        return crop(archive(P,film,k),px,py,factor,w,h)
    still=plate(key)
    if start in (180,432,852,384,600) and j>0:
        if offset<14:
            still=sweep(plate(roll[j-1][0]),still,ease(offset/14),0,3,hot)
    # The space between the reels lets the old and new states remain visible.
    for direction in (-1,1):
        other=(j+direction)%len(roll)
        q=archive(P,film,roll[other][0])
        around=veil(fit(q,w,h),INK,.52)
        put(page,around,x+direction*(w+48),y)
    put(page,still,x,y)
    frame_corners(page,x,y,w,h,c)
    # In the pin close-up both tests share an identical camera, including
    # this small additional crop. Place a drafting circle on the actual pin.
    if film==B and start==600:
        z=ease((n-19)/14)*ease((duration-1-n)/9)
        ix=x+w*(.5+(.437-px)/factor)
        iy=y+h*(.5+(.679-py+.131*ease((offset-3)/8)*j)/factor)
        r=round(55/factor)
        if z>.001:
            copy=page.copy()
            cv.ellipse(copy,(round(ix),round(iy)),(r,r),-90,0,round(360*z),(31,39,43),6,cv.LINE_AA)
            cv.ellipse(copy,(round(ix),round(iy)),(r,r),-90,0,round(360*z),(128,181,255),3,cv.LINE_AA)
            page=mix(page,copy,z)
    line(page,(86,125),(1834,125),c,1)
    typein(page,title,86,901,55,c,724,100,-1.45)
    caption(page,note,89,991,30,c)
    total=len(roll)
    label(page,'%02d   /   %02d'%(j+1,total),1834,943,24,hot,'right',spacing=2.9)
    for i in range(total):
        xx=1834-(total-i)*63
        line(page,(xx,1009),(xx+50,1009),hot if j==i else (148,157,161),6 if j==i else 2)
    return page

@lru_cache(maxsize=1)
def bearing_stats():
    return json.loads((HERE/'plates/braking/bearing.json').read_text(encoding='utf8'))

def axle(P,n):
    """Two passes of the same front wheel, registered to the bearing.
    The graphs show horizontal axle error at the opening of each exposure.
    """
    readings=bearing_stats()
    frame=readings['frames'][n%48]
    x,y=readings['centre'][n%48]
    page=base(False).copy()
    c,hot=sheet_header(page,B,'AXLE TEST')
    line(page,(86,125),(1834,125),c)
    if n<48:
        if 'bearing' not in P.caps:
            path=HERE/'plates/braking/bearing.mp4'
            P.caps['bearing']=cv.VideoCapture(str(path))
            assert round(P.caps['bearing'].get(cv.CAP_PROP_FRAME_COUNT))==48
            P.cursors['bearing']=0
        cap=P.caps['bearing']
        if P.cursors['bearing']!=n:cap.set(cv.CAP_PROP_POS_FRAMES,n)
        ok,old=cap.read()
        assert ok
        P.cursors['bearing']=n+1
        new=P.picture(B,frame,2560)
        for j,pic in enumerate([old,new]):
            dx=86+j*895
            # Use identical framing for both photographs. The cross stays on
            # the designed axle, independent of travel in the rendered rim.
            w,h=853,608
            sample=crop(pic,x/2560.,y/1080.,.314,w,h)
            put(page,sample,dx,193)
            centre=(dx+w//2,193+h//2)
            for size,col in [(5,INK),(2,IVORY)]:
                for i in (0,1):
                    for s in (-1,1):
                        d=np.eye(2,dtype=int)[i]*s
                        line(page,centre+d*36,centre+d*64,col,size)
            dot(page,np.array(centre),IVORY,5)
            label(page,['FIRST PASS','AXLE PIVOT'][j],dx,148,18,c,spacing=3.7)
            label(page,'F  %03d'%frame,dx+w,148,18,hot,'right',spacing=2.8)
            line(page,(dx,864),(dx+w,864),(155,163,171))
            points=[(dx+i*(w-1)/47,864-3.05*v) for i,v in enumerate(readings['open_px'][j])]
            poly(page,np.array(points),(149,154,161),2)
            if n>0:poly(page,np.array(points[:n+1]),hot,3)
            dot(page,np.array(points[n]),hot,6)
        typein(page,'Holding the centre of the wheel',86,948,49,c,724,100,-1.25)
        label(page,'LATERAL DRIFT',1834,964,18,hot,'right',spacing=3.7)
    else:
        pic=P.picture(B,frame,2560)
        w,h=1552,655
        xoff=(W-w)//2
        put(page,fit(pic,w,h),xoff,190)
        frame_corners(page,xoff,190,w,h,c)
        marker(page,xoff+w*x/2560,190+h*y/1080,18,IVORY)
        typein(page,'One axis for the rim and tyre',86,901,55,c,724,100,-1.45)
        caption(page,'The hub stays centred through the entire exposure',89,991,30,c)
        label(page,'F  %03d'%frame,1834,943,24,hot,'right',spacing=2.9)
        line(page,(1602,1009),(1834,1009),(148,157,161),2)
        line(page,(1602,1009),(1602+232*(n-48)/47.,1009),hot,5)
    return page

def bench(P,film,n):
    out=P.bench(film,n).copy()
    # A broad graduated flag keeps the notation legible on the lens move.
    q=np.clip((np.arange(H,dtype='f')-748.)/284.,0.,1.)
    out[748:]=cv.multiply(out[748:],np.tile((1.-q[748:]**.96*.92)[:,None,None],(1,W,3)),dtype=cv.CV_8U)
    left=96;accent=COL[film]
    if film==T:
        label(out,'STRAIGHT EIGHT',left,921,20,accent,spacing=5)
        caption(out,'One turn of the cam for every two of the crank',left,968,38)
        for cx,k in [(1618,1),(1776,.5)]:
            cy=943
            cv.circle(out,(cx,cy),37,IVORY,1,cv.LINE_AA)
            angle=(.17+n/36.)*math.tau*k-math.pi/2
            tip=np.array([cx+37*math.cos(angle),cy+37*math.sin(angle)])
            line(out,(cx,cy),tip,accent,3)
            dot(out,tip,accent,6)
            label(out,'CRANK' if k==1 else 'CAM',cx,1000,16,IVORY,'center')
    else:
        start=n<92
        label(out,'BODY SECTIONS' if start else 'AIR BRAKE',left,921,21,(117,139,255),spacing=5)
        caption(out,'25 cross sections define the body' if start else 'Twin hydraulic rams lift the blade',left,968,38)
        if not start:
            # The actuator eases 1.42 degrees past the 76 degree stop.
            deg=76*smooth((n-103)/33)+1.42*smooth((n-124)/12)*(1.-smooth((n-136)/7))
            cx,cy=1778,1004
            cv.ellipse(out,(cx,cy),(92,92),0,180,256,IVORY,1,cv.LINE_AA)
            line(out,(cx-100,cy),(cx,cy),IVORY)
            q=math.radians(deg)
            line(out,(cx,cy),(cx-95*math.cos(q),cy-95*math.sin(q)),(94,107,255),4)
            dot(out,(cx,cy),IVORY)
            typein(out,f'{deg:.0f}°',1638,952,46,IVORY,720,align='right')
    return out

def cross_section(P,film,at,length,first):
    n=at
    frame=first+n
    x=P.transmission(film,frame)
    s=P.picture(film,frame)
    t=smooth((n-length*.17)/(length*.6))
    pic=sweep(x,s,t,-.26,8,COL[film])
    page=screen(pic,INK)
    sheet_header(page,film,'X-RAY TO FINAL',dark=True)
    caption(page,'Eight pistons on a common crank' if film==T else 'The pin leaves piston No. 3',86,990,39)
    label(page,'FRAME   %03d'%frame,1834,1004,20,IVORY,'right',spacing=3.)
    return page

def passes(P,film,n,length):
    f=72+n
    layers=P.layers(film,f)
    # Four treatments in a common animated gate, all registered in camera.
    a=n/length
    stages=[('CONTOURS',lambda:lineart(layers)),('CLAY',lambda:plaster(layers)),
            ('PART MASKS',lambda:colors(layers,film)),('LIGHTING',lambda:P.picture(film,f,grade_it=False)),
            ('FINAL COLOUR',lambda:P.picture(film,f))]
    pos=a*5.15-.85
    i=max(0,min(4,int(math.ceil(pos))))
    t=smooth(pos-i+1.)
    if i>0 and t<1.:
        img=sweep(stages[i-1][1](),stages[i][1](),t,-.14,5,COL[film])
    else:img=stages[i][1]()
    page=screen(img,INK)
    sheet_header(page,film,'RENDER PASSES',dark=True)
    active=i-1 if i>0 and t<.45 else i
    for j,(xx,(text,_)) in enumerate(zip((86,483,749,1140,1470),stages)):
        accent=COL[film] if film==T else (94,107,255)
        c=accent if j==active else IVORY
        label(page,text,xx,996,22,c,spacing=3.8)
        if j==active:line(page,(xx,1041),(xx+46,1041),c,3)
    return page

def lightpaths(P,film,n,length):
    # Project old part positions into the current camera. A single physical
    # history is allowed to read even as the lens moves laterally.
    f=(320 if film==T else 340)+n
    reveal=smooth((n-39)/43.)
    if reveal<1.:
        data=motion(film)
        layers=P.layers(film,f)
        top=plaster(layers)
        mid=lineart(layers,True)
        old=cv.addWeighted(top,.5,mid,.67,0.)
        k=min(1.,n/56.)
        start=166 if film==T else 174
        end=round(start+(f-start)*smooth(k))
        begin=round(start+(end-start)*smooth((n-33)/46))
        travel=data['pos'][begin:end+1]
        units=data['units']
        inkplate=np.zeros_like(old)
        # Only rigid groups with a measurable trajectory enter the drawing.
        # Draw the upper half first for the warm edge where paths cross.
        positions=project(data,f,travel)
        delta=np.linalg.norm(positions[-1]-positions[0],axis=1)
        for idx in range(len(units)):
            if delta[idx]<26:continue
            name=units[idx]
            fast=name=='Fasteners' or name.startswith('08 ')
            if fast and idx%3!=0:continue
            if not fast and idx%3==2:continue
            co=(240,200,128) if film==T else (80,111,253)
            if fast:co=(93,185,240)
            power=name in ('Eight','Motor','Roots','Valves') or name.startswith('06 ')
            if not(power or fast or name in ('Bonnet','Services') or name.startswith(('01 ','07 ','09 '))):continue
            p=positions[:,idx]
            if not np.all(np.isfinite(p)) or np.max(np.abs(p))>40000:continue
            if n>2:
                poly(inkplate,p,tuple(int(v*.49) for v in co),1)
                dot(inkplate,p[-1],co,2 if fast else 3)
        bloom=cv.GaussianBlur(fit(inkplate,960,405),(0,0),3.5)
        glow=cv.addWeighted(inkplate,.98,fit(bloom),.55,0.)
        old=cv.addWeighted(old,.97,glow,.84,0)
    if reveal>0.:final=P.picture(film,f)
    if reveal==1.:return screen(final)
    page=screen(old if reveal==0. else sweep(old,final,reveal,-.23,8),INK)
    sheet_header(page,film,'MOTION PATHS',dark=True)
    caption(page,'Tracing the release in three dimensions',86,990,39)
    label(page,'FRAME   %03d'%f,1834,1004,20,IVORY,'right')
    if n>50:
        a=smooth((n-50)/26)
        for y in (0,Y+A):page[y:y+Y]=cv.convertScaleAbs(page[y:y+Y],alpha=1-a)
    return page

def tyre_marks(P,n):
    f=468+n
    data=motion(T)
    photo=P.picture(T,f)
    d=data['station'][f]
    pause=smooth(n/13)*smooth((95-n)/15)
    lines=photo.copy()
    for idx,(path,col) in enumerate(zip(data['curves'],(COLD,COLD,(99,178,250)))):
        pos=data['distance']
        begin=max(-2.8,d-11.6) if idx<2 else .855
        cutoff=(d-begin)*smooth(n/46.)+begin
        points=project(data,f,path[(pos>=begin)&(pos<=cutoff)])
        if len(points)<2:continue
        poly(lines,points,(19,18,15),6)
        poly(lines,points,col,2)
        dot(lines,points[-1],col,6)
    page=screen(mix(photo,lines,pause*.9),INK)
    sheet_header(page,T,'THE TURN',dark=True)
    for x,color,desc in [(86,COLD,'The tyres follow the bend'),(1042,(99,178,250),'The oil runs straight')]:
        line(page,(x,1012),(x+53,1012),color,4)
        dot(page,(x+53,1012),color)
        caption(page,desc,x+81,990,38)
    return cv.convertScaleAbs(page,alpha=smooth((108-n)/10))

HITS=(490,498,503,506,508)
def washer(P,n):
    f=480+n
    photo=P.picture(B,f)
    page=screen(photo,INK)
    sheet_header(page,B,'LAST CONTACT',dark=True)
    # The baseline and tops of all four rebounds use the actual animation
    # clock, with the vertical axis magnified to resolve the final bounce.
    hot=(93,153,251)
    caption(page,'Five contacts before the wobble',86,987,38)
    left=912;right=1827
    tx=lambda k:left+(right-left)*((k-480)/32)
    def bounce(t):
        if t<490:return 73*((490.-t)/10)**.75
        for a,b,h in zip(HITS,HITS[1:],(.0275,.0097,.00247,.00076)):
            if a<=t<=b:
                r=(t-a)/(b-a)
                return 56*4*r*(1.-r)*math.sqrt(h/.0275)
        return 0.
    now=min(f,512)
    q=np.linspace(480,512,385)
    pos=np.array([(tx(s),1030-bounce(s)) for s in q])
    poly(page,pos,(82,85,90),2)
    poly(page,pos[q<=now],hot,3)
    for i,k in enumerate(HITS):
        dot(page,(tx(k),1030),hot if k<=f else IVORY,6)
    if f<513:dot(page,(tx(now),1030-bounce(now)),WHITE,7)
    return cv.convertScaleAbs(page,alpha=smooth((96-n)/10))

def outdoor(P,film,n):
    unit=units[film]
    blue=film==T
    final=P.coast(unit,140+n)
    wipe=ease((n-19)/93.)
    if n<112:
        raw=P.chalk(film,n)
        view=sweep(raw,final,wipe,-.18,9.,guide=COL[film])
    else:view=final
    if n>=120:return screen(view)
    # The dark matte rolls off the last eight frames to clear the snap.
    page=screen(view,INK)
    c,hot=sheet_header(page,film,'MOTION STUDY' if blue else 'WATER STUDY',dark=True)
    label(page,'POWERTRAIN' if blue else 'WAKE',85,997,24,hot,spacing=4.5)
    caption(page,'A second path for the straight eight' if blue else 'A trail from each tyre',459,986,36)
    label(page,'FINAL LIGHT',1835,997,23,c,'right',opacity=smooth((n-32)/21.),spacing=4.5)
    if n>104:page=mix(page,screen(view),ease((n-104)/15.))
    return page

@lru_cache(maxsize=1)
def lens_data():
    return {int(k):p for k,p in json.loads((HERE/'plates/camera.json').read_text()).items()}

def lens_demo(P,film,n):
    blue=film==T
    first=920 if blue else 1140
    f=first+n
    photo=P.coast('crossing',f)
    page=screen(photo,INK)
    c,hot=sheet_header(page,film,'THE CROSSING',dark=True)
    pos=lens_data()
    roll,d,mm,ap=pos[f]
    # The strip below the photograph uses the .blend's evaluated camera.
    # The focus ruler has logarithmic spacing over a 160-fold variation.
    caption(page,'Camera roll' if blue else 'Focus distance',85,986,35,c)
    r='%.1f°'%abs(roll) if blue else ('%.0f mm'%(d*1000) if d<.98 else '%.2f m'%d)
    typein(page,r,620,983,42,hot,760,96,-1.4,align='right')
    def param(v):
        return clamp((180.-abs(v[0]))/180.) if blue else clamp(math.log(max(.071,v[1])/.071)/math.log(17./.071))
    left,right=695,1496
    u=left+(right-left)*param(pos[f])
    basey=1012
    line(page,(left,basey),(right,basey),(83,85,86),2)
    line(page,(left,basey),(u,basey),hot,3)
    for k in range(61):
        x=round(left+(right-left)*k/60)
        size=12 if k%10==0 else 6 if k%5==0 else 2
        line(page,(x,basey-size),(x,basey+size),hot if x<=u else (124,123,126))
    dot(page,(u,basey),hot,9)
    dot(page,(u,basey),c,4)
    label(page,'%.1f mm     f/%.1f'%(mm,ap),1835,1000,22,c,'right',spacing=2.3)
    return page

def closing(P,film,n,length):
    b=film==B
    # Stay with the Bugatti as the lens settles. In the second film,
    # switch to the opposite camera at precisely the same shutter time.
    f=(1256 if b else 1036)+n
    page=screen(P.coast('return' if b else 'crossing',f),INK)
    bars(page,86,52,29,COL[film])
    label(page,'INERTIA',158,55,23,IVORY,spacing=6.)
    label(page,'VFX BREAKDOWN',1834,61,18,IVORY,'right',spacing=5.8)
    m=lettering(NAMES[film],60 if b else 73,860,77 if b else 108,-1.8,.159,1034 if b else 635)
    optical_title(page,m,86+m.shape[1]*.5,982 if b else 975,smooth(n/15))
    label(page,CARS[film],1834,1002,21,COL[film],'right',smooth((n-5)/14),4.)
    return cv.convertScaleAbs(page,alpha=smooth((length-1-n)/15))

def show(P,name,f):
    film=BTS[name]
    if f<studies[film][0][0]:return open_titles(P,film,f)
    if 1920<=f<2016:return closing(P,film,f-1920,96)
    if 1804<=f<1920:return lens_demo(P,film,f-1804)
    if 1608<=f<1804:return outdoor(P,film,f-1608)
    if nextroll[film][0]<=f<1608:return filmstrip(P,film,f,nextroll[film])
    if film==B and 384<=f<480:return axle(P,f-384)
    for s in studies[film]:
        if s[0]<=f<s[1]:return filmstrip(P,film,f,s)
    if film==T:
        if 288<=f<432:return bench(P,film,f-288)
        if 580<=f<672:return cross_section(P,film,f-580,92,228)
        if 912<=f<1068:return passes(P,film,f-912,156)
        if 1068<=f<1216:return lightpaths(P,film,f-1068,148)
        if 1216<=f<1324:return tyre_marks(P,f-1216)
    else:
        if 240<=f<384:return bench(P,film,f-240)
        if 720<=f<792:return cross_section(P,film,f-720,72,254)
        if 900<=f<1080:return passes(P,film,f-900,180)
        if 1080<=f<1220:return lightpaths(P,film,f-1080,140)
        if 1220<=f<1316:return washer(P,f-1220)
    raise ValueError((name,f))
