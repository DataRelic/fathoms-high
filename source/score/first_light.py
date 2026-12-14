"""I. Wind the clock, open the valves. Someone in the fog knows the tune."""
from book import *


def dusk(s):
    # Pressure gauge, distant tower bells and a hint of the leap.
    s.put('glass',1,1,'Bb5',8.8,.22,shape=SWELL,pan=.27)
    s.put('pf',1,1.6,'Eb3',9,.34,pan=-.21)
    s.put('hp',1,3,'Bb3',7,.32)
    s.put('ch',1,4.5,'G5',6.5,.47,pan=-.37)
    s.strings(2,'Eb9 Ab/Eb Eb+',(.298,.36,.35),'open',shape=SWELL)
    s.put('db',2,0,'Eb2',17.5,.27,shape=LONG)
    s.put('bell',2,0,'Eb4',8.7,.37)
    s.put('hp',2,2,'G4',5.6,.34)
    s.put('hp',2,3,'Bb4',5,.29)
    s.put('hp',2,4,'D5',3,.29)
    s.put('hp',2,5,'Eb5',6,.31)
    s.put('gl',2,5,'Eb6',7,.249)
    s.put('hp',3,0,'C5',6,.39)
    s.put('ch',3,3,'Bb4',6,.28)
    s.put('cl',3,1,'G4',3.05,.454,shape=LONG,color=.1)
    s.put('cl',3,4,'Eb4',2.1,.416,legato=True)
    s.put('cl',4,0,'D4',3.8,.405,legato=True,shape=DECAY)
    s.hit('spray',4,4,.24,p=54)
    # Descending steps on varnished wood. The brass takes a breath.
    s.line('bn.',5,'Eb3 - Bb3 G3 - F3 | Eb3 -/2 - D3 Eb3 | F3 - C4 - Ab3 Bb3 | F3/2 -/4',
           (.53,.51,.48,.46),slur=False,gate=.66)
    s.line('cl.',5,'-/3 Bb4 -/2 | -/2 G4 Ab4 Bb4 - | C5 - Ab4 - F4 - | D4/2 -/4',.36,slur=False,gate=.68)
    s.pizz(5,'Eb Eb/G Fm7',(.42,.39,.43),triple=True)
    s.weave(5,'Eb Eb/G Fm7 Bbs',.286,('1-3-4-','13-45-','135-4-','0135--'))
    s.put('bp',8,0,'Bb1',2,.49)
    s.put('cp',8,0,'F3',1.4,.42)
    for j,u in enumerate((0,2,3,5,6,10,11,12,14,16,17,18)):
        s.hit('click',5,u,.177 if u%3 else .227,p=[54,61,56][j%3])
    s.hit('ratchet',8,2.55,.19,.77,55)
    s.put('ct',8,1,'Bb2',4.72,.305,shape=BUILD)
    s.put('at',8,1.74,'D4',3.78,.258,shape=BUILD)


def watch(s):
    # A call shaped like a question. Its resolving note is withheld.
    s.line('pipe',9,'Bb3 G4/3! F4/2',.733,gate=.889,slur=False,pan=-.145,tag='watch')
    s.put('tb',9,0,'Bb2',.94,.372,pan=-.09)
    s.put('hn',9,1,'G3',2.96,.38,pan=-.13)
    s.put('hn',9,4,'F3',1.87,.35,legato=True,pan=-.12)
    s.put('glass',9,1.28,'G5',2.87,.315,shape=LONG,pan=.3)
    s.put('glass',9,4.35,'F5',5.44,.264,shape=DECAY,pan=.46)
    s.put('hp',9,.04,'Bb2',3.,.387)
    s.put('hp',9,1.07,'Eb3',5.,.398)
    s.put('hp',9,4.,'Bb3',4.,.31)
    s.hit('foam',9,1,.21)
    s.put('ch',10,1.93,'F5',5.2,.196,pan=.55)
    s.put('va',10,0.,'Bb3',8.35,.24,shape=DECAY)
    s.put('vn',10,0.,'F4',9.8,.232,shape=DECAY)
    s.put('pf',11,3.05,'D4',4.5,.27)
    s.put('pf',11,3.31,'Bb4',4.35,.226)
    s.put('bp',12,1,'Bb1',2,.21)
    s.put('hp',12,3,'F3',3.85,.235)
    # Directional, initially very distant.
    s.line('child',13,'Bb4 G5/3! F5/2',.547,gate=.78,pan=.39,slur=False,tag='echo',params={'reach':1.24})
    s.put('gl',13,1.03,'G6',3.9,.19,pan=.41)
    s.put('bn.',14,.76,'Eb3',.62,.59,pan=-.225)
    s.put('bn.',14,1.50,'Bb2',1.28,.59,pan=-.208)
    s.put('ap',14,.76,'G3',.65,.353)
    s.put('cp',14,1.5,'Bb2',1.33,.361)
    s.hit('tick',14,1.56,.17,.34,56)
    s.strings(15,'Ab+ Ab/Bb',(.29,.355),'trem',shape=SWELL)
    s.put('vc',15,0.,'Eb3',5.9,.356,shape=SWELL)
    s.put('vc',16,0.,'F3',5.6,.366,shape=LONG)
    s.weave(15,'Ab+ Ab/Bb',(.34,.39),('12-4-5','1234545defed'),leg=2.74)
    s.hit('wave',17,0.,.27,p=56)
    s.hit('stars',17,0.,.334,p=62)


