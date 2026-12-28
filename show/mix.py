"""Six stereo mixes. All in points below are exact 24 fps frame numbers.
Read the original 48 kHz film mixes and the six original scores.
"""
import sys,math,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'audio'))
from dub import Dub,wav,db,SR,peak_db,gate,filt,np
F=1/24
dest=ROOT/'work'/'show'
scores={'confluence':'crosswind','launch':'inertia','blue':'azur','silver':'argent',
        'making-blue':'benchblue','making-silver':'benchsilver'}

def score(d,key,env):
    name=scores[key]
    song=wav(name)
    assert (len(song)==d.length or (key.startswith('making-') and len(song)==60*SR and d.length==84*SR)) and np.isfinite(song).all()
    # Keep the orchestral stereo image, including its own room tone.
    gain=np.interp(np.arange(len(song))/SR,*zip(*env))
    d.mix[:len(song)]+=song*db(gain[:,None])

def sync(d,film,at,first,stop,gain,fi=.075,fo=.13,lo=43,hi=17040):
    """Place a piece of the original mix sample-for-sample at the picture cut."""
    name='Braking' if film=='B' else 'Tangent'
    stock=wav(name)[first*2000:stop*2000]
    level=peak_db(stock)+gain+3.01
    d.place(stock,at/24,level,send=-32,fi=fi,fo=fo,lo=lo,hi=hi)

def pull(d,frame,level,sec=1.5,side=1):
    t=frame*F
    path=[(0,-.78*side),(.86*sec,.055*side),(1.45*sec,.67*side)]
    d.air(t-sec,1.45*sec,level,52,651,path,fi=.99*sec,fo=.458*sec,drive=.25,send=-12)
    d.air(t-.68*sec,1.04*sec,level-8,879,4496,path,fi=.67*sec,fo=.37*sec,drive=.46,send=-8)
    d.clip('workshop',t-sec*.71,6.802,7.503,level-5,-.1*side,speed=.98/sec,reverse=True,fi=.39*sec,fo=.067,send=-13,hi=4900)

def weight(d,frame,level,size=1.):
    # A short pitch decay and a longer reverberant low-frequency impact.
    t=np.arange(int(SR*1.6*size))/SR
    r=t/size
    th=2*np.pi*(49*r+.87*(1-np.exp(-64*r))+1.39*(1-np.exp(-19*r)))
    y=(np.sin(th)+.18*np.sin(th*2.03))*np.exp(-6*r)
    y+=.16*filt(d.rng.normal(size=len(t)),40,330)*np.exp(-10*r)
    d.place(y,frame*F,level,0,fi=.0017,fo=.28,send=-10)
    d.clip('workshop',frame*F-.035,.096,.63,level-4,-.04,speed=.35/size,lo=67,hi=2680,send=-8)
    d.air(frame*F-.025,1.35*size,level-3,45,202,.01,fi=.043,fo=1.27*size,send=-12)

def stamp(d,frame,level,side=1,long=False):
    # Three mechanical ratchet stops for the three slashes in the mark.
    t=frame*F
    for i,(offset,k,pan) in enumerate([(0,1.52,-.45),(.092,1.27,.02),(.177,1.8,.47)]):
        d.pin(t+offset,level-i*.7,pan*side,size=k,hard=.36,tail=1.3 if long else .5,send=-6 if long else -11)
        d.clip('workshop',t+offset-.014,.116,.394,level-2,pan*side,
               speed=(1.64 if not long else .68)/k,hi=5870,lo=77,fo=.092,send=-9)

