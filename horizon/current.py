"""An eddy of water from above meets the last flowers in the pass.
Only the individual seed leaves and drops that cross the picture are modelled.
"""
from earth import *
def ringlet(red,rng):
    if red:
        w,n=mat('Saline film',(.496,.872,.934),.052,.08,.573)
        connect(w,n,'Transmission Weight',.842)
        connect(w,n,'IOR',1.337)
        return [w]
    vals=[]
    for c in ((.957,.061,.005),(.992,.343,.009),(.882,.16,.011),(.976,.574,.015)):
        m,n=mat('Corolla   /   free',c,.349,0,.155)
        connect(m,n,'Sheen Weight',.167)
        n2=shader(m,'BsdfTranslucent')
        connect(m,n2,0,col(c))
        connect(m,m.node_tree.nodes.get('Material Output'),0,plug(m,shader(m,'MixShader'),.25,n.outputs[0],n2.outputs[0]))
        vals.append(m)
    return vals
def template(red,rng,palette,num):
    if red:
        u,v=np.meshgrid(np.linspace(-pi/2,pi/2,10),np.linspace(0,tau,15),indexing='ij')
        r=.0094 if num%4 else .0067
        radius=r*np.cos(u)*(1.-.141*np.sin(u))
        x=radius*np.cos(v);y=radius*np.sin(v)
        z=np.sin(u)*(r*rng.uniform(1.,1.56))+.24*r*np.sin(u*2)
    else:
        u,v=np.meshgrid(np.linspace(0,1,7),np.linspace(-1.,1.,6),indexing='ij')
        r=rng.uniform(.012,.027)
        w=.537+.52*np.sin(u*2.91-.343)
        x=r*(2.*u-1.-.19*u*v**2)
        y=r*v*w
        z=r*(.21*v**2+.229*(u-.29)**2+.094*np.sin(v*4.4+u*8.)+.36*u*v)
    patches=faces(*x.shape)[:,::-1]
    return geometry('Salt' if red else 'Petal',np.stack([x,y,z],2),patches,[palette[num%len(palette)]],smooth=True)
def free():
    col=collection('05   /   Over the centre line')
    for red in (False,True):
        r=random.Random(339+red)
        palette=ringlet(red,r)
        petals=[template(red,r,palette,j) for j in range(11)]
        pts=T[T>=899.5]
        for j in range(95 if red else 48):
            # Most are low. A few come forward on the near side of the lens
            # in the brief interval when the two suspensions cross paths.
            start=r.uniform(-2.856,1.52)
            seed=r.uniform(-3.,1.6)
            time0=r.uniform(-.17,.33)
            high=r.random()<(.25 if red else .387)
            left=r.random()<.61
            lane=r.uniform(-2.38,-1.48) if left else r.uniform(1.124,2.491)
            offset=r.uniform(-.354,.46)
            wave=r.uniform(0.,tau)
            height=r.uniform(.94,2.347)*(r.uniform(1.09,1.51) if high else .378)
            height*=1. if not red else .718
            adv=r.uniform(-2.971,1.44) if not high else r.uniform(.26,2.795)
            spin=r.uniform(4.,18.)
            axis=V((r.uniform(-1.,1.),r.uniform(-1.,1.),r.uniform(-1.,1.))).normalized()
            scale=r.uniform(.225,.766) if red else r.uniform(.478,.985)
            if j%23==0 and high:scale*=1.37
            obj=add('Spindrift' if red else 'Marigold',petals[j%len(petals)],col)
            def sample(f):
                # Integrate along the moving road. Air slows with the two cars.
                dist=9.-separation(f)
                u=max(0.,(dist+1.743*(f-1035.)/224.)/11.-time0)
                k=min(1.,u);lift=sin(k*pi)
                z=max(.009,.017+height*lift*(1.+.16*sin(5.56*u+wave)))
                if red:z+=.153*min(1.,u)
                x=start-8.+k*(5.69+adv)+.512*sin(wave+4.11*k)
                y=lane-(.368+offset)*sin(6.13*k+wave)
                q=Q(axis,spin*u+wave)@Q(Y,k*3.65)
                w=scale*ease(.015,.131,u)*(1.-ease(.871,1.,u))
                return world((x,y,z),red),q,(w,w,w)
            poses=[sample(f) for f in pts]
            pos,rots,scl=zip(*poses)
            motion(obj,pts,pos,rots)
            animate(obj,'scale',pts,scl)
