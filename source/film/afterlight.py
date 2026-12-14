"""The gallery seen from the far side of the lens. Two cuts of warm light
rotate with the Fresnel drum, visible to the curved pupil in the reflection set.
"""
from math import exp
from craft import bpy,box,key,node,rgba,ZERO
from timing import transform,smooth


def light_cones(drum):
    mat=bpy.data.materials.new('Reflection • amber haze')
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    link=nt.links.new

    def calc(x,y,name,op,*items,clip=False):
        n=node(nt,'Math',x,y,name)
        n.operation=op
        n.use_clamp=clip
        for s,v in zip(n.inputs,items):
            if isinstance(v,(float,int)):
                s.default_value=v
            else:
                link(v,s)
        return n.outputs[0]

    xyz=node(nt,'TexCoord',-1781,350,'On the drum')
    cross=node(nt,'VectorMath',-1566,499,'Across the lens')
    cross.operation='MULTIPLY'
    cross.inputs[1].default_value=(1.,0.,1.)
    link(xyz.outputs['Object'],cross.inputs[0])
    radius=node(nt,'VectorMath',-1349,511,'Radius')
    radius.operation='LENGTH'
    link(cross.outputs[0],radius.inputs[0])
    length=node(nt,'SeparateXYZ',-1557,202,'Bulls-eye')
    link(xyz.outputs['Object'],length.inputs[0])
    y=calc(-1337,191,'Twin beams','ABSOLUTE',length.outputs['Y'])
    width=calc(-1081,201,'Fresnel taper','MULTIPLY_ADD',y,.075,.63)
    k=calc(-873,416,'Illuminated disc','DIVIDE',radius.outputs[1],width)
    unit=calc(-661,414,'Falloff','SUBTRACT',1.,k,clip=True)
    soften=calc(-467,341,'Penumbra','POWER',unit,1.09)
    beyond=calc(-1081,-61,'Turn to mist','MULTIPLY_ADD',y,-.108,1.,clip=True)
    gate=calc(-1081,-288,'Beyond the glass','MULTIPLY_ADD',y,2.,-2.78,clip=True)
    deep=calc(-719,-96,'A distant light','MULTIPLY',gate,beyond)
    cone=calc(-212,244,'Shaft','MULTIPLY',deep,soften)
    intensity=calc(18,254,'Two lanterns','MULTIPLY',cone,.425)
    beam=node(nt,'VolumePrincipled',236,288,'Golden air',Density=0.)
    beam.inputs['Emission Color'].default_value=rgba('ffbb65')
    link(intensity,beam.inputs['Emission Strength'])
    out=node(nt,'OutputMaterial',553,301)
    link(beam.outputs[0],out.inputs['Volume'])
    # Fade out at 9.26 m, keeping both glossy ray origins outside the
    # volume during the passage (nearest axial pupil surface at 10.1 m).
    ob=box('Reflection • the two lights',ZERO,(2.68,18.62,2.68),mat,drum)
    ob.visible_camera=False
    ob.visible_diffuse=False
    ob.visible_shadow=False
    ob.visible_volume_scatter=False
    ob.display_type='WIRE'
    key(ob,3263,hide_render=False)
    key(ob,3264,hide_render=True)
    def sweep(f,eye):
        local=transform(drum).inverted()@eye
        sigma=.63+.075*abs(local.y)
        incidence=exp(-.684*(local.x**2+local.z**2)/sigma**2)
        luminance=(.53+.962*incidence)*smooth(3263.,3246.,f)
        key(intensity.node.inputs[1],f,default_value=luminance)
    return sweep
