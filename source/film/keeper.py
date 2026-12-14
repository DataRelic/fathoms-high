"""Pip. Head and bill in a common socket, with separate soft parts for secondary motion."""
from math import exp
from craft import *
from atelier import compass
import inlay
from inlay import enamel
from eyes import Lid


def cloth(name, hue, wool=.18, grain=145):
    return material(name,hue,.78,sheen=wool,grain=(grain,.016,.32),spec=.24)


def patched(name, dark, pale, mask, blush=None):
    """Continuous flocked fabric, including the two-colour heart on the face."""
    mat = cloth(name,dark,.12,188)
    nt = mat.node_tree
    p = nt.nodes['Principled BSDF']
    if 'Pattern' not in nt.nodes:
        pat = node(nt,'Attribute',-1040,605,'Pattern')
        pat.attribute_name = 'Pattern'
        tint = node(nt,'MixRGB',-730,580,'Dyed wool')
        tint.inputs[1].default_value, tint.inputs[2].default_value = rgba(dark),rgba(pale)
        nt.links.new(pat.outputs['Fac'],tint.inputs[0])
        output = tint.outputs[0]
        if blush is not None:
            cheeks = node(nt,'Attribute',-960,860,'Blush')
            cheeks.attribute_name = 'Blush'
            mix = node(nt,'MixRGB',-460,725,'Peach')
            mix.inputs[2].default_value = rgba('fa8c61')
            nt.links.new(cheeks.outputs['Fac'],mix.inputs[0])
            nt.links.new(output,mix.inputs[1])
            output = mix.outputs[0]
        dye = node(nt,'MixRGB',-170,550,'Flecking')
        dye.blend_type = 'MULTIPLY'
        dye.inputs[0].default_value = .48
        nt.links.new(output, dye.inputs[1])
        nt.links.new(nt.nodes['Surface'].outputs[0],dye.inputs[2])
        nt.links.new(dye.outputs[0],p.inputs['Base Color'])
    def bind(ob):
        for keyname, arr in [('Pattern',mask),('Blush',blush)]:
            if arr is not None:
                field = ob.data.attributes.new(keyname,'FLOAT','POINT')
                field.data.foreach_set('value',np.asarray(arr,dtype=np.float32).ravel())
    return mat, bind


def groom(ob, count, length, radius, mats, seed=12, comb=(0,.42,-.48), frizz=.25, select=None):
    """Scatter tapered tufts on the rest mesh. Fibres follow the local grain, with curled tips."""
    if count<1:
        return
    rng = np.random.default_rng(seed)
    data = ob.data
    verts = np.empty((len(data.vertices),3),np.float32)
    norms = np.empty_like(verts)
    data.vertices.foreach_get('co',verts.ravel())
    data.vertices.foreach_get('normal',norms.ravel())
    tri = np.empty((len(data.loop_triangles),3),np.int32)
    data.loop_triangles.foreach_get('vertices',tri.ravel())
    tv = verts[tri]
    areas = np.linalg.norm(np.cross(tv[:,1]-tv[:,0],tv[:,2]-tv[:,0]),axis=1).astype('float64')
    choice = tri[rng.choice(len(areas),count,p=areas/areas.sum())]
    uvw = rng.dirichlet((1.,1.,1.),size=count)
    p = np.sum(verts[choice]*uvw[:,:,None],axis=1)
    n = np.sum(norms[choice]*uvw[:,:,None],axis=1)
    n /= np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-5)
    pull = np.asarray(comb)[None,:] + rng.normal(0,frizz,(count,3))
    tangent = pull-(pull*n).sum(axis=1,keepdims=True)*n
    heights = rng.uniform(.45,1.42,(count,1))*length
    random_tip = rng.normal(0,.23,(count,3))
    points = np.stack([p-n*length*.21, p+(.48*n+.39*tangent+.11*random_tip)*heights,
                       p+(.77*n+.94*tangent+random_tip)*heights],axis=1)
    weights = np.array([1.,.79,.035])*radius*rng.uniform(.55,1.3,(count,1))
    if not isinstance(mats,tuple):
        mats = (mats,)
    pattern = np.zeros(count)
    if len(mats)>1:
        field = np.empty(len(verts),np.float32)
        data.attributes['Pattern'].data.foreach_get('value',field)
        pattern = (field[choice]*uvw).sum(axis=1)>.5
    for i, mat in enumerate(mats):
        keep = pattern==i
        if select is not None:
            keep = keep & select(p)
        if np.any(keep):
            fibers(ob.name+' • fleece '+str(i+1),points[keep],weights[keep],mat,ob)


