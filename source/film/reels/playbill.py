"""Five still portraits for the private screening. An entire friend held in a breath."""
from performance import *
from atelier import flecks
from lightplay import single_bubble,light_ball
from footwork import PIVOT


# Lens, station point, aim, globe, radius, bearing of the gaze, roll, sky
SITTINGS=[
    (34.2,(4.982,-4.967,.668),(5.515,-1.311,1.497),(5.265,-1.761,1.744),.285,.886,.027,.936),
    (34.7,(4.411,-4.719,.473),(5.429,-1.422,1.536),(5.251,-1.721,1.792),.272,.939,-.018,.971),
    (37.3,(4.183,-5.191,1.161),(5.427,-1.352,1.539),(5.337,-1.651,1.742),.268,.928,.017,.813),
    (33.8,(5.194,-4.896,.914),(5.497,-1.534,1.441),(5.281,-1.817,1.687),.288,.908,-.019,.932),
    (49.9,(5.165,-5.382,.726),(4.704,-1.442,1.555),(5.252,-1.723,1.687),.257,.941,.019,.949),
]


def direct(u):
    u.set(tower='deck',pip=1.51,calf=2,portrait=((4.731,-1.345,1.686),.63,.956,1.32),
          time=104.,power=.385)
    u.s.render.use_motion_blur=False
    u.s['Film']='Fathoms High   •   The playbill'
    u.s['Conductor']='Five still photographs. Frame 7000 opens the set.'
    with collection('Glass  •  All in a breath'):
        sphere=single_bubble('Bubble • a whole ocean')
        lamp=light('Paper moon • silver',ZERO,'82ffff',2.34,.117,kind='POINT')
        spill=light('Paper moon • glow',ZERO,'5ddaff',6.28,.147,kind='POINT')
        spark=light_ball('Breath • compass',.042,'fff1a3',12.44,bulb=.168)
        motes=pivot('Breath • Milky Way')
        rng=np.random.default_rng(177)
        dust=emissive('Dust • gold','ffe1a2',5.122)
        ice=emissive('Dust • blue','97f5ff',2.878)
        stars=[]
        for i in range(127):
            a=rng.uniform(-1.214,5.021)
            r=rng.normal(.38,.116)
            spark_x,spark_z=cos(a)*r,sin(a)*r
            if spark_x<-.256 and spark_z<-.059:
                continue
            stars.append((spark_x,rng.uniform(-.244,.244),spark_z,rng.uniform(.0009,.0041)))
        for j,m in enumerate((dust,ice)):
            flecks('Breath • floating dust',stars[j::2],m,motes,n=8,m=4)
    for f in u.frames:
        i=min(max(0,f-7000),len(SITTINGS)-1)
        mm,cam,aim,globe,r,gaze,roll,night=SITTINGS[i]
        u.play(f)
        theta=.547
        pip=bird(u.pip,f,(4.175,-1.136,.166),theta,
                (-.315+.051*cos(i*1.476),-.132+.042*sin(i*1.41),gaze-theta),
                1.,(.947,.59),.413,.919,.116+.081*(i%2),(.037,.089,0.),
                left=(-.116,.317,0.),right=(-.281,-.387,.107),
                cap=(.026,-.09,-.443),fluff=(.339,-.231,.473),
                steps={s:planted(chart,495.) for s,chart in PIVOT.items()},gaze_drift=.091)
        p=V(globe)
        h=.194+sin(i*1.33)*.092
        purl=swim(u.purl,f,p+V((-.772*r,.003,-.033)),rot=(.1,-.261,h),size=.411*r,
                   phase=2.978+i*.341,push=.877,bank=.083,look=(-.893,-.381),chime=.619)
        key(sphere,f,location=p,scale=(r,)*3,rotation_euler=(0,0,.087*(i-2)))
        key(lamp,f,location=p+V((-.064,.018,.224)))
        key(spill,f,location=p+V((-.163,-.342,.125)))
        key(motes,f,location=p)
        key(spark,f,location=p+V((r*.686,-r*.537,r*.511)))
        u.view(f,cam,aim,mm,2.541,pip.eye.lerp(purl.eye,.464),roll,night=night,
               rose=.097,silk=.296,sea=.561,lunar=(-.929,.334,.166),solar=(-.355,.918,-.191),
               sat=1.112,exposure=-.307,bloom=.866,
               callPoint=p,callPower=.067,callRange=.421,callColor=(.109,.671,.995))
