"""Compass rose. Each light is a swimming goldfin. The three choirs leave the
well of cloud around the lighthouse, rise clear of the migration and catch the
downbeat together. The outer fish read as the bezel of the keeper's enamel pin.
"""
from performance import *
from mathutils.kdtree import KDTree
from shoal import School, BOW, face
from lightplay import coverage,no_shadow
from reels.migration import above
from reels.watch_again import macro
import inlay
from cues import events

# Same 16 vertices, in the same proportions, as the stamped star on the cap.
LEVEL=84.2
FOLD=round(frame(112))
CUT=round(frame(113))
TILT=.1002
HARP=np.array([n.start for n in events('hp') if frame(111,5.4)<n.start<CUT])


def in_the_air(radius,y,altitude):
    """Match the angles subtended by each layer of the curved pin.

    The outgoing camera is looking down from above the migration. Each file
    of fish has its own depth. Reverse project the corresponding stroke in
    the incoming macro lens to the file's altitude, using the shared gate.
    """
    lens,distance=macro(CUT)
    position,_,_,wide=above(CUT-1)
    on_gate=radius*lens/(distance/inlay.SCALE + y-inlay.LIGHT_Y)
    return on_gate*(position.z-LEVEL-altitude)/wide


RADIUS=in_the_air(inlay.LIGHT,inlay.LIGHT_Y,1.2)
BRASS=in_the_air(inlay.GOLD,inlay.GILT_Y,1.2)
GALLERY=in_the_air(inlay.RIM,0.,-4.35)
THREAD=in_the_air(inlay.PIPE,inlay.PIPE_Y,-.68)
EDGE=in_the_air(inlay.EDGE,inlay.enamel(inlay.EDGE)-.00018,-2.76)
PEARL=in_the_air(inlay.PEARL,inlay.enamel(inlay.PEARL)-.000611,-2.76)
MARKS=np.array([in_the_air(inlay.start(i),inlay.enamel(inlay.start(i))-.00018,-2.76)
                for i in range(inlay.MINUTES)])


def ease(t):
    u=np.clip(t,0.,1.)
    return u*u*(3.-2.*u)


def between(a,b,t):
    return a+(b-a)*t


def polar(angle,r):
    return r*np.exp(angle*1j)


def bearing(f):
    # One spiral turn resolves into a nearly stationary compass at the edit.
    return act(f,(4677,-2.616),(4711,-2.126),(4742,-1.231),(4771,-.645),
               (4795,-.208),(4814,-.006),(4840,.076),(4859,TILT))


def light_from_below(f):
    # The bell at 4808 lights a second travelling wave. The fish are already
    # approaching their marks when their reflected light becomes visible.
    rise=smooth(4786,4804,f)
    chime=thump(f,FOLD,7.14,19.34)
    return (smooth(4736,4791,f),bearing(f),rise,.208+.872*chime)


points=np.array([polar(j*pi/8,RADIUS*inlay.arm(j)) for j in range(17)])
segments=np.abs(np.diff(points))
knots=np.r_[0.,np.cumsum(segments)]/np.sum(segments)


def around(u):
    """Arc-length parameter, slightly rounded at the tips to keep the fins turning."""
    t=u%1.
    d=.0018
    return (.25*np.interp((t-d)%1.,knots,points)+.5*np.interp(t,knots,points)+
            .25*np.interp((t+d)%1.,knots,points))


def casting(tag,shell,leaf,glitter,values,first,last):
    """Three-dimensional castings for distant fish. Four movable solids, one
    draw per piece. Here the eyes subtend less than a quarter of a pixel.
    """
    mats=[]
    for name,col,level in zip(('back','wings','belly'),(shell,leaf,glitter),values):
        m=emissive('Luminous goldfin • '+tag+' • '+name,col,level)
        m['Illuminated inlay']=True
        nt=m.node_tree
        hue=nt.nodes['Light']
        # Different polished surfaces catch different fractions of the light.
        identity=node(nt,'ObjectInfo',-997,76,'Casting')
        fraction=node(nt,'Math',-764,143,'A glint')
        fraction.operation='POWER'
        nt.links.new(identity.outputs['Random'],fraction.inputs[0])
        fraction.inputs[1].default_value=5.16
        amount=node(nt,'Math',-527,143,'Foil')
        amount.operation='MULTIPLY_ADD'
        amount.inputs[1].default_value=2.728
        amount.inputs[2].default_value=.671
        nt.links.new(fraction.outputs[0],amount.inputs[0])
        heat=node(nt,'Math',-299,143,'Resonance')
        heat.operation='MULTIPLY'
        nt.links.new(amount.outputs[0],heat.inputs[0])
        nt.links.new(heat.outputs[0],hue.inputs['Strength'])
        for f in range(first,last+1):
            rise=smooth(4703,4764,f)
            accent=.37*sing(f,'ch',2.47,14.,.361)+.536*thump(f,4808,6.,16.)
            tone=(.306+.507*rise+.236*smooth(4771,4812,f)+accent)
            key(heat.inputs[1],f,default_value=level*tone)
        mats.append(m)
    n=8
    with collection('Star • '+tag+' • body',False) as body:
        x,t=np.meshgrid(np.array([a[0] for a in BOW]),np.arange(n)*tau/n,indexing='ij')
        xyz=face(x,t).reshape(-1,3)
        ids=([1,0,0,1,2,2,2,2]*(len(BOW)-1))+[0,2]
        no_shadow(mesh(tag+' • body',xyz.tolist(),quads(n,len(BOW),caps=True),mats,material_indices=ids))
    with collection('Star • '+tag+' • tail',False) as aft:
        v=[(-.025,0.,0.),(-.277,.009,-.206),(-.21,-.017,.155),
           (-.127,-.006,-.083),(-.082,.019,.047),(.031,0.,.035),(.031,0.,-.035)]
        no_shadow(mesh(tag+' • tail',v,[(0,1,3),(0,4,2),(0,3,4),(3,6,5,4)],mats,
                       material_indices=[2,2,0,1]))
    wings=[]
    for s in (-1,1):
        with collection('Star • '+tag+' • wing '+str(s),False) as wing:
            v=[(-.036,0.,-.009),(.014,0.,.019),(-.027,.181*s,.043),
               (-.139,.287*s,.074),(-.383,.332*s,.123),(-.314,.238*s,.038),
               (-.223,.119*s,-.017),(-.098,.067*s,-.005),(-.134,.156*s,.044)]
            no_shadow(mesh(tag+' • vanes',v,[(0,1,2,8,7),(2,3,4,8),(8,4,5,6),(6,7,8)],
                           mats,material_indices=[0,2,1,1]))
        wings.append(wing)
    return (body,aft,*wings)


