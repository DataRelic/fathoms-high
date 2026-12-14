"""II. A small disturbance and a big entrance. The clarinet learns its new duet."""
from performance import *
from gestures import HAT,PIROUETTE,hiccup,stubborn
from footwork import PIVOT,LAND
from lightplay import bubbles,burst,Ripple,light_ball,fin_tip,wake,single_bubble
from reels.watch import at_the_edge
import stage

SURFACE=(12.834,-1.276,-3.766,.833)


def entrance(w,f):
    xyz=travel(f,(736,14.23,-.95,-8.66),(749,13.132,-1.272,-4.697),
               (757,12.401,-1.394,-2.371),(772,11.049,-1.487,.978),
               (784,9.829,-1.702,2.936),(792,8.944,-1.797,3.169),
               (802,7.757,-1.748,2.574),(814,6.725,-1.562,1.361),
               (820,6.475,-1.36,1.354),(831,6.138,-1.176,1.827),(844,5.914,-1.193,1.922))
    rot=act(f,(743,-.22,1.17,.193),(755,-.17,1.082,.169),(766,.164,.884,.288),
            (780,.397,.531,.334),(790,.274,-.002,.161),(800,-.016,-.383,.025),
            (812,-.491,-.337,-.207),(821,-.257,.041,-.081),(834,.041,.159,.111))
    spread=act(f,(745,-.071),(758,.537),(774,.966),(791,.931),(812,-.13),(825,.374),(838,.254))
    eyes=blink(f,779,818,down=3.6,up=4.1,hold=2.31)*smooth(754,763,f)
    phase=act(f,(735,-1.11),(754,1.399),(772,4.452),(792,6.151),(812,9.439),(831,11.898),(845,13.23))
    chime=act(f,(734,.51),(754,1.461),(768,.619),(779,.376),(793,.893),(809,.176),(827,.191),(831,1.12))
    return swim(w,f,xyz,rot,.969,phase,push=1.24-.36*smooth(780,831,f),bank=-rot[0]*1.66,
             spread=spread,twist=.52*cos(phase),eyes=eyes,look=(-.74,-.416+.48*sin(f*.126)),chime=chime)


def well(f):
    surf=act(f,(661,13.709,-.451,-5.163),(694,12.681,-1.621,-4.979),
             (712,12.01,-1.27,-4.568),(726,13.318,-.651,-4.616),
             (746,12.935,-1.298,-4.568),(754,12.838,-1.244,-3.56),(779,11.091,-1.413,-.147))
    k=act(f,(658,.064),(680,.236),(701,.179),(706,.363),(720,.251),(731,.384),
          (740,.226),(752,.933),(760,.517),(783,.0))
    return dict(breach=SURFACE,splash=(f-754.)/24.,callPoint=surf,callPower=k,
                callColor=(.063,.819,1.22),callRange=1.27+.46*k)


def exhale(u):
    with collection('Tide  •  Bubbles'):
        a,b=u.take.first-4,u.take.end+4
        bubbles('Tide • three breaths',683,(12.69,-1.16,-4.067),a,b,187,19,.842,58.,46.,
                direction=(-.028,-.006,.01),gust=plume_drift)
        bubbles('Tide • smaller breaths',707,(13.011,-1.27,-3.998),a,b,671,33,.496,51.,39.,
                direction=(-.026,.012,.021),gust=plume_drift)
        if u.no==9:
            for j,t in enumerate([681.,705.,730.]):
                burst('Tide • breath '+str(j),t,(12.81,-1.293,-3.935),(-.159,-.01,1.),
                      a,b,225+j,.67,88,.092,.0024,.677,39.,10.,tints=('fff4b7','86fff7','45e4ff'),power=7.6)


def plume_drift(f):
    return (.961*smooth(737,778,f),0.,0.)


def bank(u):
    u.set(tower='wide',pip=.946,calf=2,portrait=((4.236,-1.2,1.47),.64))
    exhale(u)
    for f in u.frames:
        u.play(f,lamp=0.)
        marks=at_the_edge(u.pip,f)
        entrance(u.purl,f)
        pos=travel(f,(657,2.738,-4.186,3.172),(680,3.351,-4.654,3.426),
                   (706,4.805,-5.532,3.377),(737,7.183,-5.657,1.92),(760,8.397,-5.119,.991))
        at=travel(f,(657,6.273,-1.022,-.24),(674,7.044,-1.167,-.839),
                  (697,10.268,-.86,-2.649),(716,12.073,-1.122,-3.267),
                  (740,12.591,-1.137,-2.886),(761,12.771,-1.265,-3.33))
        focus=act(f,(639,4.07),(674,4.133),(680,4.79),(697,10.916),
                  (719,9.069),(753,7.689),(760,7.52))
        mm=act(f,(660,26.1),(699,27.572),(735,34.63),(763,32.62))
        u.view(f,pos,at,mm,.429,focus,.045-.086*smooth(669,743,f),
               exposure=-.124,bloom=.824,**well(f))


