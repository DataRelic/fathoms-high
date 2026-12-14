"""A place to send the sound. Terraced sea stacks, timber houses and a clock viaduct.
The low vault at (-52,-9) has a clear seven-metre passage on the outgoing course.
"""
from atelier import *
from masonry import Pieces
from trams import Transit
from mathutils import Matrix

# Easting, northing, lower quay, radius, rise to the crown, tower kind.
ISLANDS = [
    (-52,-35,-9.4,15.7,6.18,0),(-52,17,-8.8,15.8,7.21,1),
    (-88,-26,-8.5,15.7,6.3,1),(-93,11,-7.74,16.,6.7,2),
    (-121,-4,-6.7,13.36,7.41,0),(-134,37,-6.7,14.75,9.41,1),
    (-96,-74,-8.2,17.8,8.22,2),(-41,62,-10.,14.5,6.31,0),
    (36,59,-9.85,13.6,5.44,2),(68,31,-8.32,16.8,6.28,1),
    (94,68,-7.83,16.94,9.4,0),(113,9,-9.8,14.,6.36,1),
    (89,-28,-8.56,15.91,6.82,2),(48,-48,-8.92,13.75,5.44,0),
    (-31,-92,-8.21,13.28,6.85,1),(-89,99,-8.17,19.72,8.31,2),
    (-17,127,-7.92,12.,6.1,0),(28,134,-7.43,15.,9.1,1),
    (-158,-56,-7.57,17.06,8.8,2),(135,105,-8.,18.3,7.43,1),
]
BRIDGES = [(0,1,1.88,3),(0,2,-1.45,3),(1,3,-1.8,3),(2,4,-.73,3),
           (3,4,.31,3),(3,5,.18,4),(0,6,-1.2,5),(1,7,-1.54,3),(8,9,-1.39,3),
           (9,10,-.66,3),(10,11,-1.2,5),(11,12,-1.6,3),(12,13,-2.16,3),
           (6,14,-1.44,5),(7,15,-.55,4),(15,16,-.83,5),(16,17,-.58,3),
           (4,18,-.53,4),(10,19,-.87,4)]


def light_grid(m):
    # Each point of the city sees the same travelling pressure front at a different time.
    m.homes=[]
    m.flame=[]
    for i,(hue,strength) in enumerate([('ff9235',1.89),('ffbc55',3.69),('ffe994',5.21),('79dfea',1.89)]):
        lamp=emissive('Town • window '+str(i+1),hue,strength)
        nt=lamp.node_tree
        loc=node(nt,'NewGeometry',-1220,340,'Position')
        length=node(nt,'VectorMath',-984,340,'Radius')
        length.operation='LENGTH'
        nt.links.new(loc.outputs['Position'],length.inputs[0])
        def calc(name,op,x,y,a,b):
            f=node(nt,'Math',x,y,name)
            f.operation=op
            for j,t in enumerate((a,b)):
                if isinstance(t,(int,float)):
                    f.inputs[j].default_value=t
                else:
                    nt.links.new(t,f.inputs[j])
            return f
        d=calc('Wave travel','SUBTRACT',-732,483,0.,length.outputs['Value'])
        m.flame.append(d.inputs[0])
        local=calc('Scale','DIVIDE',-544,283,d.outputs[0],6.9)
        local.use_clamp=True
        fall=calc('Dissolve','SUBTRACT',-537,46,d.outputs[0],10.)
        tail=calc('Remainder','DIVIDE',-317,-30,fall.outputs[0],19.)
        tail.use_clamp=True
        wave=calc('Crest','SUBTRACT',-303,231,local.outputs[0],tail.outputs[0])
        peak=calc('Glow','MULTIPLY',-61,80,wave.outputs[0],strength*2.97)
        plus=calc('Steady light','ADD',159,91,peak.outputs[0],strength*.693)
        em=nt.nodes['Light']
        em.location=(385,449)
        nt.nodes['Material Output'].location=(634,427)
        nt.links.new(plus.outputs[0],em.inputs['Strength'])
        m.homes.append(lamp)
    m.stone=material('Quay • slate','293048',.746,grain=(17,.06,.34,'5c5761'))
    m.rock=material('Stack • basalt','1f273f',.749,grain=(43,.147,.46,'5c5364'))
    m.limestone=material('Quay • stone','7c6860',.696,grain=(25,.046,.32,'b79069'))
    m.sills=material('House • trim','bd9e71',.67,grain=(33,.02,.34,'f8ce92'))
    m.facade=[material('House • plaster '+str(i),a,.73,grain=(19,.041,.241))
              for i,a in enumerate(('ac5837','456f78','e5b270','72453c','b6563b','bf905a','38576b','ca966c'))]
    m.dark=material('House • dark window','213349',.26,.36,coat=.27)


