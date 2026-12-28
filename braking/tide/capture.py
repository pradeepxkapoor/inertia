"""Store the pursuit, cast-off, spring water and lens as editable animation."""
from workshop import *
import chase,drive,insert
from negative import store_action,pack_stills
import time

def channels(c):
    parameters=[(cam.data,name) for cam in (c.camera,c.insert) for name in ('lens','dof.focus_distance','dof.aperture_fstop')]
    for s in (c.stop_glow,c.station,c.ripple):
        parameters.append((s.id_data,s.path_from_id('default_value')))
    for key,n,index in c.surface_keys:
        parameters.append((key.id_data,key.path_from_id('value')))
    return parameters

def moving(c):
    return [c.car,c.camera,c.insert,c.crest,*c.flakes,*c.pressure,*[o for p in c.parts for o in p.meshes]]

def times():
    edge=SC.render.motion_blur_shutter*.501
    return (np.arange(chase.COUNT)[:,None]+A([-edge,.0,edge])[None,:]).astype('f').ravel()

def capture(c):
    samples=times()
    field=channels(c)
    obs=moving(c)
    assert len(set(obs))==len(obs)
    params=np.empty((len(samples),len(field)),'f')
    array=np.empty((len(samples),len(obs),10),'f')
    tick('Timeline',len(obs),'objects',len(samples),'shutter positions')
    for i,t in enumerate(samples):
        drive.update(c,float(t))
        insert.update(c,float(t))
        for j,ob in enumerate(obs):
            quat=ob.rotation_euler.to_quaternion()
            array[i,j]=(*ob.location,*quat,*ob.scale)
        for j,(owner,path) in enumerate(field):params[i,j]=owner.path_resolve(path)
        if i%96==1:tick('Frame',round(t))
    assert np.isfinite(array).all() and np.isfinite(params).all()
    return samples,field,params,obs,array

def install(times,field,params,obs,xyz):
    count=0
    for j,ob in enumerate(obs):
        a=xyz[:,j].copy()
        q=a[:,3:7]
        flips=np.sum(q[1:]*q[:-1],axis=1)<0
        q[1:]*=np.cumprod(np.where(flips,-1.,1.))[:,None]
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=q[0].tolist()
        if np.max(np.abs(a[:,7:]-1))<.000003:
            a[:,7:]=1.
            ob.scale=(1.,1.,1.)
        for name,values in [('location',a[:,:3]),('rotation_quaternion',q),('scale',a[:,7:])]:
            count+=store_action(ob,name,values,times)
    for (owner,path),data in zip(field,params.T):
        count+=store_action(owner,path,data,times)
    tick('Editable keyframes',count)
    return count

def make(c,here):
    for name,frame in chase.CUTS.items():SC.timeline_markers.new(name,frame=frame)
    SC.name='Tide'
    SC.render.use_motion_blur=True
    SC.render.use_persistent_data=True
    SC.render.filepath='//frames/'
    SC.render.image_settings.file_format='PNG'
    SC.render.image_settings.color_mode='RGB'
    SC.render.image_settings.color_depth='16'
    SC.cycles.samples=16
    SC.cycles.use_adaptive_sampling=False
    SC.cycles.use_denoising=True
    SC.cycles.denoising_use_gpu=False
    SC.cycles.use_animated_seed=False
    SC.cycles.device='CPU'
    key_count=install(*capture(c))
    centre=np.asarray([chase.position(t)[2] for t in range(chase.COUNT)],'f')
    boundaries=np.arange(chase.COUNT,dtype='f')-.4995
    key_count+=store_action(c.exposed.id_data,c.exposed.path_from_id('default_value'),centre,boundaries,discrete=True)
    SC['Frames']=f'{chase.COUNT} frames at {chase.RATE} fps'
    SC['Shot']='One continuous exposure path. Metres. Positive X is forward.'
    SC['Shutter']='Lens, rigid motion and spray distance sampled at open, centre and close.'
    SC['Keyframes']=key_count
    SC['World']='Industrial Sunset Pure Sky · Poly Haven · CC0'
    SC.frame_set(0)
    bpy.context.view_layer.update()
    for scene in bpy.data.screens:
        for area in scene.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.shading.color_type='MATERIAL'
    pack_stills()
    for image in bpy.data.images:
        if image.type in {'IMAGE','UV_TEST'}:assert image.packed_file,image.name
    bpy.context.preferences.filepaths.save_version=0
    name=here/'Tide.blend'
    tick('Writing',name)
    bpy.ops.wm.save_as_mainfile(filepath=str(name),compress=True,relative_remap=True)
    tick('Saved',round(name.stat().st_size/2**20,2),'MiB')