def airborne(u):
    u.set(calf=2,portrait=((10.43,-1.42,1.48),1.046,.82,1.24))
    exhale(u)
    with collection('Tide  •  Breaching'):
        for i in range(3):
            launch=749.8+5.12*i
            burst('Tide • corona '+str(i),launch,(12.58,-1.162,-3.419),(-.231,.086,1.),
               u.take.first-3,u.take.end+3,385+i,1.11-i*.179,236,.219+.033*i,.00841,.407+.192*i,
               46.,10.,tints=('fff0ba','a8fff4','ffb441','fff3b1'),power=8.77)
        bubbles('Tide • cast off',753,(12.58,-1.265,-3.613),u.take.first-3,u.take.end+3,
                878,57,.497,57.,18.,direction=(-.072,-.004,.086),burst=True,gust=plume_drift)
    with collection('Light  •  Follow spot'):
        keylight=light('Tide • sky',ZERO,'ffddb8',211.,2.47,kind='POINT')
        back=light('Tide • ember',ZERO,'ff9d42',162.,1.131,kind='POINT')
    for f in u.frames:
        marks=entrance(u.purl,f)
        key(keylight,f,location=marks.eye+V((-1.411,-1.48,2.435)))
        key(back,f,location=marks.spout+V((.33,1.191,.874)))
        pos=travel(f,(748,9.485,-8.775,-2.43),(761,9.546,-8.219,-1.462),
                   (778,9.657,-7.892,.664),(793,9.389,-8.464,1.925),
                   (812,7.773,-8.161,2.161),(838,5.19,-7.376,1.757))
        at=travel(f,(748,12.969,-1.149,-3.581),(755,12.823,-1.371,-3.209),
                  (765,12.299,-1.492,-1.573),(779,11.354,-1.446,.981),
                  (792,10.334,-1.442,2.89),(805,8.959,-1.481,2.552),
                  (817,7.911,-1.237,1.553),(837,7.087,-1.163,1.589))
        mm=act(f,(742,30.2),(771,25.73),(797,34.74),(838,42.96))
        roll=act(f,(745,-.017),(770,.111),(794,.016),(812,-.128),(836,.014))
        u.view(f,pos,at,mm,1.21,marks.eye,roll,bloom=1.13,exposure=-.18,**well(f))


def direct(u):
    if u.no==9:
        return bank(u)
    if u.no==10:
        return airborne(u)
    if u.no<15:
        return [greeting,bow,duet,play][u.no-11](u)
    if u.no==15:
        return tickle(u)
    return sneeze(u)


def hello(w,f):
    # C, B flat, G, E flat. Lift and fall, becoming a bow on the second phrase.
    xyz=act(f,(819,6.493,-1.362,1.372),(831,6.154,-1.174,1.834),(841,5.854,-1.232,2.137),
             (851,5.761,-1.285,1.938),(863,5.526,-1.295,1.408),(875,5.644,-1.236,1.656),
             (891,5.707,-1.146,1.696),(901,5.683,-1.109,1.507),(920,5.976,-1.219,1.756),
             (947,5.817,-1.171,1.729),(966,5.82,-1.315,1.682),(980,5.934,-1.141,1.865),
             (989,5.725,-1.287,1.389),(995,5.494,-1.203,.994),(1002,5.423,-1.239,.959),
             (1014,5.891,-1.295,1.886),(1022,5.819,-1.274,1.947),(1035,5.674,-1.173,1.57),
             (1046,5.809,-1.199,1.636),(1059,6.022,-1.073,1.852))
    rot=act(f,(821,-.31,.052,-.101),(832,.023,.148,.116),(844,.013,.224,.215),
             (857,-.269,-.056,.324),(865,-.118,-.237,.454),(873,.152,.126,.314),
             (892,.195,.066,.135),(901,.241,-.078,.049),(916,-.097,.087,.093),
             (944,-.084,.113,.26),(967,.247,-.076,.11),(981,.107,.261,.119),
             (994,-.047,-.459,.05),(1004,-.094,-.474,.025),(1016,.169,.219,.167),
             (1034,.226,-.047,.093),(1045,-.138,.042,.145),(1062,-.071,.167,.131))
    vel=sing(f,'greeting',2.61,5.24,.326)
    xyz=V(xyz)+V((0.,0.,.023*sin(f*.209)+.032*vel))
    rot=V(rot)+V((.054*sin(f*.142),vel*.044,.039*cos(f*.126)))
    eyes=blink(f,852,894,937,974,1024,1041,down=3.,up=3.8)*(1.-pulse(f,983,989,1005,1012))
    look=act(f,(824,-.781,-.219),(839,-.899,-.476),(862,-.904,.11),(885,-.778,-.029),
               (904,-.749,.171),(941,-.98,.356),(976,-.928,.361),(1014,-.913,-.016),
               (1035,-.869,.364),(1058,-.94,-.047))
    phase=11.898+.078*(f-831)+.22*sin((f-831)*.157)
    return swim(w,f,xyz,rot,.969,phase,push=.753+.217*sin(f*.063),
                bank=1.37*rot.x,twist=sin(f*.082)*.491,
                spread=.241+.31*sin(f*.145)+.71*thump(f,996,13,19),eyes=eyes,look=look)