def arch_shape(w,h,res=7):
    return [(-w*.5,0.),(w*.5,0.),*((w*.5*cos(a),h-w*.5+w*.5*sin(a)) for a in np.linspace(0,pi,res))]


def build_house(idx,m,rng):
    b=Pieces()
    floors=2+int(idx%4==0)+int(idx in (4,7))
    w=2.64+rng.uniform(-.32,.3)
    d=2.74+rng.uniform(-.23,.37)
    h=1.45*floors
    peak=rng.uniform(.89,1.89)
    plaster=m.facade[idx%len(m.facade)]
    roof=[m.tile,m.coral,m.blue,m.tile,m.tile,m.copper,m.sea][idx%7]
    b.block((0,0,(h-2)*.5),(w,d,h+2.),plaster)
    b.block((0,0,-.23),(w+.21,d+.21,.431),m.stone)
    for x in (-.5*w,.5*w):
        for y in (-.5*d,.5*d):
            b.block((x,y,h*.49),(.103,.103,h*1.09),m.sills)
    for j in range(floors+1):
        b.block((0,0,1.45*j),(w+.169,d+.148,.093),m.sills)
    shape=[(-.5*w,h),(.5*w,h),(0,h+peak)]
    b.custom(shape,0,d,plaster)
    for side in (-1,1):
        def end(x):
            return h+peak-(x/(.5*w))*peak
        for k in range(7):
            x1=(k-.14)/7*w*.556
            x2=(k+1.)/7*w*.556
            pts=[(side*x,z) for x,z in [(x1,end(x1)),(x2,end(x2)),(x2,end(x2)+.126),(x1,end(x1)+.081)]]
            b.custom(pts,0,d+.396,roof)
        b.block((side*.55*w,0,h-.082),(.096,d+.422,.106),m.bronze)
    b.block((0,0,h+peak+.109),(.163,d+.534,.17),m.copper)
    b.profile((0,-d*.5-.018,h+peak*.312),[(.237,0.),(.227,.06)],m.bronze,12,axis='Y')
    b.profile((0,-d*.5-.019,h+peak*.312),[(.17,.062),(.16,.07)],m.homes[idx%3],12,axis='Y')
    for level in range(floors):
        for col in range(3):
            x=w*.306*(col-1)
            y=-d*.5
            z=.312+level*1.45
            door=level==0 and col==1
            if door:
                b.block((0,y-.042,.601),(.628,.105,1.203),m.teal)
                b.block((0,y-.123,.915),(.443,.074,.328),m.homes[1])
                b.block((0,y-.126,1.271),(.893,.425,.129),roof)
                continue
            lamp=m.homes[int(rng.integers(3))] if rng.random()<.782 else m.dark
            b.custom([(x+u,z+v) for u,v in arch_shape(.459,.894)],y-.017,.081,m.blue)
            b.custom([(x+u,z+v+.058) for u,v in arch_shape(.356,.774)],y-.068,.038,lamp)
            b.block((x,y-.094,z+.397),(.034,.022,.737),m.bronze)
            b.block((x,y-.095,z+.504),(.386,.021,.047),m.bronze)
            b.block((x,y-.082,z+.022),(.539,.19,.081),m.sills)
        for side in (-1,1):
            for col in (-1,0,1):
                x=side*(w*.5+.015)
                y=.291*d*col
                z=.715+level*1.45
                b.block((x,y,z),(.084,.441,.813),m.blue)
                ma=m.homes[int(rng.integers(3))] if rng.random()<.68 else m.dark
                b.block((x+side*.045,y,z),(.021,.331,.686),ma)
                b.block((x+side*.057,y,z+.098),(.023,.339,.046),m.bronze)
            if idx%3:
                b.block((side*w*.242,d*.5,z),(w*.269,.081,.741),m.blue)
                for a in (-1,1):
                    b.block((side*w*.242+a*w*.058,d*.5+.05,z),(w*.091,.056,.633),m.homes[(level+idx)%3])
    if idx%2:
        z=h-1.339
        b.block((0,-d*.5-.278,z),(w*.889,.565,.118),m.limestone)
        for u in np.linspace(-.418,.418,12):
            b.block((u*w,-.5*d-.504,z+.254),(.029,.038,.504),m.black)
        b.block((0,-.5*d-.514,z+.521),(.884*w,.053,.039),m.brass)
    x=rng.choice([-1.,1.])*.31*w
    b.block((x,d*.274,h+peak*.49),(.379,.419,peak*.937),plaster)
    b.block((x,d*.274,h+peak*.935),(.489,.538,.146),m.bronze)
    if idx%3==1:
        b.cylinder((0,0,h+peak+.521),.034,.969,m.edge,8)
        b.profile((0,0,h+peak+.982),[(.032,-.095),(.111,0.),(.02,.151)],m.edge,8)
    b.bake('House • '+str(idx+1),bevel=.012)


