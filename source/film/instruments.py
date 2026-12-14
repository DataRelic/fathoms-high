"""The lighthouse's own orchestra. Pedals, regulator, gear train, iris and expanding horns."""
from atelier import *
from footwork import KEYS,STOP

DIAL = (2.066,-1.486,1.421)
CRYSTAL_RADIUS = .649


def crystal_depth(radius):
    return .372-.082*(radius/CRYSTAL_RADIUS)**2


def gear(parent,m,loc,r,teeth,mat=None,thick=.075,rot=ZERO):
    """Stepped tooth flanks, cut annulus, slotted spokes and a keyed hub."""
    g=pivot('Pinion • %d teeth'%teeth,loc,parent,rot)
    mat=mat or m.brass
    outer=[]
    for j in range(teeth):
        for off,d in ((-.5,.857),(-.37,.887),(-.236,.988),(-.18,1.),(.18,1.),(.236,.988),(.37,.887)):
            k=tau*(j+off)/teeth
            outer.append((sin(k)*r*d,cos(k)*r*d))
    n=len(outer)
    v=[]
    for layer,z in ((.705,-thick*.5), (1.,-thick*.5), (1.,thick*.5),(.705,thick*.5)):
        for a,b in outer:
            f=layer*r/sqrt(a*a+b*b) if layer<1. else 1.
            v.append((a*f,b*f,z))
    mesh('Pinion • teeth',v,quads(n,4,caps=False,loop=True,flip=True),mat,g,smooth=False,bevel=.005)
    torus('Pinion • rim',(0,0,thick*.49),r*.773,r*.013,m.edge,g,n=56,sides=8)
    for j in range(6):
        a=tau*j/6
        box('Pinion • spoke',rpos(.51*r,a,0),(.124*r,.56*r,thick*.764),mat,g,.01,(0,0,a))
    cylinder('Pinion • boss',ZERO,.293*r,thick*1.21,mat,g,.007,n=28)
    cylinder('Pinion • locking nut',(0,0,thick*.67),.177*r,thick*.48,m.bronze,g,.008,n=6)
    cylinder('Pinion • axle',(0,0,thick*.72),.09*r,thick*.65,m.edge,g,.004,n=24)
    return g