def greeting(u):
    u.set(calf=3,portrait=((6.682,-1.211,1.686),.783,.93,1.08))
    with collection('Light  •  A soft reply'):
        reply=light('Purl • voice',(6.698,-2.211,1.971),'81faff',8.,.481,kind='POINT')
    spouts={}
    for f in u.frames:
        marks=hello(u.purl,f)
        spouts[f]=marks.spout
        voice=sing(f,'greeting',1.67,7.31,.463)
        key(reply,f,location=marks.spout+V((-.32,-.776,.027)))
        key(reply.data,f,energy=2.1+16.51*voice)
        pos=travel(f,(824,3.995,-5.946,1.229),(849,4.107,-5.723,1.443),
                   (870,4.084,-5.536,1.651),(913,3.584,-5.014,1.903))
        at=act(f,(824,6.83,-1.187,1.831),(842,6.699,-1.159,1.951),(865,6.263,-1.213,1.629),
               (878,6.297,-1.163,1.697),(910,6.41,-1.171,1.632))
        u.view(f,pos,at,47.+4.32*smooth(825,903,f),1.048,marks.eye,-.039+.067*smooth(834,896,f),
               exposure=-.147,bloom=.885,callPoint=marks.spout,callPower=.08*voice,callRange=.733,
               callColor=(.11,.71,1.))
    with collection('Voice  •  Six droplets'):
        for i,note in enumerate(events('greeting')):
            pt=spouts[round(note.start)]
            burst('Little whistle '+str(i+1),note.start,pt,(.58,.059,1.),
                  u.take.first-2,u.take.end+2,182+i,.461 if i%4==0 else .316,
                  44 if i in (0,4) else 17,.064 if i in (0,4) else .049,.0029,.461,25.,3.2,
                  tints=('b6ffff','73f4ff','fff6a7'),power=6.11)


def manners(p,f):
    # Offer a formal salute, with the weight on the landward leg. A large bow, and a peek.
    nod=act(f,(899,0.),(910,-.076),(921,-.109),(928,-.071),(940,.626),
              (946,.683),(957,.081),(966,-.146),(975,.009),(987,-.021),(1002,.163),
              (1016,-.097),(1028,.031),(1044,-.071),(1058,.028))
    glance=act(f,(898,.943,-.09),(915,.732,.463),(928,.894,.012),(949,.981,.155),
                 (966,.952,.496),(986,.951,.09),(999,.846,-.711),(1017,.924,.463),
                 (1046,.875,.018),(1058,.917,.314))
    salute=act(f,(894,.124),(903,.171),(912,1.047),(922,2.84),(930,2.869),(943,2.787),
              (950,2.893),(958,1.721),(966,.386),(976,.079),(993,.128),(1009,.299),
              (1019,.692),(1032,.139),(1044,.113),(1062,.319))
    extra=act(f,(899,.153),(912,.322),(925,.115),(945,.764),(955,.573),(965,.108),
              (986,.087),(1002,.261),(1021,.782),(1032,.228),(1048,.16),(1058,.363))
    press=pulse(f,914,925,951,967)
    shut=pulse(f,928,933,947,955)
    eye=blink(f,913,973,1022,1049)
    eyes=(eye*(1.-shut),eye*(1.-pulse(f,927,932,950,956)))
    lean=act(f,(896,.02,.144),(917,-.081,-.026),(930,.053,.03),(944,.442,-.021),
             (961,-.117,.087),(977,.033,.079),(997,.131,.147),(1018,-.118,-.016),
             (1034,.045,.103),(1057,.01,.094))
    theta=act(f,(891,.847),(912,1.051),(929,1.147),(944,1.18),(965,.94),(988,1.07),
              (1004,1.17),(1021,.916),(1046,.994),(1061,.994))
    side=act(f,(899,-.136),(914,-.183),(923,.049),(946,.079),(959,.232),(975,-.019),
             (994,-.246),(1010,-.087),(1024,.286),(1039,-.073),(1047,-.162),(1060,.147))
    turn=act(f,(895,.354),(919,.089),(940,.017),(957,-.143),(974,.238),(998,.243),
             (1014,.242),(1035,.286),(1055,.179))
    gape=act(f,(897,.153),(913,.063),(925,.011),(944,.003),(952,.047),(959,.139),
             (976,.014),(991,.046),(1009,.142),(1017,.061),(1022,.221),(1028,.056),
             (1035,.146),(1044,.057),(1054,.109))
    lift=act(f,(897,.591),(923,.312),(939,-.419),(961,.769),(985,.986),
             (1004,1.043),(1021,.622),(1042,.268),(1057,.541))
    tip=act(f,(907,0.),(921,.0),(929,1.),(939,.337),(951,.21),(955,.0))
    jolt=land(f,954,12.,9.)+land(f,1018,11.,9.)
    x=4.17+.034*sin(.068*f)
    marks=bird(p,f,(x,-1.063,.166),theta,head=(nod*.733,side,turn),eyes=eyes,
                steps={s:planted(chart,f) for s,chart in PIVOT.items()},
                look=glance,worry=.147+.201*lift,lift=lift,beak=gape,lean=(*lean,0.),
                bounce=.034*cos(f*.15)-.064*nod,stretch=-nod*.071,
                left=(-.19-.216*press,salute,-.086*press),right=(.271*extra,-extra,.078*extra),
                cap=(.047*nod-.11*tip,.168*tip,-.024*tip),
                cap_shift=(.013*tip,0.,.055*tip),fluff=(-.591*nod,.116*land(f,929)-.483*jolt,-.082*press))
    reach_amount=pulse(f,911,922,951,965)
    brim=transform(p.hat)@V((-.382,-.456,.018))
    reach(p,f,-1,brim,reach_amount,(-.144,-.089,.065))
    return marks


