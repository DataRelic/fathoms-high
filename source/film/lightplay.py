"""Music made visible. Modelled wave fronts, light filaments, seed stars and airborne spray.
All movement is baked to ordinary object animation or editable native mesh shape keys.
"""
from atelier import *
from timing import *
from mathutils import Matrix


def light_thread(name,tint,intensity):
    """Light without a solid silhouette. Scene-linear even at zero alpha in the EXR."""
    mat=emissive(name,tint,intensity)
    mat['Filament']=True
    tree=mat.node_tree
    if not tree.nodes.get('Photons'):
        dial=node(tree,'Value',-447,535,'Brightness')
        dial.outputs[0].default_value=intensity
        tree.links.new(dial.outputs[0],tree.nodes['Light'].inputs['Strength'])
        plus=node(tree,'AddShader',128,317,'Photons')
        clear=node(tree,'BsdfTransparent',-112,85,'Clear')
        tree.nodes['Material Output'].location=(395,318)
        tree.links.new(tree.nodes['Light'].outputs[0],plus.inputs[0])
        tree.links.new(clear.outputs[0],plus.inputs[1])
        tree.links.new(plus.outputs[0],tree.nodes['Material Output'].inputs[0])
    return mat


def no_shadow(ob):
    ob.visible_shadow=False
    ob.visible_diffuse=False
    ob.visible_transmission=False
    return ob


def magnitude(mat):
    return mat.node_tree.nodes['Brightness'].outputs[0]


def shape_film(ob,frames,coordinates,linear=False):
    """Interpolated geometry caches for coherent light trails. Has no external runtime."""
    base=ob.shape_key_add(name='Rest')
    base.interpolation='KEY_LINEAR'
    for j,f in enumerate(frames):
        k=ob.shape_key_add(name='Frame %04d'%f,from_mix=False)
        array=np.asarray(coordinates(f),dtype=np.float32).reshape(-1,3)
        if len(array)!=len(k.data):
            raise ValueError('Topology changed for '+ob.name)
        k.data.foreach_set('co',np.ascontiguousarray(array).ravel())
        if j>0:
            key(k,frames[j-1],value=0.)
        key(k,f,value=1.)
        if j<len(frames)-1:
            key(k,frames[j+1],value=0.)
    # Each pair is a partition of unity. No repeated ease at each sample.
    action=ob.data.shape_keys.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:
                        pt.interpolation='LINEAR'
    ob.active_shape_key_index=0
    return ob


def coverage(first,last,step):
    frames=list(range(int(first),int(last)+1,step))
    if frames[-1]!=int(last):
        frames.append(int(last))
    return frames


