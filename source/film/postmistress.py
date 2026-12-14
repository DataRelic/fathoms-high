"""Dot runs the sorting office on the west viaduct. Her home coordinates are
the coach floor. Positive X is the tail of the car on the return crossing.
"""
from atelier import *
from keeper import groom,cloth,patched
from eyes import Lid


def uniform():
    m=palette()
    m.caramel=cloth('Dot • chestnut','a55025',.249)
    m.honey=cloth('Dot • honey','bf6d37',.197)
    m.peach=cloth('Dot • peach','f3a07c',.271)
    m.custard=cloth('Dot • double cream','fff0cd',.253)
    m.russet=cloth('Dot • russet','7e3624',.259)
    m.blush=cloth('Dot • felt rose','fa7957',.13)
    m.pupil=material('Dot • ink','0a0c18',.179,.01,coat=.488)
    m.mahogany=material('Dot • iris','7e3c1f',.221,.12)
    m.piping=material('Dot • ochre piping','f0b55c',.427,.163,grain=(91,.002,.086))
    m.lid=cloth('Dot • line','391927')
    m.indigo=cloth('Dot • jacket','164965',.163,117)
    m.navy=cloth('Dot • seam','182b44',.276)
    m.scarlet=cloth('Dot • ribbon','ca2824')
    m.enamel=material('Dot • patent leather','101c32',.247,.138,.672,grain=(31.,.0016,.384))
    m.berry=material('Dot • bead','7b2a2d',.305,sheen=.186,coat=.156,grain=(24,.006,.218))
    m.filament=emissive('Dot • catchlight','fff3cb',2.17)
    m.skylight=emissive('Dot • reflection','95faff',1.51)
    m.cream=material('Dot • stationery','ffecbe',.572,grain=(118,.001,.078))
    return m


def portrait(head,m,q):
    # Double-curve jacquard front and a darker top seam under the brim.
    n,k=108,68
    a,b=np.meshgrid(np.arange(n)*tau/n-pi,np.linspace(-pi*.5+.001,pi*.5-.001,k))
    v=np.sin(b)
    r=np.cos(b)**.915
    x,y,z=.521*np.sin(a)*r*(1.-v*.141),-.47*np.cos(a)*r,.432*v
    # The profile stays narrow under the eyes, then swells over the cheeks.
    y-=.036*np.exp(-((v+.183)/.356)**2-(a/.478)**2)
    edge=.188-.361*np.abs(a)**1.263+.112*np.cos(4*a)-.343*np.exp(-np.square(a/.422))
    field=np.minimum((edge-v)*8.+.451,1.-3.82*np.maximum(np.abs(a)-1.297,0.))
    cheeks=np.exp(-np.square((np.abs(a)-.871)/.237)-np.square((v+.234)/.176))
    ma,bind=patched('Dot • face','bb6331','ffe7b3',np.clip(field,0.,1.),cheeks*.978)
    ob=mesh('Dot • head',np.stack((x,y,z),-1).reshape(-1,3).tolist(),quads(n,k,caps=True),ma,head)
    bind(ob)
    groom(ob,int(46872*q),.019,.00128,(m.honey,m.custard),251,(0,.304,-.867),.198)
    for s in (-1,1):
        cheek=ball('Dot • whisker pad',(s*.098,-.454,-.104),(.151,.145,.115),m.custard,head,n=44)
        groom(cheek,int(4287*q),.008,.00103,m.custard,380+s,(s*.74,.257,-.436),.134)
        for j,(xx,zz) in enumerate(((.123,-.084),(.149,-.114),(.172,-.08))):
            ball('Dot • stitch',(xx*s,-(.597-.0091*j),zz),.0085,m.russet,head,n=12)
    nose=pivot('Dot • twitch',(0,-.577,-.039),head)
    lathe('Dot • rose hip',[(.017,-.058,.033,0,-.023),(.064,-.019,.061,0,-.016),
          (.079,.019,.069,0,-.003),(.061,.043,.051,0,.0),(.011,.047,.018,0,.0)],
          m.berry,nose,subdiv=2,n=32)
    ball('Dot • nose light',(-.024,-.069,.019),(.016,.006,.008),m.peach,nose,rot=(-.154,0,-.301),n=18)
    jaw=pivot('Dot • smile',(0,-.417,-.185),head)
    ball('Dot • mouth',(0,-.067,-.021),(.121,.045,.073),m.lid,jaw)
    ball('Dot • tongue',(0,-.093,-.057),(.077,.023,.032),m.blush,jaw)
    chin=ball('Dot • chin',(0,-.019,-.074),(.159,.082,.082),m.custard,jaw)
    groom(chin,int(3291*q),.011,.0013,m.custard,453,(0.,.213,-.632))
    for s in (-1,1):
        box('Dot • incisor',(s*.023,-.539,-.192),(.043,.034,.054),m.bone,head,.008)
    return nose,jaw