def bow(u):
    u.set(tower='deck',pip=1.064,portrait=((4.223,-1.147,1.39),.749,.899,1.071))
    for f in u.frames:
        u.play(f)
        marks=manners(u.pip,f)
        pos=travel(f,(897,7.492,-4.898,1.651),(932,7.144,-5.25,1.496),(961,6.616,-5.743,1.324),
                   (984,6.174,-6.165,1.119))
        at=act(f,(892,4.382,-1.104,1.479),(912,4.367,-1.064,1.448),
               (929,4.312,-1.129,1.453),(944,4.527,-1.222,1.211),(962,4.446,-1.169,1.432),
               (983,4.501,-1.141,1.38))
        u.view(f,pos,at,36.7-1.31*smooth(903,971,f),1.282,marks.eye,
               .039-.049*smooth(910,977,f),exposure=-.261,bloom=.754)


def duet(u):
    u.set(tower='deck',pip=1.009,calf=2,portrait=((5.15,-1.23,1.427),.86,.798,1.06))
    for f in u.frames:
        u.play(f)
        bird_marks=manners(u.pip,f)
        kid=hello(u.purl,f)
        pos=travel(f,(966,5.458,-9.619,1.064),(1003,5.224,-8.961,1.261),
                   (1031,5.011,-8.635,1.563),(1061,5.02,-8.514,1.802))
        at=act(f,(970,5.783,-1.186,1.477),(995,5.723,-1.191,1.351),(1017,5.769,-1.208,1.469),
               (1055,5.724,-1.164,1.376))
        u.view(f,pos,at,40.355,1.16,bird_marks.eye*.436+kid.eye*.564,
               -.022+.043*smooth(970,1053,f),exposure=-.174,bloom=.744)


def round_the_horn(w,f):
    # Wind up on the pizzicato. A corkscrew, held upside down through the two whistles.
    xyz=travel(f,(1047,5.805,-1.16,1.688),(1059,6.035,-1.092,1.822),
           (1070,6.481,-.765,1.404),(1082,6.811,-.302,1.539),
           (1095,6.545,-.569,2.171),(1107,6.219,-.814,2.286),
           (1115,6.094,-1.132,2.312),(1129,5.816,-1.349,1.836),
           (1139,5.712,-1.487,1.47),(1147,5.787,-1.53,1.712),
           (1156,6.194,-1.486,2.157),(1165,6.235,-1.339,2.02),
           (1179,5.883,-1.226,1.552),(1196,5.811,-1.171,1.664))
    spin=act(f,(1045,-.12),(1055,.12),(1068,.607),(1074,.458),
           (1086,-1.447),(1095,-3.08),(1105,-3.236),(1111,-3.138),
           (1117,-3.41),(1132,-6.382),(1139,-6.59),(1150,-6.119),
           (1158,-5.892),(1172,-6.514),(1182,-6.455),(1194,-6.163))
    pitch,yaw=act(f,(1048,.061,.134),(1058,.168,.176),(1070,-.349,.285),(1083,.184,.632),
             (1093,.251,.582),(1101,.075,.613),(1108,-.047,.71),
             (1116,-.082,.62),(1126,-.24,.184),(1137,-.118,-.076),
             (1146,.122,.061),(1157,.261,.309),(1164,.073,.233),
             (1179,-.187,.04),(1195,.052,.241))
    laugh=sing(f,'chuckle',1.77,6.1,.36)
    phase=29.14+(f-1053)*.123+.434*sin(f*.24)
    eyes=blink(f,1069,1087,1117,1131,1156,1173,down=2.63,up=4.51)
    ripple=beats(f,'chuckle',4.3,8.4)
    return swim(w,f,V(xyz)+V((0,0,.017*ripple)),(spin,pitch+.029*ripple,yaw),.969,phase,
          push=1.012+.218*sin(f*.127),bank=.667*sin(spin+.33),
          spread=.183+.47*sin(.104*(f-1055))+.09*ripple,twist=.432*cos(f*.138),
          eyes=eyes,look=(-.782,.312*cos(f*.11)),chime=.267+.953*laugh)


SPIN=Track((1125,0.),(1131,.088),(1136,-.043),(1141,-.261),(1151,-.812),
           (1157,-1.068),(1163,-.979),(1176,-1.007),(1198,-1.))


