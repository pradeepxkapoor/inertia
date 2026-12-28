"""Capture every loose pin and fastener before the wind catches the assembly."""
from metal import *
from dataclasses import dataclass

@dataclass(slots=True)
class Fastener:
    part:Built
    axis:V
    rotation:Q
    size:float
    kind:str
    name:str
    id:int
class Stock:
    def __init__(self):
        self.models={}
        self.all=[]
        self.rng=random.Random(3592)
    def add(self,rig,c,n,r,k='bolt',mat='bright'):
        point=V(c); n=V(n).normalized()
        tag=(k,mat)
        if tag not in self.models:
            p=Part(k.capitalize()+' • '+mat,'Fasteners')
            R=6.
            if k in ('bolt','short','stud'):
                y={'short':2.15,'bolt':4.7,'stud':9.3}[k]
                p.bolt(O,Z,R,mat,'gun',R*y,thread=True)
                if k=='stud':p.cyl(-Z*25,Z,3.,43,'gun',12)
            elif k=='nut':
                p.nut(O,Z,R,mat)
                p.ring(Z*2.5,Z,3,.44,'gun',9,4)
            elif k=='washer':p.sleeve(O,Z,R,3.45,1.24,mat,14,.23)
            elif k=='tab':
                p.plate(O,X,Y,[(-13,-6),(12,-6),(13,0),(9,9),(-9,9),(-13,0)],2.1,mat,3)
                p.sleeve(O,Z,5.56,3.5,3,'gun',12)
            elif k=='spring':
                p.spring(-Z*16,Z*12,R,1.,5.5,mat,5,10)
            elif k=='ball':
                p.sphere(O,R,mat,10,6)
            elif k=='roller':p.cyl(O,Z,R,20,mat,11,.82)
            elif k=='ring':p.ring(O,Z,R,.68,mat,23,5)
            elif k=='lockwire':
                p.tube([(-1,-30,0),(0,-10,0),(-2,0,2),(-6,3,3),(-7,8,2),(-2,12,0),(3,11,0),(5,8,1),(0,0,2),(1,-8,2),(3,-27,1)],1,mat,5,2)
            elif k=='screw':p.screw(O,Z,R,mat);p.cyl(-Z*9,Z,R*.51,18,mat,9)
            elif k=='plug':
                p.bolt(O,Z,R,mat,'gun',12,thread=True)
                p.cyl(Z*7,Z,R*.57,9,'bronze',14,1)
            else:raise ValueError(k)
            part=p.finish(O,rig)
            part.pivot=point
            part.obj.location=(point-rig.pivot)*.001
            self.models[tag]=part
        else:part=self.models[tag].clone(pivot=point,rig=rig)
        a=Z.rotation_difference(n)@Q(Z,self.rng.uniform(-pi,pi))
        part.obj.rotation_quaternion=a
        part.obj.scale=(r/6.,)*3
        self.all.append(Fastener(part,n,a,r,k,rig.obj.name,len(self.all)))
        return part
    def stud(self,rig,c,n,r=7,mat='bright',bolt='bolt'):
        c=V(c);n=V(n).normalized()
        self.add(rig,c,n,r*1.28,'washer','bronze')
        self.add(rig,c+n*r*.15,n,r,bolt,mat)