def fabric_shell(name,parent,radii,kind,down,white,amount):
    n,m = (192,110) if kind=='head' else (120,76)
    a,b,c = radii
    theta,phi = np.meshgrid(np.arange(n)*tau/n-pi,np.linspace(-pi*.5+.0001,pi*.5-.0001,m))
    z = np.sin(phi)
    k = np.abs(theta)
    if kind=='head':
        rad = np.cos(phi)**.91 * (1-.085*z)
        border = (.71-.37*np.exp(-np.square(k/.36))-.26*((k-.67)/1.06)**2)
        low = -.81+.08*np.cos(2*k)
        distance = ((z-(border+low)*.5)/((border-low)*.5).clip(.08))**2 + (k/1.69)**5
        mask = np.clip(.5+(1-distance)*9,0,1)
        blush = .84*np.exp(-((k-.985)/.255)**2-((z+.215)/.135)**2)*mask
    else:
        rad = np.cos(phi)**.91 * (1-.22*z)
        distance = ((z+.24)/1.06)**2 + (k/1.09)**2
        mask = np.clip(.5+(1-distance)*10,0,1)
        blush = None
    v = np.stack([a*rad*np.sin(theta),-b*rad*np.cos(theta),c*z],axis=-1).reshape(-1,3)
    mat,bind = patched('Felt • '+kind,'172337','fff1d8',mask,blush)
    ob = mesh(name,v.tolist(),quads(n,m,caps=True),mat,parent)
    bind(ob)
    if kind=='head':
        groom(ob,int(137000*amount),.0103,.00116,(down,white),select=lambda p:p[:,2]<.39)
    else:
        groom(ob,int(64000*amount),.019,.0018,(down,white))
    return ob


def bezel(pin,amount,gold,dark):
    """Rose in a spun gilt mount. The scale is the same forty-eight divisions
    the families make at high water. The inlay conforms to the cabochon."""
    from atelier import flecks
    n=144 if amount>.97 else 64
    metal=material('Pin • rolled gold','ec9738',.273,.896,.214,grain=(101,.00073,.163))
    ball('Pin • rim',ZERO,(inlay.RIM,.021,inlay.RIM),metal,pin,n=n)
    ball('Pin • glass',(0,-.009,0),(inlay.GLASS,.017,inlay.GLASS),dark,pin,n=n)
    torus('Pin • gallery',(0,enamel(.0712),0),.0712,.001879,gold,pin,(pi/2,0.,0.),n=n)
    torus('Pin • piping',(0,inlay.PIPE_Y,0),inlay.PIPE,.000763,gold,pin,(pi/2,0.,0.),n=n)
    if amount>.73:
        face=material('Pin • leaf','ffc55d',.29,.682,.376,emit=.463,tint='ffa92d')
        dial=[]
        pearls=[]
        for i in range(inlay.MINUTES):
            a=tau*i/inlay.MINUTES
            start=inlay.start(i)
            dial.append([(r*sin(a),enamel(r)-.00018,r*cos(a),1. if i%3==0 else .733)
                         for r in np.linspace(start,inlay.EDGE,7)])
            if i%6==0:
                r=inlay.PEARL
                pearls.append((r*sin(a),enamel(r)-.000611,r*cos(a),.00133))
        strokes('Pin • minutes',dial,.00047,face,pin,sides=2)
        flecks('Pin • hours',pearls,face,pin,n=12,m=7)
        rng=np.random.default_rng(74821)
        silver=material('Pin • silver dust','7be4ec',.261,.357,.314,emit=.525,tint='83ebeb')
        dust=[]
        for i in range(117):
            a=rng.uniform(-pi,pi)
            r=rng.uniform(.031,.062)
            dust.append((r*sin(a),enamel(r),r*cos(a),rng.uniform(.000163,.00054)))
        flecks('Pin • stars',dust,silver,pin,n=7,m=4)
    compass(pin,inlay.GOLD,gold,(0,inlay.GILT_Y,0))


