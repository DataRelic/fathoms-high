"""The lantern, cast gallery, bell tower and the flags in the high wind."""
from atelier import *
from instruments import Flowers, Regulator, Pedals


def flag(parent,m,name,length,width,fork=False,shade=0,quality=1):
    # Three harmonics of the same gust at successively smaller wavelengths.
    n,mx=22*quality+1,9
    v=[]
    for j in range(mx):
        q=j/(mx-1)
        for i in range(n):
            u=i/(n-1)
            cut=.28*(1.-abs(2*q-1)) if fork else 0.
            corner=1.-u*(.26 if fork else .975)
            v.append((length*u*(1.-cut),0.,(q-.5)*width*corner-.112*width*u))
    faces=quads(n,mx,False)
    colors=[m.coral,m.blue,m.teal]
    indices=[]
    for j in range(mx-1):
        for i in range(n-1):
            stripe = (.12 < (i+.5)/(n-1) < .24) if fork else (i==2 or i==3)
            indices.append(1 if stripe or (fork and j in (0,mx-2)) else 0)
    ob=mesh(name,v,faces,[colors[shade],m.bone],parent,material_indices=indices)
    ob.shape_key_add(name='Basis')
    waves=[]
    for j in range(4):
        k=ob.shape_key_add(name=['Wind • push','Wind • sail','Ripple • push','Ripple • sail'][j])
        k.slider_min=-1.
        for ix,p in enumerate(v):
            x,y,z=p
            u=x/length
            angle=-u*(7.27 if j<2 else 14.69)+z/width*(.47 if j<2 else .98)+(-pi/2 if j%2 else 0.)
            q=(.198 if j<2 else .068)*width*(u**.75)
            k.data[ix].co=(x-.035*q*sin(angle),y+q*sin(angle),z+.42*q*cos(angle))
        waves.append(k)
    mod=ob.modifiers.new('Canvas','SOLIDIFY')
    mod.thickness=.006
    return waves


def shaft(parent,m):
    stucco=material('Tower • roughcast','d4bc8e',.8,grain=(62,.075,.25,'ffe9ca'))
    paint=material('Tower • red oxide','973126',.64,grain=(62,.072,.29,'cb482b'))
    rings=[(4.298,-21.7),(4.29,-19.85),(4.06,-19.54),(3.761,-16.9),
           (3.544,-14.37),(3.33,-11.87),(3.137,-9.35),(2.94,-6.84),(2.763,-4.32),(2.64,-2.15),
           (2.788,-1.944),(2.89,-1.781),(2.93,-.65)]
    lathe('Tower • taper',rings,[stucco,paint],parent,n=128,rings=[0,0,1,0,0,1,1,0,0,0,1,1])
    for r,z in [rings[1],rings[3],rings[5],rings[7],rings[9]]:
        torus('Tower • masonry course',(0,0,z),r,.079,m.bronze,parent,n=112)
        torus('Tower • water lip',(0,0,z+.081),r+.012,.036,m.brass,parent,n=112)
    cylinder('Tower • footing',(0,0,-18.91),4.306,.416,m.teal,parent,.06,n=112)
    railstart=-10.9
    cylinder('Tower • inspection walk',(0,0,railstart),4.24,.253,m.teal,parent,.05,n=112)
    torus('Tower • walk lip',(0,0,railstart),4.21,.072,m.edge,parent,n=112)
    torus('Tower • walk guard',(0,0,railstart+.739),4.12,.039,m.black,parent,n=112)
    with collection('Tower • side lights',False) as bay:
        obj=pivot('Bay • frame')
        port(obj,m,.347)
        box('Bay • sill',(0,-.164,-.377),(.97,.262,.129),m.teal,obj,.039)
        line('Bay • hood',[(.45*sin(t),-.154,.442*cos(t)+.022) for t in np.linspace(-1.457,1.457,23)],
             .061,m.copper,obj)
    for i in range(20):
        a=tau*i/20
        bar('Tower • walk stanchion',rpos(4.12,a,railstart+.1),rpos(4.12,a,railstart+.74),.031,m.bronze,parent)
        if i%2==0:
            line('Tower • return',[rpos(r,a,z) for r,z in [(3.53,-14.46),(3.614,-13.96),
                 (3.632,-12.51),(3.486,-9.444),(3.31,-8.578),(3.247,-6.02),(3.233,-2.01)]],
                 .041,m.copper,parent,smooth=True,sides=1)
    for j,(r,z) in enumerate([(3.707,-15.64),(3.127,-8.34),(2.828,-4.817)]):
        for i in range(10):
            a=tau*(i+.5)/10
            instance('Tower • window',bay,rpos(r,a,z),parent,(0,0,a))
    moulding('Tower • capital',[(2.607,-2.674),(2.917,-2.41),(3.12,-2.344),(3.272,-1.897),
             (3.252,-1.679),(3.445,-1.553),(3.602,-1.315)],m.teal,parent,n=112)
    for i in range(16):
        a=tau*i/16
        p=turned('Tower • bracket',0,a,0,parent)
        line('Tower • support',[(0,-3.425,-1.61),(0,-4.139,-.77),(0,-4.814,-.437)],
             .115,m.copper,p,smooth=True)
        line('Tower • scroll',[(0,-3.48,-1.39),(0,-3.71,-1.095),(0,-3.72,-.72),
             (0,-3.995,-.613),(0,-4.024,-.783)],.053,m.brass,p,smooth=True)
    torus('Tower • collar',(0,0,-2.312),3.108,.065,m.edge,parent,n=120)


