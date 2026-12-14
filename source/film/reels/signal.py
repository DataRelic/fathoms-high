"""III. The two versions of the broken call, a match on the compass, and an idea."""
from performance import *
from footwork import HEEL,LAND
from lightplay import Ripple,burst,light_ball,fin_tip,wake
from reels.visitor import knockback,knockback_controls
from instruments import DIAL


def direct(u):
    if u.no==17:
        return recover(u)
    if u.no==18:
        return far_away(u)
    if u.no==19:
        return one_missing(u)
    if u.no==20:
        return compass(u)
    if u.no==21:
        return decide(u)
    return stamp(u)


def listening(k,f):
    if f<=1389:
        return knockback(k,f)
    pose=act(f,(1389,1.088,-.021,.043,.288),(1401,1.187,-.094,.137,.244),
             (1411,1.328,-.263,.176,.27),(1425,1.423,-.077,-.073,.157),
             (1444,1.337,-.163,-.168,.194),(1474,1.291,-.11,-.087,.219),
             (1497,1.391,-.038,.011,.136),(1531,1.273,-.148,.101,.223),
             (1544,1.394,-.223,.095,.118),(1572,1.292,-.053,-.143,.217),
             (1591,1.239,.119,-.201,.16),(1632,1.276,.144,-.017,.112),
             (1661,1.134,.075,.169,.247),(1686,1.043,.063,.073,.151))
    a,dip,cock,turn=pose
    look=act(f,(1388,.971,.056),(1398,.931,.153),(1403,.824,.527),
               (1410,.724,.917),(1427,.901,.322),(1435,.819,.217),
               (1479,.747,.54),(1490,.94,.172),(1529,.873,.38),
               (1564,.942,.177),(1597,.832,-.482),(1688,.952,-.171))
    bend=act(f,(1387,.075),(1409,-.057),(1422,.101),(1451,.168),(1485,.114),
               (1509,.086),(1545,-.023),(1593,.157),(1643,.074),(1687,.043))
    lift=act(f,(1388,.674),(1399,.424),(1405,.93),(1424,.768),(1458,.591),(1580,-.139),(1684,-.261))
    wing=act(f,(1386,.119),(1409,.326),(1434,.147),(1468,.091),(1548,.241),(1607,.073))
    controls=dict(heading=a,head=(dip,cock,turn),
           look=look,worry=.12+.448*smooth(1392,1421,f),lift=lift,
           beak=.02+.122*thump(f,1411,12.,26.)+.037*thump(f,1483,10.,19.),
           lean=(bend,.144*cock,0.),bounce=.013*sin(f*.137),left=(-.036,wing,-.042),
           right=(.108*wing,-.612*wing,-.016),fluff=(.151*land(f,1412,11.,11.),.012,.034))
    if f<1401:
        # Let the cap adjustment finish through the blink. Cross the pose controls
        # in joint space so the weight and the tip of the bill stay continuous.
        r=smooth(1389,1401,f)
        prev=knockback_controls(f)
        for key,value in controls.items():
            if np.isscalar(value):
                controls[key]=prev[key]*(1.-r)+value*r
            else:
                controls[key]=tuple(x*(1.-r)+y*r for x,y in zip(prev[key],value))
    return bird(k,f,(4.124,-1.063,.166),steps={s:planted(chart,f) for s,chart in LAND.items()},
                eyes=blink(f,1393,1417,1451,1498,1537,1578,1623,1668,down=2.81,up=4.41),**controls)


