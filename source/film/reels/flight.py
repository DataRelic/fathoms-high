"""VIII. A kiss, a turn, a shoal of brass and a pair of dancing whales."""
from performance import *
from lightplay import fin_tip, wake, sprinkle, burst, coverage, Ripple
from reels.answer import hear, immensity, floodlights, ATLAS_SIZE, eye_frame
from reels.airborne import DEEP, KEEL, FINCH, FLUTTER, great, little
from footwork import PAD
from currents import BRIGHT, School
from touch import Rostrum
from undertone import undertone


def direct(u):
    return (found,vault,slipstream,turn,rollover)[u.no-39](u)


def embrace(w,adult,a,f,contact=None):
    """Purl rides a sector of the turning rostrum. Lead the new impulse with the nose,
    then uncurl the flukes after the change of direction."""
    if f<3448:
        return hear(w,f)
    x,theta=act(f,(3447,.006,.497),(3458,.008,.662),(3478,.014,.916),
                (3495,.016,.824),(3508,.021,.607),(3517,.027,.715))
    point=a.mat@V(adult.surface(x,theta))
    rot=act(f,(3447,-.283,.339,9.735),(3458,-.143,.244,9.603),
            (3466,-.051,-.021,9.408),(3482,.16,.064,9.377),
            (3497,.232,.082,9.515),(3509,.067,.27,9.414),
            (3522,-.173,1.107,9.211),(3531,-.257,1.253,8.916),
            (3544,-.741,.854,7.922),(3558,-.609,.109,6.869),
            (3572,-.106,-.05,6.38))
    size=.954
    kiss=point-(Euler(rot).to_matrix()@V((0.,0.,w.profile[0][-1])))*size
    kiss+=a.mat.to_quaternion()@V((0.,.037,.014))
    if f<3519:
        load=act(f,(3456,0.),(3460,.977),(3469,.37),(3482,.293),
                 (3496,.782),(3502,.516),(3509,0.))
        w.press(f,load)
        kiss=contact.seat(a.mat,kiss,rot,size,load)
    if f<=3458:
        hear(w,f)
        kiss=w.root.location.lerp(kiss,smooth(3447.01,3458.,f))
    launch=V(travel(f,(3506,18.383,.079,5.269),(3517,17.937,-.414,6.648),
                    (3531,18.459,-1.409,9.568),(3544,18.286,-2.863,11.493),
                    (3559,16.619,-3.291,11.996),(3573,14.286,-3.599,11.847)))
    pos=kiss.lerp(launch,smooth(3506,3519,f))
    phase=3.8+(f-2836)*.0586+.13*sin((f-2836)*.0586)+4.84+2.723*smooth(3501,3566,f)
    eyes=act(f,(3447,0.),(3451,.671),(3456,.447),(3462,0.),(3497,0.),
               (3512,.913),(3526,1.),(3569,.969))*blink(f,3542)
    gaze=act(f,(3445,.831,.588),(3468,.741,.438),(3496,.572,.287),
              (3517,.754,.715),(3532,.635,.233),(3552,-.047,-.192),(3571,-.748,-.061))
    push=act(f,(3446,1.137),(3464,.666),(3492,.324),(3508,.727),(3536,1.183),(3568,.664))
    spread=act(f,(3446,.002),(3464,.546),(3486,.343),(3508,-.184),(3529,.49),
               (3541,.814),(3556,.183),(3571,-.216))
    return swim(w,f,pos,rot,size,phase,push,bank=.175+1.54*rot[0],spread=spread,
                twist=.31*sin(.071*f),eyes=eyes,look=gaze,
                chime=.19+.842*sing(f,'flight',2.,8.,.462)+.738*thump(f,3458,4.,24.))


def drift_lights(u):
    with collection('A blue ocean  •  Moonlight'):
        lamp=light('Purl • lamp',ZERO,'ffe3ac',141.,2.77,kind='POINT')
        spill=light('Purl • blue',ZERO,'5fcfff',96.,1.31,kind='POINT')
        lamp.visible_glossy=False
        spill.visible_glossy=False
    return lamp,spill


def kiss_lights(rig,f,p):
    lamp,spill=rig
    key(lamp,f,location=p.nose+V((-2.216,-2.319,2.68)))
    key(spill,f,location=p.nose+V((1.187,-1.271,1.616)))
    key(spill.data,f,energy=48.713+317.*thump(f,3459,6.,22.)+57.*sing(f,'flight',2.1,7.,.68))


