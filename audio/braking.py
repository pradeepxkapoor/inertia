"""The Braking Distance • dry trackside perspective; sound stops with the car."""
from dub import Dub

def main():
    s=Dub(576,19617)
    s.air(0,24,-35,100,1000,drive=.57,rate=4,env=[(0,0),(6,4),(12,0),(19,-5),(24,-11)],send=-22)
    s.air(0,24,-42,1343,5981,drive=.72,rate=6,env=[(0,5),(9,0),(15,4),(19,-3),(24,-7)])
    # Close tyre shot. A click every time the track marking passes.
    s.clip('engine2',-.49,.98,10.95,-6,[(0,-.35),(2.98,.04),(4.83,-.1),(7.21,.44),(9,.66)],
           speed=[(0,.9),(4.66,1.06),(6.78,1.1),(7.74,1.07),(8.17,.64),(8.56,.14),(10.5,.12)],
           dur=10.6,env=[(0,4),(2.28,2),(2.58,1),(4.7,0),(5.93,1),(7,-2),(7.72,-4),(8.5,-6),(10.46,-19)],fi=.19,fo=1.25,send=-12)
    s.exhaust(.01,8.67,[(0,2790),(2.36,3970),(2.52,3620),(5.59,6080),(6.57,6720),(7.16,6600),(7.78,5430),(8.23,1950),(8.66,220)],-15.4,[(0,-.56),(2.5,-.18),(5,.08),(6.8,.29),(8,.68)],[(0,0),(2.33,-1),(2.5,-5),(2.72,1),(6,1.4),(7.38,-2),(7.62,-6),(8.56,-12)],rough=.016,send=-11)
    s.clip('rubber',-.3,.18,5.54,-14,.36,speed=.95,env=[(0,8),(2.58,7),(3.12,-1),(5,-2)],hi=6500,fo=.89)
    s.air(.0,8.34,-15,270,2897,[(0,.31),(2.41,.14),(6.8,-.08)],drive=.55,rate=71,fi=.12,fo=1.4,env=[(0,4),(2.4,3),(2.5,-3),(5,-3),(7,2)])
    for t in [.37,1.16,1.87,2.5,3.095,3.66,4.19,4.69,5.167]:
        s.air(t,.085,-14 if t<2.5 else -17,69,292,.12,fi=.004,fo=.08)
        s.air(t,.123,-23,980,5100,.36,drive=.76,rate=86,fi=.01,fo=.105)
    s.air(1.91,1.37,-14,40,417,[(0,.77),(.54,.38),(.71,-.42),(1.25,-.87)],fi=.48,fo=.8)
    # Latch and servo. The broad surface catches air behind the seats.
    s.clip('workshop',5.41,.66,1.58,-12,-.44,speed=.86,send=-13)
    s.clip('workshop',5.60,6.78,7.72,-10,-.28,speed=.74,hi=5500,send=-12)
    s.air(5.52,2.18,-11,93,483,-.19,fi=.64,fo=.44,drive=.41,rate=28)
    s.air(5.7,2.18,-16,1000,3490,-.09,fi=.97,fo=.87,drive=.4)
    s.clip('rubber',6.07,4.79,7.83,-10,.38,speed=[(0,1.36),(1.24,1.08),(1.91,.74),(2.54,.28),(3.96,.13)],dur=4.31,lo=220,hi=7900,fi=.36,fo=.95,send=-10)
    # Organise the transients, then leave a gap under suspended parts.
    s.clip('workshop',7.39,.085,.51,-8,-.26,speed=.66,send=-8)
    s.pin(7.79,-11,-.17,1.89,.58,1.1,send=-11)
    s.clip('workshop',7.91,9.78,10.75,-10,.4,speed=.53,send=-8)
    s.air(7.96,2.41,-7,34,117,.14,drive=.15,fi=.33,fo=1.95,send=-11)
    s.impacts(7.65,10.47,36,-18)
    s.clip('workshop',8.99,6.72,7.9,-10,[(0,-.17),(1.27,.54)],speed=.32,send=-7)
    s.clip('rubber',9.04,7.74,8.99,-14,.39,speed=.63,send=-8)
    # The canted straight eight fills the frame.
    s.clip('engine2',10.16,4.7,6.27,-18,.09,speed=.265,hi=1370,fi=.64,fo=1.46,send=-10)
    s.air(10.28,3.99,-16,111,1350,[(0,-.31),(1.5,.26),(3.9,.49)],rate=19,drive=.76,fi=.48,fo=1.2,send=-9)
    for k,t in enumerate((10.49,10.86,11.04,11.58,11.85,12.56,12.94,13.71)):
        pos=.62-k*.16
        s.pin(t,-14-k*.5,pos,3.99-k*.33,.69,.84,send=-8)
        s.pin(t+.04,-25,pos,.89+k*.06,.57,.61,send=-8)
        s.clip('workshop',t-.035,.12,.47,-11-k*.51,pos,speed=.5+k*.074,send=-8)
        s.air(t+.04,.19,-21,364,6456,pos,drive=.93,rate=86,fi=.018,fo=.154)
    s.air(13.42,2.74,-9,59,398,[(0,-.66),(.8,-.45),(1.5,.24),(2.26,.86)],drive=.24,fi=.72,fo=1.66,send=-9)
    s.clip('workshop',13.76,.03,.63,-7,-.08,speed=.24,send=-7)
    s.clip('rubber',14.15,7.74,8.98,-13,[(0,-.08),(2,.88)],speed=.35,send=-7)
    s.impacts(14.12,16.62,40,-21)
    s.air(14.23,4.2,-18,43,99,drive=.5,rate=11,fi=1.32,fo=2.51)
    s.clip('workshop',15.72,9.49,10.8,-15,.45,speed=.48,send=-8)
    s.air(16.16,3.09,-23,185,3300,[(0,-.55),(1,.15),(2,.84)],fi=.42,fo=2.34,drive=.63,rate=9)
    s.pin(17.48,-24,.57,2.3,.53,2.5,send=-8)
    s.pin(18.41,-22,.71,.95,.63,2.,send=-7)
    # The last part is a 71.4 mm bronze thrust washer. Align the first
    # audible edge of the recording to the actual frame of ground contact.
    rate=.921
    s.clip('coin',490/24-(.974-.896)/rate,.896,1.279,-13.3,-.19,
           speed=rate,lo=91,hi=15100,fi=.012,fo=.122,send=-10)
    for frame,g,pan,rate in [(498,-19,-.11,1.046),(503,-22,-.05,1.1),
                              (506,-26,.013,.961),(508,-31,.036,1.22)]:
        s.clip('coin',frame/24-(.974-.945)/rate,.945,1.114,g,pan,
               speed=rate,lo=261,hi=10450,fi=.008,fo=.087,send=-15)
        s.pin(frame/24+.004,g-3,pan,1.43,.43,.83,send=-9)
    # Roll on the edge, then follow the precession law in coda.py with
    # a pair of light ticks per turn. The last half-turn goes almost flat.
    s.clip('coin',506/24,1.198,3.82,-23,[(0,.016),(1.45,.12)],speed=1.55,fi=.11,fo=.25,send=-15)
    s.clip('coin',23.-(4.69-3.735)/1.259,3.735,4.89,-18,.107,speed=1.259,fi=.162,fo=.115,send=-12)
    for k in range(13):
        lo=0.;hi=1.
        for _ in range(22):
            u=(lo+hi)/2
            if .236*u+.42*u**2+2.114*u**3+3.907*u**5 < .19+.5*k:lo=u
            else:hi=u
        s.pin((512+40*u)/24,-32.+k*.47,.08+.056*(-1)**k,1.074+u*.415,.41,.46,send=-17)
    s.air(20.17,2.84,-32,256,2800,[(0,-.2),(2.2,.18)],drive=.85,rate=42,fi=.28,fo=.62)
    s.clip('workshop',551.66/24,.115,.48,-29,.08,speed=1.17,send=-13)
    s.finish('Braking',space=.77,lu=-16.5)
if __name__=='__main__':main()
