"""Inside the station. The drum, followers, wind chest and gear trains use one musical spindle."""
from math import tan,acos
from atelier import *
from timing import *
from mechanics import spindle,bellows_pressure,iris_opening,reed_light
from lightplay import coverage,sprinkle,burst


def flywheel_profile(teeth,module,bore,depth):
    """A 20° involute spur gear. Angles are measured from the centre of a tooth."""
    pitch=.5*module*teeth
    top=pitch+.949*module
    root=pitch-1.219*module
    base=pitch*cos(20*D)
    def flank(r):
        angle=acos(min(1.,base/r))
        return .473*pi/teeth+(tan(20*D)-20*D)-(tan(angle)-angle)
    radii=np.linspace(max(base,root+.153*module),top,6)
    contour=[(-pi/teeth,root),(-flank(radii[0])-.233*module/pitch,root)]
    contour+=[(-flank(r),r) for r in radii]
    contour+=[(flank(r),r) for r in reversed(radii)]
    contour+=[(flank(radii[0])+.233*module/pitch,root)]
    row=[(tau*j/teeth+a,r) for j in range(teeth) for a,r in contour]
    v=[]
    for inner,z in [(True,-depth/2),(False,-depth/2),(False,depth/2),(True,depth/2)]:
        for a,r in row:
            d=bore if inner else r
            v.append((cos(a)*d,sin(a)*d,z))
    return v,quads(len(row),4,loop=True)


