"""Special Delivery. A journey from the sorting office to the stalls."""
from performance import *
from trams import RAIL
from postmistress import dispatch
from reels.window import take_off
from airmail import Letter


HONEY=dict(night=.314,rose=.017,silk=0.,sea=.255,solar=(-.792,.603,.094),
           lunar=(.459,.875,-.153),exposure=-.457,bloom=.791,lift=.193,sat=1.101)


def sorting(u,f,car,dot,pos):
    # Ears anticipate the turn. Follow the face with a short delay, then rack to the wax.
    face=transform(dot.head)@V((0,-.459,.02))
    eye=car@V(travel(f,(6375,.123,-1.109,1.154),(6410,.079,-1.094,1.186),
                    (6438,-.014,-1.039,1.21),(6468,-.054,-1.068,1.17),(6506,.013,-1.119,1.138)))
    at=car@V(act(f,(6374,.043,-.569,1.185),(6405,.027,-.569,1.181),(6429,.004,-.568,1.198),
                (6442,-.021,-.568,1.194),(6455,-.023,-.58,1.186),(6476,-.009,-.575,1.196),
                (6486,.004,-.58,1.197),(6506,.011,-.59,1.165)))
    mm=act(f,(6371,25.12),(6422,25.73),(6446,24.28),(6478,25.74),(6505,26.74))
    focus=face.lerp(pos,smooth(6482,6497,f)*.942)
    u.view(f,eye,at,mm,3.31,focus,.023*cos((f-6404)*.038),**HONEY)


def release(u,f,car,pos):
    # Come through the festoon at the low point and drift downwind on the first two beats.
    v=travel(f,(6496,.057,-.39,.127),(6511,.042,-.391,.051),
             (6524,.019,-.304,.064),(6530,.041,-.298,.085),
             (6538,.154,-.604,.138),(6548,.382,-.713,.117),
             (6557,.537,-.633,.322),(6568,.574,-.354,.593),
             (6582,.576,-.53,.647),(6602,.427,-.814,.645))
    # Slip between the envelope and the north lantern. A linked lens move
    # holds the size of the paper as the lens clears the frosted glass.
    squeeze=1.-.269*thump(f,6521.32,11.,10.)
    eye=pos+car.to_quaternion()@V(v)*squeeze
    target=act(f,(6495,.018,.0,.003),(6519,.015,.0,.015),(6537,-.018,.0,.014),
                 (6558,-.074,-.012,.027),(6585,-.105,-.021,-.017),(6602,.0,.0,.013))
    at=pos+car.to_quaternion()@V(target)
    mm=act(f,(6497,42.41),(6513,34.09),(6528,19.15),(6542,31.773),(6562,36.43),
               (6582,38.117),(6602,43.626))
    u.view(f,eye,at,mm*squeeze,3.81,pos,.087*cos((f-6520)*.094),**HONEY)


def direct(u):
    if u.no==94:
        from reels.airlift import chase
        return chase(u)
    if u.no==95:
        from reels.admission import curtain
        return curtain(u)
    u.set(city=(0,1,2,3,4,5,6,7,14,15,18),power=.693,time=17.)
    service=u.town.rail.lines[0,1]
    service.centre=6290.
    base=transform(service.bridge)
    dot=dispatch(service.car)
    with collection('Mail  •  Par avion'):
        letter=Letter()
    with collection('Carriage • studio reflections'):
        for loc,col,power,w,h in [((-1.995,-3.187,4.025),'ffb967',318.,2.33,.781),
                                  ((.984,1.815,3.491),'74edff',168.,1.875,.116),
                                  ((3.169,-1.239,.456),'ffb856',94.,1.456,.152)]:
            light('Post • rake',loc,col,power,w,(0,0,1.25),parent=service.frame,aspect=h)
    for f in u.frames:
        t=f-u.take.first
        u.play(f,radius=0.)
        car=transform(service.car)
        pos,q=take_off(dot,letter,car,f)
        if u.no==92:
            sorting(u,f,car,dot,pos)
            continue
        if u.no==93:
            release(u,f,car,pos)
            continue
        x=service.distance(f)
        origin=V((x,0.,RAIL))
        delta=travel(t,(-4,-5.346,-4.546,3.089),(29,-4.713,-4.278,2.33),
                      (60,-3.534,-4.674,1.463),(91,-.765,-5.067,1.043),
                      (116,1.583,-5.421,1.487),(152,5.747,-6.41,4.264),(184,10.278,-6.77,6.205))
        cam=base@(origin+V(delta))
        target=act(t,(-4,-.174,-.026,1.118),(47,-.156,-.041,1.123),
                   (92,-.028,-.014,1.25),(134,-.162,-.146,1.157),(184,-.42,1.232,.853))
        face=base@(origin+V(act(t,(-4,-1.052,-.362,1.32),(66,-.778,-.442,1.243),
                                   (92,-.086,-.563,1.177),(138,.861,-.415,1.35),(184,.87,-.427,1.22))))
        mm=act(t,(-4,31.764),(59,29.323),(94,26.483),(149,29.875),(184,32.197))
        u.view(f,cam,base@(origin+V(target)),mm,1.21,face,.033*cos(.035*t),**HONEY)