def button_eye(head,m,s):
    socket=pivot('Dot • orbital',(s*.237,-.416,.066),head,(-.077,0,.46*s))
    eye=pivot('Dot • open',ZERO,socket)
    bead=pivot('Dot • glance',(0,-.022,0),eye)
    ball('Dot • dark rim',ZERO,(.103,.038,.127),m.lid,eye,n=40)
    ball('Dot • honey',(0,-.016,0),(.094,.039,.113),m.mahogany,eye,n=40)
    ball('Dot • bright eye',ZERO,(.077,.046,.099),m.pupil,bead,n=42)
    line('Dot • iris thread',[(.076*cos(a),-.044,.099*sin(a),.191+.717*sin(pi*i/15))
                          for i,a in enumerate(np.linspace(3.737,5.714,16))],.0059,m.piping,eye)
    ball('Dot • lantern',(-.025,-.043,.037),(.018,.008,.0215),m.filament,bead,(-.2,0,-.168),n=23)
    ball('Dot • sea',(.033,-.042,.011),(.008,.004,.007),m.skylight,bead,n=16)
    lid=pivot('Dot • eyelid',(0,-.023,0),socket)
    line('Dot • lash',[(.102*t,-.005-.009*(1-t*t),.026*(1-t*t),1.17-.86*t*t)
                       for t in np.linspace(-1.,1.,16)],.011,m.lid,lid)
    brow=pivot('Dot • brow',(0,.029,.159),socket)
    line('Dot • brow cord',[(.087*s*t,.011*t*t,.025*(1.-t*t),.985-.873*t*t)
                             for t in np.linspace(-1.,1.,14)],.016,m.lid,brow)
    return Lid(eye,lid,.102,.126,.026,.032,.071),bead,brow


def receiver(head,m,s,q):
    """Sewn cup with a turned-back edge. The entire ear swivels at the root."""
    root=pivot('Dot • receiver '+str(s),(.334*s,.004,.156),head)
    ear=pivot('Dot • ear',(.168*s,.003,.145),root,(.044,0,.353*s))
    profile=[(.002,-.089),(.182,-.074),(.27,-.021),(.291,.023),(.285,.078),
             (.261,.106),(.237,.115),(.217,.108),(.19,.068),(.1,.026),(.009,.017)]
    shells=lathe('Dot • shell',profile,[m.caramel,m.honey,m.custard,m.peach],ear,
                 rot=(pi/2,0,0),n=68,rings=[0,0,0,1,1,1,2,3,3,3],subdiv=1)
    shells.scale=(1.,1.018,1.)
    groom(shells,int(14374*q),.0164,.00127,m.honey,361+s,(.186*s,.663,.11),.327,
          select=lambda p:np.hypot(p[:,0],p[:,1])>.246)
    arc=[(.235*cos(a),-.114,.237*sin(a)) for a in np.linspace(0.,tau,82)[:-1]]
    line('Dot • ear welt',arc,.0075,m.custard,ear,closed=True)
    # The insertion is buried inside the cheek. Accent the inside of the cup only.
    line('Dot • cup seam',[(.169*s*cos(a),-.069,.171*sin(a),.611+.437*cos(a))
                       for a in np.linspace(-1.29,1.832,21)],.0092,m.blush,ear)
    return root