class Regulator:
    """Regulator faces local -Y. The dial and the counterweights have their own axes."""
    def __init__(self,parent,m):
        self.root=turned('Engine • regulator',0,0,0,parent)
        self.root.location=DIAL
        self.root.rotation_euler.z=.616
        ob=self.root
        cylinder('Valve • column',(0,.085,-.961),.228,1.04,m.teal,ob,.024)
        for z,r in [(-1.32,.302),(-1.14,.268),(-.868,.257),(-.68,.285)]:
            cylinder('Valve • packing',(0,.085,z),r,.063,m.brass,ob,.014)
        disc('Pressure • shell',ZERO,.783,.412,m.teal,ob,.052,96)
        for y,r,t,ma in [(.161,.77,.044,m.copper),(-.178,.768,.065,m.brass),
                         (-.224,.695,.035,m.edge),(-.237,.638,.018,m.bronze)]:
            rim('Pressure • bezel',(0,y,0),r,t,ma,ob,96)
        back=material('Pressure • slate','102a41',.442,.23,.121,grain=(68,.00139,.226,'0e2233'))
        disc('Pressure • shadow',(0,-.211,0),.687,.064,back,ob,.005,96)
        rivets('Pressure • pegs',.762,-.239,16,m.edge,ob,.022,axis='Y')
        dots=[]
        sweep=pi*.756
        for i in range(49):
            a=-sweep+2.*sweep*i/48.
            major=i%4==0
            j = i/48
            length=.104 if major else .051 if i%2==0 else .037
            ma=m.red if j>.848 else (m.bone if major else m.brass)
            z=.598-length*.5
            box('Pressure • index',(z*sin(a),-.25,z*cos(a)),(.023 if major else .012,.015,length),ma,ob,
                .003,(0,a,0))
            if major:
                dots.append((.446*sin(a),-.258,.446*cos(a),.016))
        flecks('Pressure • lume',dots,m.warm,ob,n=12,aspect=(1.,.56,1.))
        line('Pressure • overrun',[(.614*sin(a),-.253,.614*cos(a)) for a in np.linspace(.66*sweep,sweep,36)],
             .009,m.red,ob)
        line('Pressure • brass arc',[(.413*sin(a),-.246,.413*cos(a)) for a in np.linspace(-sweep,sweep,72)],
             .007,m.brass,ob)
        self.engrave(ob,m,sweep)
        self.needle=pivot('Pressure • needle',(0,-.281,0),ob)
        shape=[(-.009,.581),(-.037,.419),(-.019,.095),(-.047,-.134),(-.013,-.171),
               (.013,-.171),(.047,-.134),(.019,.095),(.037,.419),(.009,.581)]
        extrusion('Pressure • hand',shape,.021,m.red,self.needle,rot=(pi/2,0,0),bevel=.006)
        extrusion('Pressure • fillet',[(-.006,.105),(-.011,.413),(0.,.533),(.011,.413),(.006,.105)],
                  .002,m.edge,self.needle,(0,-.011,0),(pi/2,0,0),.00062)
        disc('Pressure • counterweight',(0,-.024,-.135),.049,.03,m.edge,self.needle)
        disc('Pressure • setting',(0,-.039,-.135),.031,.005,m.bronze,self.needle)
        disc('Pressure • counter screw',(0,-.042,-.135),.018,.006,m.brass,self.needle,.002)
        box('Pressure • screw slot',(0,-.045,-.135),(.027,.002,.005),m.black,self.needle,
            .0006,(0,.516,0))
        self.escapement(m)
        self.crystal(ob,m)
        box('Pressure • case',(0,.25,-.812),(1.272,.252,.89),m.teal,ob,.065)
        self.wheels=[]
        for x,z,r,teeth in [(-.407,-.81,.27,21),(-.046,-.976,.174,14),(.319,-.837,.265,21)]:
            self.wheels.append(gear(ob,m,(x,-.057,z),r,teeth,rot=(pi*.5,0,0)))
        for side in (-1,1):
            x=.628*side
            line('Pressure • return',[(x,-.08,-1.363),(x,-.08,-.552),(.639*side,.064,-.274),
                                      (.774*side,.214,-.218),(.87*side,.432,-.521),(.874*side,.45,-1.347)],
                 .054,m.copper,ob,smooth=True,sides=3)
            for z in (-1.28,-1.17,-.67):
                cylinder('Pressure • pipe collar',(x,-.08,z),.081,.067,m.edge,ob,.008,n=16)
        self.hand=-1.89
        self.needle.rotation_euler.y=self.hand

    def engrave(self,ob,m,sweep):
        """Fired enamel, a seconds track and the paired wings of a goldfin."""
        leaf=material('Pressure • gold transfer','f5b961',.342,.718,.229,emit=.092,tint='ffa443')
        strokes('Pressure • hairlines',
                [[(r*sin(a),-.244,r*cos(a)) for a in np.linspace(-sweep,sweep,136)]
                 for r in (.389,.473)],.00193,leaf,ob)
        strokes('Pressure • seconds',
                [[(r*sin(a),-.245,r*cos(a)) for r in (.405,.378 if j%8==0 else .39 if j%2==0 else .4)]
                 for j,a in enumerate(np.linspace(-sweep,sweep,97))],.00231,m.edge,ob)
        pivot_z=-.273
        fin=[]
        for side in (-1,1):
            for j in range(3):
                x=.226+j*.064
                z=pivot_z+.011+j*.045
                a=.114+j*.015
                wing=[(a,z-.012),(a+.026,z-.014),(x-.028,z+.023),(x,z+.047),
                      (x-.037,z+.037),(a+.022,z+.008)]
                extrusion('Pressure • remex',[(side*u,v) for u,v in wing],.008,m.brass,ob,
                          (0.,-.249,0.),(pi/2,0,0),.0022)
                fin.append([(side*(a+.012),-.254,z-.002),(side*(x-.032),-.254,z+.029),
                            (side*(x-.013),-.254,z+.039,.06)])
        strokes('Pressure • gilt quills',[[pt if len(pt)>3 else (*pt,1.) for pt in row]
                for row in fin],.00353,leaf,ob)
        rim('Pressure • star surround',(0,-.249,pivot_z),.087,.00431,m.brass,ob)
        rim('Pressure • key line',(0,-.247,pivot_z),.098,.00196,leaf,ob)
        compass(ob,.135,m.edge,(0.,-.255,pivot_z),name='Pressure • compass')
        flecks('Pressure • points',[(.076*sin(a),-.251,pivot_z+.076*cos(a),.00432)
               for a in np.linspace(pi/8,tau+pi/8,9)[:-1]],leaf,ob)

    def escapement(self,m):
        """A recessed collet. The eight studs share an axis with the iris blades."""
        pin=self.needle
        lathe('Pressure • jet',[(.066,-.013),(.081,-.01),(.086,-.006),(.086,.029),
              (.084,.035),(.08,.041),(.074,.043),(.035,.043)],m.brass,pin,
              rot=(pi/2,0,0),n=96)
        rim('Pressure • rolled lip',(0,-.041,0),.08,.0027,m.edge,pin,n=96)
        disc('Pressure • collet',(0,-.041,0),.074,.009,m.blue,pin,.003,n=96)
        rim('Pressure • chaton',(0,-.048,0),.053,.006,m.edge,pin,n=96)
        rivets('Pressure • clasps',.065,-.045,8,m.edge,pin,.0047,axis='Y')
        lathe('Pressure • sapphire',[(.049,.041),(.049,.053),(.047,.056),(.044,.061),
              (.038,.064),(.029,.0666),(.017,.0679),(.004,.0685)],
              m.blue_light,pin,rot=(pi/2,0,0),n=96)

    def crystal(self,ob,m):
        """A watch crystal with a shallow crown and thin, coated reflections."""
        glass=material('Pressure • crystal','ceeafe',.136,1.)
        glass['Thin glass']=True
        nt=glass.node_tree
        if not nt.nodes.get('Coating'):
            p=nt.nodes['Principled BSDF']
            p.location=(-130,-166)
            trans=node(nt,'BsdfTransparent',-53,67,'Clear')
            f=node(nt,'Fresnel',-836,355,'Rim',IOR=1.39)
            factor=node(nt,'Math',-519,355,'Coating')
            factor.operation='MULTIPLY'
            factor.inputs[1].default_value=.481
            nt.links.new(f.outputs[0],factor.inputs[0])
            mix=node(nt,'MixShader',236,264,'Reflect')
            nt.links.new(factor.outputs[0],mix.inputs[0])
            nt.links.new(trans.outputs[0],mix.inputs[1])
            nt.links.new(p.outputs[0],mix.inputs[2])
            output=nt.nodes['Material Output']
            output.location=(481,265)
            nt.links.new(mix.outputs[0],output.inputs[0])
        lathe('Pressure • crystal',[(r,crystal_depth(r)) for r in np.linspace(CRYSTAL_RADIUS,.0001,24)],
              glass,ob,rot=(pi/2,0,0),n=144,caps=False).visible_shadow=False
        lathe('Pressure • sleeve',[(.674,.22),(.673,.281),(.67,.293),(.662,.299),
              (.649,.299),(.643,.295),(.643,.244)],m.bronze,ob,
              rot=(pi/2,0,0),n=128,caps=False,loop=True)
        rim('Pressure • crystal seat',(0,-.295,0),.65,.0091,m.edge,ob,n=128)

    def pose(self,frame,hand,rotation):
        key(self.needle,frame,rotation_euler=(0,hand,0))
        for i,wheel in enumerate(self.wheels):
            key(wheel,frame,rotation_euler=(pi/2,rotation*(-1.5 if i==1 else 1.)+i*.141,0))