def piston(d,start,dur,level,red,side,high=False):
    """Mix the even pulse of a straight eight with the induction recording."""
    t=start*F;k=dur*F
    rpm=5360 if red else 4140
    pan=[(0,-.37*side),(.77*k,.165*side),(k,.44*side)]
    level-=1.77
    d.exhaust(t,k,[(0,rpm*.653),(.47*k,rpm*.94),(.51*k,rpm*.729),(.95*k,rpm*1.119),(k,rpm*.976)],
              level-2.8,pan,[(0,-2.6),(.45*k,-1),(.51*k,-6.57),(.671*k,-2),(k,.72)],send=-14)
    d.air(t,k,level-4.93,64,681,pan,fi=.17,fo=.2,drive=.312,send=-18)
    src='engine2' if red else 'engine1'
    begin=(4.521 if high else 2.323) if red else (2.26 if high else 1.72)
    rate=(1.019 if red else 1.12)*(.979 if high else .86)
    d.clip(src,t,begin,10.79 if red else 8.72,level,pan,
           speed=[(0,rate*.83),(.84*k,rate*1.065),(k,rate*1.105)],dur=k,lo=72,
           hi=13788 if red else 9768,fi=.133,fo=.176,send=-13)
def release(d,f,level,side):
    pull(d,f,level-3,.76,-side)
    t=f*F
    d.clip('workshop',t-.021,.104,.721,level-.37,.26*side,speed=.774,send=-6)
    d.clip('workshop',t+.18,6.799,7.43,level-2,-.441*side,speed=.519,hi=3532,send=-7)
    d.pin(t+.083,level-2,.36*side,2.785,.53,2.74,send=-6)
    d.impacts(t+.065,t+1.392,22,level-4,side)
    d.air(t-.073,2.8,level-1,47,215,[(0,.54*side),(2.2,-.637*side)],fi=.105,fo=2.69,drive=.31,send=-8)
def close(d,frame,level,side):
    # The returning loose metal starts well before the body joins the mount.
    t=frame*F
    pull(d,frame,level-1.,.792,side)
    d.impacts(t-.715,t-.042,18,level-5,side)
    d.clip('workshop',t-.525,9.714,10.345,level-4,.11,speed=1.201,reverse=True,fi=.345,fo=.009,send=-8)
    d.clip('workshop',t-.023,.105,.683,level,.061,speed=1.273,send=-8)
    d.clip('workshop',t+.01,6.807,7.146,level-2.,-.094,speed=.682,send=-7)
    d.pin(t+.014,level-4,-.18*side,1.856,.347,1.73,send=-7)
    weight(d,frame,level+.7,.814)
def roads(d,at,red,trim=0.,closeup=False):
    """Two four-wheel passes, with local perspective through the engine."""
    t=at*F
    side=-1 if red else 1
    lead=24 if closeup else 0
    split=t-lead*F
    piston(d,at-2,113-lead,trim-11.92,red,side,True)
    if red:
        d.clip('sea',t,0,14,trim-12.35,[(0,.58),(8,-.217),(14,-.621)],speed=1.,fi=.137,fo=.39,hi=11894,send=-16)
        d.clip('spray',t,.951,4.699,trim-10.86,[(0,.03),(3.94,-.86)],speed=.836,fi=.182,fo=.41,send=-11)
        d.clip('rubber',split+3.01,6.22,7.76,trim-16.16,-.29,speed=.814,fi=.122,fo=.398,hi=4274,send=-8)
        d.clip('spray',split+3.75,4.06,5.7,trim-12.4,.36,speed=.457,fi=.44,fo=.68,send=-9)
        d.clip('sea',split+4.09,6.034,11.069,trim-15.,-.076,speed=.562,fi=1.352,fo=1.84,hi=900,send=-11)
        d.clip('spray',split+7.69,5.22,7.21,trim-18 if closeup else trim-20.6,.535,speed=.618,fi=.305,fo=.615,send=-6)
        d.clip('spray',t+11.456,3.284,6.707,trim-9.2,[(0,-.312),(2.32,.64)],speed=1.25,fi=.266,fo=.31,send=-9)
    else:
        d.clip('rubber',t+.149,1.36,6.165,trim-15,-.148,speed=1.063,fi=.279,fo=.737,hi=3889)
        d.clip('petals',t+.676,.0,3.276,trim-14.,[(0,.791),(2.831,-.621)],speed=1.06,send=-12)
        d.clip('rubber',split+3.385,6.44,7.784,trim-18.,.331,speed=.841,fi=.08,fo=.42,hi=5410,send=-9)
        d.clip('petals',split+5.62,3.588,5.54,trim-17,.38,speed=.68,fi=.274,fo=1.063,send=-9)
        edge=split+221*F
        d.clip('petals',edge-.32,7.108,9.625,trim-14.12,[(0,-.64),(2.076,.12)],speed=1.032,fo=.523,send=-10)
        d.pin(edge,trim-17.37,-.48,1.43,.452,1.67,send=-9)
        d.pin(split+232*F,trim-21.82,-.405,1.246,.327,1.74,send=-10)
        d.clip('petals',t+11.399,.143,2.81,trim-15.04,-.17,speed=1.258,fo=.393)
    release(d,at+111-lead,trim-11.9,side)
    d.air(split+4.317,6.99,trim-19.,62,987,[(0,-.641*side),(6.3,.427*side)],fi=.773,fo=1.866,drive=.72,send=-10)
    d.impacts(split+5.12,t+10.24,34,trim-18.1,-side)
    d.clip('coin',split+6.93,.922,1.389,trim-18.42,-.144*side,speed=.411,send=-5)
    d.clip('pass',split+6.,3.228,8.11,trim-17.3,-.385*side,speed=.883,fi=.96,fo=1.62,send=-12)
    if closeup:
        d.clip('workshop',split+7.73,9.413,10.667,trim-17.42,-.092,speed=.517,fi=.43,fo=.42,send=-7)
    close(d,at+281,trim-6.9,side)
    piston(d,at+279,59,trim-9.03,red,side,True)