class Flight:
    def __init__(self,count,seed,kind):
        rng=np.random.default_rng(seed)
        self.kind=kind
        self.n=count
        self.s=(np.arange(count)+rng.random(count))/count
        self.b=rng.uniform(-1.,1.,count)
        self.depth=rng.normal(0.,1.,count).clip(-2.217,2.217)
        self.lag=rng.random(count)
        self.mass=rng.random(count)
        self.phase=rng.random(count)*tau
        self.v=rng.random(count)*.35+.8
        self.phi=rng.random(count)*tau
        self.delta=rng.normal(0.,1.,count)
        self.v0=rng.uniform(-.042,.042,count)
        # Eight helical updrafts. Different arrival times leave gaps between waves.
        self.t0=4687.+self.lag*34.21+(kind%3)*3.41+(5.77 if kind==2 else 0.)
        self.spread=(14.+rng.random(count)*17.33)+self.b*1.21
        self.scale=rng.uniform(.756,1.36,count)

    def run(self,f):
        t=f-FOLD
        s=self.s
        wave=self.phase+f*self.v*.074
        # Two complete currents trace the rim. A pair of close schools swim in
        # opposite directions along the inner fold and the tips of each point.
        if self.kind==0:
            u=s+t*(.00089+.00011*self.v)
            loop=around(u)
            # The gold edge peels outwards from the luminous inner star.
            opening=ease((f-FOLD+1.-self.lag*5.4)/29.)
            p=loop*(1.+.0121*self.depth+opening*(BRASS/RADIUS-1.))
            p+=polar(wave,.481)+polar(self.phi,1.537*self.delta)
            z=1.789*self.depth+.692*np.sin(wave)+1.2
            size=1.217
        elif self.kind==1:
            u=s+t*(.001126+.00023*self.v)
            inner=.103+.853*np.sqrt(self.mass)
            p=around(u)*inner+polar(wave,.673)+polar(self.phi,.827*self.delta)
            z=5.7*(1.-inner)+2.063*self.depth+.813*np.cos(wave)
            size=1.043
        elif self.kind==2:
            # The raised facets are made of long files swimming toward each tip.
            j=np.floor(s*16.).astype(int)
            end=points[j]
            d=1.-np.abs(((16.*s+t*.009*self.v)%2.)-1.)
            p=end*d+polar(self.phi,.586*self.delta)+polar(wave,.816)
            z=6.72*(1.-d)+1.234*self.depth+.428*np.sin(wave)
            size=.96
        elif self.kind==3:
            u=s+t*.001698*self.v
            core=GALLERY-2.12*np.sin(tau*(u*12.+.012*t))
            p=polar(tau*u,core+1.704*self.delta)
            z=-4.35+1.59*self.depth+1.845*np.sin(11.*tau*u+t*.049)
            size=1.227
        elif self.kind==4:
            u=s-t*.001087*self.v
            core=THREAD+1.841*np.sin(tau*(u*8.-.011*t))
            p=polar(tau*u,core+1.523*self.delta)
            z=-.68+1.28*self.depth+.749*np.sin(8.*tau*u+t*.161)
            size=1.047
        else:
            # Four opposing marks answer each pluck, including the pickup.
            # The large stops curl around a pearl instead of a line.
            assert len(HARP)*4==inlay.MINUTES
            j=np.floor(inlay.MINUTES*s).astype(int)
            d=1.-np.abs((s*inlay.MINUTES+t*.0213)%2.-1.)
            delay=f-HARP[(-j)%len(HARP)]
            note=ease((delay+3.9)/3.9)*ease((6.94-delay)/6.94)
            close=ease((delay+6.8)/12.24)
            r=between(EDGE,MARKS[j],d)
            pearl=(j%6==0)&(self.lag<.61)
            r=np.where(pearl,PEARL+1.79*self.b,r)
            r+=7.27*(1.-close)-3.04*note
            a=tau*j/inlay.MINUTES+(.0047+.0021*(1.-close))*self.delta
            a+=np.where(pearl,.013*np.sin(self.phi),0.)
            p=polar(a,r)
            z=.511*self.depth+.311*np.sin(wave)-2.76+3.18*note
            size=.965+.394*note
        early=1. if self.kind in (3,4) else 0.
        until=ease((f-4744.-self.lag*16.+10.1*early)/(49.4-7.*early))
        spin=bearing(f)
        # Read as elemental bands in the distance, splitting into separate fish
        # as the lens gets over the lighthouse.
        end=p*np.exp(1j*spin)
        lift=ease((f-self.t0)/45.)
        spread=ease((f-self.t0-18.)/53.)
        sector=np.floor(8.*s+.5)/8.
        a0=sector*tau+.21*(s-sector)*tau+spin
        delta=self.b*8.41+5.29*np.sin(self.phase+t*.047)
        loose=76.+self.kind*12.1+37.2*(1.-self.mass)+delta
        radius=between(self.spread,loose,spread)
        angle=a0+.713-1.281*(radius/155.)-.798*(1.-lift)-1.091*(1.-spread)
        angle+=self.v0+.028*self.delta+.134*np.sin(3.17*spread+sector*4.*tau)
        angle+=.612*(1.-lift)*self.b
        w=between(polar(angle,radius),end,until)
        height=between(-24.+2.94*self.depth,LEVEL+z,lift)
        height+=lift*(1.-until)*(7.91*np.sin(3.*angle+.416*self.phase+t*.047)+5.31*self.b)
        center=np.column_stack((w.real,w.imag,height))
        bank=.33*np.sin(1.41*wave)+.74*(1.-until)*np.sin(angle*9.+.36*self.phase)
        phase=.46*f*self.v+self.phase
        return center,self.scale*size,phase,bank