def build_belfry(idx,m):
    b=Pieces()
    h=[7.8,6.2,8.5][idx]
    n=8 if idx!=1 else 12
    b.profile(ZERO,[(2.9,-4.),(2.66,.83),(2.296,1.2),(2.181,h*.69),(2.24,h*.91),
             (2.438,h),(2.446,h+.28)],m.facade[[2,1,3][idx]],n)
    for z,r,w,ma in [(2.,2.66,.245,m.bronze),(h*.684,2.416,.201,m.brass),
                     (h,2.65,.33,m.teal),(h+.286,2.713,.169,m.brass),(h+2.73,2.61,.199,m.copper)]:
        b.cylinder((0,0,z),r,w,ma,32)
    for j in range(n):
        a=(j+.5)*tau/n
        for x in (-.33,.33):
            rad=2.104 if n==8 else 2.169
            b.block(rpos(rad,a+x*.527,h*.453),(.443,.16,h*.312),m.blue,a+x*.527)
            b.block(rpos(rad+.091,a+x*.527,h*.453),(.284,.066,h*.293),m.homes[(j+idx)%3],a+x*.527)
        b.cylinder(rpos(2.279,a,h+1.474),.136,2.761,m.sills,10)
        b.cylinder(rpos(2.279,a,h+2.413),.219,.401,m.edge,12)
        b.cylinder(rpos(2.279,a,h+.611),.215,.295,m.teal,12)
    b.profile((0,0,h),[(1.618,.329),(1.833,1.357),(1.62,2.736)],m.homes[1 if idx!=1 else 3],n)
    for z in (.754,1.92,2.149):
        b.cylinder((0,0,h+z),1.884,.089,m.brass,n)
    if idx==0:
        rows=[(2.874,2.684),(2.462,3.041),(2.16,3.854),(1.65,4.601),(.867,5.176),(.324,5.358),(.224,5.848)]
    elif idx==1:
        rows=[(2.675,2.69),(1.746,3.206),(1.389,4.507),(.812,5.94),(.403,6.76),(.075,8.313)]
    else:
        rows=[(2.719,2.64),(2.037,3.084),(2.48,3.97),(2.3,4.7),(1.59,5.391),(.777,5.935),(.23,6.953)]
    b.profile((0,0,h),rows,[m.tile,m.coral,m.sea][idx],32,smooth=True)
    for j in range(12):
        a=tau*j/12
        for (r,z),(r2,z2) in zip(rows,rows[1:]):
            v=[]
            for radius,high in [(r,z),(r2,z2)]:
                for q in range(5):
                    v.append(rpos(radius+.044*cos(tau*q/5),a+.048*sin(tau*q/5)/max(radius,.35),h+high))
            b.insert(v,quads(5,2),m.edge)
    z=h+rows[-1][1]
    b.cylinder((0,0,z+.533),.08,1.57,m.edge)
    b.profile((0,0,z+.839),[(.07,-.24),(.247,-.091),(.251,.072),(.012,.317)],m.homes[2])
    b.bake('Campanile • '+str(idx))
    for i in range(4):
        p=turned('Clock • face',2.167,i*pi/2,h*.844)
        disc('Clock • shadow',ZERO,1.078,.253,m.bronze,p)
        disc('Clock • face',(0,-.148,0),.909,.083,m.homes[2],p)
        rim('Clock • housing',(0,-.124,0),1.027,.109,m.copper,p,n=32)
        for j in range(12):
            a=j*tau/12
            box('Clock • index',(.757*sin(a),-.205,.757*cos(a)),(.062,.021,.161),m.bronze,p,0,(0,a,0))
        for a,r in [(-.468,.328),(1.097,.266)]:
            box('Clock • hand',(r*sin(a),-.233,r*cos(a)),(.067,.056,r*2.1),m.blue,p,0,(0,a,0))