def crossing():
    d=Dub(1440,817)
    score(d,'confluence',[(0,1),(4,1.4),(8,-.3),(11.8,-.33),(13.,2.71),(17.95,3.8),
                          (18.65,-.22),(22.5,1.1),(28,-1.21),(32,1.4),(34.27,1.75),(34.61,-.71),
                          (39,.3),(41,-1.),(46,-.35),(47.82,2.1),(50.32,1.5),(52.81,-1.54),(56.54,-2.),(59,.62)])
    # Between the wheels. The three upshifts alternate across the speakers.
    piston(d,-3,69,-10.76,False,1,True)
    piston(d,56,59,-10.49,True,-1,True)
    piston(d,106,79,-11.46,False,1)
    for k,s in ((60,-1),(108,1),(180,-1),(516,1),(564,-1)):
        pull(d,k,-15.7,.673,s)
        d.clip('workshop',k*F-.023,.101,.327,-20,.28*s,speed=.627,send=-14)
    roads(d,180,False)
    piston(d,510,59,-11.42,True,1,True)
    roads(d,564,True)
    # A half-roll out of the window puts the two motors on opposite sides.
    piston(d,896,94,-10.71,True,1)
    d.clip('pass',37.58,3.17,8.369,-12.2,[(0,-.92),(2.74,-.422),(4.2,.689)],speed=1.126,fi=.593,fo=1.16,send=-9)
    d.clip('engine1',39.846,2.734,6.652,-15.21,[(0,-.948),(2,-.539)],speed=1.287,fi=.893,fo=1.59,hi=3118,send=-9)
    release(d,970,-14.,-1)
    release(d,989,-12.,1)
    weight(d,988,-10.,1.62)
    d.impacts(41.38,46.98,77,-17.6,-1)
    d.clip('petals',42.171,6.923,9.985,-19.06,-.44,speed=.717,fi=.432,fo=.79,send=-8)
    d.clip('spray',43.35,4.96,7.264,-21.32,.583,speed=.74,fi=.7,fo=1.46,send=-7)
    d.air(40.481,6.924,-15.34,42,228,drive=.29,fi=1.92,fo=1.227,send=-9)
    # The music has one quiet struck string here. Let its decay stay naked.
    pull(d,1139,-19.3,.777)
    d.clip('coin',47.5-.068,.929,1.428,-16.674,.047,speed=.681,send=-5)
    d.pin(47.522,-22.,-.032,1.72,.36,2.91,send=-8)
    d.impacts(48.54,50.32,31,-22.22,-1)
    d.air(48.393,4.81,-16.18,44,781,drive=.58,fi=3.946,fo=.88,send=-12)
    pull(d,1275,-15.68,1.86,-1)
    close(d,1278,-6.34,1)
    d.clip('engine2',53.166,5.703,10.71,-9.14,[(0,.74),(.96,.14),(1.877,-.927)],speed=1.752,fi=.395,fo=.87,send=-10)
    piston(d,1283,78,-9.731,False,1,True)
    stamp(d,1357,-15.874,1,True)
    weight(d,1356,-9.48,1.386)
    d.clip('pass',56.17,6.285,9.476,-18.894,-.34,speed=.916,fi=.113,fo=2.15,send=-7)
    return d