def found(u):
    u.set(calf=3,mother=3,power=.361)
    floodlights(u)
    rig=drift_lights(u)
    contact=Rostrum(u.atlas,u.purl)
    paths={-1:{},1:{}}
    for f in range(3420,u.frames[-1]+1):
        if f<u.frames[0]:
            hear(u.purl,f)
            for side in paths:
                paths[side][f]=fin_tip(u.purl,side)
            continue
        a=immensity(u.atlas,f)
        p=embrace(u.purl,u.atlas,a,f,contact)
        kiss_lights(rig,f,p)
        for side in paths:
            paths[side][f]=fin_tip(u.purl,side)
        if f==3458:
            undertone(u.atlas,contact.hit)
        if f==3459:
            touch=p.nose.copy()
        pos=travel(f,(3443,18.621,-5.976,4.813),(3460,18.811,-6.218,4.761),
                 (3471,18.878,-7.533,4.937),(3489,17.447,-13.227,4.942),
                 (3507,16.514,-15.417,5.071),(3525,15.135,-16.043,5.963),
                 (3546,12.286,-17.142,7.574),(3571,9.248,-18.747,8.149))
        at=travel(f,(3443,17.487,.802,4.282),(3459,18.108,.912,4.699),
                 (3471,18.464,.921,4.986),(3488,21.866,.498,5.641),
                 (3506,22.438,.087,6.085),(3525,21.888,-.074,7.532),
                 (3546,20.439,-.386,9.214),(3571,18.776,-1.184,9.087))
        mm=act(f,(3446,42.346),(3460,43.126),(3487,25.765),(3514,27.192),
               (3546,28.318),(3571,31.617))
        roll=act(f,(3446,.023),(3464,.011),(3497,-.043),(3533,.061),(3556,.113),(3571,.042))
        focus=p.nose.lerp(a.eye,.394*pulse(f,3463,3491,3508,3530)+.157*smooth(3527,3554,f))
        u.view(f,pos,at,mm,2.153,focus,roll,exposure=-.386,bloom=.918,silk=1.167,rose=.211,lift=.72,
               lunar=(-.207,.917,.166),night=.918,callPoint=p.nose,callRange=.918+.651*smooth(3507,3537,f),
               callPower=.069+.687*thump(f,3458,4.,16.)+.197*sing(f,'flight'),
               callColor=(.46,1.193,1.407))
    with collection('To be together  •  Nacre'):
        for side,path in paths.items():
            prior={f:xyz for f,xyz in path.items() if f<=3459}
            wake('First flight • '+str(side),prior,24.,.883,4.616,('87eaff','ffeda5'),seed=522+side,
                 first=u.frames[0],last=3495,drift=(-.004,.002,-.008),count=107)
            arc={f:xyz for f,xyz in path.items() if f>=3508}
            wake('Little voice • '+str(side),arc,28.,.898,5.124,('ffea99','81eaff'),
                 seed=518+side,first=3507,last=u.frames[-1],drift=(.004,-.0038,-.009),count=217)
        burst('A little morning',3457,touch,(-.461,-.931,.347),3455,3510,1418,.283,173,.092,.00128,
              2.17,36.,7.84,tints=('ffec99','cbffff','73edff'),power=9.82)


def cheer(k,f):
    feet={s:planted(pad,f) for s,pad in PAD.items()}
    arc=smooth(3564,3629,f)
    weight=.49+.109*sin(.071*f)
    root=feet[-1][0].lerp(feet[1][0],weight)
    wings=act(f,(3553,.345),(3579,.518),(3598,1.12),(3615,.72),(3633,1.285),(3651,.903))
    pitch=act(f,(3554,-.372),(3578,-.517),(3605,-.846),(3626,-.696),(3651,-.428))
    yaw=act(f,(3551,.988),(3582,.833),(3609,.24),(3633,-.09),(3648,-.358))
    head=act(f,(3556,.368),(3585,.595),(3605,.186),(3626,-.512),(3649,-.797))
    return bird(k,f,root,yaw,(pitch,-.134+.251*arc,head),eyes=blink(f,3578,3618),
            look=(.881-1.817*arc,.857),worry=-.15,lift=.851,beak=.213+.119*sin(.123*f),
            lean=(-.12,-.156*arc,.076),bounce=.028*sin(.194*f),stretch=.047,
            left=(.14,wings,.17),right=(.094,-.911*wings,-.126),steps=feet,
            fluff=(.061*cos(f*.327),.111*sin(.312*f),-.128*arc))