class Pedals:
    def __init__(self,parent,m):
        self.root=pivot('Manual • footboard',parent=parent)
        self.keys=[]
        self.fires=[]
        box('Manual • case',(3.899,-1.074,.02),(2.36,1.498,.141),m.blue,self.root,.054)
        box('Manual • gilded toe',(3.899,-1.82,.045),(2.356,.047,.097),m.brass,self.root,.014)
        for i,(x,y,z) in enumerate(KEYS):
            center=pivot('Manual • valve '+str(i+1),(x,y,z),self.root)
            self.keys.append(center)
            porcelain=m.bone if i not in (1,3) else m.teal
            box('Pedal • stem',(0,0,-.072),(.378,1.17,.125),m.black,center,.031)
            box('Pedal • rim',(0,0,-.04),(.431,1.328,.067),m.edge,center,.024)
            box('Pedal • key cap',(0,0,-.018),(.406,1.29,.038),porcelain,center,.018)
            stop=emissive('Indicator • '+str(i+1),'ffaf43',.45)
            self.fires.append(stop.node_tree.nodes['Light'].inputs['Strength'])
            cylinder('Pedal • inset',(0,-.48,.003),.093,.014,m.bronze,center,.005)
            torus('Pedal • indicator',(0,-.48,.011),.074,.011,stop,center,n=32,sides=8)
            flat_star('Pedal • star',(0,-.48,.014),.058,.009,m.edge,center,ZERO,bevel=.001)
            for side in (-1,1):
                box('Pedal • inlay',(side*.172,0,.001),(.01,1.14,.003),m.brass,center)
        plate=pivot('Stop • base',STOP,self.root)
        cylinder('Stop • cast iron',(0,0,-.223),.298,.28,m.blue,plate,.027)
        cylinder('Stop • lip',(0,0,-.11),.312,.071,m.brass,plate,.014)
        torus('Stop • bearing',(0,0,-.103),.276,.024,m.edge,plate)
        self.stop=pivot('Stop • full steam',ZERO,plate)
        cylinder('Stop • piston',(0,0,-.078),.179,.214,m.black,self.stop,.018)
        cap=lathe('Stop • mushroom',[(.183,-.071),(.239,-.066),(.27,-.023),(.268,.026),
                  (.228,.063),(.183,.078),(.097,.084),(.005,.0845)],m.red,self.stop,n=64,subdiv=1)
        flat_star('Stop • compass',(0,0,.085),.15,.011,m.edge,self.stop,ZERO)
        torus('Stop • bezel',(0,0,.067),.209,.009,m.edge,self.stop)

    def state(self,frame,pressure,down=0.):
        for i,v in enumerate(pressure):
            x,y,z=KEYS[i]
            key(self.keys[i],frame,location=(x,y,z-v*.061))
            key(self.fires[i],frame,default_value=.36+v*10.2)
        key(self.stop,frame,location=(0,0,-.093*down))


