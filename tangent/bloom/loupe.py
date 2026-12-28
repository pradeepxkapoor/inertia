"""An alternate prime lens on the same release, frames 168 through 263."""
from metal import *
from glass import sample
from finish import Finish
import photo

def bezel(cap):
    glass=Finish('Crown glass',(.947,.958,.966),.047,.92)
    ray=glass.node('BsdfTransparent')
    glass.link((.988,.989,.996,1.),ray,0)
    mx=glass.node('MixShader')
    fresnel=glass.node('Fresnel')
    fresnel.inputs['IOR'].default_value=1.34
    glass.link(fresnel.outputs[0],mx,0)
    glass.link(ray.outputs[0],mx,1)
    glass.link(glass.bs.outputs[0],mx,2)
    glass.link(mx.outputs[0],glass.nodes.get('Material Output'),'Surface')
    enamel=Finish('Aged linen',(.64,.531,.344),.513,.083).breakup(47.,.189,.15,None,1224.,.00008)
    for slot in cap.obj.material_slots:
        if slot.material==materials['glass']:slot.material=glass.m
        if slot.material==materials['clay']:slot.material=materials['Aged linen']
    p=Part('Nickel clips and scale','Radiator')
    o=v3(1052.,0.,994.)
    # Wire stays pinched into the ears of the dial surround.
    for sign in (-1,1):
        v=Y*sign
        q=v3(1052.,0.,906.)
        for i in range(2):
            root=q+v*31.+Z*27.+X*(11.-22.*i)
            p.cyl(root,Z,3.5,4.7,'brass',16,.34)
            p.screw(root+Z*3.,Z,2.89,'nickel')
        p.tube([q+v*31.+Z*28.+X*11.,q+v*35.+Z*39.+X*11.,
                o+v*39.+X*9.-Z*18.,o+v*41.+X*8.,o+v*34.+Z*22.+X*7.,
                o+v*34.+Z*22.-X*7.,o+v*41.-X*8.,o+v*39.-Z*18.-X*9.,
                q+v*35.+Z*39.-X*11.,q+v*31.+Z*28.-X*11.],1.31,'bright',10,4)
        for j in (-1,1):
            p.screw(o+v*35.5+X*(8.7*j),X*j,2.02,'brass')
            if sign>0:
                p.ring(o+X*(8.9*j),X,32.29,.69,'bronze',76,7)
                p.ring(o+X*(8.9*j),X,35.,.41,'bright',76,7)
                p.ring(o+X*(3.64*j),X,28.38,.17,'gun',73,6)
                p.ring(o+X*(3.64*j),X,26.44,.26,'brass',73,6)
            for i in range(21):
                angle=.23+i*.0791
                a=v*cos(angle)+Z*sin(angle)
                if i%5==0:
                    p.sphere(o+a*19.34+X*(3.77*j),.83,'gun',7,5)
                else:
                    p.rod(o+a*21.31+X*(3.68*j),o+a*22.77+X*(3.68*j),.19,'gun',5)
    p.ring(o-Z*68.,Z,31.36,.66,'bronze',67,8)
    p.finish(cap.pivot,cap)

# frame   instrument weight   gate     az     tilt  mm    roll   T   pan   lift   rack
arc=[
    (168, .04,                1.51,   136., 14.1,  56., -5.2, 3.1,-.09, .009, -.04),
    (181, .26,                1.35,   161., 11.2,  61., -4.1, 3.2,-.04, .071, -.08),
    (194, .62,                1.19,   191.,  4.5,  68.,  1.9, 3.4, .04, .038,  .09),
    (208, .965,                .82,   213., -6.7,  72.,  4.6, 4.1, .072, .009,-.007),
    (220, 1.,                  .54,   221.,-10.6,  74.,  2.7, 4.3, .035, .024,-.011),
    (232, 1.,                  .467,  226.,-11.4,  76.,  1.4, 4.7,-.002, .011,-.017),
    (247, 1.,                  .487,  222., -4.1,  77.,  2.1, 4.5,-.051, .014,-.019),
    (263, .99,                 .645,  209.,  5.5,  78.,  4.7, 3.6,-.083, .006,-.011)]
class Prime:
    def __init__(self,nose):
        self.nose=nose
        bezel(nose.cap)
        self.lace=photo.lamp('Return • thermometer',(-1.,-2.,2.),O,0.,(.87,.93,1.),.53,.13)
        self.honey=photo.lamp('Cut light • stems',(.1,.3,1.),O,0.,(1.,.68,.367),.34,.087)
        cam=self.body=link('Insert',b.data.cameras.new('Insert • lens'),'Rig')
        cam.rotation_mode='QUATERNION'
        cam.data.dof.use_dof=True
        cam.data.dof.aperture_blades=11
        cam.data.dof.aperture_rotation=.36
        cam.data.sensor_width=36.
        cam.data.clip_start=.018
        cam.data.clip_end=5000.
    def set(self,p):
        w,width,a,e,focal,roll,stop,pan,lift,rack=sample(arc,p.f)
        f=self.nose
        focus=f.casing.obj.location.lerp(f.screen.obj.location,.72).lerp(f.cap.obj.location,w)
        aim=p.car+p.rot@focus
        a=rad(a)
        e=rad(e)
        direction=v3(cos(a)*cos(e),sin(a)*cos(e),sin(e))
        length=width*focal/36.
        cam=self.body
        q=(-direction).to_track_quat('-Z','Y')@Q(Z,rad(roll))
        cam.location=aim+direction*length+q@v3(pan,lift,0.)
        cam.rotation_quaternion=q
        cam.data.lens=focal
        cam.data.dof.focus_distance=length+rack
        cam.data.dof.aperture_fstop=stop
        stem=p.car+p.rot@self.nose.cap.obj.location
        k=ease(p.f,181.,219.)*(1.-ease(p.f,263.,278.))
        self.lace.location=stem+v3(-.371,-.297,.186)
        self.honey.location=stem+v3(.314,.076,.262)
        photo.aim(self.lace,stem)
        photo.aim(self.honey,stem)
        self.lace.data.energy=2.06*k
        self.honey.data.energy=2.46*k