def flying_feet(f,mark,yaw,height):
    """Planted at either end of the turn. In flight, trail one foot and
    extend the other. Give the two soles a different pitch and toe angle."""
    t=linear(*PIROUETTE,f)
    blend=smooth(0.,1.,t)
    a,b=PIROUETTE
    # The body winds up on the ground and keeps turning after the feet land.
    swivel=-tau*(SPIN(clamp(f,a,b))-SPIN(a))/(SPIN(b)-SPIN(a))
    feet={}
    for s in (-1,1):
        before,angle,_=planted(PIVOT[s],f)
        after,other,_=planted(LAND[s],f)
        rest=before.lerp(after,blend)
        rest.z=mark[2]
        ankle=rotate(rest-V(mark),swivel)+V(mark)
        stretch=height*(.923+.077*cos(f*1.12))
        ankle+=rotate((.027*s*height,.132*s*stretch,.074*s*height),yaw)
        pitch=(.16-.299*s)*stretch
        heading=angle+(other-angle)*blend+swivel+.187*s*height
        feet[s]=(ankle,heading,pitch)
    return feet


def pirouette(k,f):
    # Pip can manage a completely different turn. Spot the head first and let the body catch up.
    a,b=PIROUETTE
    time=linear(a,b,f)
    airborne=4.*time*(1.-time)
    anticipate=thump(f,a-2.86,8.,4.3)
    heading=1.03+tau*SPIN(f)+.123*sin((f-1053)*.069)
    down=act(f,(1050,-.031),(1058,-.078),(1071,.092),(1094,-.29),
             (1103,-.189),(1118,-.171),(1130,-.027),(1134,.176),(1140,-.16),
             (1154,-.155),(1159,.323),(1166,-.173),(1177,.132),(1189,-.033))
    cock=act(f,(1050,-.148),(1068,.313),(1088,-.517),(1099,-.793),(1108,-.813),
             (1119,-.342),(1129,.108),(1136,.183),(1152,-.118),(1158,-.484),
             (1164,-.181),(1171,.332),(1181,-.192),(1195,.152))
    look=act(f,(1050,.159),(1070,.434),(1096,.19),(1111,.244),(1121,.335),
             (1131,-.264),(1138,-.661),(1148,-.09),(1154,.447),(1162,.049),(1182,.319))
    l=act(f,(1046,.064),(1060,.364),(1074,.147),(1088,.891),
          (1102,1.036),(1114,.919),(1124,.248),(1133,1.394),(1138,1.684),
          (1147,.374),(1154,1.331),(1161,1.536),(1170,.994),(1181,.248),(1191,.109))
    settle=land(f,b,11.,9.)
    eye=blink(f,1064,1082,1116,1166,1182)*(1.-pulse(f,1130,1134,1148,1153))
    z=.166+.788*airborne
    offset=act(f,(1049,.003),(1114,.032),(1135,.018),(1156,-.054),(1188,-.047))
    x=4.17+offset+.112*airborne
    mark=(x,-1.063-.065*airborne,z)
    feet=flying_feet(f,mark,heading,airborne)
    settle_load=thump(f,b+1.1,1.77,4.86)
    return bird(k,f,mark,heading,steps=feet,loads={-1:1.13*settle_load,1:.872*settle_load},
          head=(down*.751,cock,look),eyes=eye,look=(.81-.74*airborne,-down*1.63+.013),
          worry=.154+.078*cos(f*.096),lift=.35+.32*thump(f,1103,17.,19.)+.38*thump(f,1156),
          beak=.067+.126*thump(f,1100,9.,20.)+.166*thump(f,1165,13.,15.)-.061*airborne,
          lean=(.42*down,.181*cock-.061*airborne,0.),bounce=.029*sin(f*.19)-.048*anticipate-.091*settle,
          stretch=-.152*anticipate+.076*thump(f,a+2.,3.,7.)-.097*settle,
          left=(-.059*l,l,.078*l),right=(.191*l,-l*(1.+.31*sin(f*.106)),.039*l),
          cap=(.034*settle,.218*airborne,.128*airborne),fluff=(-.173*settle,.574*settle,.467*airborne))


def play(u):
    u.set(tower='wide',pip=1.004,calf=2,portrait=((4.995,-.819,1.69),.812,.776,.99))
    traces={-1:{},1:{}}
    for f in u.frames:
        u.play(f,lamp=.087)
        bird_marks=pirouette(u.pip,f)
        kid=round_the_horn(u.purl,f)
        if 1071<=f<=1140:
            for side in (-1,1):
                traces[side][f]=fin_tip(u.purl,side)
        pos=travel(f,(1046,3.516,-6.692,3.992),(1076,3.037,-6.343,2.672),
                   (1103,2.963,-7.221,1.859),(1122,3.801,-7.858,1.238),
                   (1157,6.212,-8.094,.996),(1198,8.772,-7.463,1.827))
        at=act(f,(1048,5.894,-1.028,1.384),(1075,6.164,-.809,1.337),(1098,6.011,-1.011,1.925),
               (1115,5.831,-1.147,1.865),(1131,5.719,-1.186,1.553),
               (1146,5.451,-1.211,1.806),(1158,5.447,-1.191,1.447),
               (1179,5.628,-1.114,1.328),(1203,5.659,-1.16,1.386))
        roll=act(f,(1048,-.007),(1077,.162),(1102,-.16),(1116,-.128),(1133,.144),
                 (1158,-.09),(1195,.036))
        mm=act(f,(1046,31.),(1072,26.2),(1101,29.8),(1138,31.7),(1162,32.11),(1192,36.83))
        u.view(f,pos,at,mm,1.41,bird_marks.eye*.544+kid.eye*.456,roll,exposure=-.21,bloom=.863)
    with collection('Voice  •  Two circles in the air'):
        for side in (-1,1):
            wake('Purl • circle '+str(side),traces[side],19.,size=.771,power=4.9,
                 tints=('f7da8c','fff2b6') if side==1 else ('7cf4ff','8edbff'),
                 seed=318+side,spacing=.614,step=1,count=203,drift=(.003,0.,.0037))
        burst('Pip • landing',1156,(4.189,-1.173,.179),(0.,0.,.68),
              1152,1187,242,.321,69,.048,.0079,1.4,12.,3.3,tints=('ffc76a','fff2c6'),power=3.44)