def feelers(head,m,s):
    socket=pivot('Dot • whisker pillow',(s*.162,-.528,-.098),head)
    for i,(rise,length) in enumerate([(.064,.489),(-.057,.54),(-.161,.456)]):
        path=[(s*(.019+length*t),-.038-.079*t+.177*t*t,
                (.023-.022*i)+rise*t-.074*t**3+.064*t*t,1.-.96*t**1.63)
               for t in np.linspace(0.,1.,15)]
        line('Dot • whisker',path,.0051,m.custard if i==1 else m.lid,socket)
    return socket


def pillbox(head,m,q):
    hat=pivot('Dot • pillbox',(-.012,.027,.323),head)
    ball('Dot • peak',(0.,-.266,.014),(.364,.286,.037),m.enamel,hat,(.119,0.,0.),56)
    line('Dot • peak trim',[(.352*sin(a),-.261-.286*cos(a),.011-.033*cos(a)) for a in
         np.linspace(-1.332,1.332,37)],.006,m.piping,hat)
    lathe('Dot • hat band',[(.347,.006),(.362,.021),(.359,.106),(.376,.118)],m.navy,hat,
          n=64,subdiv=1)
    torus('Dot • cord',(0.,0.,.056),.36,.0091,m.piping,hat,n=72)
    torus('Dot • braid',(0.,0.,.078),.362,.0072,m.brass,hat,n=72)
    crown=lathe('Dot • crown',[(.336,.081),(.369,.098),(.414,.155),(.427,.192),
            (.417,.235),(.376,.253),(.157,.276),(.024,.27)],m.indigo,hat,subdiv=1,n=68)
    groom(crown,int(5951*q),.009,.001,m.indigo,425)
    torus('Dot • red braid',(0,0,.197),.426,.013,m.scarlet,hat,n=72)
    for s in (-1,1):
        ball('Dot • hat button',(s*.346,-.102,.061),.032,m.edge,hat,n=22)
    crest=pivot('Dot • badge',(0,-.415,.145),hat,(-.184,0,0))
    disc('Dot • seal',ZERO,.094,.034,m.edge,crest,n=32)
    disc('Dot • hard enamel',(0,-.017,0),.078,.028,m.navy,crest,n=32)
    box('Dot • letter',(0,-.034,0),(.115,.014,.071),m.bone,crest,.004)
    line('Dot • fold',[(-.052,-.045,.032),(0,-.045,-.006),(.052,-.045,.032)],.005,m.edge,crest)
    disc('Dot • wax',(0,-.048,-.005),.016,.009,m.red,crest,n=16)
    return hat


def coat(root,m,q):
    body=pivot('Dot • jacket',(0.,0.,.476),root)
    cut=[(.273,-.399),(.338,-.371),(.366,-.308),(.361,-.21),(.302,-.069),
         (.336,.036),(.332,.126),(.293,.202),(.194,.274),(.142,.281)]
    jacket=lathe('Dot • coat',cut,m.indigo,body,n=64,subdiv=1)
    groom(jacket,int(15831*q),.01,.00123,m.indigo,120)
    torus('Dot • braid',(0,0,-.274),.357,.014,m.piping,body,n=56)
    torus('Dot • hem',(0,0,-.29),.365,.012,m.navy,body,n=56)
    for s in (-1,1):
        path=[(s*x,y,z) for x,y,z in [(.161,-.137,.228),(.159,-.274,.103),(.119,-.298,.016),
               (.129,-.289,-.091),(.145,-.323,-.213),(.148,-.331,-.269)]]
        line('Dot • piping',path,.0092,m.piping,body,smooth=True)
        for z,r in [(-.194,.347),(-.069,.294),(.048,.316),(.15,.292)]:
            ball('Dot • jacket button',(s*.086,-r,z),(.031,.019,.031),m.edge,body,n=20)
        ball('Dot • lapel',(s*.126,-.238,.178),(.155,.034,.052),m.navy,body,(0,-s*.56,s*.46))
        tab=pivot('Dot • knot',(s*.056,-.3,.169),body,(0,-.16*s,0))
        ball('Dot • bow',(s*.048,0,0),(.084,.058,.071),m.scarlet,tab)
        shoe=pivot('Dot • shoe',(s*.173,-.106,.066),root,(0,0,s*.172))
        ball('Dot • boot',ZERO,(.134,.204,.081),m.enamel,shoe,n=30)
        ball('Dot • sole',(.0,-.005,-.035),(.136,.201,.031),m.bronze,shoe,n=28)
    ball('Dot • bow knot',(0,-.312,.165),(.064,.053,.068),m.coral,body)
    tail=[(.0,.271,-.267,.98),(-.18,.437,-.279,.94),(-.527,.503,-.396,.837),
          (-.725,.317,-.436,.634),(-.882,.184,-.397,.441),(-.921,.279,-.303,.24)]
    line('Dot • tail',tail,.036,m.peach,body,smooth=True)
    return body