def spacing(xyz,radius):
    """Short-range separation with a soft personal radius. Each sweep reads
    the old positions and writes the corrections simultaneously, so none of
    the six voices takes priority over a neighbour.
    """
    tree=KDTree(len(xyz))
    points=xyz.tolist()
    for j,p in enumerate(points):
        tree.insert(p,j)
    tree.balance()
    reach=radius.max()
    edges=[(i,j) for i,p in enumerate(points)
           for _,j,d in tree.find_range(p,reach+radius[i])
           if j>i and d<radius[i]+radius[j]]
    correction=np.zeros_like(xyz)
    if edges:
        a,b=np.array(edges).T
        v=xyz[a]-xyz[b]
        distance=np.maximum(np.linalg.norm(v,axis=1),.0001)
        force=v*((radius[a]+radius[b])/distance-1.)[:,None]
        np.add.at(correction,a,force*.473)
        np.add.at(correction,b,-force*.473)
    return correction


CHOIRS=[
    ('East and west','f65b15','ff971c','ffca58',(3.567,5.631,10.647),[(0,3768),(3,3288)]),
    ('Deep current','0b7091','15ddff','58ecff',(1.863,4.512,7.228),[(1,6352),(4,2240)]),
    ('The poles','ffce64','ffe397','fff6c8',(6.34,8.421,15.223),[(2,1760),(5,1424)])]


def rose(u):
    frames=coverage(u.frames[0],u.frames[-1],3)
    schools=[]
    for i,(name,_,_,_,_,parts) in enumerate(CHOIRS):
        for k,n in parts:
            flight=Flight(n,7034+k*112,k)
            arrays=tuple(map(np.stack,zip(*(flight.run(f) for f in frames))))
            schools.append((k,i,arrays))
    locations=np.concatenate([a[0] for k,i,a in schools],axis=1)
    radii=np.concatenate([a[1] for k,i,a in schools],axis=1)*.362
    last=0.
    for j,f in enumerate(frames):
        target=locations[j]
        q=target+.416*last
        for _ in range(3):
            q+=spacing(q,radii[j])
        last=q-target
        locations[j]=q
    print('MIGRATION',radii.shape[1],'goldfins /',len(frames),'samples each',flush=True)
    start=0
    for i,(name,a,b,c,energy,parts) in enumerate(CHOIRS):
        with collection('Bearing  •  '+name):
            cast=casting(name,a,b,c,energy,u.frames[0],u.frames[-1])
            school=School(cast=cast)
            for k,group,arrays in schools:
                if i!=group:
                    continue
                _,scales,phase,bank=arrays
                end=start+scales.shape[1]
                school.assemble('Bearing '+str(k+1),frames,locations[:,start:end],scales,phase,bank=bank)
                start=end
