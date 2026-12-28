"""The red car. Call apply(objects) once on either the fabricated meshes or
the unmodified silver car appended from the animated Blender scene.
The bonnet and scuttle must keep their original local design coordinates.
"""
import bpy
import numpy as np

def number_plate(size=1024):
    """Ivory paint and hand-drawn, raked black figures on a common mask."""
    y,x=np.mgrid[0:size,0:size].astype(np.float32)
    x=(x+.5)/size-.5
    y=(y+.5)/size-.5
    r=np.sqrt(x*x+y*y)
    data=np.empty((size,size,4),'f')
    data[:,:,:3]=(.895,.838,.68)
    data[(r>.454)&(r<.462),:3]=(.296,.027,.012)
    data[:,:,3]=np.clip(.481*size-r*size,0,1)
    u=x/.548+.55-.127*(y/.548)
    v=y/.548+.5
    def poly(path):
        a,b=path[-1];out=np.zeros_like(x,dtype=bool)
        for c,d in path:
            if d!=b:out^=((b>v)!=(d>v))&(u<(c-a)*(v-b)/(d-b)+a)
            a,b=c,d
        return out
    one=[(.013,.798),(.228,1.),(.405,1.),(.405,.0),(.185,.0),(.185,.741),(.013,.588)]
    seven=[(.535,1.),(1.076,1.),(1.076,.796),(.764,.0),(.519,.0),(.844,.798),(.535,.798)]
    ink=poly(one)|poly(seven)
    data[ink,:3]=(.0065,.006,.0054)
    img=bpy.data.images.new('No. 17 • ivory disc',size,size,alpha=True,float_buffer=False)
    img.colorspace_settings.name='Non-Color'
    img.alpha_mode='CHANNEL_PACKED'
    img.pixels.foreach_set(data.ravel())
    img.update()
    img.pack()
    return img

def coach_finish(m,img):
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    prior=bs.inputs['Base Color'].links[0].from_socket
    def node(kind):return tree.nodes.new('ShaderNode'+kind)
    def connect(socket,to,index):
        if isinstance(socket,bpy.types.NodeSocket):tree.links.new(socket,to.inputs[index])
        else:to.inputs[index].default_value=socket
    def math(op,a,b=.0,c=.0):
        n=node('Math');n.operation=op
        for j,x in enumerate((a,b,c)):connect(x,n,j)
        return n.outputs[0]
    def mix(f,a,b,mode='MIX'):
        n=node('MixRGB');n.blend_type=mode
        for j,x in enumerate((f,a,b)):connect(x,n,j)
        return n.outputs[0]
    def tex(u,v):
        join=node('CombineXYZ')
        connect(u,join,'X');connect(v,join,'Y')
        tex=node('TexImage');tex.image=img
        tex.extension='CLIP';tex.interpolation='Linear'
        connect(join.outputs[0],tex,0)
        return tex.outputs[0],tex.outputs[1]
    # The original hammer marks, grit, oil and carbon stay in their physical places.
    stock=mix(1.,prior,(1.021,.0174,.0081,1.),'MULTIPLY')
    pos=node('SeparateXYZ')
    connect(node('TexCoord').outputs['Object'],pos,0)
    x,y,z=pos.outputs
    flank_u=math('MULTIPLY_ADD',x,1./.404,.433/.404)
    side=math('MULTIPLY_ADD',flank_u,math('SIGN',y),-.5)
    col,a=tex(math('MULTIPLY',side,-1.),math('MULTIPLY_ADD',z,1./.404,.5-.629/.404))
    side_alpha=math('MULTIPLY',a,math('GREATER_THAN',math('ABSOLUTE',y),.653))
    paint=mix(side_alpha,stock,col)
    front,b=tex(math('MULTIPLY_ADD',y,1./.60,.5-.042/.60),math('MULTIPLY_ADD',x,-1./.60,.5+1.377/.60))
    top_alpha=math('MULTIPLY',b,math('GREATER_THAN',z,.672))
    painted=mix(top_alpha,paint,front)
    connect(painted,bs,'Base Color')
    sum_alpha=math('MAXIMUM',side_alpha,top_alpha)
    connect(math('MULTIPLY_ADD',sum_alpha,-.181,.235),bs,'Metallic')
    connect(math('MULTIPLY_ADD',sum_alpha,-.422,.654),bs,'Coat Weight')
    bs.inputs['IOR'].default_value=1.49
    # Mineral paint over lacquer. Its diffuse pigment stays legible at low incidence.
    mineral=node('BsdfDiffuse')
    connect(painted,mineral,'Color')
    connect(.403,mineral,'Roughness')
    connect(bs.inputs['Normal'].links[0].from_socket,mineral,'Normal')
    weight=math('MULTIPLY',sum_alpha,.663)
    finish=node('MixShader')
    connect(weight,finish,0)
    connect(bs.outputs[0],finish,1)
    connect(mineral.outputs[0],finish,2)
    connect(finish.outputs[0],tree.nodes.get('Material Output'),'Surface')
    m.diffuse_color=(.494,.009,.004,1)
    m['Tidal red']=True

def apply(objects):
    """Modify the unique Mercedes materials used by the supplied datablocks."""
    mats={m for o in objects if o.type=='MESH' for m in o.data.materials if m}
    paint=[m for m in mats if m.name.startswith('Fine aluminium lacquer')]
    if not paint:raise ValueError('Mercedes aluminium finish was not found on the supplied meshes')
    img=None
    for m in paint:
        if m.get('Tidal red'):continue
        if img is None:img=number_plate()
        coach_finish(m,img)
    for m in mats:
        if m.name.startswith(('Vermilion race paint','Lining brush')) and not m.get('Tidal red'):
            tree=m.node_tree
            clear=tree.nodes.new('ShaderNodeBsdfTransparent')
            tree.links.new(clear.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
            m['Tidal red']=True
    return paint

def acrylic():
    m=bpy.data.materials.new('Lamp covers • bent acrylic')
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    for key,value in [('Base Color',(.964,.987,.993,1.)),('Roughness',.024),
                      ('Metallic',.0),('Coat Weight',.042),('Coat Roughness',.055),
                      ('IOR',1.476),('Transmission Weight',1.)]:
        bs.inputs[key].default_value=value
    path=tree.nodes.new('ShaderNodeLightPath')
    tr=tree.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs[0].default_value=(.951,.977,.983,1.)
    mix=tree.nodes.new('ShaderNodeMixShader')
    tree.links.new(path.outputs['Is Shadow Ray'],mix.inputs[0])
    tree.links.new(bs.outputs[0],mix.inputs[1])
    tree.links.new(tr.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
    return m

def optics(objects):
    """Add clear, thick fairings to a car appended from the silver scene."""
    obs=[o for o in objects if o.type=='MESH']
    lens=None
    housings=[]
    for ob in obs:
        if 'Headlight fairing' in ob.name or 'Headlight fairing' in ob.data.name:
            slots=ob.data.materials
            if len(slots)!=1 or not slots[0] or not slots[0].name.startswith('Flint glass'):continue
            if lens is None:lens=acrylic()
            ob.data.materials[0]=lens
            mod=ob.modifiers.new('2.7 mm formed acrylic','SOLIDIFY')
            mod.thickness=.0027
            mod.offset=-1.
            mod.use_even_offset=True
            housings.append(ob)
        for m in ob.data.materials:
            if m and m.name.startswith('Filament bulb'):
                m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=12.2
    return housings