def arm(body,s,m,q):
    shoulder=V((s*.287,-.088,.099))
    upper=pivot('Dot • arm',shoulder,body)
    elbow=pivot('Dot • forearm',ZERO,body)
    for ob in (upper,elbow):
        ob.rotation_mode='QUATERNION'
    for ob in (upper,elbow):
        if ob==upper:
            garment=ball('Dot • sleeve',(0,0,-.428),(.116,.112,.65),m.indigo,ob,n=32)
        else:
            garment=lathe('Dot • sleeve',[(.047,-.984),(.059,-.897),(.064,-.791),
                    (.068,-.657),(.081,-.478),(.104,-.227),(.107,-.036),
                    (.091,.138),(.026,.204)],m.indigo,ob,n=32,subdiv=1)
        groom(garment,int(1761*q),.009,.00107,m.indigo,423+s,(.132,.036,-.611))
    for z,ma,rad in [(-.674,m.piping,.071),(-.771,m.scarlet,.069)]:
        cylinder('Dot • sleeve braid',(0,0,z),rad,.085,ma,elbow,.005,n=32)
    palm=pivot('Dot • hand '+str(s),ZERO,body)
    ball('Dot • paw',ZERO,(.081,.063,.097),m.peach,palm,n=32)
    for i in range(3):
        ball('Dot • finger',(s*(i-1)*.045,.008,.059-.013*abs(1-i)),
             (.032,.048,.081-.012*abs(1-i)),m.peach,palm,(0,s*(i-1)*.162,0),n=20)
    # A curled thumb goes round the edge of the letter. It touches the front
    # while the three fingers stay behind the airmail rule.
    ball('Dot • thenar',(-s*.015,-.048,-.016),(.056,.071,.049),m.peach,palm,n=29)
    ball('Dot • thumb',(-s*.068,-.103,.006),(.045,.042,.079),m.peach,palm,
         (.05,-s*1.022,.183*s),n=28)
    return shoulder,upper,elbow,palm


def bend(f,rig,s,co,angles):
    # The wrist goal is in torso space, so a letter held in both paws stays put.
    origin,upper,lower,hand=rig
    end=V(co)
    reach=end-origin
    span=reach.length
    u=reach.normalized()
    elbow=V((1.176*s,.189,-.877))
    pole=(elbow-u.dot(elbow)*u).normalized()
    joint=(origin+end)*.5+pole*sqrt(max(.0142,.227**2-(.5*span)**2))
    for ob,a,b in ((upper,origin,joint),(lower,joint,end)):
        v=b-a
        q=V((0,0,-1.)).rotation_difference(v)
        if q.dot(ob.rotation_quaternion)<0.:
            q.negate()
        key(ob,f,location=a,rotation_quaternion=q,scale=(1.,1.,v.length))
    key(hand,f,location=end,rotation_euler=angles)