def racing_light(u):
    """A wash from the moon, a curving rim and a pair of moving pools of bounce."""
    with collection('Sky  •  On the wing'):
        high=light('Arctic • rim',ZERO,'99ebff',25161.,14.82,kind='POINT')
        low=light('Overcast • bounce',ZERO,'7aceff',14637.,11.46,kind='POINT')
        small=light('A spot of amber',ZERO,'ffb876',303.,2.838,kind='POINT')
        fill=light('A spot of blue',ZERO,'66e2ff',274.,2.193,kind='POINT')
        if u.no>=42:
            coral=light('Rose from the quays',ZERO,'ff9b5e',18316.,7.763,kind='POINT')
            edge=light('Refracted line',ZERO,'40fff9',15386.,5.284,kind='POINT')
            coral.visible_glossy=False
        for ob in (low,small,fill):
            ob.visible_glossy=False
    def track(f,p,a,pos):
        v=(V(pos)-a.nose).normalized()
        if u.no>=42:
            shoulder=a.mat@V((.781,0.,-.138))
            flare=smooth(3791,3841,f)
            key(coral,f,location=shoulder+V((12.51,3.437,-10.207)))
            key(coral.data,f,energy=(16849.+4917.*sing(f,'mother',4.2,11.5,.69))*flare)
            key(edge,f,location=a.mat@V((1.672,.839,-.457)))
            key(edge.data,f,energy=(11218.+5368.*sing(f,'child',2.8,8.,.72))*flare)
        key(high,f,location=a.nose+V((4.1,8.639,15.698))-v*8.67)
        key(low,f,location=a.nose+V((3.31,-4.87,-13.617))+v*7.13)
        key(small,f,location=p.nose+V((-1.887,1.003,2.371))+v*1.416)
        key(fill,f,location=p.nose+V((1.164,-.371,.121))+v*2.176)
        key(small.data,f,energy=249.+76.*sing(f,'roll flight'))
        key(low.data,f,energy=8538.+4813.*(cos(.053*f)+1.)*.5)
    return track


def duet(u):
    tracking=racing_light(u)
    trails={(name,s):{} for s in (-1,1) for name in ('Atlas','Purl')}
    first,last=u.frames[0],u.frames[-1]
    for f in range(max(3512,first-41),last+1):
        if f<3568:
            a=immensity(u.atlas,f)
            p=embrace(u.purl,u.atlas,a,f)
        else:
            a=great(u.atlas,f)
            p=little(u.purl,f)
        for s in (-1,1):
            trails['Atlas',s][f]=fin_tip(u.atlas,s)
            trails['Purl',s][f]=fin_tip(u.purl,s)
        if f>=first:
            yield f,a,p,tracking
    with collection('Duet  •  Gilded wake'):
        for (name,s),path in trails.items():
            if name=='Atlas':
                wake(name+' • low voice '+str(s),path,43.,4.17,5.141,
                     ('70e9ff','ffea89','c8dfff'),seed=627+s,first=first,last=last,
                     drift=(.011,.004,-.029),count=4*len(path),strands=3,braid=1.614,dust=1.94)
            else:
                path={i:point for i,point in path.items() if i<=4078}
                wake(name+' • little voice '+str(s),path,31.,1.134,5.742,('ffef85','9cfbff'),
                     seed=633+s,first=first,last=last,drift=(.002,.005,-.015),
                     count=4*len(path),strands=2,braid=1.383,dust=1.13)


def vault(u):
    u.set(tower='wide',pip=.891,calf=3,mother=3,power=.392)
    with collection('Station  •  The watch'):
        light('A last gleam',(5.117,-3.274,3.133),'ffa759',146.,3.993,(4.548,-.719,1.651))
        light('Porch • blue',(6.152,1.347,5.162),'7afcff',238.,2.818,(4.515,-.994,1.843))
    for f,a,p,tracking in duet(u):
        critter=cheer(u.pip,f)
        u.play(f,lamp=.161)
        pos=travel(f,(3564,3.516,-6.349,.846),(3578,2.738,-9.429,.618),
                   (3598,2.285,-19.364,1.929),(3614,3.287,-28.498,2.647),
                   (3631,5.397,-39.187,4.219),(3650,7.147,-52.67,5.651))
        at=travel(f,(3564,9.513,1.068,5.51),(3579,9.419,-.121,6.031),
                  (3598,8.078,-.128,7.293),(3616,7.41,-.522,9.096),
                  (3632,5.291,-1.873,11.639),(3650,3.428,-3.797,12.012))
        roll=act(f,(3566,.014),(3596,-.074),(3622,-.012),(3649,.034))
        mm=act(f,(3566,17.938),(3584,18.47),(3611,21.348),(3649,22.421))
        focus=critter.eye.lerp(p.nose,smooth(3560,3599,f))
        tracking(f,p,a,pos)
        u.view(f,pos,at,mm,2.617,focus,roll,exposure=-.294,bloom=.894,
               silk=1.428,night=.92,rose=.218,lift=1.03,lunar=(-.215,.927,.397),
               callPoint=p.nose,callColor=(.34,.891,1.353),callRange=1.91,callPower=.182)
    with collection('Goldfins  •  From below'):
        BRIGHT.stage(School(),u.frames[0],u.frames[-1],leader=School(detail=True))


