"""Frame-gate check at integer or fractional stations without rendering."""
import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
os.environ['CHECK_COMPOSITION']='1'
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene import *
def surface(mesh):
    xyz=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    axis=np.array([(cos(j)*cos(i),cos(j)*sin(i),sin(j)) for j in lin(-pi/2,pi/2,8)for i in circle(12)],'f')
    return xyz[np.unique((xyz@axis.T).argmax(axis=0))]
sets={}
for item in b.context.scene.objects:
    if item.type!='MESH':continue
    if not item.parent or item.users_collection[0].name=='Fasteners':continue
    sets[item]=surface(item.data)
print('Station | left right top bottom (% total) | grow | right, up (m)')
for f in range(0,336,int(os.environ.get('EVERY','4'))):
    update(f)
    b.context.view_layer.update()
    cam=eye.body
    ip=cam.matrix_world.inverted()
    projected=[]
    for ob,xyz in sets.items():
        view=np.array(ip@ob.matrix_world,dtype='f')
        projected.append(xyz@view[:3,:3].T+view[:3,3])
    points=np.concatenate(projected,axis=0)
    x,y,z=points.T
    px=-x/z*cam.data.lens/36
    py=-y/z*cam.data.lens/36*1920/810
    width=glass.sample(glass.knots,f)[3]
    print('%03d  %4.1f %4.1f %4.1f %4.1f   %.3f   % .2f  % .2f'%(f,50+100*px.min(),50-100*px.max(),50-100*py.max(),50+100*py.min(),max(np.ptp(px),np.ptp(py))/.84,(px.min()+px.max())*.5*width,(py.min()+py.max())*.5*width*810/1920))