class Ripple:
    """The little filigree that comes off the rim of a horn, in a plane normal to travel."""
    def __init__(self,name,start,origin,axis,seed=17,life=58.,velocity=.459,
                 radius=.766,spread=.133,hue='ffc34f',energy=1.,parent=None,rich=True,drift=ZERO):
        self.start,self.origin,self.axis=start,V(origin),V(axis).normalized()
        self.life,self.velocity,self.radius,self.spread,self.energy=life,velocity,radius,spread,energy
        self.drift=V(drift)
        self.frame=pivot(name,origin,parent,self.axis.to_track_quat('Z','Y'))
        self.ring=pivot(name+' • crest',parent=self.frame)
        rng=np.random.default_rng(seed)
        self.twist=rng.uniform(.446,1.48)*(-1 if seed%2 else 1)
        ma=light_thread(name+' • filament',hue,1.)
        self.fire=magnitude(ma)
        def circle(a,offset,kind):
            q=a*6.+.643*seed
            r=1.+offset+.0093*sin(q)+.004*sin(a*17.)+.0062*sin(a*4.49+cos(a))
            z=.014*cos(a*8.1+seed)-offset*.433
            if kind:
                r+=.019*cos(a*3.+kind*.73)
                z+=.061*sin(2*a+seed*.56)-.047*kind
            return r*cos(a),r*sin(a),z
        full=[]
        for j in range(192):
            a=tau*j/192.
            full.append((*circle(a,0.,0),.726+.261*cos(4*a+.31)+.274*sin(7*a+seed)))
        no_shadow(line(name+' • running edge',full,.00473,ma,self.ring,closed=True,sides=1))
        if rich:
            paths=[]
            for i in range(11):
                low=rng.uniform(0.,tau)
                high=low+rng.uniform(.51,2.61)
                r=rng.uniform(-.12,.074)
                seq=[]
                for t in np.linspace(0.,1.,62):
                    a=low+(high-low)*t
                    seq.append((*circle(a,r,i%3+1),.733*max(.001,sin(pi*t))**.69))
                paths.append(seq)
            no_shadow(strokes(name+' • ghost rings',paths,.00316,ma,self.ring,sides=1))
        debris=[]
        for i in range(318 if rich else 91):
            a=rng.uniform(0.,tau)
            d=rng.normal(0.,.051 if i%3 else .139)
            x,y,z=circle(a,d,0)
            debris.append((x,y,z-rng.exponential(.077),rng.uniform(.00103,.00781)*(1.4 if i%47==1 else 1.)))
        no_shadow(flecks(name+' • spray',debris,ma,self.ring,n=5,m=2,aspect=(1.,1.,1.53)))
        for j in range(7 if rich else 3):
            angle=tau*(j+rng.uniform(-.21,.21))/7.
            p=circle(angle,rng.uniform(-.013,.013),0)
            no_shadow(flat_star(name+' • light',p,rng.uniform(.023,.056),.001,ma,self.ring,
                                (0.,0.,angle),arms=4,indent=.184,bevel=0.))

    def animate(self,first,last):
        frames=coverage(max(first,int(self.start-4)),min(last,int(self.start+self.life+4)),2)
        for f in frames:
            self.pose(f)
        return self

    def pose(self,f):
        t=f-self.start
        u=clamp(t/self.life)
        d=self.velocity*max(-1.,t)
        r=self.radius+self.spread*max(-1.,t)
        k=pulse(f,self.start-1.75,self.start+1.22,self.start+self.life*.33,self.start+self.life)
        v=V((0,0,d))+self.drift*(u*u)
        key(self.ring,f,location=v,scale=(r,r,r*.79),rotation_euler=(0.,0.,self.twist*u))
        key(self.fire,f,default_value=self.energy*k*(1.11+4.79*exp(-u*3.1)))


def sprinkle(name,frames,birth,life,pos,vel,radius,acceleration=(0.,0.,-.004),swirl=.0,seed=36,
             tints=('fff0a3','fdb15f','62f6ff'),power=7.41,parent=None,shape=ONE):
    """Ballistic spray with drag, velocity-aligned diffraction and phase-scrambled scintillation."""
    count=len(birth)
    points=np.array([(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)],dtype=float)
    points*=np.asarray(shape)
    facets=np.array([(j,(j+1)%4,4) for j in range(4)]+[((j+1)%4,j,5) for j in range(4)])
    faces=facets[None,:,:]+6*np.arange(count)[:,None,None]
    rng=np.random.default_rng(seed)
    mats=[light_thread('Spray • '+t+' · '+str(power),t,power) for t in tints]
    ids=np.repeat(rng.choice(len(mats),size=count),len(facets))
    birth=np.asarray(birth).reshape(-1,1)
    life=np.broadcast_to(np.asarray(life).reshape(-1,1),(count,1))
    xyz=np.asarray(pos)
    velocity=np.asarray(vel)
    radii=np.asarray(radius).reshape(-1,1)
    grav=np.asarray(acceleration)
    phase=rng.uniform(0.,tau,size=(count,1))
    spin=rng.uniform(.093,.473,size=(count,1))
    def pose(f):
        dt=np.clip(f-birth,0.,life)
        u=dt/life
        burst=np.maximum(0.,np.minimum(1.,u*9.7))*(1.-u**1.51)
        flicker=.77+.23*np.cos(spin*f+phase)
        size=np.maximum(1.e-7,radii*burst*flicker)
        at=xyz+velocity*(1.-np.exp(-dt*.019))/.019+grav*.5*dt**2
        if swirl:
            a=phase+dt*spin*.42
            at+=swirl*u*np.column_stack([np.sin(a),np.cos(a),np.sin(a*1.49)])
        return (at[:,None,:]+size[:,:,None]*points[None,:,:]).reshape(-1,3)
    ob=mesh(name,pose(frames[0]).tolist(),faces.reshape(-1,3).tolist(),mats,parent,
            smooth=False,material_indices=ids.tolist())
    no_shadow(ob)
    return shape_film(ob,frames,pose)


