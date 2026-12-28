"""A short lens path inside the flight, in the same space and time as the pursuit."""
from workshop import *
import chase,track
from types import SimpleNamespace

def setup(c):
    c.insert=obj('Insert',bpy.data.cameras.new('Inside the turn'),scl('22 • Tidal shelf'))
    c.insert.data.clip_start=.006
    c.insert.data.clip_end=860.
    c.insert.data.sensor_width=36.
    c.insert.data.dof.aperture_blades=9
    c.anchors={o.name:(o,Vector(p.pivot)) for p in c.parts for o in p.meshes}
    c.insert_view=SimpleNamespace(camera=c.insert)

def at(c,name):
    ob,pt=c.anchors[name]
    return np.asarray((ob.matrix_basis@pt)[:])

def look(c,pt,angle,degree,distance,lens,fstop,roll,pan=0.,rise=0.):
    az,el,roll=np.radians([angle,degree,roll])
    side=v(cos(az),sin(az),0.)
    ray=v(sin(az)*cos(el),-cos(az)*cos(el),sin(el))
    up=np.cross(ray,side)
    view=pt+(pan*side+rise*up)*distance*36./lens
    eye=pt+ray*distance
    M=c.car.matrix_basis
    world=lambda vec:M@Vector(vec)
    track.look(c.insert_view,world(view),world(eye),lens,fstop,roll,world(pt))

def update(c,t):
    t=min(280.,max(153.,t))
    piston=at(c,'Piston 1')
    lamp=at(c,'Main reflector')
    # Hold a small moving part, withdraw outboard of the fairing and shift
    # focus as the fluted reflector enters from the right.
    piston_az,piston_el,dp,lamp_az,lamp_el,dl,lens,number,bank,pan,rise=chase.curve(t,[
        [153,79.,-3.,  .854,15.,-7.,1.91,57.,6.4,  5., .04, .016],
        [168,69.,-4.2, .781,17.,-6.,1.79,61.,6.5,  4., .044,.012],
        [180,53.,-4.,  .818,17.6,-5.4,1.62,64.,6.2,2.2, .054,.014],
        [188,39.,-4.7, .930,18.,-5.,1.558,65.,6.2,.56, .056,.014],
        [199,41.,-2.35,1.328,18.,-4.4,1.436,68.,6.3,-3.3,.081,.012],
        [211,43.,-1.7,2.33,23.,-3.6,1.342,64.,6.6,-6.5,.032,.011],
        [224,44.,-1.1,2.91,31.,-4.4,1.249,61.,6.3,-8.4,-.042,.014],
        [243,44.,-1.1,2.91,44.,-5.9,1.094,64.,5.7,-8.6,-.073,.012],
        [263,44.,-1.1,2.91,53.,-4.1,.902,62.,5.3,-5.9,-.021,.003],
        [280,44.,-1.1,2.91,59.,-.45,.79,58.,4.9,-2.,.0,.0]])
    def direction(az,el):
        a,e=np.radians([az,el])
        return v(sin(a)*cos(e),-cos(a)*cos(e),sin(e))
    a=chase.smooth(190.,222.,t)
    eye=(1.-a)*(piston+dp*direction(piston_az,piston_el))+a*(lamp+dl*direction(lamp_az,lamp_el))
    aim=chase.smooth(205.,224.,t)
    ray=unit((1.-aim)*unit(piston-eye)+aim*unit(lamp-eye))
    right=unit(np.cross(ray,Z))
    up=unit(np.cross(right,ray))
    focus=chase.smooth(210.,219.,t)
    distance=1./((1.-focus)/np.linalg.norm(piston-eye)+focus/np.linalg.norm(lamp-eye))
    target=eye+distance*(ray+(pan*right+rise*up)*36./lens)
    M=c.car.matrix_basis
    world=lambda a:M@Vector(a)
    track.look(c.insert_view,world(target),world(eye),lens,number,radians(bank),world(eye+distance*ray))