def bridge(parent,m,a,b,height,n):
    x,y,_,r,*_=ISLANDS[a]
    x1,y1,_,r1,*_=ISLANDS[b]
    center=((x+x1)*.5,(y+y1)*.5,height)
    length=sqrt((x1-x)**2+(y1-y)**2)-.88*(r+r1)
    n=min(n,max(1,round(length/5.62)))
    angle=atan2(y1-y,x1-x)
    root=pivot('Viaduct • %02d–%02d'%(a,b),center,parent,(0,0,angle))
    step=length/n
    kit=Pieces()
    # Two belvederes house lifts down to the lower quays.
    for q,lower,sign in [(-length*.5,ISLANDS[a][2]-height,-1),(length*.5,ISLANDS[b][2]-height,1)]:
        step_x=q+sign*1.123
        kit.block((step_x,0,(lower+.231)*.5),(2.93,3.786,.231-lower),m.stone)
        for k in range(4):
            u=lower+(k+.69)*(-lower/4.)
            kit.block((step_x,0,u),(3.14,3.89,.196),m.limestone)
            for sx in (-1,1):
                kit.block((step_x-sx*1.381,0,u-.47),(.285,3.88,.73),m.teal)
                kit.block((step_x-sign*1.554,sx*1.142,u-.466),(.034,.487,.555),m.homes[2])
        kit.block((step_x,0,.159),(3.42,4.122,.32),m.brass)
        for side in (-1,1):
            kit.block((step_x,side*1.76,1.36),(3.02,.26,2.2),m.teal)
            kit.block((step_x,side*1.91,1.362),(1.538,.08,1.297),m.homes[(a+b)%3])
            for dx in (-.5,0.,.5):
                kit.block((step_x+dx,side*1.96,1.369),(.067,.045,1.312),m.bronze)
        kit.block((step_x,0,2.47),(3.49,4.16,.269),m.brass)
        kit.block((step_x,0,2.671),(3.538,4.28,.189),m.teal)
        kit.profile((step_x,0,2.74),[(1.829,0.),(1.149,.711),(.312,1.126),(.094,1.859)],m.coral,8)
        kit.cylinder((step_x,0,4.588),.149,.172,m.homes[1])
    kit.block(ZERO,(length,2.51,.47),m.stone)
    kit.block((0,0,.207),(length,2.786,.164),m.limestone)
    for side in (-1,1):
        kit.block((0,side*1.249,.637),(length,.071,.046),m.brass)
        kit.block((0,side*1.249,-.145),(length,.173,.127),m.brass)
        for x in np.arange(-length*.5,length*.5,.792):
            kit.block((x,side*1.246,.441),(.061,.064,.501),m.bronze)
    for j in range(n+1):
        q=(j-.5*n)*step
        kit.block((q,0,-7.243),(1.284,2.181,14.39),m.stone)
        kit.block((q,0,-3.95),(1.911,2.521,.448),m.limestone)
        kit.block((q,0,-4.186),(1.978,2.598,.115),m.brass)
        # The shaft continues far enough down to disappear into the cloud, even at low tide.
        kit.block((q,0,-25.46),(1.773,2.442,42.58),m.stone)
        for z in (-4.682,-7.417,-10.152,-12.887,-15.622):
            kit.block((q,0,z),(1.912,2.598,.163),m.limestone)
            kit.block((q,0,z-.115),(1.824,2.509,.071),m.brass)
            if z>-12.1:
                for s in (-1,1):
                    for side in (-1,1):
                        kit.block((q+.571*s,side*1.248,z-1.412),(.112,.094,2.581),m.limestone)
                    kit.block((q+s*.914,0,z-1.412),(.085,.174,2.19),m.homes[0])
        for side in (-1,1):
            kit.block((q,1.29*side,-1.932),(.863,.191,3.725),m.limestone)
            kit.block((q,1.415*side,-1.773),(.253,.116,1.994),m.homes[1])
            kit.cylinder((q,1.264*side,1.047),.078,1.693,m.blue)
            kit.profile((q,1.264*side,1.72),[(.086,-.287),(.167,-.107),(.194,.31),(.085,.457)],m.homes[2],8)
            kit.profile((q,1.264*side,1.72),[(.236,.315),(.085,.611),(.04,.674)],m.bronze,8)
        if j==n:
            break
        centerX=q+step*.5
        half=step*.5-.487
        for side in (-1.,1.):
            for jx in range(19):
                theta=pi*(jx+1)/20.
                x=centerX+half*cos(theta)
                z=-4.458+4.072*sin(theta)
                kit.cylinder((x,side*1.239,z),.058,.112,m.homes[1],10)
            for jx in range(7):
                theta=pi*(jx+1)/8.
                x=centerX+(half-.039)*cos(theta)
                z=-4.696+4.072*sin(theta)
                kit.block((x,side*.875,z),(.096,.313,.093),m.homes[2])
        for y,width,outline in [(0,2.191,False),(-1.13,.172,True),(1.13,.172,True)]:
            for p in range(21):
                v,w=pi*p/21,pi*(p+1)/21
                left,right=centerX+half*cos(v),centerX+half*cos(w)
                dz1,dz2=-4.61+4.072*sin(v),-4.61+4.072*sin(w)
                shape=[(left,dz1),(right,dz2),(right,dz2+.35 if outline else -.13),(left,dz1+.35 if outline else -.13)]
                kit.custom(shape,y,width,m.limestone if outline else m.stone)
        for x in np.linspace(q+.85,q+step-.85,9):
            for side in (-1.,1.):
                kit.block((x,1.38*side,.061),(.086,.109,.076),m.homes[0])
    kit.bake('Viaduct • vaults',root,bevel=.018)
    for side in (-1,1):
        cables=[]
        bulbs=[]
        for j in range(n):
            def span(u):
                return ((j-.5*n+u)*step,side*1.287,1.54-.614*4*u*(1.-u))
            cables.append([span(u) for u in np.linspace(0.,1.,21)])
            bulbs.extend([(*span(u),.068) for u in np.linspace(.061,.939,11)])
        strokes('Viaduct • garland',cables,.018,m.bronze,root,sides=1)
        flecks('Viaduct • lamps',bulbs,m.homes[1],root,n=8,m=4)
    return root,length