def recover(u):
    u.set(tower='deck',pip=1.186,portrait=((4.118,-1.183,1.423),.663,.687,1.067))
    with collection('Light  •  A voice passes'):
        reflection=light('Purl • reflected light',ZERO,'8af8ff',.6,.46,kind='POINT')
    for f in u.frames:
        u.play(f)
        k=listening(u.pip,f)
        strength=sing(f,'asking',2.94,7.97,.53)
        key(reflection,f,location=k.eye+V((.573,-.319,.24+.39*strength)))
        key(reflection.data,f,energy=.771+11.85*strength)
        pos=travel(f,(1333,7.414,-4.326,1.443),(1360,7.33,-4.614,1.518),
                   (1395,7.044,-4.771,1.743),(1439,6.287,-4.394,1.721))
        at=act(f,(1334,4.359,-1.097,1.527),(1359,4.329,-1.147,1.461),
               (1372,4.316,-1.148,1.572),(1388,4.467,-1.182,1.534),(1412,4.536,-1.139,1.662),
               (1432,4.669,-1.148,1.592))
        u.view(f,pos,at,43.13+5.15*smooth(1356,1429,f),1.37,k.eye,
               .031-.053*smooth(1361,1425,f),exposure=-.264,bloom=.713)


def calling(w,f):
    # The sea has no echo. Draw away from the known light and wait in the open.
    xyz=travel(f,(1389,6.139,-1.129,1.736),(1401,7.463,.397,1.969),(1412,8.923,.574,2.538),
                (1426,10.494,.143,2.346),(1441,11.983,-.451,2.449),
                (1461,13.711,-1.083,2.728),(1480,14.814,-1.363,2.491),
                (1493,15.182,-1.451,2.269),(1504,15.312,-1.673,2.248),
                (1519,15.542,-1.816,2.336),(1530,15.68,-1.86,2.495),
                (1540,15.941,-1.926,2.823),(1553,16.147,-1.881,2.803),
                (1569,16.323,-1.844,2.556),(1580,16.32,-1.753,2.381),
                (1591,16.181,-1.751,1.992),(1609,15.926,-1.628,1.734),
                (1625,15.714,-1.476,1.733),(1651,15.46,-1.388,1.771),
                (1673,15.277,-1.308,1.654),(1691,15.079,-1.227,1.67))
    roll,pitch,yaw=act(f,(1388,.071,.191,-.611),(1401,.541,.166,-1.96),
                (1411,.308,.35,-2.689),(1432,-.17,.064,-3.491),
                (1458,.174,.193,-3.433),(1477,.124,-.061,-3.108),
                (1496,.274,-.043,-3.297),(1518,.124,.106,-3.599),
                (1532,-.07,.207,-3.411),(1543,-.11,.37,-3.379),
                (1557,.061,.289,-3.308),(1569,.196,.074,-3.197),
                (1578,.08,.071,-3.329),(1599,-.014,-.271,-3.454),
                (1618,-.068,-.185,-3.508),(1631,-.054,-.143,-3.394),
                (1648,-.18,-.09,-3.278),(1687,-.127,-.147,-3.206))
    answer=sing(f,'asking alone',3.53,7.56,.42)
    eyes=blink(f,1402,1436,1472,1508,1569,down=3.3,up=4.84)
    eyes*=1.-pulse(f,1532,1538,1551,1559)
    eyes*=1.-.29*smooth(1582,1601,f)-.71*pulse(f,1606,1613,1654,1666)
    gaze=act(f,(1433,.782,.443),(1473,.691,.38),(1492,.939,.068),(1537,.82,.574),
               (1562,.887,.462),(1571,.719,.365),(1579,.976,.376),(1588,.964,-.47),
               (1601,.468,-.913),(1619,-.481,-.48))
    tail=.349+.526*smooth(1601,1431,f)+.13*cos(f*.121)
    phase=2.721+(f-1431)*.0721-.018*max(f-1569.,0.)
    wing=act(f,(1400,.326),(1413,.611),(1434,-.187),(1457,.291),(1484,-.171),(1514,.073),
               (1542,.628),(1558,.41),(1576,.143),(1604,-.764),(1627,-.631),(1654,-.458),(1689,-.616))
    return swim(w,f,V(xyz)+V((0.,0.,answer*.024)),(roll,pitch,yaw),.969,phase,
         push=tail,bank=-roll*1.38,spread=wing,twist=.2*sin(f*.077),
         eyes=eyes,look=gaze,chime=.063+.77*answer)