def main_reel():
    d=Dub(1440,6208)
    score(d,'launch',[(0,2),(5,4),(7,3),(10,4),(16,2),(18,1),(19.85,-2),(27.3,-2),(29,0),
                      (33,3),(34.88,-1),(38,-2.3),(46,-1.8),(47.5,-1),(52.6,-1.9),(54,-3),(58,0)])
    # Lights over the black floor. One motor stirs on either side.
    d.air(0,7.5,-26,43,198,drive=.41,fi=.15,fo=.82,send=-11)
    stamp(d,24,-18)
    d.clip('engine1',1.15,.91,4.1,-19,-.56,speed=.74,fi=.83,fo=1.15,hi=637,send=-9)
    d.clip('engine2',2.3,1.69,5.5,-20,.53,speed=.85,fi=1.12,fo=1.55,hi=820,send=-10)
    pull(d,96,-20,1.2)
    d.pin(4.012,-22,-.7,2.93,.54,1.93,send=-8)
    d.clip('workshop',5.42,.035,.68,-20,.44,speed=.58,send=-9)
    pull(d,180,-11,1.45,-1)
    # Keep adjacent reversals crossfaded without moving their sync points.
    sync(d,'T',180,3,39,-6.7,.041,.42)
    sync(d,'B',205,3,44,-6.3,.39,.45)
    sync(d,'T',235,75,146,-9.1,.39,.48)
    sync(d,'B',295,59,129,-9.1,.42,.46)
    stamp(d,239,-13.8)
    stamp(d,299,-13.5,-1)
    sync(d,'T',355,152,192,-6.4,.39,.38)
    sync(d,'B',386,132,171,-6.7,.32,.36)
    sync(d,'T',416,183,206,-5.1,.28,.29)
    sync(d,'B',432,162,185,-6.5,.24,.33)
    sync(d,'T',446,194,228,-3.8,.37)
    pull(d,480,-12,.92)
    weight(d,480,-7.3,1.1)
    sync(d,'B',480,192,252,-1.5,.044)
    d.impacts(20,22.47,29,-17.4,1)
    # Alternate engine details on the accented brass.
    for at,who,start in [(540,'T',230),(570,'B',252),(600,'T',260),(630,'B',282),
                         (660,'T',290),(690,'B',312)]:
        sync(d,who,at,start,min(start+30,340),-1.,.032,.085)
    pull(d,660,-14,1.,-1)
    d.impacts(26.4,28.13,13,-15.6,-1)
    # In the quiet section, two very small movements are exposed.
    d.clip('workshop',28.55,6.8,7.82,-19,.26,speed=.37,fi=.18,lo=189,hi=4770,send=-5)
    d.air(29.19,5.63,-26,101,540,drive=.62,fi=.31,fo=.71,rate=6,send=-7)
    for k,t in enumerate([30.12,30.56,31.21,32.01]):
        d.pin(t,-17-k,-.55+k*.32,2.56+k*.23,.32,1.9,send=-7)
    d.clip('coin',32.58,.923,1.652,-16,.12,speed=.56,hi=5666,send=-5)
    pull(d,840,-8,1.83)
    weight(d,840,-6.7,.91)
    sync(d,'T',840,320,411,-2,.07,.28)
    sync(d,'B',931,340,430,-1,.09,.37)
    d.impacts(38.7,41.2,34,-17.)
    pull(d,1021,-10,.91,-1)
    d.clip('pass',42.0,3.63,8.03,-14,[(0,.7),(1.02,0),(2.3,-.68)],speed=1.58,fi=.32,fo=1.1)
    sync(d,'T',1057,471,531,-4.)
    d.air(44.2,3.55,-12,46,202,[(0,.45),(3.34,-.55)],drive=.43,fi=1.15,fo=.77)
    pull(d,1140,-9.5,1.4)
    weight(d,1140,-6.7,1.17)
    d.clip('coin',47.5-(.974-.916)/.61,.916,1.478,-11.,.09,speed=.61,send=-6)
    pull(d,1178,-10.8,1.31,-1)
    d.impacts(48.35,50.54,72,-15.4)
    d.clip('rubber',47.47,7.35,8.774,-16,[(0,-.8),(3.5,.82)],speed=.36,fi=.21,fo=1.53,send=-8)
    d.air(47.43,5.26,-11,45,130,drive=.23,fi=.66,fo=3.9)
    # The final four seconds of the silver film play in sync after the hit.
    sync(d,'B',1260,480,576,4.7,.034,.19,lo=77)
    stamp(d,1358,-17,1,True)
    weight(d,1356,-13,1.22)
    return d