def embarrassed(w,f):
    deep=hiccup(f)
    ah=thump(f,1292,5.6,11.1)
    shake=.018*sin(f*1.81)*pulse(f,1253,1270,1285,1293)
    x,y,z=act(f,(1182,5.794,-1.249,1.546),(1189,5.797,-1.19,1.596),
             (1208,5.672,-1.285,1.563),(1222,5.567,-1.262,1.513),
             (1239,5.621,-1.276,1.588),(1252,5.541,-1.229,1.493),
             (1279,5.67,-1.126,1.372),(1287,5.672,-1.224,1.402),
             (1292,5.358,-1.24,1.204),(1299,5.761,-1.163,1.274),
             (1308,6.05,-1.111,1.702),(1316,5.967,-1.23,1.629),
             (1323,5.797,-1.264,1.281),(1332,5.809,-1.242,1.535),
             (1346,5.717,-1.189,1.493),(1360,5.687,-1.207,1.317),
             (1370,5.759,-1.28,1.466),(1388,5.968,-1.219,1.654))
    roll,pitch,yaw=act(f,(1182,-.132,-.063,.117),(1192,.16,.043,.174),
             (1215,.337,-.069,.272),(1231,-.026,-.113,.156),(1245,-.141,-.062,.194),
             (1258,.087,-.134,.092),(1281,.078,-.07,.112),(1288,.123,.082,.153),
             (1293,-.036,-.409,.071),(1304,-.22,.317,.026),(1314,.297,.304,.148),
             (1324,.273,-.222,.229),(1337,-.078,.054,.144),(1349,-.224,.06,.096),
             (1361,-.27,-.113,.091),(1371,.23,.038,.201),(1398,.074,.151,.231))
    look=act(f,(1186,-.874,-.241),(1198,-.103,.986),(1209,.137,.961),(1214,-.718,.072),
             (1225,-.912,.29),(1232,.281,.973),(1246,.208,.989),(1252,-.934,.133),
             (1269,.135,.961),(1292,.119,.57),(1300,-.823,.927),
             (1313,-.812,.949),(1323,-.861,.064),(1336,-.915,.11),(1364,-.909,.076))
    eyes=blink(f,1192,1211,1227,1248,1321,1354,1376,down=2.61,up=3.77)
    eyes*=(1.-.723*deep)*(1.-pulse(f,1274,1281,1296,1302))
    phase=46.05+(f-1190)*.108+.48*sin(f*.236)+1.26*smooth(1283,1295,f)
    return swim(w,f,(x+.484*deep+shake,y+.33*shake,z+.405*deep-shake),
          (roll+.127*deep,pitch+.532*deep+shake,yaw),.969,phase,
          push=.717+.44*deep+.623*ah,bank=.341*sin(f*.116),spread=.086+.296*cos(f*.2)+deep*.833-.67*ah,
          twist=-.29*deep+.6*ah,eyes=eyes,look=look,chime=.176+.527*deep+1.94*ah)


def trapped(ob,f,kid):
    r=stubborn(f)
    stretch=.174*hiccup(f)+.091*sin(.773*f)+.061*land(f,1196,7,10)+.1*land(f,1230)
    center=kid.spout+kid.mat.to_3x3()@V((-.06*r,.052*r,.84*r*(1.+stretch)))
    center+=V((.104*r*sin(f*.67),.043*r*cos(f*.337),0.))
    key(ob,f,location=center,scale=(r,r/(1.+stretch),r*(1.+stretch)),rotation_euler=(0,.17*cos(f*.28),-.283))
    return center


def tickle(u):
    u.set(pip=1.,calf=3,portrait=((6.111,-1.234,1.76),.911,.861,1.032))
    with collection('Air  •  An impending sneeze'):
        bubble=single_bubble('Bubble • stubborn')
        reflection=light('Bubble • spill',ZERO,'83fcff',.6,.241,kind='POINT')
    for f in u.frames:
        k=knockback(u.pip,f)
        kid=embarrassed(u.purl,f)
        center=trapped(bubble,f,kid)
        key(reflection,f,location=center)
        key(reflection.data,f,energy=1.78*hiccup(f)+.33)
        pos=travel(f,(1185,3.458,-5.965,2.518),(1218,3.325,-5.473,2.117),
                   (1250,3.527,-5.27,1.987),(1289,3.633,-5.095,1.882))
        at=act(f,(1185,5.927,-1.222,1.514),(1197,6.116,-1.24,1.763),(1214,5.911,-1.197,1.604),
               (1230,6.212,-1.274,1.942),(1249,5.981,-1.292,1.727),
               (1272,6.441,-1.183,1.976),(1281,6.584,-1.166,2.021))
        u.view(f,pos,at,42.1+3.911*smooth(1203,1282,f),1.164,kid.eye*.748+center*.252,
               .032*sin(.063*f),exposure=-.154,bloom=.875)


