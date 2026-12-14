"""One last watch. After the leap the answering step descends into the key of F.
Both feet still play, the sea is the antiphonal voice.
"""
from performance import *
import inlay
from footwork import LEFT,RIGHT
from reels.promise import North



def late(k,f):
    # Plant, transfer, listen. The last turn toward the sea is on a silent beat.
    contacts={-1:planted(LEFT,f),1:planted(RIGHT,f)}
    pressure=pedal_notes(f)
    for pos,angle,pitch in contacts.values():
        pos.z-=sum(.061*depth*smooth(.41,.18,abs(pos.x-x)) for depth,(x,_,_) in zip(pressure,KEYS))
    mark=V(act(f,(4853,3.67,-1.071,.166),(4875,3.674,-1.068,.166),(4892,3.736,-1.041,.166),
        (4901,3.669,-1.086,.166),(4909,3.604,-1.109,.117),(4918,3.894,-1.114,.126),
        (4929,4.081,-1.089,.137),(4939,4.192,-1.13,.131),(4947,4.103,-1.123,.111),
        (4957,4.054,-1.135,.142),(4967,4.168,-1.057,.166),(4984,4.219,-1.046,.166),
        (5008,4.206,-1.064,.166),(5048,4.152,-1.067,.166),(5108,4.162,-1.061,.166)))
    yaw=act(f,(4850,.312),(4876,.34),(4898,.224),(4908,.163),(4921,.359),
            (4933,.431),(4944,.334),(4966,.873),(4987,1.125),(5032,1.066),(5109,1.043))
    dip,tilt,turn=act(f,(4851,-.123,-.123,-.167),(4862,-.126,-.128,-.171),
        (4875,-.093,-.136,-.193),(4886,.076,-.262,-.22),(4898,.167,-.114,-.201),
        (4907,-.006,-.043,-.253),(4918,-.146,.106,.284),(4931,-.236,.138,.242),
        (4947,-.123,-.078,.494),(4959,-.299,-.201,.641),(4970,-.331,-.189,.475),
        (4979,-.465,-.114,.231),(4995,-.529,.142,.069),(5013,-.412,.236,.052),
        (5037,-.493,.173,.008),(5068,-.468,.141,.055),(5106,-.421,.086,-.036))
    tone=sing(f,'goodnight',2.614,7.16,.528)
    lift=act(f,(4852,.461),(4873,.412),(4882,.298),(4893,.139),(4906,.617),
             (4915,.918),(4938,.718),(4957,.603),(4979,.981),(5010,.568),(5099,.48))
    worry=act(f,(4853,.413),(4883,.476),(4902,.134),(4914,-.036),(4934,.11),
             (4950,.283),(4965,.416),(4978,.05),(5011,.266),(5058,.368))
    look=act(f,(4853,.761,.971),(4870,.733,.944),(4886,-.44,-.37),(4892,-.656,-.946),
             (4908,-.589,-.14),(4914,.474,.427),(4928,.778,.647),(4947,.941,.666),
             (4964,.913,.714),(4983,.631,.87),(5012,.877,.714),(5041,.686,.745),(5103,.81,.702))
    eyes=blink(f,4906,4954,4999,5077,down=3.1,up=4.74,hold=1.486)
    eyes*=1.-pulse(f,4882,4886,4891,4898)
    lean=act(f,(4854,-.061,.061,.091),(4877,-.043,.083,.112),(4896,.15,-.17,-.136),
             (4907,.024,-.069,-.016),(4918,-.116,.087,.013),(4932,-.063,.091,.124),
             (4947,.078,-.093,.073),(4963,-.098,.013,.067),(4989,-.091,.117,.028),
             (5032,-.061,.071,.034),(5104,-.043,.098,.061))
    open_arm=act(f,(4855,.071),(4882,.083),(4896,.219),(4906,.324),
            (4917,.641),(4933,.397),(4945,.442),(4953,.333),(4968,.123),
            (4981,.237),(5002,.123),(5029,.072),(5106,.071))
    bill=act(f,(4854,.029),(4883,.014),(4899,.008),(4921,.066),(4948,.014),
             (4966,.033),(4980,.162),(5006,.087),(5038,.061),(5103,.018))
    bob=act(f,(4853,.018),(4884,.042),(4896,.019),(4909,-.047),(4914,.021),
            (4919,-.024),(4933,.061),(4945,-.027),(4967,.046),(4979,.079),(5012,.029),(5106,.021))
    answer=pulse(f,4971,4987,5001,5036)
    breath=act(f,(4854,.011),(4891,-.047),(4917,.058),(4943,-.024),(4968,.021),
               (4988,.059),(5033,.033),(5104,.013))
    wave=land(f,4908,11.,9.)+land(f,4917,13.,15.)+land(f,4945,15.,12.)
    return bird(k,f,mark,yaw,head=(dip+.024*wave,tilt,turn),eyes=eyes,look=look,
            lift=lift,worry=worry,beak=bill+.025*tone,lean=lean,bounce=bob,stretch=breath,
            left=(-.071-.28*tone,open_arm,-.148*tone),right=(.033-.39*answer,-open_arm,.07*tone),
            cap=(.034*wave,-.018*wave,.073*wave),fluff=(.212*wave,.044*tone,.049*answer),
            steps=contacts,breath=.837,gaze_drift=.68,loads=cushion(f,LEFT,RIGHT))