def bonnet(head,amount,gold):
    hat = pivot('Cap • tilt',(0,0,.35),head,(-.105,-.115,-.27))
    red = cloth('Cap • poppy','bf2822',.23,110)
    knit = cloth('Cap • yarn','df3925',.20,95)
    purl = cloth('Cap • binding','ae2420',.22,184)
    warm = cloth('Cap • oat','ffe3a1')
    dark = material('Pin • midnight enamel','092435',.235,.467,.29,
                    grain=(3.74,.00411,.118,'0e5456'))
    crown = [(0.,.515,0.,0.),(.075,.518,-.006,0.),(.17,.493,-.03,.016),
             (.25,.441,-.069,.042),(.32,.369,-.117,.069),(.37,.277,-.167,.089),
             (.403,.168,-.216,.104),(.411,.052,-.266,.117),(.407,.012,-.292,.123)]
    def layer(h):
        return [float(np.interp(h,np.arange(len(crown)),x)) for x in zip(*crown)]
    # The underside shows during the tossed-cap silhouette. Knit it as a hollow shell.
    lining=cloth('Cap • lining','7e141c',.19,108)
    inside=[(r*.91,z*.92,r*.88,x,y) for z,r,x,y in reversed(crown)]
    shell=inside+[(r,z,r*.97,x,y) for z,r,x,y in crown]
    lathe('Cap • soft crown',shell,[lining,red],hat,n=88,subdiv=2,
          rings=[0]*len(inside)+[1]*(len(crown)-1))
    # Knit courses follow the bend of the crown. The stitches are actual plied cord.
    def st(h, a, add):
        z,r,x,y = layer(h)
        return (x+(r+add)*sin(a),y-(r*.97+add)*cos(a),z)
    rows = []
    for i in range(13):
        h = 1.515+i*.39
        num = round(layer(h)[1]*163)
        for j in range(num):
            a = (j+.5*(i%2))*tau/num
            w = tau/num*.37
            rows.append([st(h+.325,a-w,.005),st(h+.12,a-w*.56,.009),st(h,a,.0085),
                         st(h+.115,a+w*.55,.009),st(h+.325,a+w,.005)])
    strokes('Cap • stockinette',rows,.0068,knit,hat,sides=1)
    cuff_profile = [(.426,-.041),(.494,-.059),(.538,-.056),(.561,-.033),(.569,.007),
                    (.567,.103),(.555,.143),(.535,.151),(.485,.138),(.464,.046)]
    cuff = lathe('Cap • turnback',cuff_profile,red,hat,n=96,caps=False,loop=True,subdiv=1)
    paths = []
    bind = []
    for i in range(96):
        a = tau*i/96
        for offset in (-.007,.007):
            ring = []
            for j,(r,z) in enumerate(cuff_profile[1:9]):
                k = a+offset+.011*sin(j*.8)
                ring.append((r*sin(k),-r*cos(k),z))
            paths.append(ring)
        if i%2==0:
            bind.append([(.581*sin(k),-.581*cos(k),z) for k,z in
                         ((a-.029,.014),(a,.047),(a+.029,.014))])
    strokes('Cap • ribs',paths,.0135,knit,hat,smooth=True,sides=1,res=3)
    strokes('Cap • herringbone',bind,.005,warm,hat,sides=1)
    torus('Cap • welt',(0,0,.13),.548,.016,purl,hat,n=112)
    torus('Cap • trim',(0,0,-.032),.554,.012,purl,hat,n=112)
    groom(cuff,int(16000*amount),.014,.00125,knit,17)
    pom = pivot('Cap • bobble',(-.263,.113,.397),hat)
    puff = ball('Cap • pom',(-.04,.006,.073),(.124,.123,.125),knit,pom)
    groom(puff,int(12400*amount),.048,.00235,knit,49,(0,0,-.14),.47)
    pin = pivot('Pin • keeper',(.411,-.420,.048),hat,(0,0,.775),inlay.SCALE)
    bezel(pin,amount,gold,dark)
    return hat,pom,pin


