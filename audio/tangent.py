"""Tangent • an accelerating pass, a close engine and an echo in the valley."""
from dub import Dub

def main():
    s=Dub(576,81722)
    # Gradually change scale from air above the track to the interior of the car.
    s.air(0,24,-30,72,524,drive=.68,rate=3,env=[(0,-6),(6,-5),(9,4),(13,0),(18,5),(23.8,-5)],send=-13)
    s.air(0,24,-33,913,5100,drive=.54,rate=4,env=[(0,0),(6,-2),(9,0),(13,-4),(19,5),(24,-2)])
    s.clip('pass',.03,.12,10.7,-21,[ (0,-.6),(3,-.4),(5,.5),(8,.85)],speed=1.12,lo=117,hi=4700,fi=.19,fo=.5)
    s.clip('engine1',-.08,.86,6.75,-7,[(0,.2),(2,.06),(3.3,-.35),(5.9,.19)],speed=[(0,.88),(2,.98),(2.7,.85),(3.15,.66),(5,.96),(6.6,.88),(7.25,.28)],dur=8.1,env=[(0,6),(1,7),(3.1,2),(4,2),(6,2),(7,-8)],send=-8)
    s.exhaust(-.12,7.6,[(0,1970),(1.9,3320),(2.8,4670),(3.05,3200),(5.4,4890),(6.52,5100),(7.02,2800),(7.5,310)],-12.5,[(0,.29),(3,.01),(4,-.1),(6,.04),(7,.44)],[(0,0),(1,-2),(2,0),(2.95,-4),(3.22,0),(6.44,-.8),(6.9,-3),(7.6,-16)],send=-8)
    s.clip('rubber',0,.66,5.79,-17,.25,speed=.83,env=[(0,7),(2.8,4),(3.3,-6),(5.5,1),(6.3,3)],hi=4800,fo=.39)
    s.clip('rubber',5.53,4.65,7.49,-15,.16,speed=[(0,1.07),(1,1.0),(1.47,.65),(2.3,.32),(3,.18)],dur=3.52,lo=250,hi=5900,fo=1.12,send=-8)
    s.air(2.31,1.21,-13,55,1300,[(0,-.8),(.74,.23),(1.21,.71)],fi=.65,fo=.5,send=-10)
    s.clip('workshop',2.79,.04,.61,-10,.16,speed=.72,send=-10)
    s.clip('workshop',2.86,6.77,7.54,-13,.02,speed=.88,send=-10)
    s.pin(3.05,-21,-.4,1.9,send=-8)
    # The lateral load arrives. Pull the sound out in time as the straps free.
    s.clip('pass',5.7,4.1,9.94,-16,.08,speed=.74,env=[(0,0),(1,2),(2,4),(5,-10),(7,-15)],fi=.31,fo=1.2,send=-6)
    s.clip('workshop',6.44,6.39,7.76,-8,-.35,speed=.55,send=-7)
    s.clip('workshop',7.53,9.58,10.94,-13,.2,speed=.46,send=-5)
    s.pin(7.3,-12,.12,1.4,.63,3.,send=-5)
    s.air(6.1,3.3,-8,32,99,[(0,.32),(2,-.3)],drive=.4,rate=7,fi=1.06,fo=1.62,send=-12)
    s.air(6.38,2.37,-18,1840,10034,.25,drive=.72,rate=75,fi=1.17,fo=1.1)
    s.impacts(7.01,9.78,33,-18,-1)
    # Time close enough to hear the cam followers. Bring the body back under them.
    s.clip('engine1',8.43,6.7,8.8,-19,-.13,speed=.335,fi=.73,fo=1.2,send=-5)
    s.clip('workshop',9.03,.06,.45,-8,.1,speed=.28,send=-7)
    s.clip('workshop',9.37,5.92,7.4,-13,-.15,speed=.38,lo=80,send=-8)
    for i,t in enumerate([9.58,9.87,10.22,10.63,11.1,11.64,12.29,13.01]):
        # The click of a mechanism precedes each heavier sound by milliseconds.
        pan=-.57+.16*i
        s.pin(t,-19+i*.48,pan,1.84+i*.24,.43,1.2,send=-9)
        s.clip('workshop',t+.01,.126,.49,-16.+i*.37,pan,speed=.93-i*.05,lo=68,hi=3200,send=-7)
        s.air(t,.32,-20,252,3700,pan,drive=.6,fi=.025,fo=.28)
    s.clip('engine1',11.57,3.91,5.57,-13,.05,speed=.36,fi=1.82,fo=1.76,reverse=True,hi=2600,send=-7)
    s.air(11.67,3.,-11,70,3400,-.09,fi=1.6,fo=1.1,send=-8)
    s.clip('workshop',12.65,6.73,8.08,-6,.16,speed=.27,send=-4)
    s.impacts(13.21,16.6,69,-14)
    s.air(13.15,3.9,-8,29,74,fi=.34,fo=3.38,drive=.18,send=-8)
    s.clip('rubber',13.41,7.65,8.94,-16,[(0,-.9),(1.45,.11),(3,.72)],speed=.31,send=-7)
    s.air(14.2,4.68,-17,250,1100,[(0,-.66),(1.88,-.24),(3.18,.47),(4.3,.9)],drive=.67,rate=5,fi=1.28,fo=1.65,send=-8)
    s.impacts(16.14,19.57,23,-20,-1)
    s.clip('workshop',16.58,9.7,10.75,-14,-.46,speed=.365,send=-6)
    s.clip('workshop',17.36,.62,1.79,-18,.45,speed=.57,send=-5)
    s.pin(18.75,-21,-.36,1.22,.74,2.2,send=-4)
    # The split becomes clear from a distance.
    # The engine and its echo drift left. Tyre noise and wind follow the car right.
    s.clip('pass',18.28,2.79,10.78,-14,[(0,.07),(1.7,.24),(3,.48),(6,.74)],speed=1.28,hi=2900,lo=70,fi=1.2,fo=1.17,send=-4)
    s.clip('engine1',17.75,3.31,9.69,-18,[(0,-.11),(2,-.42),(4,-.78)],speed=1.24,fi=1.47,fo=1.9,send=-4,hi=1970)
    s.air(18.39,4.73,-12,46,237,drive=.25,rate=2,fi=1.03,fo=3.44,send=-10)
    s.air(19.26,3.79,-22,860,6900,.58,drive=.64,rate=120,fi=.32,fo=2.8)
    s.clip('workshop',21.04,9.67,10.9,-19,-.64,speed=.66,send=-4)
    s.clip('rubber',19.2,4.1,7.31,-25,[(0,.18),(1.1,.36),(3.3,.71)],speed=.89,fi=.64,fo=1.17,lo=385,hi=4700,send=-7)
    s.finish('Tangent',space=1.29,lu=-16.5)
if __name__=='__main__':main()
