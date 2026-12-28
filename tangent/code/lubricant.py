"""A trace of the wet crank keeps moving along its local tangent."""
from metal import *
from motion import crank_angle
from power import AXIS
from finish import Finish

def bead(p):
    # A narrow tail breaks away from the larger drop. Local Z follows
    # the instantaneous direction of motion after detachment.
    prof=[(-2.47,.024),(-2.34,.093),(-1.95,.163),(-1.55,.254),(-1.1,.424),(-.88,.676),(-.54,.874),(-.22,.97),(.056,.998),(.34,.94),(.67,.747),(.887,.439),(.98,.216),(1.,.03)]
    p.lathe(O,Z,prof,'SAE',16,caps=True)
class Oil:
    def __init__(self,cradle):
        f=Finish('SAE',(.431,.124,.015),.082,.13)
        f.set('IOR',1.471).set('Transmission Weight',.42)
        f.set('Coat Weight',.96).set('Coat Roughness',.043)
        f.set('Coat Tint',(.991,.895,.691,1.))
        f.set('Emission Color',(.136,.042,.0038,1.)).set('Emission Strength',.29)
        rng=random.Random(196)
        self.beads=[]
        # One sparse strand breaks at a time on the near rim of a web.
        for bank,(i,side,born,a,r) in enumerate(((6,-1,271.,1.085,2.14),(3,1,279.,.93,2.86),(1,-1,299.,1.163,2.48))):
            pivot=AXIS[i]+X*side*20
            for j in range(7):
                start=born+j*1.76+rng.uniform(-.53,.51)
                angle0=a+.019*j+rng.uniform(-.071,.078)
                phase=angle0-crank_angle(start)
                h=crank_angle(start+.5)-crank_angle(start-.5)
                source=v3(side*(4.+rng.uniform(-1.67,1.04)),79.*cos(angle0),79.*sin(angle0))
                v=X*rng.uniform(-.557,.557)+X.cross(source)*h*rng.uniform(.876,1.03)
                if not self.beads:
                    p=Part('Oil • draw and pinch','Eight')
                    bead(p)
                    o=p.finish(O,cradle)
                    o.pivot=pivot
                else:o=self.beads[0][0].clone(pivot=pivot)
                size=r if not j else (1.41 if j==3 else rng.uniform(.44,1.06))
                self.beads.append((o,start,source,v,size,phase))
    def set(self,path):
        for o,t,c,v,r,phase in self.beads:
            age=path.f-t
            loft=0.05+.95*ease(age,-5.2,1.2)
            if age<0.:
                a=phase+path.angle
                pos=v3(c.x,79*cos(a),79*sin(a))
                direction=X.cross(pos).normalized()
                elongation=.4+1.32*ease(age,-5.2,0.)
            else:
                # Effective gravity in negative time, slight air resistance.
                age_eff=88.*(1-exp(-age/88.))
                pos=c+v*age_eff-Z*.009*age**2
                direction=(v*exp(-age/88.)-Z*.018*age).normalized()
                elongation=.57+1.15*exp(-age*.215)+.14*sin(age*1.32)*exp(-age*.153)
            size=r*loft*1.23
            o.obj.scale=(size,size,size*elongation)
            o.pose(pos,Z.rotation_difference(direction))