def burst(name,start,origin,direction,first,last,seed=789,size=.8,count=110,speed=.118,
          gravity=.0048,spread=.64,life=31.,emit=5.,**options):
    rng=np.random.default_rng(seed)
    axis=np.array(V(direction).normalized())
    v=axis+rng.normal(size=(count,3))*spread
    v/=np.linalg.norm(v,axis=1,keepdims=True)
    velocity=v*rng.uniform(.48,1.56,(count,1))*speed
    parents=np.array(origin)+rng.normal(size=(count,3))*size*.038
    r=(.006+.027*rng.random(count)**2.1)*size
    b=start+rng.uniform(0.,emit,count)
    lives=life*rng.uniform(.49,1.18,count)
    frames=coverage(max(first,int(start-3)),min(last,int(start+emit+life*1.18+3.)),2)
    return sprinkle(name,frames,b,lives,parents,velocity,r,acceleration=(0.,0.,-gravity),
                    swirl=size*.16,seed=seed,**options)


def light_ball(name,radius,tint='ffe8a4',power=6.5,parent=None,bulb=0.):
    """A moving point of light with a chased brass glint."""
    m=emissive(name+' • flame',tint,power)
    center=pivot(name,parent=parent)
    no_shadow(ball(name+' • heart',ZERO,radius*.29,m,center,n=20))
    for rot in ((pi/2,0,0),(0,pi/2,0),(0,0,pi/4.)):
        no_shadow(flat_star(name+' • ray',ZERO,radius,radius*.037,m,center,rot,arms=8,indent=.156,bevel=0.))
    if bulb:
        light(name+' • spill',ZERO,tint,bulb,radius*1.31,kind='POINT',parent=center)
    return center