def portrait(blue):
    d=Dub(960,3508 if blue else 3017)
    key='blue' if blue else 'silver'
    if blue:
        score(d,key,[(0,2),(4,2.5),(6,-1),(12,0),(18,-2),(20,3),(23,1),(24,0),(28,-1.1),(35.32,-2),(37,0)])
    else:
        score(d,key,[(0,1),(4,4),(5.35,1),(11,1),(16,-1.6),(20,2),(23.9,2),
                     (24,-2),(27.8,-3.3),(30,-3.1),(31.42,-4),(32.12,-9.2),(34,-6.),(36,0)])
    # Reflections move up the flank before the first start.
    pan=-1 if blue else 1
    d.air(.04,4.8,-24,185,1490,[(0,-.51*pan),(3.4,.55*pan)],fi=.79,fo=1.83,send=-9)
    d.clip('workshop',.52,6.72,7.61,-17,.28*pan,speed=.61,send=-6)
    d.clip('engine1' if blue else 'engine2',1.57,.93,5.9,-17,.17*pan,speed=.98,hi=647,fi=1.12,fo=1.3,send=-8)
    pull(d,72,-15,1.07,pan)
    weight(d,72,-11,.72)
    stamp(d,73,-16,pan,True)
    pull(d,120,-11.6,1.19,-pan)
    if blue:
        sync(d,'T',120,0,294,-5.617,.044,.21)
        stamp(d,192,-16,1)
        d.impacts(12.73,15.4,16,-18.2)
        d.pin(16.79,-17,.23,3.78,.46,1.84,send=-7)
        d.clip('workshop',17.164,9.71,10.64,-18,-.16,speed=.49,send=-6)
        sync(d,'T',414,263,311,-7.7,.35,.34,hi=2730)
        sync(d,'T',462,320,362,-1.87,.04,.51)
    else:
        sync(d,'B',120,0,304,-6.1,.036,.184)
        stamp(d,180,-15.7,-1)
        d.impacts(14.25,16.,21,-18.)
        d.clip('coin',17.396,.926,1.533,-16,.36,speed=.44,send=-7)
        d.pin(17.666,-18,-.26,3.5,.54,1.79,send=-5)
        d.clip('workshop',18.629,9.48,10.6,-13.2,.37,speed=.51,send=-5)
        sync(d,'B',473,365,397,-2.2,.03,.42)
    at=462 if blue else 473
    pull(d,at,-11.,.966,pan)
    weight(d,at,-8.29,1.12)
    d.impacts(20.,22.68,32,-17.2,-pan)
    d.clip('pass',20.9,4.2,9.3,-14,[(0,-.7),(1.8,.1),(3.2,.82)],speed=1.43,hi=1850,fi=.62,fo=1.81)
    d.air(20.6,3.53,-11,58,158,drive=.33,fi=1.34,fo=1.86)
    pull(d,576,-11.,1.15,pan)
    weight(d,576,-11.38,1.17)
    roads(d,576,not blue,-.319 if blue else .0,True)
    pull(d,720,-16.29,.88,1)
    d.pin(30.11,-18.1,-.348,2.445,.35,1.818,send=-10)
    pull(d,816,-17.,.77,-1)
    weight(d,912,-11.75,1.2)
    stamp(d,913,-14.3,pan,True)
    return d