def far_away(u):
    u.set(tower='wide',pip=.88,calf=2,portrait=((13.12,-1.276,2.346),.743,.469,1.24))
    with collection('Voice  •  No echo'):
        for i,note in enumerate(events('asking')):
            origin=[(7.224,.094,2.244),(8.472,.489,2.559),(10.466,-.012,2.43)][i]
            Ripple('Whistle • '+str(i),note.start,origin,(1.,.127,.12),908+i,
                   61.+9*i,.297,.316,.069,'7efbff' if i>0 else 'ffc472',.722,rich=True).animate(1429,1532)
    for f in u.frames:
        u.play(f,lamp=.08)
        k=listening(u.pip,f)
        kid=calling(u.purl,f)
        pos=travel(f,(1424,2.667,-4.148,1.764),(1452,3.018,-4.123,1.879),
                   (1485,3.793,-4.231,2.268),(1538,5.978,-5.081,2.63))
        at=act(f,(1422,10.528,-.083,2.237),(1446,11.633,-.177,2.354),
             (1488,13.992,-.515,2.567),(1513,14.573,-.672,2.848),(1535,14.893,-.716,2.897))
        u.view(f,pos,at,22.61+7.32*smooth(1433,1529,f),.521,kid.eye,
               .012-.049*smooth(1439,1525,f),exposure=-.329,bloom=.899,night=.923)


def one_missing(u):
    u.set(calf=3,portrait=((15.073,-1.52,2.184),.727,.496,1.115))
    with collection('Light  •  A star short'):
        flare=light('Setting • song',ZERO,'8ff7ff',.4,.109,kind='POINT')
        fill=light('Setting • reflection',ZERO,'ffa74b',1.4,.104,kind='POINT')
    spouts={}
    for f in u.frames:
        kid=calling(u.purl,f)
        spouts[f]=kid.spout
        gems=[kid.mat@u.purl.landmark(j,1) for j in range(4)]
        face=kid.mat@V(u.purl.surface(.53,.10,.026)*np.array([1,-1,1]))
        k=smooth(1595,1672,f)
        approach=smooth(1611,1683,f)
        n=sing(f,'alone',3.17,6.63,.462)
        t=act(f,(1636,0.),(1646,0.),(1661,3.),(1666,0.),(1671,0.),(1683,3.))
        j=min(int(t),2)
        glow=gems[j].lerp(gems[j+1],t-j)
        key(flare,f,location=glow+V((.033,-.193,.103)))
        key(flare.data,f,energy=2.33*n+.62*(thump(f,1652,9.,9.)+.778*thump(f,1675,7.,7.)))
        key(fill,f,location=gems[3]+V((-.143,-.153,.251)))
        key(fill.data,f,energy=.084+.37*approach)
        pos=travel(f,(1520,17.711,-6.806,2.257),(1547,17.394,-6.519,2.519),
                   (1572,17.214,-6.34,2.766),(1602,16.774,-5.877,2.196),
                   (1628,15.389,-5.581,2.119),(1673,14.011,-4.918,2.36))
        face_at=V(travel(f,(1520,14.866,-1.84,2.322),(1545,15.021,-1.817,2.594),
               (1575,15.221,-1.773,2.389),(1606,15.212,-1.619,1.945),
               (1637,14.668,-1.426,1.819),(1688,14.33,-1.18,1.74)))
        aim0=face_at.lerp(gems[0],smooth(1611,1633,f))
        sweep=act(f,(1622,0.),(1633,.012),(1646,.316),(1656,1.476),
                  (1665,2.231),(1679,3.))
        i=min(2,int(sweep))
        at=aim0.lerp(gems[i].lerp(gems[i+1],sweep-i),smooth(1621,1644,f))
        close=gems[3]+V((-.16,-.91,.412))*.943
        pos=V(pos).lerp(close,approach)
        eye=face.lerp(at,k)
        mm=act(f,(1525,44.42),(1589,47.74),(1634,53.45),(1687,57.18))
        stop=act(f,(1526,.962),(1583,1.235),(1630,1.81),(1668,3.44),(1687,5.78))
        u.view(f,pos,at,mm,stop,eye,.019+.058*k,exposure=-.238-.471*approach,
               bloom=.841-.324*approach,night=.916)
    with collection('Voice  •  Three'):
        for j,note in enumerate(events('alone')):
            burst('Voice • falter '+str(j),note.start,spouts[round(note.start)],(-.31,.024,1.),
               1529,1614,617+j,.177 if j==2 else .337,18 if j!=1 else 49,.043 if j!=1 else .071,.0035,.424,
               28.,6.,tints=('9afafa','b7fffd','ffeb95'),power=5.77)


