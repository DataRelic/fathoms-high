"""Eyelids for the sewn and enamel characters.
Cut an opening in socket space, across all the inlaid parts and the moving glass.
One animation curve opens the entire assembly. A separate strand follows the top lid.
"""
from craft import *
from math import sqrt


class Lid:
    def __init__(self,open_eye,lash,width,height,crown,lip,depth):
        self.eye=open_eye
        self.lash=lash
        self.width=width
        self.height=height
        self.crown=crown
        self.lip=lip
        self.depth=depth
        self.rest=lash.location.copy()
        socket=open_eye.parent
        tree=bpy.data.node_groups.new(socket.name+' • lids','ShaderNodeTree')
        tree.interface.new_socket(name='Open',in_out='OUTPUT',socket_type='NodeSocketFloat')
        out=tree.nodes.new('NodeGroupOutput')
        out.location=(1416,322)
        p=node(tree,'TexCoord',-1384,34,'Orbit')
        p.object=socket
        xy=node(tree,'SeparateXYZ',-1164,34,'Local point')
        tree.links.new(p.outputs['Object'],xy.inputs[0])

        def math_at(name,operation,x,y,*values):
            o=node(tree,'Math',x,y,name)
            o.operation=operation
            for pin,val in zip(o.inputs,values):
                if isinstance(val,(int,float)):
                    pin.default_value=val
                else:
                    tree.links.new(val,pin)
            return o.outputs[0]

        self.aperture=node(tree,'Value',-1142,653,'Openness').outputs[0]
        self.aperture.default_value=1.
        x=math_at('Width','DIVIDE',-967,37,xy.outputs['X'],width)
        x2=math_at('Arc','MULTIPLY',-761,37,x,x)
        z=math_at('Height','DIVIDE',-973,-248,xy.outputs['Z'],height)
        k=self.aperture
        shut=math_at('Lid','SUBTRACT',-786,648,1.,k)
        arch=math_at('Socket arc','SUBTRACT',-542,47,1.,x2)
        arch.node.use_clamp=True
        oval=math_at('Ellipse','SQRT',-307,-174,arch)
        taper=math_at('Corners','MULTIPLY',-290,-424,x2,shut)
        arc=math_at('Edge','MULTIPLY_ADD',-85,-424,taper,-.74,1.113)
        extent=math_at('Opening','MULTIPLY',119,-179,arc,oval)
        half=math_at('Aperture','MULTIPLY',378,-106,extent,k)
        low=math_at('Upper lid leads','MULTIPLY_ADD',-313,425,k,-.671,crown/height)
        bias=math_at('Rest','MULTIPLY',-94,393,shut,low)
        seam=math_at('Line','MULTIPLY',125,347,bias,arch)
        gap=math_at('From seam','SUBTRACT',379,330,z,seam)
        dist=math_at('Veil','ABSOLUTE',601,330,gap)
        ok=math_at('Aperture mask','LESS_THAN',837,330,dist,half)
        tree.links.new(ok,out.inputs['Open'])

        self.mask=tree
        self.cover(open_eye.children_recursive)

    def cover(self,objects):
        """Extend this eyelid to additional corneal surfaces or reflected objects."""
        socket=self.eye.parent
        copies={}
        for ob in objects:
            if ob.type not in ('MESH','CURVE'):
                continue
            for slot in ob.material_slots:
                ma=slot.material
                if ma not in copies:
                    cut=ma.copy()
                    cut.name=socket.name+' • '+ma.name.split(' • ')[-1]
                    nt=cut.node_tree
                    result=nt.nodes['Material Output']
                    bs=result.inputs['Surface'].links[0].from_socket
                    x,y=result.location
                    group=node(nt,'Group',x,y+298,'Blink')
                    group.node_tree=self.mask
                    clear=node(nt,'BsdfTransparent',x,y+94,'Through')
                    switch=node(nt,'MixShader',x+214,y,'Under the lid')
                    nt.links.new(group.outputs['Open'],switch.inputs[0])
                    nt.links.new(clear.outputs[0],switch.inputs[1])
                    nt.links.new(bs,switch.inputs[2])
                    result.location=(x+444,y)
                    nt.links.new(switch.outputs[0],result.inputs['Surface'])
                    copies[ma]=cut
                slot.material=copies[ma]

    def set(self,k,frame=None):
        k=max(0.,min(1.,float(k)))
        h=self.height
        a=self.crown/h
        # The corners of a blink stay anchored while the centre travels over the pupil.
        z0=(1.-k)*(a-.671*k)+1.113*k
        stop=min(1.,k/.088)
        extra=stop*(self.depth*sqrt(max(.01,1.-min(.999,z0)**2))-self.lip)
        co=self.rest+V((0.,-extra*.68,0.))
        size=max(.001,min(1.,(1.-k)*2.88))
        vertical=max(.001,z0/a)
        scale=(1.,1.+stop*1.077,vertical)
        eye_size=max(.0001,min(1.,k/.049))
        eye=(eye_size,)*3
        if frame is None:
            self.aperture.default_value=k
            self.eye.scale=eye
            self.lash.location=co
            self.lash.scale=tuple(v*size for v in scale)
        else:
            key(self.aperture,frame,default_value=k)
            key(self.eye,frame,scale=eye)
            key(self.lash,frame,location=co,scale=tuple(v*size for v in scale))