def visitor(s):
    # The melody is finished in the space between their phrases.
    s.line('cl',17,'Bb3 G4/3! F4/2 | Eb4/2.5 -/.5 G4 Ab4 Bb4',(.705,.586),color=.33)
    s.line('oc',17,'Bb4 G5/3! F5/2 | Eb5/2.5 -/3.5',(.437,.385),pan=.1,delay=.024)
    s.line('child',19,'C6/3! Bb5 G5 Eb5 | F5/3.5 -/1.5 Bb4',(.616,.565),gate=.827,pan=.225,
           params={'reach':.63},tag='greeting')
    s.line('cl',21,'Bb4/2! A4 G4/2 D4 | Eb4/2 C4 Ab3/2 C4',(.632,.583),color=.41)
    s.line('oc',23,'D5 Bb5/2! Ab5 G5 F5 | Eb5/4.5 -/1.5',(.64,.582),pan=.12)
    s.line('hn',23,'D4 Bb4/2! Ab4 G4 F4 | Eb4/5 -',(.49,.41))
    s.pizz(17,THEME_HARMONY,[.42,.39,.37,.415,.432,.425,.467,.441])
    s.weave(17,THEME_HARMONY,[.354,.356,.383,.326,.369,.363,.399,.36],
            ('1-345-','1-35d4','1-3-54','13-45-','1-2345','123-54','13-45d','1-3454'),leg=2.25)
    s.strings(17,'Eb9 Ab+ Cm7 Bb',(.313,.301,.294,.312),'open',shape=LONG)
    s.strings(21,'Gm9 Ab+ Bb7 Eb6',(.378,.365,.415,.362),'all',shape=LONG)
    s.line('fl',18,'-/3 G5 Ab5 Bb5 | C6/3 -/3',(.32,.278),delay=.016)
    s.line('bn.',19,'G3 - Eb3 -/2 G3 | F3 - D3 - Bb2 -',.325,slur=False,gate=.65)
    for j in range(4):
        s.hit('triangle',17+2*j,1,.176+j*.017,p=57+j)
    for b,u,p,d,v in [(17,1,'G6',4,.3),(18,0,'Eb6',3,.24),(19,0,'C6',4,.28),(20,0,'F6',4,.221),
                       (21,0,'Bb5',5,.294),(22,0,'Eb6',3,.258),(23,1,'Bb6',2,.31),(24,0,'Eb6',6,.33)]:
        s.put('gl',b,u,p,d,v*.82,pan=.23)
    s.hit('spray',21,0,.264)
    s.put('pf',24,3,('F4','G4','C5'),2.57,.29)


def hat_trick(s):
    dance = 'Eb Bb/D Cm7 Eb7 Ab+ Fm9 Bb7 Eb'
    s.pizz(25,dance,[.46,.49,.475,.483,.5,.508,.529,.464],triple=True)
    s.line('cl.',25,'G4 - Bb4 Eb5 - D5 | F4 - Bb4 D5 - F5 | Eb5 D5 C5 Bb4 - G4 | Bb4 - G4 Gb4 G4 -',
           (.549,.56,.588,.583),slur=False,gate=.722)
    s.line('bn.',25,'Eb3 - Bb3 - G3 - | D3 - F3 - Bb3 - | C4 - G3 - Eb3 - | Db3 - Bb2 - Eb3 -',
           .447,slur=False,gate=.613)
    s.line('child',26,'- F5/1.75 -/.25 F5 -/2 | -/3 G5/2 - | Bb5/2 -/4',.459,pan=.3,gate=.68,
           tag='chuckle',params={'reach':.7})
    s.line('fl',29,'C5 Ab5/2! G5 F5 Eb5 | C5 F5/2! Eb5 D5 C5 | Bb4 D5 F5 Ab5 Bb5 D6 | Eb6/2 -/4',
           (.57,.55,.618,.58))
    s.line('cl',29,'C4 Ab4/2! G4 F4 Eb4 | C4 F4/2! Eb4 D4 C4 | Bb3 D4 F4 Ab4 Bb4 D5 | Eb5/2 -/4',
           (.56,.58,.61,.51))
    s.line('mr',25,'Eb4 - G4 - Bb4 - | D4 - F4 - Bb4 - | Eb4 - C5 - G4 - | Db4 G4 Bb4 Db5 -/2',
           .32,gate=.75,slur=False)
    s.weave(29,'Ab+ Fm9 Bb7',(.403,.414,.456),('1-34d4','123434','12345d'),leg=2.)
    for b in range(25,32):
        s.hit('skin',b,0,.312,p=60+(b%2))
        s.hit('rim',b,4,.274,p=61-(b%3))
        s.hit('sand',b,3,.204,p=59+b%3)
        if b%2:
            s.hit('jangle',b,2,.228,p=59)
    s.strings(29,'Ab+ Fm9 Bb7',(.29,.32,.359),'high',shape=SWELL)
    # A tiny sneeze that sends the hat up and over.
    s.put('child',31,4.88,'Bb5',1.76,.676,bend=((0,-6.),(.069,1.6),(.16,2.8),(.31,-5.3),(.54,-11.1)),pan=.16,tag='sneeze')
    s.hit('jingle',32,0,.398,p=55)
    s.hit('spray',32,.35,.33,p=68)
    s.put('tu.',32,.07,'Eb2',1.38,.612)
    s.put('gl',32,0.,'Eb7',4.,.428)
    s.put('mr',32,3.61,'Eb4',.86,.425)
    s.put('mr',32,4.22,'Bb3',.73,.32)
    s.hit('click',32,3.61,.357,p=54)


def write(s):
    dusk(s)
    watch(s)
    visitor(s)
    hat_trick(s)
