from metal import *
from power import C,AXIS,CAM,Train
from roots import Blower
from hardware import Stock
from plumbing import Works
from motorcast import Case

class Eight:
    def __init__(self,rig):
        self.groups={}
        self.stock=Stock()
        self.train=Train(rig,self.groups)
        self.case=Case(rig,self.groups,self.stock)
        self.roots=Blower(rig,self.groups,self.stock)
        self.works=Works(rig,self.groups,self.stock)
    def set(self,theta):
        self.train.set(theta);self.roots.set(theta)
