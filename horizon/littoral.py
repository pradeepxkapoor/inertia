"""The high water. Generate real topography on each side of the road."""
from earth import *

def sandstone():
    m,n=mat('Billions of years   /   cliffs',(.24,.154,.11),.76)
    pos=obj(m)
    x,y,z=xyz(m,pos)
    # Two geological frequencies and one small erosion map.
    dep=noise(m,rgb(m,'MULTIPLY',pos,(.065,.083,5.81)),.22,2,.668)
    s=rgb(m,'MULTIPLY',pos,(.102,.101,.136))
    un=tex(m,HERE/'assets/coast_land_rocks_01_diff_2k.jpg',s,False,True)
    ht=tex(m,HERE/'assets/coast_land_rocks_01_disp_2k.jpg',s,True,True)
    veins=remap(m,dep,.314,.654)
    clr=blend(m,veins,(.188,.244,.286,1.),(1.08,.797,.536,1.))
    fresh=blend(m,1.,un,clr,'MULTIPLY')
    rough=tex(m,HERE/'assets/coast_land_rocks_01_rough_2k.jpg',s,True,True)
    contact=op(m,'ADD',z,noise(m,s,12))
    wet=remap(m,contact,-12.,-10.5,1.,0.)
    color=blend(m,wet,fresh,(.158,.201,.263,1.),'MULTIPLY')
    # Broken shadows between the exposed ribs of rock. The surface
    # coordinates belong to this coast even when it faces down.
    g=shader(m,'NewGeometry')
    face=shader(m,'VectorTransform')
    face.vector_type='NORMAL';face.convert_from='WORLD';face.convert_to='OBJECT'
    a,b,c=xyz(m,plug(m,face,g.outputs['Normal']))
    slope=op(m,'ABSOLUTE',c)
    ribbon=noise(m,rgb(m,'MULTIPLY',pos,(.68,.66,.106)),.47,5,.642)
    rust=blend(m,remap(m,ribbon,.236,.773),(.227,.304,.496,1.),(1.84,1.23,.83,1.))
    color=blend(m,.79,color,rust,'MULTIPLY')
    # Windward headlands carry coarse mat vegetation above the spray.
    leaf=op(m,'MULTIPLY',remap(m,z,-3.9,-1.3),
            remap(m,op(m,'ADD',slope,ribbon),.82,1.41))
    color=blend(m,leaf,color,(.137,.451,.305,1.),'MULTIPLY')
    connect(m,n,'Base Color',color)
    connect(m,n,'Roughness',remap(m,wet,0,1,.799,.231))
    bump=shader(m,'Bump')
    connect(m,bump,'Height',op(m,'ADD',ht,op(m,'MULTIPLY',rough,.145)))
    connect(m,bump,'Distance',.47)
    connect(m,bump,'Strength',.62)
    connect(m,n,'Normal',bump.outputs[0])
    d=shader(m,'CameraData').outputs['View Distance']
    far=remap(m,d,31.,193.)
    layer=remap(m,op(m,'ADD',z,op(m,'MULTIPLY',dep,3.17)),-9.,14.,1.,0.)
    mist=op(m,'ADD',op(m,'MULTIPLY',layer,.00223),.00148)
    # Horizontal fog warms the horizon, leaving the high shelves in cool shade.
    scatter=blend(m,layer,(.412,.481,.678,1.),(1.353,.719,.571,1.))
    fog=blend(m,far,scatter,(1.588,.921,.667,1.))
    weight=op(m,'SUBTRACT',1.,op(m,'EXPONENT',op(m,'MULTIPLY',d,op(m,'MULTIPLY',mist,-1.))))
    haze_light=plug(m,shader(m,'Emission'),fog,1.)
    mix=plug(m,shader(m,'MixShader'),weight,n.outputs[0],haze_light)
    connect(m,m.node_tree.nodes.get('Material Output'),0,mix)
    m.cycles.emission_sampling='NONE'
    return m

def water():
    m,n=mat('Sapphire bath',(.021,.215,.318),.195,.321,.832)
    p=rgb(m,'MULTIPLY',obj(m),(.403,.962,.354))
    a=noise(m,p,.132,4)
    b=noise(m,p,3.87,3)
    c=noise(m,p,21,2)
    flicker=op(m,'ADD',b,op(m,'MULTIPLY',c,.174))
    blue=blend(m,remap(m,a,.367,.76),(.004,.048,.094,1.),(.028,.354,.426,1.))
    connect(m,n,'Base Color',blue)
    connect(m,n,'Coat Roughness',remap(m,b,.4,.76,.057,.231))
    w=shader(m,'Bump')
    connect(m,w,'Height',flicker)
    connect(m,w,'Distance', .028)
    connect(m,w,'Strength',.271)
    connect(m,n,'Normal',w.outputs[0])
    connect(m,n,'Coat Normal',w.outputs[0])
    haze(m,n,(1.264,.881,.699),.0037)
    output=m.node_tree.nodes.get('Material Output')
    wash=output.inputs[0].links[0].from_socket
    d=shader(m,'CameraData').outputs['View Distance']
    fog=remap(m,d,47.,129.)
    connect(m,output,0,plug(m,shader(m,'MixShader'),fog,wash,shader(m,'BsdfTransparent').outputs[0]))
    return m

def shore():
    rock=sandstone()
    lake=water()
    for red in (False,True):
        name='Upper' if red else 'Lower'
        pivot=add(name+' shoreline',col=GEO)
        if red:pivot.location=(0,0,DECK);pivot.rotation_euler[1]=pi
        from coast import terrain
        co,polys=terrain(red)
        scarp=geometry('Citadels',co,polys,[rock],smooth=False)
        # Separate each level's direct light in the double horizon.
        cliff=put(name+' coast',scarp,pivot,red)
        cliff.visible_shadow=False
        cliff.visible_diffuse=True
        sea=geometry('Sea',np.array([[-244.,-244.,-12.],[244.,-244.,-12.],[244.,244.,-12.],[-244.,244.,-12.]]),[[0,1,2,3]],[lake])
        ocean=put(name+' sea',sea,pivot,red)
        ocean.visible_shadow=False
        tick(name,'sea stacks',len(polys))