def workshop(blue):
    d=Dub(2016,681 if blue else 690)
    key='making-blue' if blue else 'making-silver'
    if blue:
        score(d,key,[(0,3.3),(10,3),(12,1.7),(18,3),(23,3),(24,1.6),(28,3),
                     (37,3),(39,1.9),(45,1.4),(52,1),(54,2),(59,2)])
    else:
        score(d,key,[(0,1),(9,1),(10,-1.5),(16,1),(23,1),(28,1),(30,0),(33,1.3),
                     (37,1.1),(40,0),(45,-.5),(50,-1.),(51,-4),(54,-3.1),(55,1.)])
    # Close keyboard-sized relay sounds on the moving work print.
    ticks=[72,108,144,180,234,432,480,528,554,672,708,744,780,816,852,882] if blue else [
           75,105,135,165,190,215,384,432,480,520,560,600,660,792,828,864]
    stamp(d,4,-22)
    d.air(0,60,-44,125,1490,drive=.65,rate=3,fi=.12,fo=2.)
    for i,at in enumerate(ticks):
        side=.29*(-1)**i
        g=-21.4-1.47*(i%3) + (0 if blue else 1.)
        d.clip('workshop',at*F-.009,.122,.326,g,side,speed=[1.33,1.04,1.51,.81][i%4],lo=281,hi=6501,send=-16)
        d.pin(at*F+.019,g-5.,-side,1.16+(i%3)*.133,.47,.55,send=-14)
    for swipe in ([8,234,480,882] if blue else [9,432,660]):
        dur=1.79 if swipe<30 else .61
        d.air(swipe*F,dur,-24,324,3320,[(0,-.57),(dur,.57)],drive=.26,rate=47,fi=.38*dur,fo=.56*dur,send=-14)
    if blue:
        # 4 crank turns in six seconds, four cylinder events per turn.
        for i in range(16):
            t=12+i*.375
            q=.46*math.sin(i*math.pi*.5)
            d.pin(t,-21-(i%2)*3,q,1.71+(i%4)*.13,.31,.87,send=-15)
            d.clip('workshop',t-.024,.092,.37,-24-(i%2)*2,-q,
                   speed=.78-.029*(i%4),lo=65,hi=2850,send=-12)
            d.air(t+.05,.16,-28,310,3890,q,drive=.73,fi=.021,fo=.12,send=-14)
        d.clip('engine1',11.77,3.11,5.22,-21,.04,speed=.324,fi=.8,fo=1.3,hi=1560,send=-14)
        sync(d,'T',580,228,320,-11.8,.1,.46,hi=6000)
        sync(d,'T',912,72,228,-14.8,.46,.33)
        sync(d,'T',1068,320,468,-11.8,.12,.7)
        sync(d,'T',1216,468,576,-8.9,.22,.41)
    else:
        # Two pencils build the forms, then sheet metal and the rams take over.
        for at,length in [(255,37),(266,31),(300,38)]:
            t=length*F
            d.air(at*F,t,-22 if at<300 else -18,950 if at<300 else 212,
                  5890,[(0,.48),(t,-.6)],drive=.61,rate=31,fi=.16,fo=.18,send=-15)
        d.clip('workshop',12.39,6.718,7.72,-17,[(0,.21),(1.51,-.52)],speed=.6,send=-11)
        d.clip('workshop',14.22,.66,1.62,-16.8,-.07,speed=.65,send=-13)
        d.clip('workshop',14.35,6.8,7.82,-18.9,-.22,speed=.61,send=-9)
        d.pin(15.708,-24,.17,1.48,.62,1.24,send=-11)
        d.clip('rubber',15.94,.31,3.92,-23,.11,speed=.94,lo=245,hi=2300,fi=.27,fo=1.47)
        sync(d,'B',720,254,326,-7.,.08,.24)
        sync(d,'B',900,72,252,-13.9,.37,.21)
        sync(d,'B',1080,340,480,-7.7,.17,.37)
        sync(d,'B',1220,480,576,2.5,.05,.27)
    at=912 if blue else 900
    for i in range(4):
        sec=(156 if blue else 180)/5.15/24
        d.air(at*F+(i+.85)*sec,sec,-23.+i,267,2650,[(0,-.6),(sec,.6)],drive=.44,fi=.47*sec,fo=.51*sec)
    at=1068 if blue else 1080
    d.impacts(at*F+.45,at*F+2.68,30,-23.7,1 if blue else -1)
    pull(d,at+60,-17.,1.06)
    stamp(d,1325 if blue else 1317,-19.5,1,True)
    d.air(55.08,4.72,-30,82,549,drive=.42,fi=.29,fo=3.7)
    # Leave the original workbench. We hear the location in isolation as
    # the individual studies are introduced, then hear the finished chase.
    at=1324 if blue else 1316
    for j in range(1,7):
        k=round(at+(1608-at)*j/7)
        d.clip('workshop',k*F-.021,.103,.453,-19.1,.36*(-1)**j,speed=.849+.071*(j%3),hi=5508,send=-12)
    if blue:
        d.clip('petals',56.151,.42,9.89,-12.693,[(0,-.63),(3.02,.71),(8.1,-.41)],speed=.89,fi=1.64,fo=1.51,send=-13)
        d.clip('rubber',57.497,1.73,6.018,-17.2,.138,speed=.584,fi=1.,fo=1.75,send=-10)
    else:
        d.clip('sea',55.428,.116,12.622,-13.95,.06,speed=1.011,fi=1.34,fo=.83,send=-11)
        d.clip('spray',59.893,1.14,7.863,-11.7,.29,speed=1.039,fi=.68,fo=1.101,send=-11)
    d.air(57.04,10.51,-22.,54,539,drive=.54,fi=2.46,fo=1.81,send=-13)
    d.clip('engine1' if blue else 'engine2',58.164,1.407,7.916,-14.18,-.26,speed=.826,fi=1.65,fo=2.35,hi=1883,send=-9)
    pull(d,1608,-14.3,.981)
    weight(d,1608,-12.91,1.1)
    # The 120-frame match wipe starts at local frame 140, then the final
    # 76 frames of the same camera play to the cut. Reuse the exact sound.
    path=str(dest/'confluence')
    if not Path(path+'.wav').is_file():run('confluence')
    a=320 if blue else 704
    sample=wav(path)[a*2000:(a+196)*2000]
    d.place(sample,1608*F,peak_db(sample)+.41,0,fi=.53,fo=.305,send=-35)
    a=920 if blue else 1140
    sample=wav(path)[a*2000:(a+212)*2000]
    d.place(sample,1804*F,peak_db(sample)+.697,0,fi=.09 if blue else .009,fo=.601,send=-35)
    if not blue:weight(d,1804,-15.71,.928)
    stamp(d,1921,-18.7,-1 if blue else 1,True)
    pull(d,1998,-19.,1.146,-1)
    weight(d,1997,-13.35,.688)
    return d

def run(key):
    out=dest/key
    dest.mkdir(parents=True,exist_ok=True)
    if key=='confluence':d=crossing()
    elif key=='launch':d=main_reel()
    elif key.startswith('making-'):d=workshop(key.endswith('blue'))
    else:d=portrait(key=='blue')
    d.finish(str(out),space=.66 if key.startswith('making') else .94,
             lu=-16. if key.startswith('making') else -15.2)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('keys',nargs='*')
    for s in p.parse_args().keys or scores:
        if s not in scores:raise ValueError(s)
        run(s)