def make_bill(head,gold):
    # Each section is a soft quadrant, narrowing sideways and deepening at the hinge.
    coal = material('Bill • slate','253c52',.36,coat=.08,grain=(65,.003,.23))
    honey = material('Bill • amber','ffb538',.35,coat=.18,grain=(56,.003,.13),sub=.1)
    red = material('Bill • coral','f44716',.32,coat=.16,grain=(70,.005,.16),sub=.11)
    flame = material('Bill • flame','ff6925',.35,coat=.12,grain=(75,.003,.16))
    shade = material('Bill • seam','5d1e21',.54)
    plum = material('Bill • interior','331826',.69)
    nostril = material('Bill • nostril','141e2a',.7)
    hinge = pivot('Bill • hinge',(0,-.461,-.073),head)
    jaw = pivot('Bill • lower',ZERO,hinge)
    # y (forward), breadth, smile, upper ridge, mandible, lean
    profile = [(.022,.096,.044,.10,.068,.00),(.051,.149,.039,.185,.101,-.028),
               (.092,.166,.024,.208,.115,-.041),(.132,.161,.014,.221,.119,-.037),
               (.169,.151,.003,.221,.115,-.029),(.188,.149,-.002,.218,.112,-.021),
               (.200,.143,-.007,.209,.105,-.017),(.215,.143,-.011,.213,.103,-.01),
               (.27,.129,-.024,.201,.094,.009),(.304,.118,-.031,.186,.086,.014),
               (.319,.110,-.035,.172,.080,.014),(.335,.107,-.039,.174,.076,.013),
               (.373,.093,-.052,.148,.067,.012),(.411,.071,-.067,.122,.051,.011),
               (.445,.046,-.089,.079,.034,.008),(.464,.028,-.108,.046,.019,.005),
               (.469,.012,-.115,.017,.01,0.)]
    bands = [0,1,0,0,0,1,1,3,3,2,2,3,2,2,2,2]
    for upper,root in [(True,hinge),(False,jaw)]:
        vertices = []
        n = 40
        for y,w,z,h,l,lean in profile:
            for i in range(n):
                a = tau*i/n
                k = sin(a)
                x = cos(a)*w
                if upper:
                    top = max(k,0)
                    vertices.append((x*(1-.22*top),-y-lean*top,z+.004+h*top+.003*min(k,0)))
                else:
                    bot = max(-k,0)
                    vertices.append((x*(.97-.1*bot),-y+.013*bot,z-.007-l*bot+.002*max(k,0)))
        indices = []
        for b in bands:
            for j in range(n):
                colored = (j<n//2)==upper
                indices.append((b if upper or b in (0,1) else 2) if colored else 4)
        indices.extend([0,2])
        mesh('Bill • '+('maxilla' if upper else 'mandible'),vertices,quads(n,len(profile),caps=True),
             [coal,honey,red,flame,plum],root,material_indices=indices,subdiv=2)
    for side in (-1,1):
        ball('Bill • corner',(side*.146,-.071,.023),(.045,.055,.057),honey,hinge)
        ball('Bill • nostril',(side*.129,-.119,.122),(.011,.018,.032),nostril,hinge,
             (.19,side*-.47,0),24)
        seam = [(side*(w-.005),-y,z-.001,.8 if y<.35 else .48) for y,w,z,*_ in profile[1:]]
        line('Bill • smile',seam,.006,shade,jaw,smooth=True)
    return jaw


def make_eye(parent,side,amber):
    s = side
    # Corneal bead and two catchlights sit in a dark stitched rim.
    rim = material('Eyes • pipe','38202b',.47)
    ink = material('Eyes • ink','101421',.54)
    glass = material('Eyes • obsidian','0b1121',.19,coat=.36,spec=.29)
    mahogany = material('Eyes • mahogany','754229',.295,coat=.2)
    bronze = material('Eyes • sun','be6f33',.3,.25)
    glint = emissive('Eyes • glints','fff9e6',3.)
    bounce = emissive('Eyes • reflected sky','b2e9ff',1.25)
    point = (.315*s,-.457,.055)
    socket = pivot('Eye • '+('port' if s>0 else 'starboard'),point,parent,(-.055,0,.59*s))
    eye = pivot('Eye • open',ZERO,socket)
    bead = pivot('Eye • glance',(0,-.018,0),eye)
    ball('Eye • russet trim',ZERO,(.118,.042,.136),rim,eye)
    ball('Eye • iris',(0,-.008,0),(.107,.048,.123),mahogany,eye)
    line('Eye • honey rim',[(.089*cos(t),-.045,.098*sin(t),.2+.8*sin((t-3.5)*1.15))
                            for t in np.linspace(3.5,5.99,15)],.009,bronze,eye)
    ball('Eye • pupil',ZERO,(.089,.053,.105),glass,bead,n=44)
    ball('Eye • light',(-.031,-.044,.044),(.021,.008,.023),glint,bead,(-.235,0,-.21),n=22)
    ball('Eye • glimmer',(.033,-.049,.022),(.008,.004,.008),bounce,bead,(-.117,0,.225),n=16)
    lid = pivot('Eye • lid',(0,-.022,0),socket)
    line('Eye • lash',[(.122*s*t,-.005-.008*(1-t*t),.031*(1-t*t),1.05-.84*t*t)
                       for t in np.linspace(-1,1,16)],.0125,ink,lid)
    brow = pivot('Eye • brow',(0,.024,.19),socket,(0,s*.04,0))
    line('Eye • brow stitch',[(s*t*.102,.014*t*t,.023*(1-t*t),1.1-.95*t*t)
                              for t in np.linspace(-1,1,13)],.017,ink,brow)
    # Flecks of the warm cheek.
    for i in range(3):
        theta = s*(.926+.094*i)
        z = -.117-.029*(i%2)
        ball('Cheek • fleck',(.607*sin(theta),-.574*cos(theta),z),
             (.008,.011,.019),amber,parent,(0,s*.33,theta),16)
    return Lid(eye,lid,.118,.136,.031,.035,.078),bead,brow


def wing_part(shoulder,side,dark,amount):
    # The sweep puts the primaries behind the elbow, leaving room to play.
    pinion = cloth('Wings • quills','243651',.15,130)
    tip = cloth('Wings • edge','425879',.17,115)
    profile = [(.009,-.669,.012,.043,.165),(.052,-.617,.076,.064,.13),
               (.09,-.55,.12,.076,.096),(.104,-.46,.154,.086,.054),
               (.121,-.315,.183,.09,.028),(.135,-.211,.196,.065,.003),
               (.124,-.09,.174,.04,0),(.102,-.024,.134,.018,0),(.065,.015,.096,0,0),
               (.009,.046,.014,-.007,0)]
    wing = lathe('Wing • folded',[(a,b,c,d*side,e) for a,b,c,d,e in profile],pinion,shoulder,n=36,subdiv=1)
    groom(wing,int(19000*amount),.019,.0017,dark,13,(0,.46,-.9))
    for i in range(4):
        ball('Wing • primary',(.124*side,.012+.075*i,-.411-i*.019),
             (.049,.073,.249-i*.018),[pinion,dark][i%2],shoulder,
             (.24+i*.07,.056*side,0),24)
    for i in range(3):
        line('Wing • bar',[(.202*side,-.086+i*.069,-.228,.1),
                           (.217*side,-.045+i*.069,-.294,.93),
                           (.207*side,-.018+i*.069,-.347,.12)],.012,tip,shoulder,smooth=True)


def webbed(u,a):
    """Closed sections from heel to toes. A gusset dips between the three pads.
    u goes across the sole. Angle zero is the leading edge of the foot.
    """
    j=abs(u)
    valley=exp(-((j-.354)/.117)**2)
    bridge=exp(-((j-.354)/.184)**2)
    edge=sqrt(max(0.,1.-u**4))
    end=-.158-(.199-.042*j*j-.059*valley)*edge
    rear=-.158+(.282-.082*j*j)*edge
    t=.5*(1.-cos(a))
    y=end+(rear-end)*t
    width=.099+.096/(1.+exp((y+.088)*18.1))
    x=u*width
    curve=max(0.,1.-u**6)**.39
    fold=exp(-((y+.272)/.164)**2)
    if sin(a)>0.:
        instep=exp(-(x/.091)**2-((y-.036)/.114)**2)
        raised=.061+.024*fold-.047*bridge*fold+.117*instep
        z=raised*curve*sin(a)**.768
    else:
        q=abs(sin(a))
        z=-.073*curve**.81*q**.742*(1.+.49*(1.-q))*(1.-.217*bridge*fold)
    return x,y,z-.015*curve*cos(a)**4


def boot(parent,side):
    foot = pivot('Foot • '+str(side),(.184*side,-.014,.072),parent,(0,0,side*.136))
    toes=material('Feet • mango','ff8026',.556,coat=.037,grain=(76,.0053,.263),sub=.073)
    lining=material('Feet • apricot','ec5816',.587,grain=(91,.004,.224))
    edge=material('Feet • fold','cf4315',.618,grain=(82,.003,.268))
    thread=material('Feet • saffron','ffc064',.657,sheen=.105,grain=(84,.002,.231))
    n,m=72,64
    verts=[webbed(sin(pi*(i/n-.5)),tau*j/m) for i in range(1,n) for j in range(m)]
    verts+=[webbed(-1,0.),webbed(1,0.)]
    faces=[]
    ids=[]
    for i in range(n):
        for j in range(m):
            k=(j+1)%m
            if i==0:
                f=(len(verts)-2,j,k)
            elif i==n-1:
                f=((i-1)*m+j,len(verts)-1,(i-1)*m+k)
            else:
                f=((i-1)*m+j,i*m+j,i*m+k,(i-1)*m+k)
            faces.append(f)
            ids.append(int(j>=m//2))
    mesh('Foot • three toes',verts,faces,[toes,lining],foot,subdiv=1,material_indices=ids)
    ball('Foot • ankle',(0,.024,.079),(.079,.086,.093),toes,foot)
    hem=[webbed(sin(pi*(i/n-.5)),0.) for i in range(n+1)]
    hem.extend(webbed(sin(pi*(i/n-.5)),pi) for i in range(n-1,0,-1))
    line('Foot • welt',hem,.0035,edge,foot,closed=True,smooth=True,sides=2)
    # Short, evenly spaced top stitches. Measure along the actual curved welt.
    loops=[]
    p=np.linspace(-.984,.984,257)
    for a in (.109,pi-.109):
        paths=np.asarray([webbed(u,a) for u in p])
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(paths,axis=0),axis=1))]
        steps=round(d[-1]/.029)
        for j in range(steps):
            pts=[]
            for t in np.linspace(-1.,1.,6):
                u=np.interp(d[-1]*(j+.5+.296*t)/steps,d,p)
                x,y,z=webbed(u,a+.014*t)
                pts.append((x,y,z+.0011*(1.-t*t),1.-.373*t*t))
            loops.append(pts)
    strokes('Foot • hand sewing',loops,.00216,thread,foot,smooth=True,sides=2)
    return foot