def gallery(parent,m):
    # Every deck board terminates on the curving outer stave.
    radius=5.295
    lathe('Deck • cast rim',[(4.813,-.692),(5.122,-.58),(5.278,-.45),(5.367,-.389),
          (5.38,-.127),(5.351,-.112),(5.296,-.105)],m.teal,parent,n=160)
    for r,z,width,ma in [(5.136,-.571,.052,m.copper),(5.338,-.422,.067,m.brass),
                         (5.38,-.336,.021,m.edge),(5.376,-.16,.039,m.bronze),
                         (5.327,-.094,.066,m.edge)]:
        torus('Deck • trim',(0,0,z),r,width,ma,parent,n=160)
    studs=[]
    for i in range(156):
        a=tau*i/156
        studs.append((*rpos(5.372,a,-.257),.032))
    flecks('Deck • bolts',studs,m.brass,parent)
    pitch=2*radius/32
    pins=[]
    rng=np.random.default_rng(5)
    for i in range(32):
        y=-radius+i*pitch+.006
        w=pitch-.012
        l=[sqrt(max(0.,radius**2-z*z)) for z in (y,y+w)]
        shape=[(-l[0],y),(l[0],y),(l[1],y+w),(-l[1],y+w)]
        extrusion('Deck • mahogany '+str(i+1),shape,.121,m.wood[int(rng.integers(0,5))],parent,
                  (0,0,-.061),bevel=.013)
        for direction in (-1,1):
            for f in (.26,.74):
                pins.append((direction*(l[0]*(1.-f)+l[1]*f-.131),y+f*w,-.002,.024))
    flecks('Deck • nails',pins,m.bronze,parent,aspect=(1.,1.,.34))
    torus('Deck • coping',(0,0,-.063),radius,.071,m.brass,parent,n=176)
    # The gangway is left clear to starboard for the whales.
    amin,amax = 122*D,(360+23)*D
    for z,width,metal in [(.149,.021,m.brass),(.526,.021,m.copper),(.902,.053,m.brass)]:
        tube_arc('Gallery • rail', (0,0,z),5.096,amin,amax,width,metal,parent,n=186)
    with collection('Gallery • castings',False) as post:
        cylinder('Gallery • post',(0,0,.452),.044,.9,m.teal,bevel=.006,n=16)
        for z,rad,h,ma in [(.047,.117,.09,m.bronze),(.132,.071,.099,m.brass),
                           (.527,.068,.075,m.brass),(.853,.072,.109,m.brass)]:
            cylinder('Gallery • socket',(0,0,z),rad,h,ma,bevel=.009,n=20)
        ball('Gallery • knob',(0,0,.934),.079,m.edge,n=18)
    with collection('Gallery • hurricane lanterns',False) as bulb:
        lamp(None,m,ZERO,.834)
    for j,a in enumerate(np.linspace(amin,amax,27)):
        instance('Gallery • stanchion',post,rpos(5.096,a,0.),parent,(0,0,a))
        if j in (0,4,8,12,16,20,23,26):
            instance('Gallery • lamp',bulb,rpos(5.096,a,.978),parent,(0,0,a))
    # Service pipes to the lamp split in opposite directions.
    for j in range(2):
        path=[]
        for i in range(94):
            a=2.881+3.721*i/93.
            path.append(rpos(2.49+.176*j,a,.107))
        line('Deck • hydraulic',path,.077,m.copper,parent,sides=3)


