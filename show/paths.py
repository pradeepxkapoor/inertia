"""Read the positions of the original parts at the 24 fps registration times.

Run with regular Python. Opens the two packed scenes read-only in separate
Blender processes, to avoid cross-contamination between module names.
"""
from pathlib import Path
import sys,subprocess,numpy as np
ROOT=Path(__file__).resolve().parents[1]
def sample(film):
    from mathutils import Vector as V
    import bpy
    scene=bpy.context.scene
    scene.frame_set(0)
    dg=bpy.context.evaluated_depsgraph_get()
    objects=[o for o in scene.objects if o.type=='MESH' and o.users_collection[0].name!='Pass'
             and not o.users_collection[0].name.startswith('20 ')]
    centers=[sum((V(x) for x in o.bound_box),V((0.,0.,0.)))/8 for o in objects]
    ct=len(objects)
    mat=np.empty((576,4,4),'f')
    xyz=np.empty((576,ct,3),'f')
    for f in range(576):
        scene.frame_set(f)
        cam=scene.camera.evaluated_get(dg)
        view=cam.matrix_world.normalized().inverted()
        mat[f]=np.array(cam.calc_matrix_camera(dg,x=2560,y=1080)@view)
        xyz[f]=np.array([o.matrix_world@v for o,v in zip(objects,centers)])
    payload=dict(matrix=mat,pos=xyz,names=[o.name for o in objects],
                 units=[o.users_collection[0].name for o in objects])
    if film=='tangent':
        sys.path.insert(0,str(ROOT/'tangent/code'))
        import motion
        s=np.linspace(-6,16,1101)
        payload['distance']=s
        payload['station']=np.array([motion.station(f)*.001 for f in range(576)])
        payload['curves']=np.array([[motion.road(x*1000,a)*.001 for x in s] for a in (-600,600)]
                                   +[[(x,-.077,0.) for x in s]])
    out=ROOT/'work'/film/'paths.npz'
    out.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(out,**payload)
    print('Recorded',ct,'centres and 576 cameras',out)
if __name__=='__main__':
    if '--' in sys.argv:sample(sys.argv[-1])
    else:
        sys.path.insert(0,str(ROOT))
        from production import scenes,ART,BLENDER
        for film in sys.argv[1:] or scenes.keys():
            subprocess.run([BLENDER,'-b','--factory-startup',
                str(ART/'Scenes'/(scenes[film]['title']+'.blend')),'-t','2',
                '--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',film],
                cwd=ROOT,check=True)
