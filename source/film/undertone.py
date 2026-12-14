"""Light travelling inside the glaze. The moving front is counted in the harp's
semiquavers. Use rest coordinates so a roll carries the flecks along with it.
"""
import numpy as np
import bpy
from craft import node,key,ramp
from movement import act,quavers


def echo_group(eye):
    nt=bpy.data.node_groups.new('First light  •  Abalone','ShaderNodeTree')
    interface=nt.interface
    for name,kind in (('Rest','Vector'),('Travel','Float'),('Strength','Float')):
        interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
    interface.new_socket(name='Glaze',in_out='OUTPUT',socket_type='NodeSocketShader')
    inputs=nt.nodes.new('NodeGroupInput')
    inputs.location=(-1490,-90)
    outputs=nt.nodes.new('NodeGroupOutput')
    outputs.location=(1500,174)
    link=nt.links.new

    def calc(x,y,label,op,*args,limit=False):
        n=node(nt,'Math',x,y,label)
        n.operation=op
        n.use_clamp=limit
        for socket,value in zip(n.inputs,args):
            if isinstance(value,(float,int)):
                socket.default_value=value
            else:
                link(value,socket)
        return n.outputs[0]

    coord=inputs.outputs['Rest']
    length=node(nt,'VectorMath',-1270,603,'Pearl')
    length.operation='LENGTH'
    link(coord,length.inputs[0])
    # Radial travel accelerates with the retreat of the camera. Invert
    # r(t)=.0083 t + .000235 t² at the fragment, including the tip of the nose.
    rad=calc(-1070,612,'Distance','MULTIPLY_ADD',length.outputs[1],4255.319,311.87)
    t=calc(-878,612,'Time to pass','SQRT',rad)
    phase=calc(-651,574,'The first touch','SUBTRACT',inputs.outputs['Travel'],t)
    grain=node(nt,'TexNoise',-1248,287,'Nacre',Scale=18.,Detail=5.,Roughness=.582,Distortion=.57)
    link(coord,grain.inputs[0])
    split=node(nt,'SeparateXYZ',-1274,-498,'Above the smile')
    link(coord,split.inputs[0])
    wind=calc(-720,294,'Lift in the current','MULTIPLY_ADD',split.outputs[2],16.,phase)
    jitter=calc(-988,249,'Small eddies','MULTIPLY_ADD',grain.outputs[0],9.,13.16)
    age=calc(-444,555,'Trail','ADD',wind,jitter)
    fraction=calc(-246,544,'Afterglow','MULTIPLY_ADD',age,.05,.14,limit=True)
    off=(0.,0.,0.)
    base=ramp(nt,fraction,[(.0,off),(.04,(.005,.053,.105)),(.1,(.053,.581,.667)),
          (.138,(.336,1.315,1.1)),(.188,(.112,.645,1.033)),(.278,(.018,.072,.259)),
          (.323,(.084,.21,.381)),(.376,(.028,.127,.274)),(.513,(.016,.054,.142)),
          (.778,off)],13,681,name='Opal  •  two crests')
    # Gold pigment, dispersed in tiny islands under the blue-green sheen.
    fine=node(nt,'TexVoronoi',-713,-810,'Stardust',Scale=177.)
    link(coord,fine.inputs[0])
    dust=calc(-455,-844,'Distant lights','MULTIPLY_ADD',fine.outputs[0],-3.574,.639,limit=True)
    stretch=node(nt,'VectorMath',-976,-62,'Flakes')
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(.879,1.014,1.469)
    link(coord,stretch.inputs[0])
    speck=node(nt,'TexVoronoi',-719,-69,'Gilt grit',Scale=69.)
    link(stretch.outputs[0],speck.inputs[0])
    radius=calc(-472,-306,'Cut gold','MULTIPLY_ADD',speck.outputs['Color'],1.72,.236)
    dot=calc(-271,-335,'Fleck','MULTIPLY_ADD',speck.outputs[0],-5.746,radius,limit=True)
    scales=calc(-56,-427,'A tiny sky','ADD',dot,dust)
    islands=calc(-470,-560,'Islands','MULTIPLY_ADD',grain.outputs[0],5.67,-2.14,limit=True)
    scatter=calc(221,-380,'Fragments','MULTIPLY',scales,islands)
    spark=ramp(nt,fraction,[(.01,off),(.088,(.41,.58,.179)),(.182,(14.8,10.7,4.41)),
       (.346,(8.5,5.29,2.56)),(.525,(1.36,.764,.244)),(.646,(7.8,5.41,2.28)),(1.,off)],
       21,275,name='Gilt  •  lingering embers')
    on=calc(122,-125,'Thick pigment','MULTIPLY_ADD',islands,.69,.093)
    opal=node(nt,'VectorMath',384,665,'Broken colour')
    opal.operation='SCALE'
    link(base,opal.inputs[0])
    link(on,opal.inputs['Scale'])
    add=node(nt,'MixRGB',698,519,'Under the surface')
    add.blend_type='ADD'
    link(scatter,add.inputs[0])
    link(opal.outputs[0],add.inputs[1])
    link(spark,add.inputs[2])
    top=calc(427,-673,'Fade into porcelain','MULTIPLY_ADD',split.outputs[2],10.667,.634,limit=True)
    away=node(nt,'VectorMath',-972,-1127,'Orbit')
    away.operation='DISTANCE'
    away.inputs[1].default_value=eye
    link(coord,away.inputs[0])
    border=calc(-335,-1137,'Clear the lid','MULTIPLY_ADD',away.outputs[1],14.,-.906,limit=True)
    clear=calc(445,-989,'Cheek','MULTIPLY',top,border)
    power=calc(856,-609,'Ebb','MULTIPLY',inputs.outputs['Strength'],clear)
    light=node(nt,'Emission',1133,273,'Awake')
    link(power,light.inputs[1])
    link(add.outputs[0],light.inputs[0])
    link(light.outputs[0],outputs.inputs['Glaze'])
    return nt


def undertone(adult,contact):
    mesh=adult.hull.data
    xyz=np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',xyz.ravel())
    xyz-=np.array(contact,dtype=np.float32)
    a=mesh.attributes.new(name='Pearl',type='FLOAT_VECTOR',domain='POINT')
    a.data.foreach_set('vector',xyz.ravel())
    mat=adult.mat.copy()
    mat.name='Porcelain • the returning note'
    mesh.materials[0]=mat
    nt=mat.node_tree
    e=node(nt,'Attribute',-36,-673,'The kiss')
    e.attribute_name='Pearl'
    g=node(nt,'Group',216,-644,'The rising tide')
    g.node_tree=echo_group(adult.surface(.685,.073)-np.array(contact))
    g.width=235.
    nt.links.new(e.outputs['Vector'],g.inputs['Rest'])
    add=node(nt,'AddShader',581,102,'First light')
    out=nt.nodes['Material Output']
    out.location=(806,100)
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],add.inputs[0])
    nt.links.new(g.outputs[0],add.inputs[1])
    nt.links.new(add.outputs[0],out.inputs['Surface'])
    for f in range(3452,3545):
        age=6.7143*(quavers(f)-quavers(3457.5))
        strength=act(f,(3453,0.),(3459,.85),(3468,.902),(3486,.671),
                      (3498,.539),(3515,.13),(3534,0.))
        key(g.inputs['Travel'],f,default_value=age)
        key(g.inputs['Strength'],f,default_value=strength)