def lantern_room(parent,m):
    base=pivot('Lantern • drum',parent=parent)
    body=moulding('Lantern • plinth',[(2.28,-.038),(2.319,.041),(2.316,.171),(2.251,.208),(2.229,.268),
                     (2.133,.312),(2.119,.805),(2.183,.862),(2.22,.916),(2.174,.964),(2.047,1.047)],m.teal,base)
    for z,r,s,ma in [(.116,2.304,.047,m.edge),(.317,2.159,.029,m.brass),(.808,2.139,.027,m.brass),
                    (.969,2.137,.044,m.edge),(3.878,2.139,.079,m.brass),(3.763,2.11,.039,m.edge)]:
        torus('Lantern • fillet',(0,0,z),r,s,ma,base,n=108)
    for i in range(16):
        a=i*tau/16
        frame=turned('Lantern • coaming',2.101,a,.569,base)
        box('Lantern • inset',ZERO,(.74,.037,.354),m.blue,frame,.02)
        for k in range(5):
            box('Lantern • vent',(0,-.023,-.104+k*.052),(.514,.058,.022),m.brass if k==4 else m.teal,
                frame,.005,(-.18,0,0))
        if i%2:
            continue
        pilaster=turned('Lantern • post',2.012,a,0,base)
        cylinder('Lantern • rib',(0,0,2.366),.071,2.72,m.teal,pilaster,.016,n=20)
        for z in (1.157,1.39,3.41,3.634):
            cylinder('Lantern • collar',(0,0,z),.124,.092,m.brass,pilaster,.014,n=24)
        line('Lantern • arch',[(x,-.023,z) for x,z in [(-.879,3.762),(-.483,3.722),(-.197,3.579),
             (0,3.211),(.197,3.579),(.483,3.722),(.879,3.762)]],.046,m.teal,pilaster,smooth=True)
        ball('Lantern • arch light',(0,-.113,3.646),.066,m.warm,pilaster,n=16)
    for z in (1.327,3.521):
        torus('Lantern • chassis',(0,0,z),1.793,.043,m.bronze,base,n=104)
    for z,rot in [(1.236,0.),(3.608,pi)]:
        stand=pivot('Lamp • foot',(0,0,z),base,(rot,0,0))
        moulding('Lamp • lathed socket',[(1.56,-.317),(1.581,-.23),(1.543,-.164),(1.196,-.139),
                 (.94,-.112),(.816,-.05),(.713,.124)],m.brass,stand)
        torus('Lamp • seal',(0,0,-.068),.936,.072,m.bronze,stand,n=80)
    lens=pivot('Lantern • turntable',(0,0,2.423),base)
    flame=emissive('Lantern • flame','ffc862',3.86)
    lens_glass=material('Lantern • flint','739593',.171,.593,.45,emit=1.86,tint='ffbc56')
    ball('Lantern • filament',ZERO,(.767,.767,1.138),flame,lens,n=72)
    for j in range(-10,11):
        z=j*.099
        r=1.116-.374*(abs(z)**1.72)
        lathe('Lantern • prism',[(r-.063,z-.048),(r,z-.038),(r+.017,z-.021),(r-.019,z+.031),(r-.083,z+.044)],
              lens_glass,lens,n=88,caps=False)
        if j%3==0:
            torus('Lantern • separator',(0,0,z-.044),r-.048,.018,m.brass,lens,n=88,sides=8)
    for j in range(6):
        a=tau*j/6
        bar('Lantern • rib',rpos(1.267,a,-1.185),rpos(1.267,a,1.185),.032,m.copper,lens,n=16)
        if j%3==0:
            boss=turned('Lantern • bullseye',1.253,a,0,lens)
            disc('Lantern • shield',ZERO,.832,.071,m.brass,boss,n=72)
            disc('Lantern • heart',(0,-.066,0),.786,.086,m.core,boss,n=80)
            for k in range(6):
                rim('Lantern • facet',(0,-.106,0),.168+.111*k,.022,m.edge if k==5 else lens_glass,boss)
            rim('Lantern • boss',(0,-.154,0),.818,.038,m.brass,boss)
    return lens,flame.node_tree.nodes['Light'].inputs['Strength']


