"""Six rail moves. The final rise shows the straight line once the car is gone."""
from metal import *
from photo import lens,lamp,sky,aim

def sweep(f,start,stop,k=.52):
    u=(f-start)/(stop-start)
    return blend(u,ease(u),k)
def dolly(a,b,t):
    return V(a).lerp(V(b),t)

class Camera:
    def __init__(self):
        self.eye=lens()
        self.eye.rotation_mode='QUATERNION'
        dof=self.eye.data.dof
        dof.use_dof=True
        dof.aperture_blades=9
        dof.aperture_ratio=1.09
    def place(self,pos,target,mm,fstop,focus=None,roll=0):
        pos,target=V(pos),V(target)
        cam=self.eye
        cam.location=pos
        q=(target-pos).to_track_quat('-Z','Y')
        if roll:q=q@Q(Z,rad(roll))
        cam.rotation_quaternion=q
        cam.data.lens=mm
        cam.data.dof.aperture_fstop=fstop
        cam.data.dof.focus_distance=(V(focus if focus is not None else target)-pos).dot((target-pos).normalized())
    def set(self,path):
        car=path.car*.001
        tangent=path.tangent*.001
        f=path.f
        if f<71.5:
            t=sweep(f,0,71,.39)
            target=car+dolly((1.069,-.126,.528),(1.167,-.443,.396),t)
            pos=car+v3(2.968-.67*t*t,-.473-1.65*t,.312+.346*t)
            focus=car+dolly((1.088,0,.566),(1.205,-.625,.389),ease(t,.33,.78))
            self.place(pos,target,48-5*t,4.4,focus,-2.2*(1-t))
        elif f<155.5:
            t=sweep(f,72,155,.34)
            a=rad(-48.-23.5*t)
            pos=car+v3(7.87*cos(a),7.87*sin(a),.821+.977*t)
            target=car+dolly((-.071,.019,.506),(-.075,.0,.521),t)
            self.place(pos,target,61,4.15)
        elif f<227.5:
            t=sweep(f,156,227,.23)
            u=ease(f,167,234)
            pos=car+dolly((1.655,-1.563,.982),(2.117,-4.179,2.647),u)
            target=car+dolly((.853,-.258,.733),(.502,0,.959),u)
            focus=car+dolly((.932,-.272,.716),(.426,-.145,1.032),u)
            self.place(pos,target,blend(62,57,t),blend(4.8,5.6,t),focus)
        elif f<319.5:
            t=sweep(f,228,319,.28)
            h=ease(f,195,265)*.455+ease(f,261,446)*.074
            u=.82*ease(f,251,366)+.18*ease(f,251,457)
            center=tangent+v3(.526-.153*u,-.481*u,.506+h+.194*u)
            pos=center+dolly((.781,-1.887,.112),(-.216,-1.243,.195),t)
            target=center+dolly((.061,-.151,.049),(-.065,-.024,.033),t)
            focus=center+dolly((.063,-.266,.051),(-.044,-.023,.072),ease(t,.16,.59))
            self.place(pos,target,blend(51.5,62,t),6.19,focus,-3.5*t)
        elif f<467.5:
            t=sweep(f,320,467,.22)
            a=rad(-46.+17*t)
            target=car.lerp(tangent,.348)+v3(-.112,-.24,.969)
            dist=blend(8.73,10.98,t)
            pos=target+v3(dist*cos(a),dist*sin(a),.692+.89*t)
            self.place(pos,target,56,5.6)
        else:
            t=sweep(f,468,575,.16)
            target=car.lerp(tangent,.523)+v3(.162-.113*t,-.323,.618)
            a=rad(8.-18.5*t)
            incl=rad(62.5+23.2*t)
            dist=blend(16.21,34.3,t*t*.37+t*.63)
            pos=target+v3(cos(a)*cos(incl),sin(a)*cos(incl),sin(incl))*dist
            self.place(pos,target,55,blend(1.24,.68,t))

class Studio:
    def __init__(self):
        from finish import Finish
        f=Finish('studio',(.021,.025,.027),.64).breakup(13,.11,.67,None,171,.004)
        p=Part('Studio • slate','Rig')
        p.grid([[(-150000,-150000,0),(150000,-150000,0)],[(-150000,150000,0),(150000,150000,0)]],'studio')
        p.finish()
        bg,_=sky();bg.inputs['Strength'].default_value=.241
        self.banks=[]
        for a in (('Long bank',(-.9,-1,4.2),(0,0,.52),197,(.82,.896,1),5.2,1.9),
                  ('Amber edge',(-1.9,2.9,2.7),(0,0,.53),430,(1,.688,.405),5,.43),
                  ('Front bank',(4,-.5,1.65),(0,0,.61),117,(1,.90,.72),3,.73)):
            obj=lamp(*a)
            self.banks.append((obj,obj.location.copy()))
    def set(self,path):
        for obj,loc in self.banks:
            obj.location=loc+path.car.lerp(path.tangent,.333)*.001
