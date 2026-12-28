"""One virtual grip move against the grain of the rigid roll."""
from metal import *
from pathlib import Path
import photo

assets=Path(__file__).resolve().parents[2]/'horizon'/'assets'
def asset(name):
    return b.data.images.load(str(assets/name),check_existing=True)
def sample(points,t):
    # Cubic interpolation, knots expressed in frames. Fair each channel
    # independently to avoid overshoot at the slit of the transition.
    i=min(len(points)-2,max(0,sum(1 for p in points if p[0]<=t)-1))
    a=points[max(0,i-1)];u=points[i];v=points[i+1];d=points[min(i+2,len(points)-1)]
    length=v[0]-u[0]
    z=sat((t-u[0])/length)
    m0=length/(v[0]-a[0])
    m1=length/(d[0]-u[0])
    return [blend(x,y,z*z*(3.-2.*z))+(y-q)*m0*(z*(1.-z)**2)-(r-x)*m1*(z*z*(1.-z))
            for q,x,y,r in zip(a[1:],u[1:],v[1:],d[1:])]
#   frame    interest (car axes)   gate m   az  elev  lens roll  stop
knots=[
   (  0,   .43,.04,.429,             4.35, -25,   4.5,  36,  1.8,  2.7),
   ( 23,   .28,.02,.464,             5.13, -42,   6.9,  39, -1.2,  3.1),
   ( 45,   .11,.19,1.15,             8.58, -54,   5.6,  29, -3.6,  4.8),
   ( 65,  -.09,.38,2.21,            14.69, -59,   2.1,  21, -2.1,  5.8),
   ( 78,  -.03,.31,1.49,            11.27, -65,   5.3,  26, -2.6,  5.5),
   ( 94,   .32,.08,.591,             5.26, -69,   9.4,  41, -1.6,  4.7),
   (112,   .63,.03,.603,             3.23, -59,   7.4,  46,  1.8,  4.2),
   (129,   .79,.08,.911,             3.65, -69,   9.3,  48,  2.4,  4.1),
   (143,   .38,.34,.934,             5.46, -86,  11.9,  49,   .4,  4.2),
   (162,   .13,.64,.961,             8.73,-109,  16.3,  48, -6.1,  4.8),
   (180,  -.38,1.43,.820,            9.74,-124,  22.5,  47,-11.8,  5.2),
   (200,  -.65,2.27,.621,           10.68,-132,  32.5,  46,-11.7,  5.8),
   (220, -1.12,2.62,.722,           11.24,-137,  41.3,  45, -8.9,  6.5),
   (244, -1.72,2.84,.762,           11.84,-141,  46.3,  44, -4.6,  6.7),
   (262, -2.17,3.01,.922,           12.49,-143,  45.2,  44,  1.0,  6.4),
   (267, -2.30,3.06,.947,           12.53,-145,  43.8,  44,  1.9,  6.4),
   (273, -1.53,2.18,.801,           11.02,-147,  39.7,  44,  2.8,  6.1),
   (282,  -.33,.31,.381,             7.33,-148,  29.1,  42,  4.8,  5.4),
   (296,  -.16,.16,.351,             5.37,-148,  12.1,  38,  1.0,  2.9),
   (311,  -.09,.28,.349,             5.46,-154,   7.5,  36, -2.6,  2.8),
   (321,   .04,.39,.351,             6.73,-159,   8.5,  35, -3.7,  4.4),
   (335,   .31,.44,.589,            10.34,-164,   5.2,  32, -1.2,  4.9)]
class Camera:
    def __init__(self):
        cam=self.body=photo.lens()
        cam.rotation_mode='QUATERNION'
        cam.data.dof.use_dof=True
        cam.data.dof.aperture_blades=10
        cam.data.dof.aperture_rotation=.28
        cam.data.sensor_width=36.
    def set(self,p):
        f=p.f
        dx,dy,z,width,a,e,focal,roll,stop=sample(knots,f)
        aim=p.car+p.rot@v3(dx,dy,z)
        a=rad(a)+p.heading
        e=rad(e)
        ray=v3(cos(a)*cos(e),sin(a)*cos(e),sin(e))
        length=width*focal/36.
        cam=self.body
        cam.location=aim+ray*length
        cam.rotation_quaternion=(-ray).to_track_quat('-Z','Y')@Q(Z,rad(roll))
        cam.data.lens=focal
        cam.data.dof.focus_distance=length-.23-.37*(1.-ease(f,115,158))-.36*ease(f,279,312)
        cam.data.dof.aperture_fstop=stop

class Daylight:
    def __init__(self):
        sc=b.context.scene
        sky=b.data.worlds.new('September • western light')
        sky.use_nodes=True
        sc.world=sky
        nodes=sky.node_tree.nodes
        links=sky.node_tree.links
        bg=nodes.get('Background')
        coords=nodes.new('ShaderNodeTexCoord')
        rotate=nodes.new('ShaderNodeVectorRotate')
        rotate.rotation_type='Z_AXIS'
        rotate.inputs['Angle'].default_value=rad(-14.)
        links.new(coords.outputs['Generated'],rotate.inputs['Vector'])
        env=nodes.new('ShaderNodeTexEnvironment')
        env.image=asset('industrial_sunset_puresky_2k.hdr')
        links.new(rotate.outputs['Vector'],env.inputs['Vector'])
        links.new(env.outputs['Color'],bg.inputs['Color'])
        bg.inputs['Strength'].default_value=.438
        sc.view_settings.view_transform='AgX'
        sc.view_settings.look='AgX - Medium High Contrast'
        sc.view_settings.exposure=.04
        sc.cycles.max_bounces=5
        sc.cycles.diffuse_bounces=2
        sc.cycles.glossy_bounces=4
        sc.cycles.transmission_bounces=5
        sc.cycles.sample_clamp_indirect=5
        sc.cycles.caustics_reflective=False
        sc.cycles.caustics_refractive=False
        sun=b.data.lights.new('Direct sun','SUN')
        sun.energy=7.12
        sun.color=(1.,.785,.536)
        sun.angle=rad(1.06)
        source=link('Late afternoon',sun,'Rig')
        source.location=(7.93,-3.86,3.61)
        photo.aim(source,O)
        self.rim=photo.lamp('Sky strip • brow',(-1.,2.,2.),O,157.,(.89,.95,1.),4.5,.67)
        self.fill=photo.lamp('White road • fill',(-1.,-3.,1.),O,113.,(.73,.84,1.),4.6,1.1)
        self.silver=photo.lamp('Strip reflection • nickel',(-1.,3.,1.),O,0.,(1.,.843,.652),6.4,.29)
        self.silver.data.diffuse_factor=.082
    def set(self,p):
        c=p.car+p.rot@(Z*.54+X*.13)
        q=c.lerp(p.block,p.release*.68)
        self.rim.location=q+p.rot@v3(-1.23,2.45,2.86)
        self.fill.location=q+p.rot@v3(-.82,-3.14,1.47)
        photo.aim(self.rim,q)
        photo.aim(self.fill,q)
        self.silver.location=p.block+v3(1.92,2.37,3.35)
        photo.aim(self.silver,p.block)
        self.rim.data.energy=162.+236.*p.release
        self.fill.data.energy=86.+113.*p.release
        self.silver.data.energy=677.*p.release
