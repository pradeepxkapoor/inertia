"""Inspect physical contact, optical framing and projected separation in the chase."""
from workshop import *
import drive,chase
import csv

def vertices(ob):
    a=np.empty(len(ob.data.vertices)*3,'f')
    ob.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
def supports(ob):
    # Keep exact extreme support vertices in 98 directions. This is an
    # approximation only for framing. Tyre and axle checks use the full mesh.
    p=vertices(ob)
    n=np.arange(-2,3)
    d=np.stack(np.meshgrid(n,n,n),axis=-1).reshape(-1,3)
    d=d[np.max(np.abs(d),axis=1)==2].astype('f')
    return p[np.argmax(p@d.T,axis=0)]
def camera_matrix(c):
    a=c.car.rotation_euler.to_matrix()
    b=c.camera.rotation_euler.to_matrix().transposed()
    return A(b@a),A(b@(c.car.location-c.camera.location))
def samples(c):
    obs=[o for p in c.parts for o in p.meshes]
    local=A([supports(o) for o in obs])
    tyres=[vertices(p.meshes[0]) for p in c.tyres]
    strip=[]
    extrema=[]
    parts=[]
    xs=[]
    for t in range(chase.COUNT):
        drive.update(c,float(t))
        mats=A([o.matrix_basis for o in obs])
        P=camera_matrix(c)
        car=local@mats[:,:3,:3].transpose(0,2,1)+mats[:,:3,None,3].transpose(0,2,1)
        camera=car@P[0].T+P[1]
        film=.5+camera[:,:,:2]/(-camera[:,:,2,None])*(c.camera.data.lens/36.)*A([1.,64/27])
        left,right=film[:,:,0].min(axis=1),film[:,:,0].max(axis=1)
        low,high=film[:,:,1].min(axis=1),film[:,:,1].max(axis=1)
        without=[j for j,ob in enumerate(obs) if 'race tyre' not in ob.name]
        floor=car[without,:,2].min(axis=1)
        bottom=without[int(np.argmin(floor))]
        extrema.append([t,left.min(),right.max(),low.min(),high.max(),floor.min(),obs[bottom].name,
                        obs[np.argmin(left)].name,obs[np.argmax(right)].name,obs[np.argmin(low)].name,obs[np.argmax(high)].name])
        if t in (129,157,196,221,246,264,271,274,278):
            for j,ob in enumerate(obs):
                x,y,z=car[j,:,:].mean(axis=0)
                if max(right[j]-left[j],high[j]-low[j])>.029:
                    parts.append((t,ob.name,len(ob.data.vertices),x,y,z,left[j],right[j],low[j],high[j]))
        for j,tyre in enumerate(c.tyres):
            hub=c.rims[j]
            front=j<2
            sign=1 if j&1 else -1
            expected=v(1.185 if front else -1.185,sign*(.665 if front else .69),.346 if front else .368)
            matrix=A(tyre.meshes[0].matrix_basis)
            wh=A(hub.meshes[0].matrix_basis)
            z=(tyres[j]@matrix[2,:3]+matrix[2,3]).min()
            dr=c.drums[j]
            dr_origin=dr.parent.T@np.r_[dr.origin,1.]
            brake=np.linalg.norm(A(dr.meshes[0].location)-dr_origin[:3])
            center=np.linalg.norm(matrix[:3,3]-expected)
            agreement=np.max(np.abs(wh-matrix))
            direction=rot((0.,0.,c.steer[j]))@rot((0.,c.spins[j],0.))
            axis=np.max(np.abs(matrix[:3,:3]-direction))
            strip.append((t,j,center,agreement,axis,z,brake))
        xs.append((t,c.x,c.y,c.distance,c.speed,c.course,c.heading,c.slip,c.steer[0],c.spins[0],c.flap,c.release))
    return extrema,strip,parts,xs

def check(c,here):
    out=here/'proofs';out.mkdir(exist_ok=True)
    extrema,strip,parts,xs=samples(c)
    for title,rows,names in (
        ('gate',extrema,'frame left right low high floor clearance left_part right_part low_part high_part'),
        ('axles',strip,'frame wheel centre agreement rotation depth drum'),
        ('layout',parts,'frame object vertices x y z left right low high'),
        ('travel',xs,'frame x y metres metres_per_frame tangent heading slip steer spin flap opening')):
        with (out/(title+'.csv')).open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(names.split());w.writerows(rows)
    print('Samples at each film frame, in metres. Dimensions in normalized film coordinates.')
    extrema=A([a[:6] for a in extrema])
    for j,description in enumerate(('left','right','bottom','top','floor'),1):
        k=(np.argmin if j%2 else np.argmax)(extrema[:,j])
        print(description,k,extrema[k,j])
    strip=A(strip)
    for j,key in enumerate(('axle residual','hub agreement','rotation residual','tread contact Z','drum residual'),2):
        print(key,strip[:,j].min(),strip[:,j].max())
    assert np.max(strip[:,2:5])<.00002
    assert np.max(strip[:,5])<.0001 and np.min(strip[:,5])>-.011
    assert np.max(strip[:,6])<.0001
    assert np.diff(A(xs)[:,3]).min()>0.
    print('Contact and axis checks passed')