def bubble_material():
    old=bpy.data.materials.get('Glass • a breath')
    if old:
        return old
    mat=material('Glass • a breath','a0eefa',.122,.477,.53,emit=.789,tint='78e8ff',spec=.55)
    mat['Thin glass']=True
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.location=(61,243)
    bs.inputs['Thin Film Thickness'].default_value=447.
    bs.inputs['Thin Film IOR'].default_value=1.333
    face=node(nt,'LayerWeight',-1398,491,'Film')
    face.inputs['Blend'].default_value=.483
    wave=node(nt,'TexNoise',-1428,46,'Eddies',Scale=2.775,Detail=2.74,Roughness=.54,Distortion=.894)
    mul=node(nt,'Math',-1208,142,'Fold')
    mul.operation='MULTIPLY'
    mul.inputs[1].default_value=.24
    nt.links.new(wave.outputs[0],mul.inputs[0])
    add=node(nt,'Math',-1014,324,'Thickness')
    add.operation='ADD'
    nt.links.new(face.outputs['Facing'],add.inputs[0])
    nt.links.new(mul.outputs[0],add.inputs[1])
    hue=ramp(nt,add.outputs[0],[(0.,'1e527a'),(.179,'2063ba'),(.368,'7afff3'),(.512,'4087e4'),
             (.676,'c98bfc'),(.804,'ffd082'),(.917,'7cffff'),(.99,'ffefa7')],-708,242)
    nt.links.new(hue,bs.inputs['Base Color'])
    nt.links.new(hue,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=1.264
    weight=ramp(nt,face.outputs['Facing'],[(0.,(.029,)*3),(.368,(.088,)*3),
                 (.704,(.189,)*3),(.838,(.371,)*3),(.974,(.974,)*3)],-652,688)
    clear=node(nt,'BsdfTransparent',85,528,'Air')
    mix=node(nt,'MixShader',363,301,'Soap film')
    nt.links.new(weight,mix.inputs[0])
    nt.links.new(clear.outputs[0],mix.inputs[1])
    nt.links.new(bs.outputs[0],mix.inputs[2])
    out=nt.nodes['Material Output']
    out.location=(594,299)
    nt.links.new(mix.outputs[0],out.inputs[0])
    return mat


def single_bubble(name):
    g=pivot(name)
    soap=bubble_material()
    pearl=emissive('Bubble • pinlight','fbffed',3.786)
    no_shadow(ball('Bubble • iridescence',ZERO,1.,soap,g,n=56))
    for low,high,r,width in [(.67,1.348,.829,.0254),(3.881,4.53,.906,.013)]:
        arc=[]
        for s in np.linspace(0.,1.,33):
            angle=(1.-s)*low+s*high
            arc.append((-r*cos(angle),-sqrt(1.-r*r),r*sin(angle),.963*sin(s*pi)+.01))
        no_shadow(line('Bubble • highlight',arc,width,pearl,g,sides=2))
    no_shadow(ball('Bubble • pinprick',(-.419,-.716,.559),.047,pearl,g,n=16))
    no_shadow(ball('Bubble • double',(-.598,-.759,.282),.082,pearl,g,n=16))
    return g


def bubbles(name,start,origin,first,last,seed,count=17,scale=1.,life=55.,span=29.,direction=ZERO,
            burst=False,gust=None,scatter=ZERO):
    rng=np.random.default_rng(seed)
    mat=bubble_material()
    pearl=emissive('Glass • reflection','ffefcf',4.13)
    white=emissive('Glass • silver pin','7df7ff',2.62)
    with collection(name+' • film',False) as globe:
        no_shadow(ball('Bubble • iridescence',ZERO,1.,mat,n=48))
        for a,b in [(.61,1.1),(3.718,4.413)]:
            arc=[]
            for s in np.linspace(0.,1.,21):
                angle=(1.-s)*a+s*b
                r=.872 if a<2. else .951
                arc.append((-r*cos(angle),-sqrt(1.-r*r),r*sin(angle),.963*sin(s*pi)+.01))
            no_shadow(line('Bubble • highlight',arc,.025 if a<2. else .012,
                    pearl if a<2. else white,sides=2))
        no_shadow(ball('Bubble • shine',(-.354,-.529,.777),.047,pearl,n=16))
        no_shadow(ball('Bubble • shine',(-.617,-.67,.391),.083,pearl,n=16))
    for i in range(count):
        t=start+rng.random()*span
        if i<3:
            t=start+[0.,span*.327,span*.796][i]
        duration=life*rng.uniform(.54,1.31)
        dt_end=t+duration
        if t>last or dt_end<first:
            continue
        r=scale*([.327,.424,.312][i] if i<3 else rng.uniform(.063,.293))
        seed_pos=V(origin)+scale*V((rng.normal()*.748,rng.normal()*.569,rng.normal()*.207))
        breeze=V(direction)+scale*V((rng.normal()*.014,rng.normal()*.013,rng.uniform(.075,.116)))
        if burst:
            breeze+=V((rng.normal()*.057,rng.normal()*.046,rng.uniform(.041,.138)))*scale
        if scatter!=ZERO:
            breeze+=V(rng.normal(size=3)*np.asarray(scatter))
        v=rng.uniform(.681,1.27)
        phase=rng.uniform(0,tau)
        hoist=instance(name+' • '+str(i),globe,seed_pos,scale=.001)
        for f in coverage(max(first,int(t-3)),min(last,int(dt_end+4)),2):
            dt=clamp(f-t,0.,duration+1.)
            bob=V((sin(.13*dt+phase)*.197,cos(.097*dt+phase)*.254,.067*sin(.214*dt+phase)))
            point=seed_pos+breeze*dt+scale*bob
            if gust is not None:
                point+=V(gust(f))
            size=max(.0001,r*pulse(f,t-1,t+5.,dt_end-3.,dt_end))
            squash=.052*sin(.417*v*dt+phase)
            key(hoist,f,location=point,scale=(size*(1.+squash),size,size*(1.-.829*squash)),
                rotation_euler=(.144*sin(dt*.064),.163*cos(phase+dt*.109),.126*sin(phase+dt*.081)))


def fin_tip(whale,side):
    """Forward kinematics at the last primary, before Blender evaluates the shot."""
    joint=whale.arm.pose.bones[whale.arm_indices[side][-1]]
    p=V(whale.fin_path(1.,side)[0])
    return transform(whale.arm)@whale.articulate(joint,p)


def normalize_rows(a):
    return a/np.maximum(1.e-9,np.linalg.norm(a,axis=-1,keepdims=True))


def path_bases(path):
    """A discrete rotation-minimising frame for swept, tapered wakes including vertical loops."""
    d=normalize_rows(np.gradient(path,axis=0))
    for i in range(len(d)):
        if np.linalg.norm(d[i])<.8:
            d[i]=d[i-1] if i else (1.,0.,0.)
    n=np.zeros_like(d)
    n[0]=np.eye(3)[np.argmin(np.abs(d[0]))]
    for i in range(len(d)):
        last=n[i-1] if i else n[0]
        axis=d[i]+d[i-1] if i else d[0]
        x=last-axis*(2*np.dot(axis,last)/max(np.dot(axis,axis),1.e-7))
        x-=d[i]*np.dot(d[i],x)
        n[i]=x/max(1.e-9,np.linalg.norm(x))
    return n,np.cross(d,n)


def wake(name,path,life=21.,size=1.,power=4.8,tints=('9ffbff','fff8b8'),seed=418,
         first=None,last=None,drift=(0.,0.,.0027),count=134,strands=2,step=2,spacing=1.,
         braid=1.,dust=.83,duration=1.):
    """Thin pointed threads of light shed by a moving object. path maps birth frame to position.
    Time in frames, space in metres. The light is advected after it leaves the surface."""
    stamps=sorted(path)
    birth,end=stamps[0],stamps[-1]
    first=int(birth-2) if first is None else max(int(birth-3),first)
    last=int(end+life+3) if last is None else min(int(end+life+3),last)
    if last<=first:
        return
    rng=np.random.default_rng(seed)
    frames=coverage(first,last,step)
    track=Track(*[(a,*path[a]) for a in stamps],free=True)
    times=np.linspace(birth,end,max(4,int((end-birth)/spacing)+1))
    line_path=np.array([track(a) for a in times])
    e1,e2=path_bases(line_path)
    c=np.asarray(drift)
    def smoothstep(a,b,t):
        v=np.clip((t-a)/(b-a),0.,1.)
        return (3.-2.*v)*v*v
    # Each ring represents a fixed age. A trail with zero radius stretching
    # into the future still rasterises after motion and float quantisation.
    # A travelling window also keeps the animation cost independent of shot length.
    n=5
    age=np.linspace(life,0.,max(5,int(np.ceil(life/spacing))+1))
    tube=quads(n,len(age))
    hoop=np.arange(n)*tau/n
    frame=(np.cos(hoop)[None,:,None]*e1[:,None,:]+np.sin(hoop)[None,:,None]*e2[:,None,:])
    for strand in range(strands):
        phase=rng.uniform(0.,tau)
        angle=rng.uniform(.104,.285)
        gain=1. if strand==0 else rng.uniform(.362,.701)
        mat=light_thread('Wake • '+tints[strand%len(tints)]+' · '+str(power),tints[strand%len(tints)],power)
        def points(f):
            born=f-age
            t=np.clip(born,birth,end)
            x=(len(times)-1)*(t-birth)/(end-birth)
            j=np.minimum(np.floor(x).astype(int),len(times)-2)
            a=x-j
            def at(values):
                w=a.reshape((-1,)+(1,)*(values.ndim-1))
                return values[j]*(1.-w)+values[j+1]*w
            dt=np.clip(f-t,0.,life)
            u=dt/life
            phase_at=phase+t*angle-.034*dt
            spread=(.039+.014*strand)*size*braid*(.62+.77*u+.27*np.sin(t*.119))*(strand+.477)
            lo=np.sin(phase_at)*spread
            hi=np.cos(phase_at*.89)*spread
            m=at(line_path)+dt[:,None]*c+(1.-(1.-u)**4)[:,None]*(lo[:,None]*at(e1)+hi[:,None]*at(e2))
            k=smoothstep(birth,birth+min(6.,life*.28),t)*smoothstep(end,end-min(5.,life*.22),t)
            taper=(1.-u**.784)*(.921+.079*np.sin(phase_at*1.9))
            w=(.0093*size*gain*k*taper)
            return (m[:,None,:]+at(frame)*w[:,None,None]).reshape(-1,3)
        ob=no_shadow(mesh(name+' • silk '+str(strand),points(frames[0]).tolist(),tube,mat))
        shape_film(ob,frames,points)
    if not count:
        return
    b=rng.uniform(birth,end,count)
    k=rng.normal(size=(count,3))
    v=c+k*(.239/life*size*dust)
    p=np.array([track(t) for t in b])+rng.normal(size=(count,3))*.022*size*dust
    r=(.005+.027*rng.random(count)**2.8)*size
    lifetime=rng.uniform(.38,1.146,count)*life*duration
    sprinkle(name+' • spindrift',coverage(first,min(int(end+life*1.2*duration)+4,
             last+int(life*.21*duration)),step),b,lifetime,p,v,r,acceleration=(0.,0.,-.141*size/life**2),
             swirl=.078*size*dust,seed=seed+44,tints=tints,power=power*1.644)