def windmill(root,m,scale,offset):
    """An eight-sided mill with a swept, slightly pitched canvas wing."""
    p=pivot('Mill • tarred timber',ZERO,root,(0,0,offset),scale)
    kit=Pieces()
    kit.profile(ZERO,[(3.118,-3.3),(3.008,.291),(2.47,1.314),(2.199,4.86),(1.431,9.674),
                      (1.629,10.04)],m.bone,12)
    for z,r,h,ma in [(1.1,2.75,.319,m.teal),(4.8,2.732,.254,m.teal),(5.21,2.29,.109,m.edge),
                     (9.993,1.947,.263,m.brass)]:
        kit.cylinder((0,0,z),r,h,ma,16)
    for j in range(12):
        a=(j+.5)*tau/12
        kit.block(rpos(2.58,a,5.203),(.073,.081,.821),m.bronze,a)
        kit.block(rpos(2.6,a,5.63),(1.42,.083,.072),m.edge,a)
        for z,rad in [(2.98,2.359),(6.47,1.954),(8.46,1.66)]:
            if z<3. and j%2:
                continue
            kit.block(rpos(rad-.071,a,z),(.68,.241,1.178),m.teal,a)
            kit.block(rpos(rad+.069,a,z),(.524,.081,.987),m.homes[1 if j%3 else 2],a)
            kit.block(rpos(rad+.104,a,z),(.557,.061,.063),m.bronze,a)
    kit.profile((0,0,9.997),[(2.,0.),(1.943,.465),(1.596,1.155),(.724,1.654),
                (.431,1.817),(.05,2.61)],m.coral,24)
    kit.bake('Mill • tower',p)
    disc('Mill • axle',(0,-1.49,9.582),.222,3.54,m.bronze,p)
    wheel=pivot('Mill • sails',(0,-3.042,9.582),p)
    disc('Mill • hub',ZERO,.413,.747,m.brass,wheel)
    flat_star('Mill • star',(0,-.396,0),.299,.075,m.warm,wheel)
    for i in range(4):
        vane=pivot('Mill • wing',ZERO,wheel,(0,i*pi/2,0))
        k=Pieces()
        k.block((0,0,3.109),(.132,.179,6.293),m.bronze)
        cloth=pivot('Mill • outboard',ZERO,vane,(0,0,.313))
        k.block((-.681,.031,4.027),(1.373,.029,4.357),m.bone)
        k.block((-1.348,0,4.026),(.091,.117,4.552),m.bronze)
        for z in np.linspace(1.82,6.178,9):
            k.block((-.661,-.048,z),(1.497,.081,.049),m.bronze)
        for z in (1.982,5.799,6.049):
            k.block((-.674,-.023,z),(1.314,.027,.195),m.coral)
        k.bake('Mill • canvas and spars',cloth)
        ball('Mill • tip light',(0,0,6.269),.094,m.homes[2],vane,n=12)
    return wheel


