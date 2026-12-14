"""The pelagic characters. A travelling fluke stroke and articulated pectorals on a deform rig.
The skin, the pleats and the hand-drawn constellation are bound to the same skeleton.
"""
from craft import *
from eyes import Lid
from math import exp
from functools import cached_property


def unit(x):
    return np.clip(x,0.,1.)


def ease(x):
    x = unit(x)
    return x*x*(3.-2.*x)


def mix(a,b,x):
    return np.asarray(a)+(np.asarray(b)-np.asarray(a))*x


def hermite(xs,controls):
    """Centred finite-difference tangents for non-uniform cross sections."""
    x = np.asarray(xs)
    table = np.asarray(controls,dtype=float)
    stops = table[:,0]
    i = np.clip(np.searchsorted(stops,x,side='right')-1,0,len(stops)-2)
    span = stops[i+1]-stops[i]
    u = np.clip((x-stops[i])/span,0.,1.)
    prev = np.maximum(i-1,0)
    following = np.minimum(i+2,len(stops)-1)
    out = []
    for y in table[:,1:].T:
        m = (y[i+1]-y[prev])/(stops[i+1]-stops[prev])*span
        n = (y[following]-y[i])/(stops[following]-stops[i])*span
        out.append((2*u**3-3*u*u+1)*y[i]+(u**3-2*u*u+u)*m+
                   (-2*u**3+3*u*u)*y[i+1]+(u**3-u*u)*n)
    return out


def pigmentation(ob,colors,pulse=None):
    a = ob.data.color_attributes.new(name='Glaze',type='FLOAT_COLOR',domain='POINT')
    c = np.ones((len(ob.data.vertices),4),np.float32)
    c[:,:3] = np.asarray(colors).reshape(-1,3)
    a.data.foreach_set('color',c.ravel())
    if pulse is not None:
        b = ob.data.attributes.new(name='Phosphor',type='FLOAT',domain='POINT')
        b.data.foreach_set('value',np.asarray(pulse,dtype='float32').ravel())