class Dot:
    def __init__(self,parent=None,amount=1.):
        self.m=m=uniform()
        self.root=pivot('Dot • floor',ZERO,parent,scale=.19)
        self.body=coat(self.root,m,amount)
        self.neck=pivot('Dot • neck',(0,-.028,.258),self.body)
        self.head=pivot('Dot • face',(0,-.016,.242),self.neck)
        self.nose,self.jaw=portrait(self.head,m,amount)
        self.eyes={}
        self.ears={}
        self.arms={}
        self.whiskers={}
        for s in (-1,1):
            self.eyes[s]=button_eye(self.head,m,s)
            self.ears[s]=receiver(self.head,m,s,amount)
            self.whiskers[s]=feelers(self.head,m,s)
            self.arms[s]=arm(self.body,s,m,amount)
        self.cap=pillbox(self.head,m,amount)

    def act(self,f,head=ZERO,eyes=1.,look=(0.,0.),surprise=0.,chatter=0.,roll=0.,
            dip=0.,perked=0.,arms=None,pluck=0.):
        key(self.body,f,location=(0.,-.024,.476+dip),rotation_euler=(dip*-.57,roll,0.))
        key(self.neck,f,rotation_euler=head)
        key(self.cap,f,rotation_euler=(-.068+.047*perked,-.111+roll*.247,.061))
        key(self.nose,f,location=(0.,-.578-.019*pluck,-.039+.013*pluck),
            scale=(1.+.066*pluck,1.,1.-.043*pluck))
        key(self.jaw,f,rotation_euler=(.627*chatter-.596,0.,0.))
        for s in (-1,1):
            lid,bead,brow=self.eyes[s]
            lid.set(eyes[s>0] if isinstance(eyes,(list,tuple)) else eyes,f)
            key(bead,f,location=(.0134*look[0],-.022,.012*look[1]))
            key(brow,f,location=(0,.035+.014*surprise,.15+.038*surprise),rotation_euler=(0.,s*(.086-.231*surprise),0.))
            key(self.ears[s],f,rotation_euler=(.169-.171*perked,.133*s*(1.-perked)+.027*roll,
                    .126*s+perked*.144*s+.035*pluck))
            key(self.whiskers[s],f,rotation_euler=(0.,s*(.072*pluck-.078*surprise),.041*s*perked))
            co,angles=arms[s] if arms else ((s*.214,-.387,-.011),(-.28,-s*.48,s*.141))
            bend(f,self.arms[s],s,co,angles)


def dispatch(car,detail=1.):
    """Dot stands in front of the bundles, within reach of the open sorting hatch."""
    with collection('Cast  •  The west line'):
        dot=Dot(car,detail)
        dot.root.location=(0.,-.478,1.024)
        light('Post • left cheek',(-.156,-.766,1.308),'fff5d9',2.29,.226,(0.,-.493,1.175),
              parent=car,aspect=.831).visible_glossy=False
        light('Post • right cheek',(.243,-.641,1.181),'69b6ff',1.371,.228,(0.,-.493,1.17),
              parent=car,aspect=.536)
        light('Post • mouse rim',(.173,-.256,1.362),'69dfff',4.73,.181,(0.,-.46,1.164),
              parent=car,aspect=.393)
    return dot


def lookout(dot,f):
    """On the street below the long note. Dot hears it before she sees it."""
    from movement import blink,act,thump,land
    wind=thump(f,2372.,13.,18.)
    dip=act(f,(34.,.121),(63.,.23),(83.,-.093),(98.,-.171),(120.,.144),(174.,-.034),
               (2333.,.151),(2344.,.044),(2356.,.19),(2372.,.392),(2389.,.143))
    turn=act(f,(52.,.317),(84.,-.461),(118.,.193),(181.,.427),
              (2327.,-.442),(2341.,-.606),(2363.,.291),(2383.,.782))
    dot.act(f,(dip,.067*cos(.138*f),turn),blink(f,68.,111.,2339.,2375.),
            (turn,-dip*2.6),wind-.081,.38+.589*wind,.066*sin(.114*f),.009*cos(.416*f),
            .72*wind+.21*land(f,2353),pluck=.181*sin(.756*f))