def hat_pose(f):
    # Pin slightly askew after the second landing. Brim just below the eye line.
    tip=act(f,(1187,0.),(1286,0.),(1290,.0),(1321,1.),(1323,1.061),(1326,.926),
            (1330,1.027),(1337,.988),(1352,1.),(1360,.967),(1366,.121),(1370,-.124),
            (1375,.072),(1383,0.))
    nudge=smooth(1362,1373,f)*smooth(1389,1373,f)
    rot=(.615*tip+.03*nudge,.188*tip+.083*nudge,.362*tip-.134*nudge)
    shift=(.022*tip,-.132*tip,-.071*tip+.064*nudge)
    return rot,shift


def knockback_controls(f):
    r=hiccup(f)
    sh=act(f,(1189,.153),(1199,-.188),(1214,-.211),(1229,.237),(1243,.289),(1250,.141),
           (1264,-.226),(1277,.022),(1287,.327),(1295,-.387),(1303,-.071),
           (1311,-.176),(1322,.243),(1331,-.114),(1342,-.097),(1361,.232),
           (1376,-.09),(1397,.081))
    lift=act(f,(1186,.191),(1198,.537),(1211,.616),(1232,.917),(1249,.182),
             (1282,.93),(1305,1.14),(1321,.123),(1352,.062),(1376,.541),(1386,.72))
    a=act(f,(1186,.984),(1207,1.058),(1234,1.134),(1251,1.213),(1287,1.092),
             (1295,.716),(1306,1.073),(1319,.805),(1333,.907),(1356,.812),(1376,.924),(1396,1.113))
    down=act(f,(1187,-.013),(1198,-.24),(1214,.072),(1231,-.278),(1248,-.092),
             (1266,-.178),(1287,-.189),(1295,-.324),(1307,-.836),(1316,-.735),
             (1323,.167),(1332,.014),(1345,-.057),(1351,.183),(1363,.14),
             (1372,-.181),(1383,.083),(1396,-.063))
    bend=act(f,(1188,.017),(1209,.163),(1228,-.062),(1252,.102),(1278,.233),
             (1287,.16),(1295,-.496),(1301,-.227),(1314,-.071),(1323,.12),
             (1333,.007),(1346,.02),(1359,.081),(1371,-.081),(1389,.074))
    arms=act(f,(1186,.158),(1206,.071),(1229,.269),(1254,.169),(1288,.364),
             (1294,1.617),(1303,1.069),(1317,.344),(1323,.117),(1338,.073),
             (1357,.092),(1371,.27),(1385,.121))
    settle=land(f,1321.7,10.8,9.7)
    surprise=thump(f,1295,5.,10.2)
    search=pulse(f,1344,1359,1372,1389)
    eye=blink(f,1208,1238,1261,1292,1349,1373,1358)*(1.-pulse(f,1317,1321,1363,1368))
    mouth=act(f,(1187,.134),(1202,.056),(1225,.014),(1230,.132),(1252,.036),(1288,.152),
              (1294,.241),(1314,.146),(1322,.033),(1357,.028),(1373,.082),(1392,.011))
    focus=act(f,(1189,.847,.218),(1198,.73,.93),(1217,.811,.43),(1226,.658,1.),
                 (1245,.733,.853),(1252,.911,.065),(1276,.749,.894),
                 (1295,.312,.2),(1304,-.091,1.1),(1317,.212,1.121),(1373,.996,.057))
    cap,shift=hat_pose(f)
    return dict(heading=a,head=(down*.874,sh,.283-.142*surprise),
           eyes=eye,look=focus,worry=.196+.294*r,lift=lift,beak=mouth,
           lean=(bend,sh*.241,0.),bounce=.019*cos(f*.209)-.073*settle+.038*surprise,
           stretch=-.083*settle-.063*surprise,left=(-.19-.295*search,arms+2.714*search,0.),
           right=(.341*arms,-arms,.037),cap=cap,cap_shift=shift,
           fluff=(.34*surprise-.493*settle,.27*surprise+.217*land(f,1364,12,13),0.))


def knockback(k,f):
    m=bird(k,f,(4.124,-1.063,.166),steps={s:planted(chart,f) for s,chart in LAND.items()},
           **knockback_controls(f))
    if f>1338:
        search=pulse(f,1344,1359,1372,1389)
        reach(k,f,-1,transform(k.hat)@V((-.449,-.388,.036)),search,(-.144,-.091,.053))
    return m