def flare(parent,m,length,mouth,fire,petals=12,fine=True):
    """Double-walled bell. Radial scallops, ribs and the return lip are one swept profile."""
    count=petals*(10 if fine else 6)
    table=[(.0,.114),(.057,.122),(.18,.126),(.3,.154),(.46,.194),(.58,.253),
           (.69,.353),(.771,.464),(.838,.591),(.893,.732),(.936,.851),(.972,.949),
           (.996,1.),(1.005,.999),(1.01,.986),(1.006,.968),(.983,.924),(.954,.84),
           (.914,.723),(.864,.591),(.795,.452),(.71,.337),(.592,.227),(.447,.163),(.293,.119),(.12,.088)]
    def point(t,r,k,extra=0.):
        a=k*tau/count
        ratio = .028*(.44+.56*t**2)
        ripple = cos(petals*a)
        rad = mouth*(r*(1.+ratio*ripple)+extra)
        return (rad*sin(a),-rad*cos(a),length*t+ripple*mouth*r**3*.039)
    v=[point(t,r,k) for t,r in table for k in range(count)]
    indices=[]
    for j in range(len(table)-1):
        for k in range(count):
            idx=0 if j<11 else 1 if j<16 else 2
            if j<11 and k%(count//petals)==0:
                idx=1
            indices.append(idx)
    mesh('Bell • fluted brass',v,quads(count,len(table),caps=False),[m.brass,m.edge,m.copper],
         parent,material_indices=indices,subdiv=1 if fine else 0)
    line('Bell • rolled rim',[point(1.,.993,k) for k in range(count)],.029*mouth,m.edge,parent,closed=True)
    paths=[]
    for j in range(petals):
        k=count//petals*j
        paths.append([point(t,r,k,.004) for t,r in table[3:13]])
    strokes('Bell • ribs',paths,mouth*.011,m.edge,parent,smooth=True,sides=1,res=3)
    for t,r in [(.165,.132),(.277,.158),(.566,.249)]:
        torus('Bell • chased band',(0,0,t*length),mouth*r,.0142*mouth,m.bronze,parent,n=56)
        torus('Bell • gilt line',(0,0,(t+.018)*length),mouth*(r+.003),.009*mouth,m.edge,parent,n=56)
    for i in range(3):
        cylinder('Bell • fitting',(0,0,(.045+.048*i)*length),mouth*(.168-.012*i),length*.038,
                 m.bronze if i%2 else m.brass,parent,.008,n=32)
    if fine:
        pilot(parent,length,mouth,fire)
        torus('Bell • pilot',(0,0,.73*length),mouth*.341,mouth*.009,fire,parent,n=80)
        for j in range(petals):
            a=(j+.5)*tau/petals
            ob=turned('Bell • stamp',.812*mouth,a,.936*length,parent)
            flat_star('Bell • rose',ZERO,.078*mouth,.008,m.edge,ob,(-.71,0,0),bevel=.001)


def pilot(parent,length,mouth,fire):
    cylinder('Bell • throat',(0,0,.268*length),mouth*.123,.017,fire,parent,n=28)
    torus('Bell • pilot',(0,0,.68*length),mouth*.286,mouth*.014,fire,parent,n=60)


class Flowers:
    def __init__(self,parent,m):
        self.root=pivot('Organ • crown',(0,0,-1.36),parent)
        self.hinges=[]
        self.hot=[]
        self.directions=[]
        # The same four range-specific bell castings, bolted to independent sliding carriages.
        models=[]
        self.sizes=[(3.6,1.225),(2.73,1.046),(4.4,1.347),(2.898,1.06)]
        for j,(length,radius) in enumerate(self.sizes):
            with collection('Organ • register '+str(j+1),False) as casting:
                anchor=pivot('Organ • casting')
                flare(anchor,m,length,radius,None,12,False)
                bar('Bell • pipe',ZERO,(0,0,.583),.146,m.black,anchor)
                ball('Bell • socket',ZERO,.281,m.brass,anchor)
                for s in (-1,1):
                    cylinder('Bell • socket screw',(.278*s,0,0),.117,.072,m.bronze,anchor,.008,(0,pi/2,0),12)
            models.append(casting)
        for i in range(16):
            a=tau*(i+.5)/16.
            mk=turned('Slide • shaft',0,a,0,self.root)
            bar('Slide • ram',(0,-2.6,0),(0,-4.375,0),.141,m.teal,mk,n=20)
            bar('Slide • piston',(0,-4.29,0),(0,-4.795,0),.089,m.brass,mk,n=20)
            socket=pivot('Slide • out',(0,-3.98,0),mk)
            bar('Slide • rod',(0,1.0,0),ZERO,.073,m.nickel,socket,n=14)
            bracket=pivot('Slide • tilt',ZERO,socket,(2.962,0,0))
            instance('Organ • mouth '+str(i),models[i%4],parent=bracket)
            fire=emissive('Organ • channel '+str(i+1),'ffae44',.196)
            self.hot.append(fire.node_tree.nodes['Light'].inputs['Strength'])
            pilot(bracket,*self.sizes[i%4],fire)
            self.hinges.append((socket,bracket))
            self.directions.append(a)
        for z,r,h,ma in [(-.069,3.586,.209,m.teal),(.077,3.651,.048,m.edge),(.127,3.574,.05,m.black)]:
            cylinder('Organ • ring',(0,0,z),r,h,ma,self.root,.009,n=104)
        self.horn=pivot('Hailer • post',(-2.645,-1.255,1.89),parent,(0,0,-1.201))
        cylinder('Hailer • riser',(0,0,-.991),.207,1.99,m.copper,self.horn,.021)
        for z in (-1.71,-1.52,-.956,-.33):
            torus('Hailer • hoop',(0,0,z),.218,.031,m.edge,self.horn)
        ball('Hailer • ball joint',ZERO,.327,m.brass,self.horn)
        self.main=pivot('Hailer • aim',ZERO,self.horn,(1.31,0,0))
        fire=emissive('Hailer • reed','ffae3c',1.)
        self.reed=fire.node_tree.nodes['Light'].inputs['Strength']
        flare(self.main,m,3.95,1.353,fire,14,True)

    def pose(self,f,extent,plays,call,swivel=0.):
        for i,(socket,bracket) in enumerate(self.hinges):
            v=extent[i] if hasattr(extent,'__len__') else extent
            j=i%4
            angle=(49.+j*6.87+4.*sin(i*1.73))*D
            k=plays[i]
            key(socket,f,location=(0,-4.146-1.083*v,-.178+.37*v))
            key(bracket,f,rotation_euler=((1.-v)*2.976+v*angle-.048*k,0,swivel*.239),
                scale=(1.+k*.035,1.+k*.035,1.+k*.018))
        for j,h in enumerate(self.hot):
            key(h,f,default_value=.135+plays[j]*23.1)
        key(self.reed,f,default_value=.176+call*36.)
        key(self.main,f,rotation_euler=(1.389-.086*call,0.,swivel),
            scale=(1+call*.024,1+call*.024,1+call*.019))
