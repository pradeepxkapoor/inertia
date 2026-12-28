"""Record rigid meshes once and evaluate their motion on the native shutter.

Each sample has a genuine camera, object poses, focus and clipping distance.
The archive is local to the build and can be regenerated from the packed scene.
"""
from pathlib import Path
import os, numpy as np, time

def export(sc,dg,target,area,weight):
    start=time.monotonic()
    pieces=[];blocks=[];points=[];faces=[];metals=[];names=[]
    first=0;face=0
    for obj in sc.objects:
        if obj.type!='MESH':continue
        c=obj.users_collection[0].name
        which=area(c)
        if c.startswith('09 '):which=4
        if which<0:continue
        ob=obj.evaluated_get(dg)
        m=ob.to_mesh()
        m.calc_loop_triangles()
        n=len(m.loop_triangles)
        if n:
            v=np.empty((len(m.vertices),3),'f')
            t=np.empty((n,3),'i')
            material=np.empty(n,'i')
            m.vertices.foreach_get('co',v.ravel())
            m.loop_triangles.foreach_get('vertices',t.ravel())
            m.loop_triangles.foreach_get('material_index',material)
            palette=np.array([weight(q.name if q else '') for q in m.materials] or [1.],dtype='f')
            values=palette[np.minimum(material,len(palette)-1)]
            pieces.append(obj);names.append(obj.name)
            blocks.append((first,len(v),face,n,which))
            points.append(v);faces.append(t+first);metals.append(values)
            first+=len(v);face+=n
        ob.to_mesh_clear()
    print(len(pieces),'moving parts',face,'triangles',flush=True)
    frames=range(sc.frame_start,sc.frame_end+1)
    cuts=set(m.frame for m in sc.timeline_markers)
    poses=[];camera=[];profile=[];ticks=[]
    brake=any(b[-1]==4 for b in blocks)
    for f in frames:
        sc.frame_set(f)
        width=sc.render.motion_blur_shutter
        # Keep the registration exposure and two true subframe positions
        # in fast sections. No temporal samples across an edit.
        samples=[0.]
        fast=f<(252 if brake else 228) or (brake and 480<=f<=553)
        if fast and f not in cuts and f+1 not in cuts:samples=[0.,-.36*width,.36*width]
        for ofs in samples:
            if ofs:
                a,b=divmod(f+ofs,1.)
                sc.frame_set(int(a),subframe=b)
            cam=sc.camera.evaluated_get(dg)
            view=cam.matrix_world.normalized().inverted()
            proj=cam.calc_matrix_camera(dg,x=3840,y=1620)
            camera.append(np.asarray(proj,dtype='f'))
            ticks.append((f,ofs))
            profile.append((cam.data.dof.focus_distance,cam.data.clip_start,width))
            mat=np.zeros((len(pieces),4,4),'f')
            for k,o in enumerate(pieces):
                if o.hide_render:continue
                a=o.matrix_world
                mat[k,:3,:]=(view@a)[:3]
                # Last row measures position relative to the centreline.
                mat[k,3,:]=a[1]
            poses.append(mat)
        if f%144==143:print('Through',f,round(time.monotonic()-start,1),'seconds',flush=True)
    dest=Path(target)
    tmp=dest.with_suffix('.part.npz')
    np.savez(str(tmp),parts=np.array(blocks,'i'),name=np.array(names),v=np.vstack(points),
             tri=np.vstack(faces),coef=np.concatenate(metals),ticks=np.asarray(ticks,dtype='f'),
             transform=np.stack(poses),lens=np.stack(camera),focus=np.asarray(profile,dtype='f'))
    os.replace(tmp,dest)
    print(dest.name,round(dest.stat().st_size/1e6,2),'MB,',len(poses),'poses',flush=True)