def resolve(k,f):
    # Very little motion on the opening close-up. Let the two marks become one.
    head=act(f,(1682,.046,.074,.098),(1701,.062,.036,.126),(1710,.018,-.103,.097),
               (1718,.164,-.211,.019),(1722,-.142,.029,-.086),(1729,-.088,.026,-.189),
               (1737,.269,.072,-.534),(1744,.226,.082,-.406))
    look=act(f,(1681,.911,-.204),(1708,.874,-.324),(1716,.539,-.637),
                (1720,-.067,.632),(1724,-.912,.176),(1729,-1.,-.67),(1741,-.936,-.672))
    heading=act(f,(1680,.659),(1709,.717),(1717,.741),(1723,.636),(1730,.323),(1744,-.283))
    lift=act(f,(1682,-.03),(1713,.112),(1719,-.312),(1722,1.134),(1728,.82),(1740,.891))
    lean=act(f,(1683,.031),(1708,.062),(1717,.122),(1722,-.096),(1731,-.027),(1742,.091))
    wing=act(f,(1681,.086),(1715,.091),(1723,.461),(1731,.187),(1746,.361))
    jolt=land(f,1721,12.,12.)
    return bird(k,f,(4.124,-1.063,.166),heading,head=head,
        steps={s:planted(chart,f) for s,chart in LAND.items()},loads=cushion(f,LAND[-1],LAND[1]),
        eyes=blink(f,1716,1734,down=2.45,up=3.22),look=look,worry=.551-.676*smooth(1717,1723,f),
        lift=lift,beak=.021+.166*thump(f,1724,5.,13.),lean=(lean,head[1]*.269,0.),
        bounce=.072*jolt-.042*thump(f,1717),stretch=.081*jolt,
        left=(-.081,wing,0.),right=(.145*wing,-.963*wing,.032),
        cap=(-.074*jolt,.082*jolt,0.),fluff=(.169*jolt,.244*land(f,1723),-.114*jolt))


def compass(u):
    u.set(tower='deck',pip=1.34,portrait=((4.14,-1.132,1.411),.682,.657,1.192))
    with collection('Light  •  An idea'):
        lamp=light('Gold • first light',ZERO,'ffe6a9',.32,.074,kind='POINT')
    for f in u.frames:
        u.play(f)
        k=resolve(u.pip,f)
        pin=transform(u.pip.pin)
        flash=thump(f,1723,6.,11.)
        u0=smooth(1688,1719,f)
        key(lamp,f,location=pin@V((-.217,-.188,.176)))
        key(lamp.data,f,energy=.292+1.48*flash)
        end=V(travel(f,(1682,7.634,-3.247,1.97),(1717,7.108,-4.271,1.468),(1746,6.041,-5.243,1.143)))
        start_eye=pin@V((-.009,-.763,.018))
        pos=start_eye.lerp(end,u0)
        end_at=V(act(f,(1680,4.271,-1.04,1.568),(1716,4.231,-1.164,1.456),
                      (1725,4.233,-1.186,1.547),(1747,3.778,-1.126,1.32)))
        at=k.pin.lerp(end_at,u0)
        mm=57.18-9.11*u0-6.74*smooth(1724,1745,f)
        u.view(f,pos,at,mm,5.12-3.82*u0,k.pin.lerp(k.eye,u0),
               .059-.077*u0,exposure=-.39+.188*u0,bloom=.71+.183*flash)