def stack(parent,m,index,homes,bells,seed):
    x,y,z,r,rise,tower=ISLANDS[index]
    rng=np.random.default_rng(seed+index*117)
    p=pivot('Quay • %02d'%index,(x,y,z),parent)
    kit=Pieces()
    kit.profile(ZERO,[(r*1.064,-20.),(r,-6.),(r*.978,-.1),(r*.949,.27)],m.rock,36)
    for j in range(33):
        a=tau*j/33
        cap=rng.uniform(-.78,.62)
        radius=rng.uniform(.95,2.13)
        kit.profile(rpos(r*.961,a,0),[(radius*1.52,-13.),(radius*1.13,cap-1.46),
                    (radius,cap-.53),(radius*.61,cap)],m.rock if j%3 else m.stone,7)
    for j,(rad,zz) in enumerate([(r,.31),(r*.685,rise*.53),(r*.398,rise)]):
        kit.cylinder((0,0,zz-2.36),rad-.19,4.81,m.stone,48)
        kit.cylinder((0,0,zz-.126),rad+.04,.246,m.limestone,48)
        kit.cylinder((0,0,zz+.012),rad+.089,.078,m.brass,48)
        count=round(tau*rad/1.43)
        for k in range(count):
            a=tau*k/count
            kit.block(rpos(rad-.185,a,zz-.892),(.237,.187,1.068),m.bronze,a)
            kit.block(rpos(rad-.085,a,zz-.782),(.139,.12,.712),m.homes[k%2],a)
        if j<2:
            track=rad-2.273
            n=int(tau*track/(3.853 if j==0 else 3.421))
            offset=rng.uniform(-.31,.31)
            for k in range(n):
                if (k+index)%12==0:
                    continue
                turn=tau*k/n+offset
                scale=rng.uniform(.816,1.091)
                length=rng.uniform(.763,1.173) if j==0 else rng.uniform(1.014,1.379)
                instance('Town • house',homes[int(rng.integers(len(homes)))],
                         rpos(track+rng.uniform(-.27,.27),turn,zz),p,(0,0,turn+rng.uniform(-.146,.146)),
                         (scale,scale,length))
    kit.bake('Town • terraces',p)
    wheel=None
    if index in (3,6,8,11,15,18):
        quay=pivot('Town • mill',(0,0,rise),p)
        wheel=windmill(quay,m,rng.uniform(.831,1.048),{3:1.128,6:2.19,8:-.353,11:-.97,15:.58,18:2.3}[index])
    else:
        instance('Town • campanile',bells[tower],(0,0,rise),p,(0,0,index*.791),rng.uniform(.794,1.083))
    if index%2==0 and wheel is None:
        cables=[]
        bulbs=[]
        for j in range(6):
            a=tau*j/6
            def co(t):
                return rpos(2.591+t*(r-3.09),a+.092*t,rise+7.02-t*(rise+1.41)-1.22*sin(t*pi))
            cables.append([co(f) for f in np.linspace(0,1,16)])
            px,py,top=co(1.)
            kitpole=Pieces()
            kitpole.cylinder((px,py,(top+.28)*.5),.055,top+.19,m.brass,8)
            kitpole.cylinder((px,py,top+.095),.098,.173,m.homes[2],8)
            kitpole.bake('Town • string anchor',p)
            bulbs.extend([(*co(f),.086) for f in np.linspace(.07,.938,12)])
        strokes('Town • wires',cables,.024,m.bronze,p,sides=1)
        flecks('Town • festoons',bulbs,m.homes[2],p,n=7,m=4)
    return wheel