def roof(parent,m):
    cylinder('Roof • frieze',(0,0,3.948),2.316,.271,m.teal,parent,.037,n=104)
    rivets('Roof • dentils',2.277,3.87,68,m.edge,parent,.073)
    torus('Roof • cornice',(0,0,4.062),2.391,.086,m.copper,parent,n=112)
    profile=[(2.472,4.02),(2.568,4.079),(2.454,4.167),(2.189,4.258),(2.094,4.354),
             (2.038,4.524),(1.961,4.79),(1.817,5.052),(1.576,5.322),(1.236,5.549),
             (.87,5.733),(.476,5.982),(.324,6.075),(.272,6.139)]
    moulding('Roof • copper cap',profile,m.tile,parent,n=112)
    paths=[]
    for i in range(24):
        a=tau*i/24
        pts=[rpos(r+.008,a,z+.009) for r,z in profile[1:]]
        paths.append(pts)
    strokes('Roof • standing seams',paths,.029,m.brass,parent,smooth=True,sides=2,res=3)
    for z,r in [(4.125,2.498),(4.359,2.092),(6.089,.339)]:
        torus('Roof • trim',(0,0,z),r,.044,m.edge,parent,n=120)
    cylinder('Vane • mast',(0,0,6.816),.064,1.78,m.brass,parent,.01,n=24)
    for z,r in [(6.142,.239),(6.34,.164),(7.624,.131)]:
        ball('Vane • cap',(0,0,z),r,m.edge,parent,n=24)
    rim('Vane • compass',(0,0,6.951),.483,.034,m.edge,parent,n=56)
    flat_star('Vane • polar star',(0,0,6.951),.613,.098,m.edge,parent)
    flat_star('Vane • light',(0,-.07,6.951),.418,.033,m.warm,parent)
    path=[(-1.34,6.973),(-1.01,7.086),(-1.062,6.976),(1.1,6.976),(1.13,6.899),
          (-1.062,6.899),(-1.01,6.788)]
    extrusion('Vane • direction',path,.061,m.brass,parent,rot=(pi/2,0,0),bevel=.009)
    for i in range(3):
        box('Vane • feather',(.821+i*.144,0,6.943),(.093,.063,.382),m.copper,parent,.009,(0,-.368,0))
    flagpole=pivot('Vane • pennant',(0,0,7.917),parent)
    bar('Vane • stem',(0,0,-.441),(0,0,.374),.034,m.brass,flagpole)
    ball('Vane • pearl',(0,0,.397),.074,m.edge,flagpole)
    return flag(flagpole,m,'Vane • swallowtail',1.976,.643,True,quality=2)


def festoons(parent,m):
    pennants=[]
    for idx,(a,b) in enumerate([(-.367,-1.214),(-2.047,-1.216),(3.12,3.86),(1.83,2.684)]):
        start=V(rpos(2.433,a,4.015))
        end=V(rpos(5.095,b,1.141))
        def co(t):
            return (1-t)*start+t*end+V((0,0,-.548*sin(pi*t)))
        line('Bunting • cord',[tuple(co(t)) for t in np.linspace(0.,1.,34)],.018,m.cork,parent)
        for j,t in enumerate(np.linspace(.116,.94,7)):
            p=co(t)
            if idx%2==0:
                ball('Bunting • fairy light',p-(V((0,0,.048))),.061,m.warm if j%3 else m.amber,parent,n=16)
            else:
                g=pivot('Bunting • tie',p,parent,(.16,1.237+.058*j,.193*j+idx))
                pennants.append(flag(g,m,'Bunting • flag',.441,.26,False,(j+idx)%3))
    return pennants


class Beacon:
    def __init__(self,base=True,machine=True):
        m=self.m=palette()
        self.root=pivot('Lightstation')
        if base:
            with collection('01  •  The striped tower'):
                shaft(self.root,m)
        with collection('02  •  Mahogany gallery'):
            gallery(self.root,m)
        with collection('03  •  Lantern and cap'):
            self.lens,self.fire=lantern_room(self.root,m)
            self.vane=roof(self.root,m)
            self.flags=festoons(self.root,m)
        with collection('04  •  Regulator and pedals'):
            self.gauge=Regulator(self.root,m)
            self.manual=Pedals(self.root,m)
        self.organ=None
        if machine:
            with collection('05  •  The brass fan'):
                self.organ=Flowers(self.root,m)
        with collection('06  •  Practical lights'):
            self.bulb=light('Lantern • east',(1.527,-.638,2.608),'ffab4c',285.,.865,kind='POINT')
            light('Lantern • front',(-.9,-1.557,2.24),'ff962d',253.,.783,kind='POINT')
            light('Gallery • gangway',rpos(4.786,2.133,1.259),'ff993f',49.,.193,kind='POINT')
            light('Gallery • watch',rpos(4.838,.404,1.263),'ffaa50',49.,.227,kind='POINT')

    def wind(self,f,t):
        for j,flag_set in enumerate([self.vane,*self.flags]):
            a=t*4.97+j*2.17+.463*sin(t*2.6+j)
            for target,v in zip(flag_set,[cos(a),sin(a),cos(1.634*a),sin(1.634*a)]):
                key(target,f,value=v)