def slipstream(u):
    u.set(city=(0,1,2,3,4,5,7,15),calf=3,mother=3,power=.467)
    with collection('Goldfins  •  A high voice'):
        pilot=BRIGHT.stage(School(),u.frames[0],u.frames[-1],leader=School(detail=True))
        rim=light('Pennies • rim',ZERO,'ffdc89',68.,1.421,kind='POINT')
        soft=light('Pennies • fill',ZERO,'91edff',34.,.974,kind='POINT')
        rim.visible_glossy=False
    for f,a,p,tracking in duet(u):
        u.play(f)
        lead=V(pilot[f])
        key(rim,f,location=lead+V((1.671,1.192,1.439)))
        key(soft,f,location=lead+V((-.887,-1.327,.733)))
        near=lead+V(travel(f,(3640,-.857,-1.784,-.237),(3652,-.512,-1.796,-.107),
                          (3663,.059,-2.43,.041),(3679,.64,-4.116,.419)))
        look=lead+V((-.069,.012,.004))
        far=V(travel(f,(3658,-26.583,-20.681,20.079),(3669,-30.541,-24.171,20.094),
                (3685,-35.713,-31.452,17.994),(3706,-45.711,-38.428,20.771),
                (3723,-55.821,-45.613,23.216),(3740,-64.373,-48.123,18.328),
                (3769,-79.378,-50.229,12.697)))
        distant=V(travel(f,(3658,-25.741,-18.731,20.28),(3670,-30.972,-18.53,21.271),
                (3685,-35.531,-17.856,20.408),(3706,-44.897,-18.694,18.886),
                (3723,-55.704,-18.866,17.544),(3740,-66.313,-19.421,16.757),
                (3769,-81.66,-21.315,16.617)))
        glide=smooth(3657,3681,f)
        pos=near.lerp(far,glide)
        at=look.lerp(distant,glide)
        roll=act(f,(3643,-.119),(3654,-.041),(3670,.093),(3694,.147),
                 (3719,-.021),(3741,-.137),(3768,.067))
        mm=act(f,(3645,39.716),(3655,42.12),(3671,33.821),(3696,27.16),
               (3727,23.317),(3751,25.332),(3769,28.169))
        tracking(f,p,a,pos)
        focus=(lead+V((-.186,-.073,.036))).lerp(p.nose,smooth(3663,3684,f))
        u.view(f,pos,at,mm,3.627-2.379*glide,focus,roll,exposure=-.354+.097*glide,
               bloom=.831,silk=1.163,night=.93,rose=.231,lift=1.267,
               lunar=(-.014,.937,.134),callPoint=p.nose,callColor=(.27,.791,1.671),
               callPower=.051+.113*glide,callRange=1.823)


def chorus(f,amt=1.):
    return (.638*amt*smooth(3791,3872,f),sing(f,'mother',3.6,12.,.531),
            sing(f,'child',2.3,8.6,.62),sing(f,'hp',2.,6.,.46))


