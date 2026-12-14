"""Sleeve bend over the breast, under the chin, and around the side of the cap.
Positions on the wing, the quills, the embroidered bars and every hair get
the same continuous displacement in shoulder coordinates. The keyed vectors
belong to the modifier, so this plays in Blender without executing a script.
"""
from timing import V,bpy,transform,key,pulse,smooth,thump


def sleeve():
    tree=bpy.data.node_groups.new('Pip • The soft elbow','GeometryNodeTree')
    handles={}
    def socket(label,kind):
        field=tree.interface.new_socket(name=label,in_out='INPUT',socket_type='NodeSocket'+kind)
        handles[label]=field.identifier
    socket('Feathers','Geometry')
    socket('Down the sleeve','Vector')
    socket('Joint','Float')
    socket('Elbow','Vector')
    socket('Wrist','Vector')
    socket('Seam','Vector')
    tree.interface.new_socket(name='Bent',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def make(kind,label,x,y):
        n=tree.nodes.new(kind)
        n.label=label
        n.location=(x,y)
        n.width=175.
        return n
    wire=tree.links.new
    start=make('NodeGroupInput','Inside the shoulder',-1330,490)
    p=make('GeometryNodeInputPosition','Point',-1330,20)
    axial=make('ShaderNodeVectorMath','Along the pinion',-1090,186)
    axial.operation='DOT_PRODUCT'
    wire(p.outputs[0],axial.inputs[0])
    wire(start.outputs['Down the sleeve'],axial.inputs[1])
    t=make('ShaderNodeMath','Span',-858,182)
    t.operation='ADD'
    wire(axial.outputs['Value'],t.inputs[0])
    wire(start.outputs['Joint'],t.inputs[1])
    t.use_clamp=True
    # Four t (1-t), from a radius at both ends to the elbow at the midpoint.
    inv=make('ShaderNodeMath','Inboard',-589,272)
    inv.operation='SUBTRACT'
    inv.inputs[0].default_value=1.
    wire(t.outputs[0],inv.inputs[1])
    scale=make('ShaderNodeMath','Outboard',-589,65)
    scale.operation='MULTIPLY'
    scale.inputs[1].default_value=4.
    wire(t.outputs[0],scale.inputs[0])
    bulge=make('ShaderNodeMath','Elbow falloff',-354,204)
    bulge.operation='MULTIPLY'
    wire(inv.outputs[0],bulge.inputs[0])
    wire(scale.outputs[0],bulge.inputs[1])
    factors=[bulge]
    for i,(low,high) in enumerate(((0.,1.),(.431,0.))):
        transition=make('ShaderNodeMapRange','Feather tips' if i==0 else 'Front seam',-352,-47-320*i)
        transition.interpolation_type='SMOOTHSTEP'
        transition.inputs[1].default_value=low
        transition.inputs[2].default_value=high
        transition.inputs[3].default_value=0.
        transition.inputs[4].default_value=1.
        wire(t.outputs[0],transition.inputs[0])
        factors.append(transition)
    # Inputs repeat so that a shot artist can read both parts of the graph.
    v=make('NodeGroupInput','In the breast frame',-57,605)
    bends=[]
    for j,label in enumerate(('Elbow','Wrist','Seam')):
        bend=make('ShaderNodeVectorMath',label,178,167-267*j)
        bend.operation='SCALE'
        wire(v.outputs[label],bend.inputs[0])
        wire(factors[j].outputs[0],bend.inputs['Scale'])
        bends.append(bend)
    delta=bends[0]
    for j in range(2):
        joint=make('ShaderNodeVectorMath','Limb' if not j else 'Sleeve',442+j*228,141-j*217)
        joint.operation='ADD'
        wire(delta.outputs[0],joint.inputs[0])
        wire(bends[j+1].outputs[0],joint.inputs[1])
        delta=joint
    pin=make('GeometryNodeSetPosition','All layers together',917,481)
    wire(v.outputs['Feathers'],pin.inputs['Geometry'])
    wire(delta.outputs[0],pin.inputs['Offset'])
    out=make('NodeGroupOutput','Cloth',1168,481)
    wire(pin.outputs['Geometry'],out.inputs[0])
    return tree,handles


def pose(f,side):
    palm=pulse(f,4184.35,4193.2,4233.,4249.) if side<0 else 0.
    # A second step of the wrist follows the hat as he cautiously looks up.
    settle=smooth(4208.,4222.,f)
    cuff=V((-.177,-.072,-.013))*palm
    seam=V((.125,.006,-.153))*palm
    tip=V((-.054-.009*settle,-.038,-.018))*palm
    # Compress the loft at the tips against the ribbing, release before
    # the hand drops down the side of the cheek.
    tip+=V((.0117,.0048,.0003))*pulse(f,4192.,4196.,4228.,4234.)*palm
    # The far primary closes low, just before the nearer one. A slight
    # squeeze on the second beat makes the pile of the two cuffs meet.
    if side<0:
        bend=pulse(f,4310,4326,4386,4404)
        fold=pulse(f,4322,4333,4375,4387)
        press=thump(f,4348.3,11.8,21.3)
        cuff+=V((-.136,-.067,-.067))*bend
        tip+=V((.044,-.074+.017*press,-.021))*fold
    else:
        bend=pulse(f,4309,4320,4390,4406)
        fold=pulse(f,4321,4330,4378,4394)
        cuff+=V((.133,-.087,-.021))*bend
        tip+=V((.027,.055,-.043))*fold
        # The same soft elbow leads each of the three farewell waves.
        swing=thump(f,4438.,8.,9.)+thump(f,4461.,8.,9.)+.47*thump(f,4483.,8.,9.)
        cuff+=V((.023,-.018,-.003))*swing
    return cuff,tip,seam


class Sleeves:
    def __init__(self,k):
        self.pip=k
        group,handles=sleeve()
        self.pieces=[]
        for side,arm in k.arms.items():
            for o in arm.children_recursive:
                if o.type not in ('MESH','CURVE','CURVES'):
                    continue
                mod=o.modifiers.new('Press against the felt','NODES')
                mod.node_group=group
                inputs={label:getattr(mod.properties.inputs,guid) for label,guid in handles.items()
                        if label!='Feathers'}
                # Distances measured before any squash on the whole body.
                model=transform(arm).inverted()@transform(o)
                inputs['Down the sleeve'].value=-model.to_3x3()[2]/.65
                inputs['Joint'].value=-model[2][3]/.65
                self.pieces.append((side,o,tuple(inputs[k] for k in ('Elbow','Wrist','Seam'))))

    def play(self,f):
        base=transform(self.pip.body)
        for side,o,handles in self.pieces:
            local=(transform(o).inverted()@base).to_3x3()
            for h,d in zip(handles,pose(f,side)):
                key(h,f,value=local@d)