def press(k,f):
    steps={s:planted(heel,f) for s,heel in HEEL.items()}
    ankle,a,toe=steps[1]
    if 1812.<=f<=1824.:
        ankle.z-=stop_depth(f)*.093
    if 1824.<f<1835.:
        ankle.z-=stop_depth(f)*.093*smooth(1835.,1824.,f)
    scuff=thump(f,1804.,9.,8.)
    if f<=1812:
        ankle.x+=.116*scuff
        ankle.y-=.157*scuff
        steps[1]=(ankle,a,toe-.171*scuff)
    xyz=act(f,(1737,4.124,-1.063,.166),(1747,4.077,-1.136,.166),
            (1759,3.916,-1.168,.167),(1771,3.799,-1.239,.166),(1779,3.747,-1.233,.184),
            (1790,3.629,-1.294,.167),(1796,3.563,-1.289,.174),
            (1807,3.441,-1.261,.202),(1815,3.355,-1.418,.201),(1823,3.428,-1.371,.195),
            (1835,3.607,-1.303,.166),(1849,3.673,-1.257,.166),(1869,3.811,-1.198,.166))
    angle=act(f,(1738,-.161),(1749,-.691),(1756,-.941),(1769,-.754),
              (1779,-.943),(1795,-.911),(1806,-.991),(1816,-1.134),
              (1835,-.694),(1851,-.314),(1865,-.038))
    pitch,cock,turn=act(f,(1738,.276,.069,-.541),(1747,.204,-.14,-.438),
              (1759,.411,.063,-.016),(1771,.494,.142,-.04),(1779,.343,-.039,-.021),
              (1791,.568,-.118,.074),(1799,.106,-.223,.183),(1808,-.081,-.183,.202),
              (1817,.536,.199,.37),(1824,.238,.147,.126),(1831,-.143,.051,-.196),
              (1869,-.06,.11,-.313))
    reach_out=act(f,(1739,.265),(1754,.482),(1763,.123),(1772,.69),(1781,.157),
              (1791,.429),(1808,1.626),(1817,.778),(1825,.471),(1845,.239),(1869,.113))
    pedal=land(f,1815.7,12.21,9.43)
    lean=act(f,(1738,.061),(1752,.137),(1774,.071),(1793,.073),(1801,-.157),
              (1808,-.219),(1816,.036),(1823,.008),(1834,.027),(1864,-.09))
    waddle=sum(s*thump(f,t+2,8,9) for s in (-1,1) for t,*_ in HEEL[s][1:])
    rock=sum(land(f,t,11.,7.) for heel in HEEL.values() for t,*_ in heel[1:4])
    eye=blink(f,1748,1776,1796,1831)*(1.-pulse(f,1809,1814,1819,1826))
    balance=.263*pulse(f,1778,1792,1827,1839)
    return bird(k,f,xyz,angle,head=(pitch,cock,turn),eyes=eye,look=(-.711,-.672-.23*scuff),
               worry=-.417+.519*smooth(1815,1833,f),lift=.356+.468*scuff,
               beak=.037+.052*scuff+.111*thump(f,1824,9.,12.),
               lean=(lean,.125*waddle-.157*scuff+balance,0.),bounce=.011-.052*rock-.084*pedal,
               stretch=.016*cos(f*.286)-.113*pedal+.011*scuff,steps=steps,sway=.042*waddle+.243*balance,
               loads=cushion(f,HEEL[-1],HEEL[1]),
               left=(-.044-.157*waddle,reach_out,-.21*reach_out),
               right=(.035+.296*waddle,-reach_out*.819,-.099*reach_out),
               cap=(.037*rock,.076*pedal,.062*waddle),
               fluff=(-.321*rock,.163*waddle+.54*land(f,1819,10.,11.),.146*scuff))