def turn(u):
    """Keep the near bank of the current in the foreground and let the duet cross
    the lens axis together. The head-on view falls on the climactic upbeat."""
    u.set(city=(0,1,2,3,4,5,6,7,14,15,18),calf=3,mother=3,power=.357)
    with collection('Goldfins  •  Home stretch'):
        BRIGHT.stage(School(),u.frames[0],u.frames[-1])
    for f,a,p,tracking in duet(u):
        u.play(f)
        pos=travel(f,(3760,-82.617,-59.351,9.362),(3786,-105.027,-60.952,8.578),
                   (3805,-133.41,-67.48,6.714),(3824,-144.74,-87.65,5.989),
                   (3844,-135.44,-108.5,6.493),(3862,-119.87,-130.63,9.146),
                   (3882,-104.7,-151.62,14.627),(3903,-102.623,-167.335,18.124),
                   (3926,-108.435,-188.143,22.975))
        at=travel(f,(3760,-79.35,-18.868,19.232),(3786,-92.66,-21.57,16.62),
                  (3805,-108.61,-27.1,13.144),(3824,-122.37,-44.46,12.914),
                  (3844,-130.118,-57.403,12.79),(3862,-131.41,-72.166,18.881),
                  (3882,-127.515,-87.636,26.931),(3903,-114.257,-101.181,34.637),
                  (3926,-104.42,-110.816,42.018))
        roll=act(f,(3764,-.104),(3801,.013),(3831,.136),(3858,.213),(3894,.048),(3927,-.097))
        mm=act(f,(3764,21.418),(3797,23.871),(3824,24.781),(3858,25.183),
               (3897,23.247),(3922,31.173))
        tracking(f,p,a,pos)
        t=smooth(3807,3902,f)
        u.view(f,pos,at,mm,1.637,p.nose.lerp(a.eye,.489),roll,
               exposure=-.383+.053*t,bloom=.907,silk=1.43-.862*smooth(3804,3884,f),
               chorus=chorus(f),rose=.139+.063*t,night=.95,
               lift=-1.918,sea=.873,lunar=(-.278,.918,.391),callPoint=p.nose,callRange=1.741,
               callPower=.073+.124*sing(f,'roll',1.9,7.,.437),callColor=(.191,.97,1.471))

def rollover(u):
    """Leave the town astern for a moment. The near shoulder is our fulcrum,
    the whole sky turns, and the horn tower comes back under the little one."""
    from reels.promise import goodbye
    u.set(tower='wide',city='all',pip=.693,calf=3,mother=3,power=.341)
    with collection('Goldfins  •  The high country'):
        BRIGHT.stage(School(),u.frames[0],u.frames[-1])
    with collection('Station  •  The watch'):
        light('Apricot light',(5.617,-3.767,3.483),'ffbb83',113.,3.048,(4.548,-.719,1.57))
        light('Sky over the porch',(6.131,1.264,4.762),'7afcff',216.,2.648,(4.515,-.994,1.693))
    for f,a,p,tracking in duet(u):
        goodbye(u.pip,f)
        u.play(f,lamp=.268)
        ease=smooth(3991,4042,f)
        offset=travel(f,(3916,2.538,-6.973,1.123),(3927,1.045,-7.489,1.614),
                (3940,-3.016,-8.261,3.329),(3956,-9.662,-7.139,5.702),
                (3971,-14.611,-5.457,7.943),(3985,-13.94,-4.329,7.758),
                (4003,-7.049,-7.638,6.063),(4025,-4.96,-10.154,7.391),
                (4047,-1.213,-10.312,5.862),(4063,.187,-8.925,3.544),
                (4081,.918,-7.724,1.739),(4103,-.555,-6.719,.838))
        target=travel(f,(3916,-1.487,.233,.321),(3928,-1.261,.318,.113),
                (3941,-1.361,.223,-.942),(3956,-2.824,-.421,-1.732),
                (3976,-3.314,-1.24,-2.412),(3994,-1.993,-1.867,-1.814),
                (4012,-1.572,-.972,-.956),(4031,-.683,.014,-.557),
                (4050,-.383,.183,-.268),(4078,-.795,.234,-.312),(4101,-1.883,.13,-.456))
        roll=act(f,(3917,-.096),(3931,-.037),(3943,.191),(3958,.692),(3977,.171),
                 (3995,-.493),(4014,-.176),(4031,.206),(4052,.131),(4086,-.156),(4101,-.041))
        mm=act(f,(3916,39.618),(3927,41.896),(3945,26.711),(3966,19.746),(3987,18.689),
               (4018,22.681),(4055,25.715),(4082,24.745),(4104,25.446))
        pos=p.nose+V(offset)
        at=p.nose+V(target)
        tracking(f,p,a,pos)
        u.view(f,pos,at,mm,2.087,p.eye,roll,exposure=-.331+.147*ease,bloom=.886,
               silk=.56-.31*ease,rose=.202-.076*ease,night=.95,chorus=chorus(f,1.-ease),
               lift=-1.91+2.417*ease,sea=.873,lunar=(-.278,.918,.391),
               callPoint=p.nose,callRange=1.167,callPower=.112,callColor=(.28,.883,1.537))