def station(u,wide=False):
    u.set(tower='wide' if wide else 'deck',pip=1.221,
          portrait=((4.016,-1.061,1.659),.718,.881,1.16),power=.38,time=203.84)
    with collection('Light  •  Watch'):
        embers=light('Piano',ZERO,'ffbb63',1.,.286,kind='POINT')
        embers.visible_glossy=False
        edge=light('A little warmth',(6.179,1.394,3.824),'f7b978',141.,1.178,
                   (4.019,-1.179,1.436),aspect=.17)
    pin=North(u.pip)
    for f in u.frames:
        u.play(f,lamp=.069+.126*sing(f,'goodnight'))
        mark=late(u.pip,f)
        pin.turn(f)
        key(embers,f,location=mark.nose+V((.071,-.126,-.126)))
        key(embers.data,f,energy=.631+.419*sing(f,'goodnight',2.1,6.,.38))
        key(edge.data,f,energy=104.+138.*sing(f,'last',4.91,19.,.381))
        yield f,mark


def macro(f):
    """Optical match used by the incoming camera and the outgoing school."""
    mm=act(f,(4852,62.714),(4864,61.127),(4881,51.318),
           (4904,36.865),(4932,35.612),(4966,34.398))
    dist=act(f,(4852,.766),(4857,.758),(4865,.896),(4874,1.588),
             (4883,3.41),(4893,5.831),(4908,6.774),(4928,6.938),(4966,6.337))
    return mm,dist


def last_watch(u):
    """From a four-hundred-metre crane shot to seven inches of scarlet yarn.
    Measure the slant of the little pin and meet it with the slant of the sky.
    """
    for f,k in station(u):
        m=transform(u.pip.pin)
        center=m@V((0.,inlay.LIGHT_Y,0.))
        normal=(m.to_3x3()@V((0.,-1.,0.))).normalized()
        right=(m.to_3x3()@V((1.,0.,0.))).normalized()
        q=(-normal).to_track_quat('-Z','Y')
        pin_roll=atan2(right.dot(q@V((0,1,0))),right.dot(q@V((1,0,0))))-.083
        mm,dist=macro(f)
        stop=act(f,(4852,5.327),(4868,4.571),(4889,1.926),(4911,1.712),(4964,1.267))
        leave=smooth(4859,4895,f)
        at=V(travel(f,(4855,3.782,-1.191,1.703),(4875,3.823,-1.301,1.662),
                (4893,3.856,-1.176,1.416),(4908,3.806,-1.136,1.213),
                (4928,4.077,-1.08,1.208),(4944,4.363,-1.063,1.352),
                (4966,4.794,-1.008,1.697)))
        at=center.lerp(at,leave)
        turn,elevation=travel(f,(4854,.518,-.027),(4875,.401,.074),(4891,.254,.063),
             (4908,.241,.042),(4927,.276,.007),(4946,.127,-.031),(4968,-.134,-.053))
        front=V((sin(turn)*cos(elevation),-cos(turn)*cos(elevation),sin(elevation)))
        pos=at+normal.lerp(front,smooth(4857,4887,f)).normalized()*dist
        roll=(1.-leave)*pin_roll+leave*act(f,(4875,.041),(4904,-.028),(4923,.012),(4966,-.014))
        focus=k.pin.lerp(k.eye,smooth(4865,4891,f))
        u.view(f,pos,at,mm,stop,focus,roll,night=.985,rose=.152,silk=.354,lift=-1.897,
               lunar=(.72,.618,.341),solar=(-.784,.549,-.289),exposure=-.541+.266*leave,
               bloom=.757+.139*leave,sat=1.143,callPoint=k.pin,
               callColor=(.272,.873,1.27),callRange=.108+.033*leave,
               callPower=.054+.143*sing(f,'goodnight'))