class Harbour:
    def __init__(self,indices=None):
        self.m=palette()
        m=self.m
        light_grid(m)
        self.root=pivot('The archipelago')
        homes=[]
        bells=[]
        rng=np.random.default_rng(143)
        for i in range(13):
            with collection(f'House design {i:02d}',False) as group:
                build_house(i,m,rng)
            homes.append(group)
        for i in range(3):
            with collection(f'Belfry design {i:02d}',False) as group:
                build_belfry(i,m)
            bells.append(group)
        ids=list(range(len(ISLANDS))) if indices is None else indices
        self.mills={}
        for i in ids:
            with collection('District %02d'%i):
                wheel=stack(self.root,m,i,homes,bells,72361)
                if wheel is not None:
                    self.mills[i]=wheel
        self.rail=Transit()
        with collection('The viaducts'):
            for a,b,h,n in BRIDGES:
                if a in ids and b in ids:
                    root,length=bridge(self.root,m,a,b,h,n)
                    self.rail.add(a,b,root,length,m)

    def wave(self,f,radius):
        self.rail.play(f)
        for k in self.m.flame:
            key(k,f,default_value=radius)
        for i,wheel in self.mills.items():
            key(wheel,f,rotation_euler=(0,i*.541+f*(.018+.0037*(i%4)),0))