def hat_trick(k,marks):
    """Independent world flight for a prop that is attached to a changing parent space.
    The second contact matches the two sampled marimba strokes in the orchestration."""
    a,b,c=HAT
    start,finish=marks[a][1],marks[b][1]
    before=start.to_quaternion()
    after=finish.to_quaternion()
    prev=None
    placed={}
    for f,(head,cap) in marks.items():
        local=head.inverted()
        centre=cap.translation
        orient=cap.to_quaternion()
        if a<=f<=b:
            t=(f-a)/(b-a)
            passby=sin(pi*t)
            centre=start.translation.lerp(finish.translation,t)
            centre+=V((-.331*passby,.072*passby,.5*10.73*((f-a)/FPS)*((b-f)/FPS)))
            roll=Euler((-.533*passby,.39*sin(t*tau),tau*t),'XYZ').to_quaternion()
            orient=roll@before.slerp(after,t)
        elif b<f<c:
            # Lower bounce, with a half-beat of lag in the loose wool.
            t=(f-b)/(c-b)
            centre.z+=.121*sin(pi*t)
            orient=orient@Euler((-.224*sin(pi*t),.115*sin(pi*t),.029)).to_quaternion()
        q=head.inverted().to_quaternion()@orient
        prev=q.to_euler('XYZ',prev) if prev else q.to_euler('XYZ')
        state(k.hat,f,location=local@centre,rotation_euler=prev)
        placed[f]=centre
    return placed


def sneeze(u):
    u.set(tower='wide',pip=1.154,calf=2,portrait=((4.657,-1.297,1.659),.85,.793,1.11))
    marks,eyes,foam={},{},{}
    with collection('Air  •  Hats off'):
        ob=single_bubble('Bubble • stubborn')
        spark=light('Air • eruption',ZERO,'abfcff',19.,.416,kind='POINT')
    for f in u.frames:
        u.play(f,lamp=.061)
        k=knockback(u.pip,f)
        kid=embarrassed(u.purl,f)
        marks[f]=(transform(u.pip.head),transform(u.pip.hat))
        eyes[f]=(k.eye,kid.eye)
        foam[f]=trapped(ob,f,kid)
    tossed=hat_trick(u.pip,marks)
    for f in u.frames:
        eye,kid=eyes[f]
        pos=travel(f,(1269,6.373,-8.188,2.148),(1288,6.157,-7.921,1.886),
                   (1304,5.601,-6.854,1.266),(1315,5.326,-6.612,1.477),
                   (1328,5.401,-6.572,1.692),(1348,5.837,-6.201,1.553))
        at=act(f,(1270,5.765,-1.213,1.576),(1285,5.73,-1.234,1.676),
               (1291,5.382,-1.232,1.359),(1297,4.677,-1.226,2.293),
               (1307,4.299,-1.118,3.044),(1312,4.273,-1.116,2.943),
               (1319,4.37,-1.125,2.026),(1323,4.411,-1.127,1.414),(1325,4.492,-1.151,1.369),
               (1330,4.683,-1.173,1.447),(1348,4.84,-1.201,1.436))
        follow=pulse(f,1290,1302,1314,1323)
        focus=eye.lerp(kid,.491*smooth(1299,1287,f)).lerp(tossed[f],follow*.904)
        mm=act(f,(1275,35.11),(1290,34.28),(1305,32.7),(1317,32.91),(1326,38.93),(1344,41.42))
        roll=act(f,(1275,.037),(1289,.058),(1297,-.081),(1308,-.054),(1322,.037),
                 (1326,-.009),(1343,.014))
        plume=act(f,(1285,6.771,-1.227,2.468),(1291,6.181,-1.236,2.004),
                (1296,4.328,-1.374,2.198),(1306,2.761,-1.371,3.489))
        key(spark,f,location=plume)
        key(spark.data,f,energy=43.*thump(f,1294,6.,13.))
        u.view(f,pos,at,mm,1.627,focus,roll,exposure=-.176,bloom=.837+.32*thump(f,1294))
    with collection('Air  •  Bless you'):
        for j in range(2):
            burst('Spit • fine mist '+str(j),1289+j*1.86,foam[1290],(-1.,-.106,.139+j*.27),
                   1287,1332,371+j,.734 if j==0 else .374,174 if j==0 else 278,.332-j*.066,.0078,.351+j*.19,
                   26.,4.,tints=('fff0ae','9efbff','37b5ff'),power=5.518)
        bubbles('Spit • bubbles',1290,foam[1290],1285,1341,48,21,.435,28.,6.7,
                direction=(-.195,-.011,-.019),burst=True,scatter=(.067,.073,.056))
        for i in range(2):
            Ripple('Air • pop '+str(i),1290+i*1.92,foam[1290],(-1.,-.017,.142),seed=643+i,life=12.,
                velocity=.427,radius=.33,spread=.078,hue=('9efaff' if not i else 'ffecb7'),
                energy=.734,rich=False,drift=(0,0,.154)).animate(1285,1340)
        burst('Cap • shaken loose',1292,tossed[1292],(-.417,.046,1.),
               1289,1337,789,.456,126,.167,.008,.681,31.,4.7,tints=('ffaf6b','ffee93'),power=6.89)