def ocean_glaze(adult):
    hue = '19426f' if adult else '217dae'
    mat = material('Porcelain • '+('open sea' if adult else 'lagoon'),hue,.332,.13,.26,sub=.086)
    nt = mat.node_tree
    if 'Slip' not in nt.nodes:
        bs = nt.nodes['Principled BSDF']
        bs.inputs['Coat Roughness'].default_value = .228
        bs.inputs['Coat Tint'].default_value = rgba('caeafe')
        bs.inputs['Sheen Weight'].default_value = .092
        bs.inputs['Thin Film Thickness'].default_value = 385
        bs.inputs['Thin Film IOR'].default_value = 1.34
        a = node(nt,'Attribute',-1000,425,'Slip')
        a.attribute_name = 'Glaze'
        e = node(nt,'Attribute',-790,-180,'Phosphor')
        e.attribute_name = 'Phosphor'
        ink = node(nt,'TexNoise',-1030,75,'Indigo pools',Scale=17.,Detail=6.,Roughness=.612,Distortion=.43)
        tone = ramp(nt,ink.outputs[0],[(.16,'717596'),(.44,'d5e2ef'),(.59,'ffffff'),(.81,'bcdcfa')],-775,258)
        mul = node(nt,'MixRGB',-403,460,'Washed pigment')
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = .67
        nt.links.new(a.outputs[0],mul.inputs[1])
        nt.links.new(tone,mul.inputs[2])
        nt.links.new(mul.outputs[0],bs.inputs['Base Color'])
        n = node(nt,'TexNoise',-965,-435,'Salt glaze',Scale=255.,Detail=4.,Roughness=.675)
        bump = node(nt,'Bump',-383,-366,Strength=.27,Distance=.0043)
        nt.links.new(n.outputs[0],bump.inputs['Height'])
        nt.links.new(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Emission Color'].default_value = rgba('68e8ff')
        nt.links.new(e.outputs['Fac'],bs.inputs['Emission Strength'])
    return mat


def build_skeleton(name,root,starts):
    bpy.context.view_layer.objects.active = None
    data = bpy.data.armatures.new(name)
    arm = new(name,data,parent=root)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones = []
    for i,(head,tail,parent,axis) in enumerate(starts):
        b = data.edit_bones.new('Rib %02d'%i)
        b.head = head
        b.tail = tail
        if parent is not None:
            b.parent = bones[parent]
        b.align_roll(axis)
        bones.append(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.select_set(False)
    data.display_type = 'BBONE'
    for b in arm.pose.bones:
        b.rotation_mode = 'XYZ'
    return arm


def skin(ob,arm,values,knots,indices):
    """Linear B-spline weights. The modifier preserves volume on the deepest downstroke."""
    k = np.interp(np.asarray(values).ravel(),knots,np.arange(len(indices)))
    # Quantise to 1/64 to assign weight blocks, without a Python call per vertex.
    z = np.rint(k*64).astype(np.int32)
    for j,ix in enumerate(indices):
        weights = 64-np.abs(z-64*j)
        group = ob.vertex_groups.new(name=arm.data.bones[ix].name)
        for w in np.unique(weights[weights>0]):
            group.add(np.flatnonzero(weights==w).tolist(),float(w)/64.,'REPLACE')
    mod = ob.modifiers.new('Swim • preserve volume','ARMATURE')
    mod.object = arm
    mod.use_deform_preserve_volume = True
    return ob


def sunstone(root,lod):
    """Foil and engraved sun rays embedded in the annulus around Atlas's pupil."""
    n,m=(1032,53) if lod==3 else (320,20)
    a,r=np.meshgrid(np.arange(n)*tau/n,np.linspace(.437,.921,m))
    t=a+.024*np.sin(5.*r+3.*a)+.005*np.sin(26.*r+15.*a)
    rays=(.48+.156*np.sin(t*147.+.871)+.097*np.sin(t*255.-.6)+.083*np.sin(59.*t+r*26.)+
          .16*np.sin(t*34.+2.36)+.089*np.cos(t*117.+.51))
    gold=np.exp(-np.square((r-.747-.028*np.sin(8.*a))/.066))
    groove=.63*np.exp(-np.square((r-.824)/.0146))+.4*np.exp(-np.square((r-.883)/.009))
    y=-.106-.366*np.sqrt(1.-np.square(r/.922))-.0041*rays-.004*gold
    pool=.144*np.sin(5.*a-11.75*r)+.087*np.cos(11.*a+4.82*r)+.108*np.cos(tau*r*21.+a*4.5)
    tone=ease((.089+1.191*rays+.216*gold-.42*groove+pool)*ease((r-.482)/.223)*ease((.943-r)/.152))
    rgb=mix(color('321834'),color('cf4c0c'),tone[:,:,None])
    rgb=mix(rgb,color('ffdf70'),(ease((rays-.216+.542*pool)*1.845)*gold)[:,:,None])
    rgb*=((.71+.51*np.maximum(0.,-np.sin(a-.621)))**2)[:,:,None]
    surface=material('Atlas • sunlight through resin','ff942c',.192,.435,.413,emit=.716)
    nt=surface.node_tree
    if not nt.nodes.get('Sunstone'):
        slip=node(nt,'Attribute',-476,272,'Sunstone')
        slip.attribute_name='Glaze'
        bs=nt.nodes['Principled BSDF']
        for channel in ('Base Color','Emission Color'):
            nt.links.new(slip.outputs['Color'],bs.inputs[channel])
    ob=mesh('Atlas • radial enamel',np.stack([r*np.cos(a),y,r*np.sin(a)+.004],axis=-1).reshape(-1,3).tolist(),
            quads(n,m,flip=True),surface,root)
    pigmentation(ob,rgb)
    if lod<2:
        return
    amber=material('Atlas • gold leaf','ffda79',.174,.81,.27,emit=.615)
    copper=material('Atlas • rings','9f3111',.217,.67,.16,emit=.219)
    ice=emissive('Atlas • opal','fff6cf',2.894)
    rng=np.random.default_rng(149)
    for i,ma in enumerate((amber,copper,ice)):
        spokes=[]
        count=[117,65,163][i]
        for j in range(count):
            a=tau*(j+rng.uniform(-.46,.46))/count
            inner,outer=rng.uniform(.564,.736),rng.uniform(.791,.91)
            if i==2:
                inner=rng.uniform(.664,.889)
                outer=inner+rng.uniform(.0038,.029)
            rays=[]
            for u in np.linspace(0.,1.,4 if i==2 else 11):
                r=inner+(outer-inner)*u
                q=a+.023*sin(r*8.+j)+.0052*cos(r*27.+j*3.37)
                rays.append((r*cos(q),-.119-.369*sqrt(max(0.,1-(r/.922)**2)),.004+r*sin(q),
                             .09+sin(pi*u)**.639))
            spokes.append(rays)
        strokes('Atlas • engraving',spokes,[.0023,.0038,.0021][i],ma,root,sides=2)
    for r,ma in ((.659,amber),(.859,copper),(.887,amber)):
        line('Atlas • chapter ring',[(r*cos(a),-.119-.368*sqrt(1-(r/.922)**2),.004+r*sin(a))
            for a in np.arange(192)*tau/192.],.0039,ma,root,sides=2,closed=True)


def eye_socket(name,root,pos,rot,r,adult=False,detail=2):
    socket = pivot(name,pos,root,rot,r)
    dark = material('Sea • eyeliner','07122a',.35,.16,.2)
    gloss = material('Sea • deep glass','051027',.18,.18,.41)
    if adult:
        gloss=material('Atlas • the sea reflected','8fb4d1',.017,.903,.36,spec=.37)
    amber = material('Sea • saffron','e4852c',.275,.38,.3,emit=.36,tint='f18e26')
    light = material('Sea • gold iris','ffce6b',.3,.32,.25,emit=.65)
    shell = material('Sea • eyelid','143656',.38,.24,.17)
    white = emissive('Sea • catch','fffad9',3.4)
    sky = emissive('Sea • fleck','79faff',2.25)
    open_ = pivot(name+' • open',ZERO,socket)
    look = pivot(name+' • pupil',(0,-.12,0),open_)
    sides=112 if adult and detail>1 else 48
    ball('Sea • orbit',(0,.105,0),(1.134,.357,1.088),shell,open_,n=sides)
    ball('Sea • glass rim',ZERO,(1.022,.381,1.023),dark,open_,n=sides)
    ball('Sea • iris',(0,-.097,.004),(.919,.364,.921),amber,open_,n=sides)
    if adult:
        sunstone(open_,detail)
    line('Sea • crescent',[(.808*cos(t),-.278,.808*sin(t),.1+.82*sin((t-3.36)*1.17))
                             for t in np.linspace(3.36,6.,54)],.012 if adult else .052,light,open_)
    ball('Sea • pupil',ZERO,(.772,.482,.807),gloss,look,n=192 if adult and detail>1 else 56)
    if adult:
        ball('Sea • reflection',(-.347,-.352,.432),(.093,.024,.095),white,look,(-.51,0,-.342),n=40)
        ball('Sea • glimmer',(-.197,-.365,.487),(.039,.016,.037),sky,look,(-.478,0,-.183),32)
        ball('Sea • mote',(.437,-.369,-.188),(.021,.009,.022),sky,look,(.18,0,.36),24)
    else:
        ball('Sea • reflection',(-.226,-.431,.296),(.162,.048,.163),white,look,(-.27,0,-.19))
        ball('Sea • glimmer',(.151,-.466,.175),(.069,.033,.072),sky,look,(-.14,0,.11),24)
        ball('Sea • mote',(.254,-.458,-.066),(.037,.015,.038),sky,look,(.05,0,.18),16)
    lid = pivot(name+' • blink',(0,-.09,0),socket)
    line('Sea • resting eye',[(t*1.08,.114*t*t,.27*(1.-t*t),.96-.83*t*t) for t in np.linspace(-1.,1.,17)],
         .105,dark,lid)
    return Lid(open_,lid,1.134,1.088,.27,.19,.627),look


# Axial station, beam, crown, throat and centreline drift. A full silhouette, no exposed seams.
CALF = ((0,.006,.008,.006,-.021),(.025,.157,.158,.128,-.014),(.089,.288,.279,.237,-.009),
        (.207,.412,.4,.337,.004),(.397,.517,.503,.417,.029),(.64,.586,.562,.488,.045),
        (.86,.602,.568,.516,.049),(1.13,.585,.546,.517,.04),(1.4,.536,.493,.482,.022),
        (1.69,.46,.418,.413,.013),(1.98,.377,.348,.316,.015),(2.224,.294,.279,.239,.017),
        (2.43,.217,.228,.177,.02),(2.71,.146,.161,.132,.033),(2.94,.112,.123,.106,.046),
        (3.11,.138,.101,.077,.055),(3.226,.12,.061,.053,.059),(3.305,.008,.008,.008,.059))
ADULT = ((0,.004,.006,.004,-.022),(.022,.156,.086,.079,-.018),(.112,.284,.165,.131,-.015),
         (.287,.357,.233,.209,-.01),(.512,.406,.309,.258,.005),(.754,.427,.37,.313,.026),
         (1.02,.433,.385,.361,.034),(1.234,.418,.384,.369,.035),(1.49,.394,.361,.347,.024),
         (1.8,.333,.311,.303,.012),(2.12,.256,.238,.218,0.),(2.44,.172,.176,.151,0.),
         (2.76,.106,.118,.089,.021),(2.995,.086,.092,.068,.035),(3.116,.109,.073,.051,.045),
         (3.217,.116,.052,.035,.047),(3.31,.006,.006,.006,.045))


class Swimmer:
    """Nose is the origin. Rest direction of travel is -X, with the near side at -Y."""
    def __init__(self,adult=False,detail=2,parent=None,name=None,livery=None,seed=None):
        self.adult,self.detail = adult,detail
        self.livery=livery
        self.flecks_seed=seed if seed is not None else (681 if adult else 617)
        self.profile = ADULT if adult else CALF
        self.name = name or ('Atlas' if adult else 'Purl')
        self.root = pivot(self.name+' • position',parent=parent)
        self.floating = pivot(self.name+' • riding the swell',parent=self.root)
        self.mat = ocean_glaze(adult)
        self.ink = material('Sea • ink','09284a',.36,.19,.21)
        self.gold = material('Sea • threads','e99f4c',.32,.55,.22,emit=.26)
        self.pearl = material('Sea • pearl','e5f5dd',.29,.28,.35,emit=.2)
        self.glow = emissive(self.name+' • lights','ffe99c',2.8)
        self.beacons = emissive(self.name+' • cold stars','81f7ff',1.86)
        self.song = [emissive(self.name+' • melody '+str(i+1),
                          'fff2b4' if i!=3 else '8bffff',3.46 if adult or i!=3 else .021)
                     for i in range(4)]
        nt=self.song[3].node_tree
        if not nt.nodes.get('Enamel'):
            dark=node(nt,'BsdfPrincipled',-128,96,'Enamel')
            dark.inputs['Base Color'].default_value=rgba('09263b')
            dark.inputs['Roughness'].default_value=.314
            dark.inputs['Metallic'].default_value=.617
            dark.inputs['Coat Weight'].default_value=.231
            add=node(nt,'AddShader',217,316,'Lit from within')
            nt.links.new(dark.outputs[0],add.inputs[0])
            nt.links.new(nt.nodes['Light'].outputs[0],add.inputs[1])
            nt.nodes['Material Output'].location=(452,318)
            nt.links.new(add.outputs[0],nt.nodes['Material Output'].inputs[0])
        self.eyes = {}
        self.setup_rig()
        self.body()
        self.tail()
        for i in (-1,1):
            self.flipper(i)
        self.dorsal()
        self.feature()
        self.decorate()
        self.pose()

    def surface(self,x,t,extra=0.):
        w,h,l,c = hermite(x,self.profile)
        z = np.sin(t)
        cheek = .91 if self.adult else .955
        return np.stack(np.broadcast_arrays(x,
            -(w+extra)*np.cos(t)*(1.-.052*z),
            c+(np.where(z>=0,h,l)+extra)*np.sign(z)*np.abs(z)**cheek),axis=-1)

    def lip_angle(self,x):
        return -.17-.23*ease(np.asarray(x)/.53)+.204*ease((np.asarray(x)-.44)/.34)-.14*ease((np.asarray(x)-.78)/.48)

    def setup_rig(self):
        self.segments = [0.,.94,1.315,1.635,1.927,2.198,2.452,2.678,2.881,3.083,3.29,3.76]
        self.axial = [(a+b)*.5 for a,b in zip(self.segments,self.segments[1:])]
        self.axial[0] = .78
        self.tail_indices = list(range(len(self.axial)))
        self.arm_indices = {}
        bones = [((x,0,0),(y,0,0),None if i==0 else i-1,(0,0,1))
                 for i,(x,y) in enumerate(zip(self.segments,self.segments[1:]))]
        for side in (-1,1):
            self.arm_indices[side] = []
            for j in range(4):
                k = len(bones)
                self.arm_indices[side].append(k)
                a,b = self.fin_path(j/4,side)[0], self.fin_path((j+1)/4,side)[0]
                bones.append((a,b,1 if j==0 else k-1,(0,0,1)))
        self.arm=build_skeleton(self.name+' • swimming',self.floating,bones)

    def bind(self,ob,xyz):
        return skin(ob,self.arm,np.asarray(xyz).reshape(-1,3)[:,0],self.axial,self.tail_indices)

    def body(self):
        n,m = [(32,46),(64,100),(128,169),(176,224)][self.detail]
        u,t = np.meshgrid(np.linspace(0,1,m),np.arange(n)*tau/n,indexing='ij')
        # More stations in the forward third and at the fluke root.
        x = self.profile[-1][0]*(.42*u+.58*(.5-.5*np.cos(pi*u)))
        w,h,l,c = hermite(x,self.profile)
        z = np.sin(t)
        boundary = self.lip_angle(x)-.073*ease((x-.98)/1.2)
        underside = ease((boundary-z+.034)/.073)
        # Pleats run lengthwise and vanish behind the flippers.
        k = np.arctan2(np.cos(t),-np.sin(t))
        grooves = np.exp(-np.square(np.sin((k+.044*np.sin(x*3.))*17.)/.31))
        grooves *= ease((-z-.283)/.285)*ease(x/.23)*ease((2.36-x)/.64)
        v = self.surface(x,t,-grooves*.0049)
        deep,blue,edge = self.livery or (('0c1036','224472','4eacc2') if self.adult else ('142764','187ea9','61ded6'))
        field = .5+.148*np.sin(4*x+1.24*np.cos(3*t))+.085*np.cos(8*x+6*t)+.076*np.sin(17*x+3*t)
        factor = ease(.76-.64*z+.84*(field-.5))
        back = mix(color(deep),color(blue),factor[:,:,None])
        aqua = np.maximum(.72*ease((.17-z)/.5),ease((x-1.76)/1.87)*.67)
        back = mix(back,color(edge),aqua[:,:,None])
        throat = mix(color('fff0ca'),color('8bcacc'),(.62*grooves+(.13 if self.adult else .062))[:,:,None])
        pigment = mix(back,throat,underside[:,:,None])
        pulse = .056*underside+.029+.13*np.exp(-np.square((z-boundary)/.132))+.07*aqua
        ob = mesh(self.name+' • body',v.reshape(-1,3).tolist(),quads(n,m,caps=True,flip=True),self.mat,self.floating)
        self.hull=ob
        pigmentation(ob,pigment,pulse)
        self.bind(ob,v)

    def fin_path(self,u,side):
        t = np.asarray(u)
        shoulder = 1.097 if self.adult else 1.035
        wing = 1.155 if self.adult else .773
        sx = shoulder+(.37*t+.68*t*t)*(.96 if self.adult else .785)
        sy = side*((.344 if self.adult else .462)+wing*(t-.119*t**4))
        sz = (-.055 if self.adult else -.085)-.24*t-.09*np.sin(pi*t)+.061*t**4
        r = hermite(t,[(0.,.092),(.08,.155),(.22,.194),(.38,.19),(.6,.158),(.77,.118),
                       (.89,.077),(.97,.042),(1.,.005)])[0]
        if self.adult:
            r *= .821
        return np.stack([sx,sy,sz],axis=-1),r

    def flipper(self,side):
        n,m = (14,24) if self.detail==0 else (32,70)
        u,t = np.meshgrid(np.linspace(0,1,m),np.arange(n)*tau/n,indexing='ij')
        mid,r = self.fin_path(u,side)
        a = np.cos(t)
        scallop = 1.+.038*np.sin(tau*(8*u+.08))*np.sin(pi*u)*np.maximum(a,0.)
        v = mid+np.stack([r*a*scallop,-side*r*a*(.27+.38*u),r*(.348*np.sin(t)+.17*a*(1.-u))],axis=-1)
        base,tip=self.livery[1:] if self.livery else ('21527e' if self.adult else '207f9f','4de4df')
        blue = mix(color(base),color(tip),ease((u-.08)/.79)[:,:,None])
        pale = np.maximum(ease((.17-np.sin(t))/.42),ease((u-.81)/.17))
        pale = np.maximum(pale,.81*np.exp(-np.square((u-.73-.069*a)/.026)))
        veins = np.exp(-np.square(np.sin(15.*a+2.8*np.cos(u*3.))/.25))*ease((u-.21)/.36)
        cs = mix(blue,color('fff2cc'),pale[:,:,None])
        pulse = .06+.39*u**3+.2*pale*u+.29*veins+.87*np.exp(-np.square((u-.633-.089*a)/.016))
        ob = mesh(self.name+' • flipper '+str(side),v.reshape(-1,3).tolist(),quads(n,m,caps=True,flip=side>0),
                  self.mat,self.floating)
        pigmentation(ob,cs,pulse)
        skin(ob,self.arm,u,[0.,.145,.389,.652,.915],[1,*self.arm_indices[side]])

    def tail(self):
        n,m = (16,26) if self.detail==0 else (36,64)
        for side in (-1,1):
            u,t = np.meshgrid(np.linspace(0.,1,m),np.arange(n)*tau/n,indexing='ij')
            a = np.cos(t)
            # Two half-moons with a deep medial notch.
            leading = 2.992+.069*u+.383*u*u+.299*u**5
            trailing = 3.352+.205*np.sin(pi*u*.913)+.31*u**3+.061*u+.009*np.sin(u*tau*9.)*np.sin(pi*u)
            x = mix(leading,trailing,.5+.5*a)
            y = side*(u*(.929 if self.adult else .844)-.016)
            z = .038+.227*u**2-.09*np.sin(u*pi)+np.sin(t)*(.077*(1.-u)**.69+.004)+.048*a*np.sin(pi*u)
            v = np.stack([x,y,z],axis=2)
            line_light = np.exp(-np.square((u-.69-.092*a)/.034))+.47*np.exp(-np.square((u-.58-.084*a)/.022))
            pale = np.maximum(ease((.105-np.sin(t))/.45),ease((u-.734)/.24))
            pale = np.maximum(pale,.85*line_light)
            base,tip=self.livery[1:] if self.livery else ('164375','51d8dc')
            blue = mix(color(base),color(tip),u[:,:,None]**.61)
            pigment = mix(blue,color('fff0c4'),pale[:,:,None])
            ob = mesh(self.name+' • fluke '+str(side),v.reshape(-1,3).tolist(),quads(n,m,caps=True,flip=side>0),
                      self.mat,self.floating)
            pigmentation(ob,pigment,.11+.28*u+.29*pale)
            self.bind(ob,v)

    def dorsal(self):
        n,m = (12,20) if self.detail==0 else (24,36)
        u,t = np.meshgrid(np.linspace(0,1,m),np.arange(n)*tau/n,indexing='ij')
        h = .224 if self.adult else .324
        x = 2.011+u**1.85*.385+np.cos(t)*(.284*(1-u)**1.88+.004)
        y = np.sin(t)*(.072*(1-u)**.85+.002)
        z = h+u*(.118 if self.adult else .149)+.012*np.sin(u*tau*.85)-.099*np.cos(t)*(1-u)
        v = np.stack((x,y,z),axis=2)
        crest = mix(color('173361'),color('65d7e5'),u[:,:,None]**1.4)
        ob = mesh(self.name+' • dorsal',v.reshape(-1,3).tolist(),quads(n,m,caps=True),self.mat,self.floating)
        pigmentation(ob,crest,.052+.195*u**3)
        self.bind(ob,v)

    def feature(self):
        # A sweeping smile inset in the change of glaze. A short stitch at its ends.
        s = np.linspace(0.,1.,96)
        x = .00027+.80773*(.048*s+.952*s**1.94)
        angle = np.arcsin(self.lip_angle(x))
        points = self.surface(x,angle,.0027)
        taper = (.633+.367*ease(x/.062))*(1.-.87*s**6)
        path = [(*p,radius) for p,radius in zip(points,taper)]
        seam = [*reversed(path),(.00015,0,points[0][2],.632),*((a,-b,c,d) for a,b,c,d in path)]
        self.lip=line(self.name+' • smile',seam,.0077 if self.adult else .0125,self.ink,self.floating,sides=3)
        for s in (-1,1):
            xeye = .685 if self.adult else .53
            t = .073 if self.adult else .1
            px,py,pz = self.surface(xeye,t,.002)
            pos = (px,-(py+(.008 if self.adult else .012))*s,pz)
            rot = (-.095,0, (.142 if self.adult else .355)*s+(pi if s==1 else 0))
            if self.detail>0:
                self.eyes[s] = eye_socket(self.name+' • eye '+str(s),self.floating,pos,rot,
                                          .0575 if self.adult else .107,self.adult,self.detail)
            else:
                ball('Sea • distant eye',pos,.046 if self.adult else .081,self.ink,self.floating,n=14)
            # A fleck under each eye and two tiny pearls on the rostrum.
            if self.detail:
                d = .154 if self.adult else .135
                pts = []
                for u in np.linspace(-1,1,19):
                    p = self.surface(xeye+.123*u,-d+.071*u*u,.0047)
                    p[1] *= -s
                    pts.append((*p,.92-.85*u*u))
                line('Sea • freckle',pts,.0046 if self.adult else .0073,self.gold,self.floating)
            for j in range(3 if self.adult else 2):
                q = .138+j*.093
                p = self.surface(q,.57-.083*j,.0004)
                p[1] *= -s
                ball('Sea • rostrum',p,(.018,.014,.012),self.pearl,self.floating,n=14)
            if self.adult and self.detail>=2:
                # A line of light-sensitive pearl flecks runs up over the orbital ridge.
                rng=np.random.default_rng(421)
                for j in range(68):
                    a=rng.uniform(.114,pi+.284)
                    d=rng.uniform(.103,.226)
                    x=.685+d*np.cos(a)
                    angle=.073+2.019*d*np.sin(a)+.083*np.sin(21.*x)
                    p=self.surface(x,angle,.0023)
                    p[1]*=-s
                    r=rng.uniform(.00051,.00148)*(1.86 if j%7==0 else 1.)
                    ball('Atlas • pearl dust',p,(r*1.36,r*.629,r),
                         self.beacons if j%3==0 else self.gold if j%3==1 else self.pearl,self.floating,n=12)
        self.spout_point = self.surface(.744,pi*.5,.001)
        for side in (-1,1):
            ball('Sea • nostril',self.spout_point+np.array([0.,.032*side,0.]),
                 (.036,.014,.004),self.ink,self.floating,(0,0,.29*side),n=20)

    @cached_property
    def cushion(self):
        """The end of Purl's nose is soft. The cheek and its glazed line
        share a displacement field so the line stays seated under load.
        """
        keys=[]
        for obj in (self.hull,self.lip):
            obj.shape_key_add(name='Rest')
            shape=obj.shape_key_add(name='Nuzzle',from_mix=False)
            co=np.empty((len(shape.data),3),np.float32)
            shape.data.foreach_get('co',co.ravel())
            x,y,z=co.T
            r2=y*y+(z-.012)**2
            falloff=np.exp(-r2/.0262)*(1.-ease((x-.052)/.069))
            x+=.014*falloff
            shape.data.foreach_set('co',co.ravel())
            keys.append(shape)
        return keys

    def press(self,f,amount):
        for shape in self.cushion:
            key(shape,f,value=amount)

    def discs(self,entries,mat,sides=10,star=False,inlay=False):
        v,faces = [],[]
        for side,x,t,r,stretch in entries:
            center = self.surface(x,t)
            d = (self.surface(x+.001,t)-center)*1000
            across = (self.surface(x,t+.001)-center)*1000
            tangent = d/max(.0001,np.linalg.norm(d))
            across /= max(.0001,np.linalg.norm(across))
            normal = np.cross(tangent,across)
            center += normal*(.00397 if inlay else .00152)
            offset = len(v)
            center[1] *= -side
            normal[1] *= -side
            tangent[1] *= -side
            across[1] *= -side
            v.append(center+r*normal*(.246 if inlay else .081))
            for j in range(sides):
                a = tau*j/sides
                k = r*((.22 if j%2 else .55 if j%4 else 1.) if star else 1.)
                v.append(center+k*(stretch*cos(a)*tangent+sin(a)*across))
                faces.append((offset,offset+j+1,offset+(j+1)%sides+1))
        ob = mesh(self.name+(' • stars' if star else ' • spangle'),np.asarray(v).tolist(),faces,mat,self.floating,
                  smooth=not star)
        self.bind(ob,v)
        return ob

    def decorate(self):
        rng = np.random.default_rng(self.flecks_seed)
        spots = [[],[],[]]
        metal = []
        chips = [[] for j in range(5)]
        for side in (-1,1):
            N = [24,133,246,398][self.detail]*(2 if self.adult else 1)
            for j in range(N):
                x = rng.uniform(.186,3.016)
                t = rng.uniform(-.198,1.55)
                if x<.89 and t<.37:
                    continue
                if t>.47 and rng.random()<.42:
                    continue
                size = (.0025+.018*rng.random()**3)*min(1.,(3.55-x)*.94)
                if self.adult:
                    size *= .644
                spots[j%3].append((side,x,t,size,rng.uniform(.85,1.95)))
            # The upward leap and the falling step. A fourth point of light for home.
            constellation = ([(.874,.385,.043),(1.19,.664,.079),(1.44,.184,.053),
                              (1.742,.465,.092),(2.081,.233,.056),(2.356,.41,.032)] if not self.adult else
                             [(.85,.325,.032),(1.165,.684,.062),(1.445,.215,.037),
                              (1.756,.458,.064),(2.085,.228,.042),(2.36,.41,.027)])
            for index,(x,t,r) in enumerate(constellation):
                metal.append((side,x,t,r*1.23,1.))
                chips[min(4,index)].append((side,x,t,r*.87,1.))
            if self.detail:
                for (a,ta,ra),(b,tb,rb) in zip(constellation,constellation[1:]):
                    f=np.linspace(.0,1.,26)
                    xs = a+(b-a)*f
                    ts = ta+(tb-ta)*f
                    points = self.surface(xs,ts,.0019)
                    points[:,1] *= -side
                    w = (.0031 if self.adult else .0045)/np.maximum(.19,hermite(xs,self.profile)[0])
                    points2 = self.surface(xs,ts+w,.0019)
                    points2[:,1]*=-side
                    v=np.concatenate((points,points2))
                    faces=[(i,i+1,i+27,i+26) for i in range(25)]
                    ob=mesh(self.name+' • filigree',v.tolist(),faces,self.gold,self.floating)
                    self.bind(ob,v)
        # Reserve the fourth star's setting. The field of small luminous scales grows around it.
        x0,t0,r0=constellation[3]
        radius=float(hermite(x0,self.profile)[0])
        for dots,mat in zip(spots,(self.beacons,self.pearl,self.glow)):
            clear=[c for c in dots if (c[1]-x0)**2+((c[2]-t0)*radius)**2>(r0*1.51+c[3])**2]
            self.discs(clear,mat,(7,9,15,36)[self.detail])
        if self.detail>=2:
            self.setting(x0,t0,r0,radius)
        self.discs(metal,self.gold,16,True)
        self.constellation=[self.discs(points,mat,16,True,True)
                            for points,mat in zip(chips,[*self.song,self.glow])]

    def setting(self,x0,t0,r,radius):
        """Chased gold leaf around the silent note, bent to the surface like the enamel stars."""
        v,faces=[],[]
        def arc(a,b,inner,outer,steps):
            t=np.linspace(a,b,steps)
            rings=[]
            for rr in (inner,outer):
                x=x0+r*rr*np.cos(t)
                angle=t0+r*rr*np.sin(t)/radius
                rings.append(self.surface(x,angle,.0026))
            for side in (-1,1):
                k=len(v)
                pair=np.vstack(rings)
                pair[:,1]*=side
                v.extend(pair)
                faces.extend([(i,i+1,i+steps+1,i+steps) for i in range(k,k+steps-1)])
        for j in range(8):
            a=j*pi/4
            arc(a+.055,a+pi/4-.055,1.068,1.087,18)
            for i in range(1,6):
                t=a+pi*i/24
                d=.066 if i==3 else .029
                arc(t-.009,t+.009,1.155-d,1.155+d,2)
        ob=mesh(self.name+' • dial engraving',np.asarray(v).tolist(),faces,self.gold,self.floating)
        self.bind(ob,v)

    @staticmethod
    def articulate(joint,p):
        """Forward kinematics for attached lights, close-focus pulls and fin wake emission."""
        while joint is not None:
            space=joint.bone.matrix_local
            p=space@joint.matrix_basis@space.inverted()@p
            joint=joint.parent
        return p

    def landmark(self,index,side=-1):
        """The raised point of an inlaid star in armature space."""
        ob=self.constellation[index]
        v=ob.data.vertices[0 if side==-1 else 17]
        location=V((0.,0.,0.))
        for group in v.groups:
            joint=self.arm.pose.bones[ob.vertex_groups[group.group].name]
            location+=self.articulate(joint,v.co)*group.weight
        return location

    def pose(self,phase=0.,push=.82,bank=0.,spread=.25,twist=0.,open_eye=1.,glance=(0.,0.),chime=0.,
             frame=None,steering=None,stroke=None):
        def apply(ob,**kw):
            if frame is not None:
                key(ob,frame,**kw)
            else:
                for k,v in kw.items():
                    setattr(ob,k,v)
        bones=self.arm.pose.bones
        def bend(i,r):
            if stroke and i in stroke:
                r=tuple(a+b for a,b in zip(r,stroke[i],strict=True))
            apply(bones[i],rotation_euler=r)
        for i in self.tail_indices[1:]:
            u = self.axial[i]/3.42
            # Axial bones stretch along local Y. The lateral stroke is deliberately restrained.
            a = phase-4.96*u
            k = (.039+.138*(i/10.)**1.12)
            if i>=9:
                k *= 1.34
            r = (k*push*sin(a)+twist*.042,
                 .024*bank*sin(phase-2.7*u),.043*bank+.038*push*cos(a-.15))
            if steering is not None:
                r=(steering[i-1]@Euler(r).to_quaternion()).to_euler('XYZ')
            bend(i,r)
        for side,indices in self.arm_indices.items():
            for j,i in enumerate(indices):
                w = phase-1.28-j*.43+side*.19
                if j==0:
                    r = (.27*push*sin(w)+.46*spread+side*.255*bank,
                         side*(.24+.191*cos(w)),side*(-.26*spread+.125*cos(w)))
                else:
                    r = (.105*push*sin(w)+.052*spread+side*.034*bank,
                         side*.038*cos(w),side*.048*cos(w+.71))
                bend(i,r)
        for side,(lid,look) in self.eyes.items():
            k = max(0.,float(open_eye))
            lid.set(k,frame)
            apply(look,location=(-side*.114*glance[0],-.119,.13*glance[1]))
        for mat,base,amp in [(self.glow,2.43,15.),(self.beacons,1.28,5.67)]:
            value = mat.node_tree.nodes['Light'].inputs['Strength']
            apply(value,default_value=base+amp*chime)