def shin(foot,body,side):
    # A native stretch constraint keeps the ankle attached on the long step up.
    from mathutils import Matrix
    socket=pivot('Pip • hip '+str(side),(.163*side,.006,-.23),body)
    shank=lathe('Foot • shin '+str(side),[(.059,0.),(.071,.029),(.067,.116),
                (.062,.209),(.072,.276)],bpy.data.materials['Feet • mango'],
                foot,(0,.025,.089),n=24)
    shank.data.transform(Matrix.Rotation(-pi/2,4,'X'))
    c=shank.constraints.new('STRETCH_TO')
    c.target=socket
    c.rest_length=.276
    c.volume='NO_VOLUME'


class Keeper:
    """All handles are native objects. Drivers are unnecessary when a shot is reopened."""
    def __init__(self,parent=None, detail=1.):
        self.root = pivot('Pip • mark',parent=parent)
        self.body = pivot('Pip • centre',(0,0,.644),self.root)
        self.head = pivot('Pip • head',(0,-.04,.581),self.body)
        down = cloth('Fuzz • midnight','172843',.14,150)
        white = cloth('Fuzz • cream','fff2da',.16)
        gold = material('Pin • gold','ffb343',.24,.79,coat=.16)
        amber = material('Fleck • cream','ffe7b3',.72)
        fabric_shell('Pip • head felt',self.head,(.604,.568,.538),'head',down,white,detail)
        fabric_shell('Pip • bib',self.body,(.456,.43,.538),'body',down,white,detail)
        self.feet = {}
        self.arms = {}
        self.eyes = {}
        for side in (-1,1):
            self.feet[side] = boot(self.root,side)
            shin(self.feet[side],self.body,side)
            ar = pivot('Pip • shoulder '+str(side),(.383*side,-.029,.231),self.body)
            self.arms[side] = ar
            wing_part(ar,side,down,detail)
            self.eyes[side] = make_eye(self.head,side,amber)
        self.jaw = make_bill(self.head,gold)
        self.hat,self.pom,self.pin = bonnet(self.head,detail,gold)
        for i in (-1,0,1):
            ball('Pip • tail fan',(i*.091,.409,-.205),(.095,.256,.078),down,
                 self.body,(.24,0,-.21*i))
        self.expression()

    def expression(self, open_eye=1., glance=(0,0), worry=0., lift=0., gape=0., frame=None):
        """glance in [-1,1]^2, worry in [-1,1], gape in radians."""
        def set_pose(ob, **data):
            if frame is None:
                for prop,value in data.items():
                    setattr(ob,prop,value)
            else:
                key(ob,frame,**data)
        for s,(lid,bead,brow) in self.eyes.items():
            k = float(open_eye[s>0] if isinstance(open_eye,(tuple,list)) else open_eye)
            lid.set(k,frame)
            set_pose(bead,location=(.014*glance[0],-.018,.016*glance[1]))
            set_pose(brow,rotation_euler=(0,s*(.045+worry*.335),0),
                     location=(0,.034+.018*lift,.173+.038*lift+.008*worry))
        set_pose(self.jaw,rotation_euler=(gape,0,0))