class Wheels:
    """All objects spin about their local Z axis. Centres and pinions are in the XY plane."""
    def __init__(self,parent,m,name='Gear train',module=.056):
        self.frame=parent
        self.m=m
        self.name=name
        self.module=module
        self.handles=[]

    def wheel(self,xy,n,phase=0.,ratio=1.,bore=.744,finish=None,spokes=6,face=False):
        m=self.m
        r=self.module*n*.5
        d=min(.233,self.module*3.01)
        ob=pivot(self.name+' • '+str(n),(*xy,0.),self.frame)
        mat=finish or m.brass
        v,f=flywheel_profile(n,self.module,bore*r,d)
        mesh('Wheel • machined teeth',v,f,mat,ob,smooth=False,bevel=min(.0039,.066*self.module))
        for z in (-.5*d,.5*d):
            torus('Wheel • scribe',(0,0,z),r*bore+.47*self.module,.0056,m.edge,ob,n=max(68,n*3),sides=6)
        rivets('Wheel • studs',r*bore+.89*self.module,d*.493,max(8,n//2),m.nickel,ob,min(r*.018,.027))
        if spokes:
            cylinder('Wheel • bush',ZERO,r*.269,d*1.45,m.bronze,ob,.011)
            cylinder('Wheel • taper',(0,0,d*.709),r*.182,d*.397,m.edge,ob,.008,n=10)
            cylinder('Wheel • nut',(0,0,d*.883),r*.104,d*.463,m.black,ob,.008,n=6)
            ball('Wheel • jewel',(0,0,d*1.069),(r*.048,r*.048,d*.102),m.amber,ob,n=18)
            for a in np.arange(spokes)*tau/spokes:
                g=pivot('Wheel • web',parent=ob,rot=(0,0,a))
                path=[(.176*r,-.093*r),(.345*r,-.034*r),(.693*r,.029*r),
                      ((bore+.035)*r,-.018*r),((bore+.035)*r,.133*r),
                      (.693*r,.102*r),(.31*r,.091*r),(.176*r,.121*r)]
                extrusion('Wheel • swept spoke',path,d*.714,mat,g,bevel=.008)
                if face:
                    cyl=ball('Wheel • inlaid pearl',(r*.595,r*.036,d*.346),r*.029,m.blue_light,g,n=14)
            bar('Wheel • spindle',(xy[0],xy[1],-.411),(xy[0],xy[1],.068),r*.094,m.nickel,self.frame)
        else:
            # A hollow drive wheel seen head-on as the lens passes through it.
            z=d*.57
            torus('Wheel • track',(0,0,z),r*bore+.03,.043,m.bronze,ob,n=128)
            torus('Wheel • guide',(0,0,z+.041),r*bore+.031,.0096,m.blue_light if face else m.warm,ob,n=128)
            torus('Wheel • retaining ring',(0,0,d*-.67),r*bore+.033,.043,m.copper,ob,n=128)
            for j in range(12):
                a=tau*j/12.
                p=V(rpos((bore+.115)*r,a,z))
                flat_star('Wheel • hour star',p,.056,.012,m.edge,ob,(0,0,a),bevel=.001)
        self.handles.append((ob,n,phase,ratio))
        return len(self.handles)-1

    def mesh_to(self,idx,angle,n,**kw):
        parent,count,b,drive=self.handles[idx]
        p=parent.location+V((cos(angle),sin(angle),0.))*self.module*.5*(n+count)
        phase=angle+pi-(pi-count*(angle-b))/n
        return self.wheel((p.x,p.y),n,phase,-drive*count/n,**kw)

    def pose(self,f):
        a=spindle(f)
        for ob,count,phase,ratio in self.handles:
            key(ob,f,rotation_euler=(0.,0.,phase+ratio*a))


def spun_tube(name,a,b,r,m,p,ends=True,colour=None):
    length=(V(b)-V(a)).length
    parent=pivot(name,a,p,(V(b)-V(a)).to_track_quat('Z','Y'))
    cylinder(name+' • drawn tube',(0,0,length*.5),r,length,colour or m.copper,parent,.007,n=28)
    if ends:
        for z in (.234*r,length-.234*r):
            cylinder(name+' • ferrule',(0,0,z),r*1.248,r*.716,m.brass,parent,.009,n=28)
            torus(name+' • packing',(0,0,z),r*1.24,r*.042,m.edge,parent,n=32,sides=6)
    return parent


def holed(name,xy,inner,outer,thickness,mat,parent,n=80,bevel=.009):
    d=thickness*.5
    return lathe(name,[(inner,-d),(outer,-d),(outer,d),(inner,d)],mat,parent,
            xy,n=n,loop=True,caps=False,bevel=bevel,smooth=False)


class Escapement:
    """Open bore planetary drives in staggered planes. The last camera passes through every bore."""
    def __init__(self,m):
        self.trains=[]
        points=[(-2.63,-8.194,1.883,.054,46,1.692),(-2.201,-6.331,2.089,.063,44,-1.321),
                (-1.787,-4.691,2.29,.061,52,1.051)]
        for i,(x,y,z,module,N,rate) in enumerate(points):
            root=pivot('Transport • layer '+str(i),(x,y,z),rot=(pi/2,0,0))
            train=Wheels(root,m,module=module)
            self.trains.append(train)
            ring=train.wheel((0.,0.),N,ratio=rate,bore=.71,spokes=0,finish=(m.brass,m.teal,m.edge)[i],face=i==0)
            for j in range(5):
                angle=tau*(j+.337*i)/5.
                k=train.mesh_to(ring,angle,[24,28,26,21,23][j],finish=[m.copper,m.edge,m.brass][(i+j)%3],
                      spokes=6,face=j%2==1)
                train.mesh_to(k,angle-.238,34,finish=m.teal if j%2 else m.bronze,face=True)
                hub=train.handles[k][0].location
                spun_tube('Frame',(hub.x,hub.y,-.38),(2.*hub.x,2.*hub.y,-.38),.111,m,root,True,m.teal)
                for z0 in (-.342,-.197):
                    torus('Frame • back wheel',(0,0,z0),hub.length,.051,m.copper,root,n=104)
            if i==0:
                self.build_iris(root,m)
        for i in range(28):
            a=tau*i/28
            x,z=4.733*cos(a),4.733*sin(a)
            spun_tube('Case • oil feed',(x-3.7,-12.,z+1.111),(x-1.77,-3.84,z+2.24),
                 .143,m,None,True,[m.blue,m.brass,m.copper][i%3])

    def build_iris(self,root,m):
        self.iris=[]
        self.spark=material('Pilot • cover glass','18455e',.279,.472,.416,emit=3.1,
                            tint='8bfaff',grain=(49,.003,.417,'1189a1'))
        c=self.spark.node_tree.nodes['Principled BSDF']
        self.brightness=c.inputs['Emission Strength']
        self.light_colour=c.inputs['Emission Color']
        fire=material('Pilot • damascene','fead50',.211,.786,.239,
                      emit=.551,tint='ffac41',grain=(62,.002,.183))
        rim=material('Pilot • reflected needle','d4823a',.367,.81,.288,
                     emit=.011,tint='ff8427',grain=(67,.0021,.22))
        self.rim=rim.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        holed('Pilot • bearing liner',(0.,0.,-.025),.849,.889,.269,rim,root,n=144,bevel=.006)
        self.afterglow=light('Pilot • last glint',(-1.47,-10.611,2.559),
                   'ff8d3f',46.,1.548,(-2.63,-8.194,1.883))
        holed('Pilot • brass collar',(0.,0.,-.181),.884,1.649,.039,m.bronze,root,n=144)
        for j in range(8):
            leaf=pivot('Pilot • blade',(0,0,-.22-j*.009),root,(0.,0.,j*tau/8.))
            # A chased lip nests below the next blade. The lenses face the
            # audience through the real inner diameter of the first drive gear.
            path=[(-.71,.689),(-.233,-.017),(-.081,-.152),(.126,-.026),
                  (.554,.232),(.811,.781),(.761,1.273),(-.693,1.273)]
            extrusion('Pilot • petal',path,.0058,self.spark,leaf,bevel=.00131)
            line('Pilot • bright edge',[(x,y,.0031) for x,y in path[:6]],
                      .00733,fire,leaf,sides=2)
            line('Pilot • fine line',[(x,y+.026,.0031) for x,y in path[:6]],
                      .00264,m.copper,leaf,sides=2)
            # Short recessed scales and a star cut into each leaf.
            for a,b in [(1.,.003),(-1.,.0026)]:
                line('Pilot • line of flight',[(a*x,y,.003+b*.1) for x,y in
                     [(.01,.056),(.042,.126),(.08,.204),(.049,.299),(.075,.624),(.021,.841)]],
                     b,fire,leaf,sides=2,smooth=True)
            for k in range(16):
                x=.129+.0145*k
                y=x*.61+.084
                d=.044 if k%4==0 else .024
                line('Pilot • division',[(x,y,.003),(x-.506*d,y+.86*d,.003)],.0019,fire,leaf,sides=1)
            flat_star('Pilot • azimuth',(.0,.204,.004),.041,.004,fire,leaf,ZERO,
                      arms=8,indent=.255,bevel=.00051)
            for radius in (.052,.061):
                torus('Pilot • chaser',(0.,.204,.0035),radius,.00227,fire,leaf,n=56,sides=5)
            for k in range(8):
                ball('Pilot • rivet',(.0,.293+.031*k,.0037),.0061 if k%4==0 else .0031,
                     m.edge,leaf,n=9)
            self.iris.append(leaf)

    def pose(self,f):
        for train in self.trains:
            train.pose(f)
        k=iris_opening(f)
        key(self.brightness,f,default_value=2.91*exp(-4.18*smooth(1867.1,1877.3,f)))
        key(self.rim,f,default_value=.173+1.38*smooth(1874.,1867.,f))
        key(self.afterglow.data,f,energy=.73+376.*smooth(1874.,1868.,f))
        tint=V(color('8bfaff')).lerp(V(color('0d6581')),smooth(1868.,1875.3,f))
        key(self.light_colour,f,default_value=(*tint,1.))
        for j,blade in enumerate(self.iris):
            a=j*tau/8.+.637*k
            key(blade,f,location=(-sin(a)*k*1.274,cos(a)*k*1.274,-.22-j*.009),
                    rotation_euler=(0.,0.,a))


def suspended(seed,a,b,count,bounds,scale=.01):
    """Motes caught in the shafts of furnace light."""
    rng=np.random.default_rng(seed)
    xyz=rng.uniform(*bounds,size=(count,3))
    dt=b-a
    vel=rng.normal(size=(count,3))*.0021+(0,0,.0067)
    birth=rng.uniform(a-dt*1.31,a+.593*dt,size=count)
    life=rng.uniform(dt*.54,dt*1.98,size=count)
    r=(.052+.884*rng.random(count)**1.82)*scale
    sprinkle('Resin • dust',coverage(a,b,5),birth,life,xyz,vel,r,acceleration=ZERO,swirl=.046,
             seed=seed+85,tints=('ffd382','ffc999','fffef2'),power=3.09)


class Barrel:
    """Twenty-four pins and sixteen followers. The harp staff is the actual punching pattern."""
    def __init__(self,m):
        self.m=m
        self.H=1.663
        self.R=1.298
        self.A=.361
        self.width=5.854
        self.notes=PINS
        keys=CHANNELS
        self.keynames=keys
        self.space=.338
        self.x={p:(i-.5*(len(keys)-1))*self.space for i,p in enumerate(keys)}
        self.tines={}
        self.notes_for={}
        self.lights=[]
        self.root=pivot('Song • the cylinder',(0,0,self.H))
        self.metal=metal('Song • burnished drum','fbc465','814c1f',.328)
        self.drum()
        self.comb()
        self.bearings()

    def drum(self):
        m=self.m
        R,W=self.R,self.width
        drum=self.root
        X=(0,pi/2,0)
        column=pivot('Song • barrel mounting',parent=drum,rot=X)
        cylinder('Song • core',ZERO,R,W,self.metal,column,.048,n=192)
        cylinder('Song • arbor',ZERO,.23,W+3.64,m.nickel,column,.032,n=48)
        with collection('Pins  •  Round foot',False) as stop:
            cylinder('Pin • root',ZERO,.109,.036,m.bronze,bevel=.007,n=28)
            cylinder('Pin • rivet',(0,0,.063),.076,.114,m.brass,bevel=.014,n=28)
            ball('Pin • striker',(0,0,.096),.073,m.edge,n=28)
            cylinder('Pin • pearl',(0,0,.167),.039,.012,m.warm,bevel=.004,n=20)
        tracks,lines=[],[]
        with collection('Score  •  Inlaid time divisions',False) as etch:
            for j in range(24):
                a=self.A-tau*j/24
                r=R+.002
                yz=(-r*cos(a),r*sin(a))
                lines.append([(-W*.463,*yz),(W*.463,*yz)])
                for s in (-1,1):
                    if j%3==0:
                        flat_star('Barrel • start of measure',(s*2.739,*yz),.069,.012,m.blue_light if j%6==0 else m.warm,
                                  rot=(pi/2-a,0,0),bevel=.001)
            strokes('Barrel • scoring',lines,.0056,m.bronze,sides=1)
            for i,x in enumerate(self.x.values()):
                row=[]
                for j in range(24):
                    a=self.A-tau*j/24
                    row.append((x,-R*cos(a),R*sin(a),.0176))
                tracks.extend(row)
                torus('Barrel • rulings',(x-.169,0,0),R,.0081,m.copper,rot=X,n=112,sides=6)
            flecks('Barrel • holes',tracks,m.bronze,n=7,m=3)
        instance('Song • divided staff',etch,parent=drum)
        for note in self.notes:
            # At the exact onset, the local angle plus the advancing spindle equals the roller angle.
            a=self.A-spindle(note.start)
            x=self.x[note.pitch]
            marker=instance('Pin • %d · %g'%(note.pitch,note.start),stop,
                    (x,-R*cos(a),R*sin(a)),drum,(pi/2-a,0.,0.))
            marker['Pitch']=note.pitch
            marker['Exposure']=float(note.start)
        self.wheels=[]
        for sign in (-1,1):
            x=sign*(W*.5-.043)
            for i,r in enumerate([R+.007,R+.048,R+.013]):
                offset=x+sign*(i-1)*.054
                cylinder('Barrel • end band',(offset,0,0),r,.061,m.brass if i!=1 else m.bronze,
                         drum,.008,X,112)
            for i,r in enumerate([1.197,1.126,.497,.345]):
                torus('Barrel • cap inlay',(x+sign*.101,0,0),r,.031,[m.edge,m.copper][i%2],drum,X,n=88)
            g=pivot('Song • reduction gear',(sign*(W*.5+.252),0,self.H),rot=X)
            w=Wheels(g,m,'Barrel',module=.056)
            main=w.wheel((0.,0.),46,ratio=-1.,bore=.72,spokes=8,face=True)
            next_id=w.mesh_to(main,2.606,21,finish=m.nickel)
            w.mesh_to(next_id,1.368,32,finish=m.copper)
            w.mesh_to(main,.906,29,finish=m.teal)
            self.wheels.append(w)

    def comb(self):
        m=self.m
        r=self.R+.113
        self.lever=1.475
        y=-r*cos(self.A)
        z=self.H+r*sin(self.A)
        self.strike_y=y
        self.strike_z=z
        self.hub_y=y+.388
        self.hub_z=z+self.lever
        with collection('Comb  •  Brass roller',False) as lever:
            edge=(0,-.388,-self.lever)
            path=[(-.078,.193),(-.067,-.184),(-.082,-.417),(-.295,-1.259),(-.455,-1.496),
                  (-.342,-1.552),(-.143,-1.284),(.041,-.472),(.077,.28)]
            # Extrusion axes (y,z,x). Build the face and side plates as one bronze arm.
            extrusion('Lifter • lever',path,.194,m.bronze,rot=(pi/2,0,pi/2),bevel=.021)
            cylinder('Lifter • bearing',ZERO,.148,.25,m.brass,bevel=.017,rot=(0,pi/2,0),n=28)
            for s in (-1,1):
                cylinder('Lifter • head',(s*.109,-.388,-self.lever),.081,.032,m.edge,
                    bevel=.007,rot=(0,pi/2,0),n=20)
                bar('Lifter • rib',(s*.091,-.022,-.071),(s*.091,-.38,-1.455),.026,m.edge,n=10)
            cylinder('Lifter • roller',edge,.111,.223,m.nickel,bevel=.018,rot=(0,pi/2,0),n=28)
            box('Lifter • hammer',(0,-.388,-1.263),(.239,.141,.236),m.teal,bevel=.03,rot=(-.261,0.,0.))
            plate=pivot('Lifter • plate',(0,-.459,-1.245),rot=(-.261,0.,0.))
            box('Lifter • plaque',ZERO,(.174,.016,.162),m.bronze,plate,.016)
            for sign in (-1,1):
                disc('Lifter • screw',(sign*.057,-.011,.049),.014,.014,m.edge,plate,.003,14)
                disc('Lifter • screw',(sign*.057,-.011,-.049),.014,.014,m.brass,plate,.003,14)
            for i in range(-2,3):
                box('Lifter • grille',(i*.024,-.015,0.),(.009,.008,.104-.035*abs(i)),m.edge,plate,.002)
            box('Lifter • crown',(0,-.284,-.927),(.223,.154,.321),m.red,bevel=.042,rot=(-.262,0.,0.))
            box('Lifter • finger',(0,-.164,-.511),(.183,.146,.448),m.brass,bevel=.017,rot=(-.255,0.,0.))
            for i in range(5):
                box('Lifter • line',(0,-.27+.018*i,-.654+.068*i),(.151,.028,.009),m.edge,
                       bevel=.003,rot=(-.255,0.,0.))
            eye=pivot('Lifter • socket',(0,-.367,-.929),rot=(-.263,0,0))
            disc('Lifter • seat',ZERO,.101,.045,m.bronze,eye,.005)
            rim('Lifter • bezel',(0,-.017,0),.089,.012,m.edge,eye)
            cylinder('Lifter • button',(0,-.038,.293),.08,.212,m.edge,bevel=.017,n=18)
        bar('Reed • axle',(-3.375,self.hub_y,self.hub_z),(3.375,self.hub_y,self.hub_z),.084,m.nickel,bevel=.016)
        for j,p in enumerate(self.keynames):
            x=self.x[p]
            h=pivot('Reed • MIDI '+str(p),(x,self.hub_y,self.hub_z))
            instance('Reed • rocker',lever,parent=h)
            mark=emissive('Reed • a note '+str(p),'ffe6a1',.26)
            ball('Reed • eye',(0,-.39,-.924),(.077,.027,.077),mark,h,(-.263,0,0),n=24)
            flat_star('Reed • stamping',(0,-.416,-.919),.059,.005,m.bronze,h,
                       (pi/2-.263,0,0),bevel=.001)
            self.tines[p]=(h,mark.node_tree.nodes['Light'].inputs['Strength'])
            self.notes_for[p]=[e for e in self.notes if e.pitch==p]
            lamp=light('Reed • voice '+str(p),(x,y-.289,z+.104),'ffb961',.6,.176,kind='POINT')
            self.lights.append(lamp)
            v=pivot('Valve • spindle',(x,self.hub_y,self.hub_z))
            cylinder('Valve • barrel',(0,0,.647),.107,.535,m.copper,v,.009,n=28)
            for h0 in (.42,.816,.924):
                torus('Valve • packing',(0,0,h0),.116,.016,m.brass,v,n=28)
            top=5.524+.381*cos(j*1.861)
            line('Valve • neck',[(0,0,.917),(0,0,1.422),(0,.05,1.642),(0,.36,1.827),
                 (0,.816,1.932),(0,1.496,1.94),(0,1.696,top-self.hub_z)],.073,m.copper,
                 v,smooth=True,sides=3)
            cylinder('Valve • marker',(0,0,.684),.109,.162,mark,v,n=30)

    def embers(self,first,last):
        for j,n in enumerate(self.notes):
            if n.start>last or n.start<first-14.:
                continue
            pt=(self.x[n.pitch],self.strike_y-.081,self.strike_z-.084)
            burst('Reed • fleck '+str(j),n.start-.4,pt,(0.,-1.,-.64),first,last,
                  134+j,.288,22,.052,.00116,.73,10.6,1.68,
                  power=7.186,tints=('ffc15a','fff5af','ffcc5a'))

    def bearings(self):
        m=self.m
        for side in (-1,1):
            x=side*3.564
            box('Cradle • cheek',(x,.266,1.039),(.376,1.134,1.942),m.teal,bevel=.109)
            cylinder('Cradle • bearing',(x,0,self.H),.463,.45,m.brass,bevel=.041,rot=(0,pi*.5,0))
            for y in (-1.121,1.093):
                spun_tube('Cradle • upright',(x,y,-.017),(x,y,5.586),.132,m,None,colour=m.teal)
                for z in (.48,.594,1.673,3.549,4.223):
                    cylinder('Cradle • brass',(x,y,z),.164,.067,m.brass,bevel=.011,n=20)
            box('Cradle • arch',(x,-.134,3.911),(.282,2.432,.265),m.blue,bevel=.042)
        box('Cradle • foot',(0,.33,.017),(7.42,3.619,.294),m.teal,bevel=.048)
        box('Cradle • edge',(0,-1.467,.009),(7.467,.036,.101),m.edge,bevel=.009)

    def pose(self,f):
        a=spindle(f)
        key(self.root,f,rotation_euler=(-a,0,0))
        for w in self.wheels:
            w.pose(f)
        for j,(p,(ob,light_strength)) in enumerate(self.tines.items()):
            contacts=self.notes_for[p]
            # Rolling contact of the hemispherical striker with the index finger.
            r=self.R+.096
            diff=min(abs(a-spindle(n.start)) for n in contacts)
            d=0.
            if diff<.151:
                clearance=(.073+.111)**2-(r*sin(diff))**2
                if clearance>0.:
                    d=max(0.,r*cos(diff)+sqrt(clearance)-self.R-.113)
            angle=-d/(self.lever*cos(self.A)+.388*sin(self.A))
            energy=reed_light(f,p)
            key(ob,f,rotation_euler=(angle,0,0))
            key(light_strength,f,default_value=.045+14.41*energy)
            key(self.lights[j].data,f,energy=.007+14.42*energy)


def casing(m):
    """The far wall is a rank of organ pipes. Milk glass skylights give the metal long highlights."""
    box('Case • rear',(0,3.926,2.977),(19.,.3,11.),m.blue,bevel=.025)
    box('Case • floor',(0,-3.,-.47),(18.,15.,.303),m.wood[3],bevel=.068)
    box('Case • crown',(0,-2.772,7.716),(18.,15.,.485),m.teal,bevel=.041)
    for s in (-1,1):
        box('Case • sides',(s*8.65,-3.,2.9),(.144,16.,10.),m.blue,bevel=.011)
        spun_tube('Case • pillar',(s*4.687,2.242,0.),(s*4.687,2.242,7.543),.34,m,None,colour=m.bronze)
        for i in range(8):
            z=.064+.953*i
            cylinder('Case • collar',(s*4.687,2.242,z),.379,.121,m.edge,bevel=.015,n=32)
        for x in (5.411,6.853,7.987):
            box('Case • pane',(s*x,.48,2.747),(.894,.214,6.613),m.window,bevel=.08)
            for dx in (-.39,.39):
                box('Case • filament',(s*x+dx,.359,2.747),(.026,.041,6.613),m.amber,bevel=.011)
            for z in np.arange(7)*.819:
                box('Case • ledge',(s*x,.338,z),(1.447,.12,.106),m.blue,bevel=.019)
    for j in range(23):
        x=(j-11)*.369
        p=pivot('Pipe • flue',(x,2.416,0.))
        tall=5.191+abs(j-11)*.214
        md=(m.nickel,m.brass,m.copper,m.teal)[j%4]
        cylinder('Pipe • resonator',(0,0,tall*.5),.153,tall,md,p,.013,n=24)
        for z in (.58,1.31,4.479,tall-.13):
            torus('Pipe • girdle',(0,0,z),.156,.022,m.edge,p,n=24,sides=8)
        box('Pipe • wind lip',(0,-.151,tall-.563),(.134,.03,.244),m.bronze,p,.009)
        box('Pipe • languid',(0,-.162,tall-.49),(.117,.013,.051),m.warm,p,.003)
    for z in (.6,3.623,5.719):
        spun_tube('Case • crosspiece',(-7.14,1.82,z),(7.14,1.82,z),.093,m,None,colour=m.teal)


def practicals():
    light('Fire • long box',(-.413,-3.711,5.736),'ffce93',138.,4.71,(0,-.091,1.64),aspect=.162)
    light('Fire • blue reflection',(4.457,-4.593,2.349),'5bdfff',201.,3.216,(1.,0,2.),aspect=.304)
    light('Fire • honey sidelights',(-4.553,-1.941,2.766),'ff9836',109.,2.72,(0,-.76,1.43),aspect=.319)
    light('Fire • coals',(1.336,-.044,.495),'ff740f',86.,2.772,(.395,-1.82,1.74),aspect=.46)
    light('Fire • from the port',(0.,2.132,4.72),'4eecff',421.,4.131,(0.,0,1.86),aspect=.312)
    light('Fire • gold in the teeth',(-5.343,-5.534,3.734),'ff8c26',344.,2.412,(-3.219,-7.16,1.143))
    light('Fire • iris reflection',(-2.463,-8.86,3.793),'608eff',149.,1.876,(-2.3,-7.184,1.791))
    light('Fire • the chain',(1.503,-7.128,3.011),'ff9d51',262.,3.56,(-2.,-5.2,1.921),aspect=.121)
    light('Fire • entrance',(-2.374,-7.764,1.879),'55f2fe',61.,.917,kind='POINT')


def concertina(m,p,frames,height):
    """Eight pleats cut from fixed-width leather panels. The hinges spread as they contract."""
    width=.179
    pleats=8
    # Corners cut on the bias. The narrower back of a bellows fits the radial chest.
    xy=np.array([(-.77,-1.),(.77,-1.),(1.,-.77),(1.,.77),(.77,1.),(-.77,1.),(-1.,.77),(-1.,-.77)])
    count=len(xy)
    def folded(f):
        rise=height(f)/(2*pleats)
        deep=sqrt(width**2-rise**2)
        v=[]
        for j in range(pleats*2+1):
            radius=.447+deep*(j%2)
            for k,(x,y) in enumerate(xy):
                v.append((x*radius*(.991-y*.114),y*radius,j*rise))
        return v
    surface=material('Chest • oxblood leather','92212a',.46,.107,.197,.263,grain=(39,.008,.424,'cf321b'))
    cuff=material('Chest • hem','48151a',.63,.08,.08,.371,grain=(132,.003,.26))
    cloth=material('Chest • relief','b74922',.478,.155,.173,.253,grain=(96,.004,.344,'fd8537'))
    path=quads(count,2*pleats+1)
    ids=[2 if j%2 else 1 if i%2 else 0 for i in range(2*pleats) for j in range(count)]
    hide=mesh('Bellows • pleated hide',folded(frames[0]),path,[surface,cuff,cloth],p,
              smooth=False,material_indices=ids,bevel=.009)
    # Folding crosses the bevel modifier's default angle threshold. Keep a fixed number
    # of vertices on all creases so that Cycles can integrate their sub-frame movement.
    hide.modifiers['Roundover'].limit_method='NONE'
    from lightplay import shape_film
    return shape_film(hide,frames,folded)


class WindChest:
    def __init__(self,m,frames):
        self.m=m
        self.controllers=[]
        self.hub=pivot('Chest • wind')
        self.R=3.836
        self.origin=.626
        with collection('Bellows  •  Piston',False) as platen:
            box('Bellows • shoe',ZERO,(1.154,1.229,.167),m.wood[0],bevel=.037)
            box('Bellows • gilding',(0.,0,.069),(1.176,1.244,.021),m.brass,bevel=.011)
            box('Bellows • cast plate',(0.,0,.112),(1.074,1.153,.085),m.teal,bevel=.031)
            cylinder('Bellows • cap',(0,0,.198),.452,.159,m.brass,bevel=.019,n=48)
            cylinder('Bellows • relief',(0,0,.288),.412,.056,m.blue,bevel=.012,n=48)
            torus('Bellows • border',(0,0,.309),.391,.024,m.edge,n=52)
            rivets('Bellows • nails',.43,.279,12,m.edge,None,.017)
            for i in (-1,1):
                for j in (-1,1):
                    cylinder('Bellows • dog',(i*.443,j*.474,.167),.082,.04,m.bronze,bevel=.006,n=8)
                    cylinder('Bellows • bolt',(i*.443,j*.474,.199),.043,.033,m.edge,bevel=.004,n=6)
            box('Bellows • keeper',(0,-.637,-.03),(.526,.069,.177),m.brass,bevel=.014)
            for i in range(5):
                box('Bellows • holes',((i-2)*.079,-.672,-.036),(.04,.022,.109),m.blue,bevel=.008)
        with collection('Tower  •  Heads',False) as valves:
            box('Valve • oak block',ZERO,(1.131,1.221,.154),m.wood[1],bevel=.039)
            box('Valve • cast shoe',(0.,0.,-.086),(1.249,1.281,.071),m.brass,bevel=.019)
            box('Valve • mount',(0,0,-.269),(1.189,1.25,.342),m.teal,bevel=.025)
            port_frame=pivot('Valve • air',loc=(0,-.645,-.272),scale=.76)
            port(port_frame,m,.194)
            for x in (-.459,.459):
                box('Valve • hinge',(x,-.66,-.164),(.161,.078,.416),m.bronze,bevel=.013)
                for z in (.003,-.313):
                    disc('Valve • rivet',(x,-.702,z),.049,.027,m.edge,None,.006,14)
            for s in (-1,1):
                x=s*.246
                line('Valve • inlet',[(x,.288,-.244),(x,.987,-.261),(x,1.325,-.132),
                     (x,1.47,.189),(x,1.638,.446),(x,1.991,.458),(x,2.147,.456)],
                     .123,m.copper,smooth=True,sides=3)
                for j,(y,z) in enumerate([(.764,-.241),(1.832,.454),(2.069,.457)]):
                    cylinder('Valve • sleeve',(x,y,z),.15,.116,m.brass,bevel=.011,rot=(pi/2,0,0),n=20)
            line('Valve • outlet',[(0,.127,-.548),(0,-2.423,-.538),
                 (0,-2.721,-.421),(0,-2.933,-.129),(0,-2.995,.423),(0,-2.995,4.45)],
                 .149,m.brass,smooth=True,sides=3)
            for z in (.448,2.676,4.415):
                cylinder('Valve • joint',(0,-2.995,z),.194,.159,m.bronze,bevel=.021,n=24)
                torus('Valve • packing',(0,-2.995,z),.179,.019,m.edge,n=24)
        for i,n in enumerate(CHANNELS):
            angle=(i+.5)*tau/16.
            station=turned('Bellows • MIDI '+str(n),self.R,angle,self.origin,self.hub)
            instance('Chest • airway',valves,parent=station)
            lid=pivot('Bellows • air volume',parent=station)
            instance('Chest • shoe',platen,parent=lid)
            mat=emissive('Bellows • light '+str(n),'ffc972' if i%3 else '9affff',.33)
            flat_star('Valve • star',(0,0,.322),.323,.027,mat,lid,ZERO,bevel=.007)
            torus('Valve • line',(0,0,.319),.337,.0076,mat,lid,n=56,sides=6)
            # Each pair of telescoping piston rods slides inside its outer posts.
            for s in (-1,1):
                x=.606*s
                line('Piston • stirrup',[(x*.59,-.417,.132),(x,-.589,.163),
                      (x,-.668,.131),(x,-.676,.012)],.043,m.brass,lid,smooth=True)
                cylinder('Piston • shaft',(x,-.676,-.648),.041,1.36,m.nickel,lid,n=16)
                cylinder('Piston • sleeve',(x,-.676,.147),.073,1.21,m.bronze,station,.018,n=16)
                torus('Piston • gasket',(x,-.676,.712),.066,.011,m.edge,station,n=20)
            keylight=light('Valve • ember',(0.,-.689,-.181),'ff651c',4.,.314,kind='POINT',parent=lid)
            self.controllers.append((lid,mat.node_tree.nodes['Light'].inputs['Strength'],keylight))
            concertina(m,station,frames,lambda f:bellows_pressure(f,i)[0])
        self.central()
        self.case()

    def central(self):
        m=self.m
        self.eye=emissive('Core • E flat','ffdb84',.72)
        cylinder('Chest • core',(0,0,.388),1.961,1.41,m.teal,self.hub,.078,n=144)
        for z,r,w,mat in [(1.061,1.96,.11,m.brass),(1.15,1.784,.033,m.amber),(1.173,1.837,.046,m.bronze),
                  (.894,1.926,.069,m.copper),(.651,1.957,.037,m.edge)]:
            torus('Core • band',(0,0,z),r,w,mat,self.hub,n=120)
        self.drive=pivot('Core • governor',(0,0,1.328),self.hub)
        shape,faces=flywheel_profile(76,.046,1.389,.19)
        mesh('Core • main gear',shape,faces,m.edge,self.drive,bevel=.0032,smooth=False)
        rivets('Core • bolts',1.502,.099,48,m.bronze,self.drive,.031)
        self.gyro=pivot('Core • reverse',(0,0,1.456),self.hub)
        holed('Core • tension',ZERO,.881,1.368,.19,m.blue,self.gyro,n=136)
        for r,z,tint in [(1.296,.124,m.amber),(1.34,.107,m.brass),(1.039,.11,m.edge),(.974,.116,m.core)]:
            torus('Core • wire',(0,0,z),r,.0288,tint,self.gyro,n=104)
        for j in range(64):
            a=j*tau/64
            p=turned('Core • mark',1.172,a,.128,self.gyro)
            box('Core • scale',ZERO,(.033,.184 if j%4==0 else .073,.05),m.warm if j%4==0 else m.brass,p,.004)
        cylinder('Core • optic',(0,0,1.504),.926,.14,m.bronze,self.hub,.039,n=92)
        ball('Core • lens',(0.,0.,1.581),(.928,.928,.126),m.window,self.hub,n=72)
        flat_star('Core • vanes',(0,0,1.677),.924,.098,m.edge,self.hub,ZERO,bevel=.014)
        flat_star('Core • light',(0,0,1.732),.841,.046,self.eye,self.hub,ZERO,bevel=.006)
        self.pilot=light('Core • spark',(0,0,2.729),'ff9a21',27.,.741,kind='POINT')
        for i in range(16):
            wave=turned('Core • signal',2.369,(i+.5)*tau/16.,1.303,self.hub)
            box('Core • bridge',ZERO,(.145,.831,.086),m.black,wave,.017)
            box('Core • line',(0,0,.05),(.039,.823,.021),self.eye,wave,.007)

    def case(self):
        m=self.m
        cylinder('Boiler • plinth',(0,0,-.456),5.603,.429,m.black,self.hub,.061,n=160)
        for r,z,h,ma in [(4.673,-.122,.121,m.teal),(4.71,.002,.04,m.brass),
                         (2.807,.144,.051,m.copper),(7.751,.113,.09,m.teal)]:
            torus('Boiler • rail',(0,0,z),r,h,ma,self.hub,n=168)
        holed('Boiler • shell',(0,0,2.48),8.941,9.16,10.5,m.blue,self.hub,n=160)
        cylinder('Boiler • grate',(0.,0.,-1.36),9.327,.244,m.wood[2],self.hub,.036,n=156)
        for i in range(32):
            a=tau*i/32
            parent=turned('Boiler • window',8.771,a,3.029,self.hub)
            box('Boiler • glazing',ZERO,(1.414,.26,6.323),m.teal if i%2 else m.window,parent,.11)
            for x in (-.62,.62):
                box('Boiler • reflection',(x,.149,0.),(.039,.064,6.07),m.amber,parent,.014)
            line('Boiler • support',[(-.612,.131,-2.451),(-.612,.186,1.874),
               (-.543,.179,2.379),(0,.158,2.431),(.57,.174,2.38),(.612,.173,1.774),(.612,.134,-2.45)],
               .063,m.brass,parent,smooth=True,sides=1)
            for z in (-1.071,.074,1.139):
                box('Boiler • muntin',(0,.194,z),(1.283,.068,.112),m.bronze,parent,.013)
            if i%2:
                a=(i*.5)*tau/16.
                arm=turned('Boiler • valve',6.831,a,5.072,self.hub)
                cylinder('Boiler • outlet',ZERO,.361,.139,m.teal,arm,.027,n=32)
                torus('Boiler • seal',(0,0,.086),.251,.061,m.edge,arm,n=32)
                cylinder('Boiler • gas',(0,0,.096),.194,.037,m.amber,arm,n=28)
                spun_tube('Boiler • connection',(0,.01,-.346),(0,-1.952,-.346),.126,m,arm)

    def pose(self,f):
        a=spindle(f)
        for j,(lid,fire,light0) in enumerate(self.controllers):
            height,power=bellows_pressure(f,j)
            key(lid,f,location=(0,0,height))
            key(fire,f,default_value=.131+power**3*5.)
            key(light0.data,f,energy=.61+power**2*6.4)
        k=smooth(1991.,2016.,f)
        key(self.gyro,f,rotation_euler=(0.,0.,2.536*a+1.873*k))
        key(self.drive,f,rotation_euler=(0.,0.,-1.813*a-.836*k))
        key(self.eye.node_tree.nodes['Light'].inputs['Strength'],f,default_value=1.147+.63*sin(f*.71)+k**4*33.)
        key(self.pilot.data,f,energy=27.+361.*k*k)