def decide(u):
    u.set(tower='deck',pip=1.007,portrait=((3.623,-1.047,1.343),.676,.779,1.048))
    for f in u.frames:
        u.play(f)
        k=press(u.pip,f)
        pos=travel(f,(1732,5.47,-6.022,1.927),(1766,5.183,-6.378,1.655),
                   (1790,4.493,-6.167,1.233),(1819,3.485,-5.906,.882))
        at=act(f,(1736,3.475,-1.102,1.256),(1767,3.313,-1.097,1.227),
               (1790,3.175,-1.26,1.223),(1807,3.262,-1.233,1.397),(1819,3.096,-1.338,1.092))
        focus=k.eye.lerp(V(STOP),smooth(1802,1819,f))
        u.view(f,pos,at,28.52-.63*smooth(1771,1819,f),1.236,focus,
             -.023+.111*smooth(1768,1814,f),exposure=-.268,bloom=.698)


def stamp(u):
    u.set(tower='deck',pip=.944,power=.413)
    with collection('Pressure  •  The charge'):
        softbox=light('Pressure • valve glint',(3.407,-2.537,1.318),'ffbd79',34.,1.2,(2.59,-1.48,.521),aspect=.363)
        softbox.data.shape='ELLIPSE'
        flare=light('Pressure • a spark',ZERO,'ff952d',1.,.117,kind='POINT')
        ice=light('Pressure • pilot',ZERO,'52efff',1.,.117,kind='POINT')
        burst('Pressure • contact stars',1815.7,(2.648,-1.399,.313),(0.,-.927,.63),
                1812,1849,233,.216,61,.065,.0031,.933,19.,4.,tints=('ffba42','ffc872'),power=3.81)
    m=transform(u.tower.gauge.root)
    button=V((2.647,-1.402,.356))
    centre=m@V((0.,-.366,.0))
    axle=m@V((0.,-.923,0.))-centre
    for f in u.frames:
        u.play(f)
        press(u.pip,f)
        pos=travel(f,(1812,3.337,-2.829,.731),(1824,3.119,-2.692,.672),
                   (1836,2.922,-2.652,.872),(1844,2.931,-2.727,1.346),
                   (1858,2.854,-2.621,1.449),(1870,2.561,-2.232,1.401))
        at=V(act(f,(1810,2.731,-1.417,.414),(1819,2.638,-1.416,.364),
               (1827,2.511,-1.579,.411),(1835,2.284,-1.581,.638),
               (1840,2.21,-1.629,1.041),(1848,2.198,-1.693,1.439),
               (1858,2.253,-1.729,1.432),(1867,*centre)))
        punch=smooth(1850,1872,f)
        pos=V(pos).lerp(centre+axle*.047,punch)
        at=at.lerp(centre,punch)
        roll=act(f,(1813,.014),(1821,.091),(1839,-.186),(1855,.036),(1872,-.813))
        focus=button.lerp(m@V((.081,-.117,-.881)),smooth(1822,1832,f))
        focus=focus.lerp(centre,smooth(1833,1847,f))
        pos+=V((.012,-.023,.062))*land(f,1815,9.,8.)
        key(flare,f,location=at+V((.033,-.133,.111)))
        key(flare.data,f,energy=1.36*pulse(f,1810,1819,1831,1845))
        key(ice,f,location=centre+V((.022,-.069,.013)))
        key(ice.data,f,energy=.009+.423*smooth(1842,1868,f))
        key(softbox,f,location=V((3.407,-2.537,1.318))+V((.11,-.17,1.331))*smooth(1830.,1863.,f))
        key(softbox.data,f,energy=34.-14.2*smooth(1839.,1858.,f))
        mm=act(f,(1810,44.),(1835,36.21),(1851,35.12),(1869,28.23))
        u.view(f,pos,at,mm,1.66+6.11*punch,focus,roll,
             exposure=-.261+.424*punch,bloom=.682+.71*punch)
