"""III. The very low fourth note, a second subject for two swimmers and the last watch."""
from book import *


def reply(s):
    # The resolution arrives from behind the listener. Deep pitch bends before the first attack.
    s.put('mother',73,0.,'Eb3',7.82,.772,pan=.07,tag='answer',
          bend=((0,-5.),(.18,-2.27),(.52,-.25),(.85,.04),(2.,.14),(3.21,-.02),(4.42,-.94),(5.02,-2.8)))
    s.put('db',73,.03,'Eb2',11.83,.544,shape=LONG)
    s.put('tb',73,.08,'Eb2',7.84,.47,shape=SWELL,color=.16)
    s.put('hn',73,.32,'Bb3',8.,.326,shape=SWELL,color=.14)
    s.hit('thum',73,.29,.356,p=53)
    s.put('glass',73,1.42,'G5',5.61,.344,shape=SWELL)
    s.put('hp',73,2.7,'Bb3',5.8,.387)
    s.put('hp',73,3.12,'Eb4',5.4,.398)
    s.put('hp',73,3.56,'F4',4.8,.385)
    s.put('hp',73,3.91,'G4',4.2,.329)
    s.put('ch',73,4.27,'Bb4',7.5,.32,pan=.34)
    s.strings(74,'Ab/Eb Eb9 Ab+',(.332,.366,.405),'high',shape=SWELL)
    s.put('vc',74,0,'Ab2',5.84,.366,shape=LONG)
    s.hit('fall',74,1.18,.29,p=47)
    s.put('child',74,3.05,'Eb5',1.57,.474,pan=.24,tag='look',params={'reach':1.4})
    s.put('child',74,4.68,'G5',.87,.415,pan=.19,tag='look')
    s.line('mother',75,'Bb2 G3/3! F3/2 | Eb3/4.6 -/1.4',(.69,.626),gate=.982,pan=.24,slur=False,tag='mother')
    s.line('vc',75,'Bb2 G3/3 F3/2 | Eb3/4.6 -/1.4',(.505,.396),delay=.077)
    s.put('db',75,0,'Eb2',5.95,.403,shape=LONG)
    s.put('db',76,0,'Ab1',5.8,.381,shape=LONG)
    s.put('bell',75,1.,'G4',6.7,.273,pan=.42)
    s.hit('tide',77,0,.35,p=55)
    h = 'B+ Db+ Eb/Bb Bb7'
    s.strings(77,h,(.452,.505,.548,.594),'all',shape=SWELL)
    s.strings(79,'Eb/Bb Bb7',(.32,.456),'trem',shape=BUILD)
    s.weave(75,'Eb9 Ab+ B+ Db+ Eb/Bb Bb7',(.32,.35,.354,.382,.402,.43),
            ('1--34-','1-345-','12345d','123454','1235d5','12345d5defef'),leg=2.53)
    s.line('hn',77,'Eb4/3 Gb4/2 Eb4 | F4/4 - Db4 | Eb4/2 Bb3 G3/2 Bb3 | C4/2 D4 Eb4/2 D4',
           (.501,.527,.537,.633),color=.52)
    s.line('vn',77,'Gb4/3 Bb4/2 Eb5 | Db5/4 - Ab4 | Bb4/2 C5 D5/2 Eb5 | F5/2 G5 Ab5/2 F5',
           (.45,.51,.529,.643),pan=-.34)
    s.line('fl',79,'Bb4/2 C5 D5/2 Eb5 | F5/2 G5 Ab5/2 F5',(.457,.559))
    s.line('child',79,'-/3 Eb5/2! F5 | G5/3 -/3',.497,tag='jump',pan=.17,gate=.827)
    s.hit('rumble',79,0,.444,length=3.89,p=46,shape=BUILD)
    s.hit('wave',81,0,.446,p=56)
    s.hit('stars',81,0,.316,p=62)


def airborne(s):
    # Full cantabile. Held line below the melody travels in contrary motion to the harp.
    h = THEME_HARMONY
    s.line('vn',81,THEME,(.76,.645,.741,.679,.807,.733,.832,.784),up=12,color=1.,pan=-.43)
    s.line('fl',81,THEME,(.574,.513,.577,.524,.616,.591,.611,.54),up=12,pan=.23,delay=.017)
    s.line('hn',81,THEME,(.719,.65,.695,.69,.762,.741,.731,.673),color=.66,delay=.006)
    s.line('solo',81,'Bb4 G5/3 F5/2 | Eb5/2.5 -/3.5 | C6/3 Bb5 G5 Eb5 | F5/4 -/2',
           (.37,.316,.38,.365),color=1.,pan=-.16,delay=-.021)
    s.line('child',82,'-/3 G5 Ab5 Bb5 | C6/3 -/3 | F5/3 -/3',(.392,.449,.37),pan=.37,gate=.79,
           tag='flight',params={'reach':.49})
    s.line('vn2',81,'Bb3/2 Eb4 G4/2 Bb4 | C5/3 G4/2 Eb4 | Eb4/2 F4 G4/2 Bb4 | D5/3 C5 Bb4 Ab4 | '
           'G4/3 D4/2 F4 | G4/2 Ab4 C5/2 G4 | F4/2 G4 F4/2 Ab4 | G4/4 F4 Eb4',
           (.528,.521,.564,.551,.58,.544,.58,.522),color=.81,pan=.06)
    s.strings(81,h,(.513,.483,.535,.534,.572,.534,.592,.573),'low',shape=LONG,join=False)
    s.weave(81,h,(.425,.389,.397,.413,.425,.438,.445,.394),
            ('12345d54d543','12345de5d543','12345defed54','12345434543-'),leg=3.)
    s.weave(81,h,.371,('1-32-3','1-321-','1-31-3','1-312-'),part='cs',leg=.763)
    s.weave(81,h,.33,('-34-35','-35-43'),part='vs',leg=.624)
    s.line('tb',81,'Eb3/4 -/2 | Eb3/3 Ab3/2 - | G3/3 -/2 Eb3 | F3/4 -/2 | G3/3 D3/2 - | Eb3/2 F3 G3/2 Ab3 | Bb3/2 G3 F3/2 D3 | Eb3/5 -',
           (.427,.418,.436,.419,.473,.451,.53,.456),delay=.012)
    s.line('tp',85,'Bb4/2 A4 G4/2 D4 | Eb4/2 C4 Ab3/2 C4 | D4 Bb4/2! Ab4 G4 F4 | Eb4/5 -',
           (.447,.401,.489,.419),color=.43)
    for i,name in enumerate(h.split()):
        b=81+i
        k=chord(name)
        if i%2==0:
            s.hit('boom',b,0,.563,p=55+i%3)
            s.hit('kettle',b,0,.518,p=k[0]+(12 if k[0]<36 else 0))
            s.hit('foam',b,0,.29,p=52+i)
            s.hit('jingle',b,3,.249,p=59)
        else:
            s.hit('kettle',b,3,.386,p=k[0]+(12 if k[0]<36 else 0))
        s.hit('skin',b,0,.357,p=55+i%3)
        s.hit('rim',b,3,.285,p=59)
        s.hit('sand',b,2,.187,p=61)
        s.hit('sand',b,5,.207,p=61)
    s.hit('crash',81,0,.444,p=56)
    s.hit('spray',83,0,.34,p=61)
    s.hit('wave',85,0,.382,p=57)
    s.hit('stars',87,1,.371,p=60)
    for b,u,p,d,v in [(81,1,'G5',4,.381),(82,0,'Eb5',3,.312),(83,0,'C6',5,.349),
                       (85,0,'Bb5',4,.334),(86,0,'G5',4,.33),(87,1,'Bb5',3,.38),(88,0,'Eb5',6,.341)]:
        s.put('ch',b,u,p,d,v,pan=.46)


def current(s):
    # Second subject. The orchestra rolls over into three quarter notes against the six.
    changes = 'Gm7 Cm7 Fm9 Bb9 Ab+ Cm7 Ab/Bb Abm6'
    phrases = ANSWER.split('|')
    song = '|'.join(phrases[:7])+'| Eb4/4.78 -/1.22'
    s.line('vn',89,song,(.663,.606,.685,.628,.752,.773,.821,.563),up=12,color=.87)
    s.line('cl',89,song,(.574,.521,.592,.557,.623,.631,.634,.498),up=0,color=.54)
    s.line('hn',89,'G3/3 Bb3/2 D4 | Eb4/2 D4 C4/2 - | Ab3/2 G3 F3/2 Eb3 | D3/4 - Bb2 | '
           'C3 G3/2 F3 Eb3 D3 | Eb3/2 F3 G3/2 C4 | Bb3/2 Ab3 G3 F3 D3 | Eb3/5 -',
           (.557,.585,.568,.53,.635,.683,.704,.539),color=.56)
    s.line('mother',89,'Bb3/2.5 Ab3/.5 G3/2 F3 | Eb3/2 D3 C3/2 -',(.46,.424),params={'reach':.44},
           tag='roll',pan=-.31)
    s.line('child',91,'Ab5/2 G5 F5/2 Eb5 | D5/4 - Bb4',(.514,.437),tag='roll',pan=.25,gate=.82)
    s.line('ob',93,'C5 G5/2 F5 Eb5 D5 | Eb5/2 F5 G5/2 C6 | Bb5/2 Ab5 G5 F5 D5 | Eb5/4 -/2',
           (.456,.48,.525,.403),color=.38,pan=.265)
    s.strings(89,changes,(.46,.498,.51,.478,.561,.574,.596,.436),'under',shape=LONG)
    s.line('vn2',89,'D5/4 -/2 | Eb5/2 D5 C5/2 - | C5/3 G4/2 C5 | Bb4/3 F4/2 D4 | '
           'Eb4/2 F4 G4 Ab4 Bb4 | C5/2 D5 Eb5/2 G5 | F5/2 Eb5 D5 C5 Bb4 | B4/2 Ab4 F4/2 -',
           (.406,.465,.448,.396,.47,.509,.503,.396),pan=.23,delay=.016)
    s.weave(89,changes,(.392,.388,.401,.392,.418,.451,.433,.34),
            ('135434','134545','1354d4','13-45-'),leg=2.6)
    s.weave(89,changes,.357,('1-3-4-','1-4-3-'),part='pf',up=12,leg=2.85)
    for i in range(7):
        b=89+i
        s.hit('skin',b,0,.358,p=54+i%2)
        s.hit('rim',b,2,.219,p=60)
        s.hit('rim',b,4,.263,p=58)
        if i%2==0:
            s.hit('thum',b,0,.481,p=59)
            s.hit('triangle',b,2,.226,p=59)
    s.hit('wave',89,0,.356,p=57)
    s.hit('spray',93,1.1,.336,p=57)
    s.hit('rumble',94,1,.358,1.47,p=46,shape=SWELL)
    s.hit('crash',95,0,.311,p=53)
    s.hit('fall',96,0,.294,p=54)
    s.put('glass',96,0,'Eb5',6.83,.308,shape=DECAY)


def promise(s):
    s.put('pf',97,0,('Eb3','G3','Bb3'),6.,.359)
    s.line('pf',97,'-/3 Bb4/2 G4 | Eb5/2 D5 C5/2 - | C5/2 Bb4 G4/2 Eb4 | F4/4 -/2',
           (.336,.366,.355,.321),gate=1.46,slur=False)
    s.weave(98,'Ab+ Cm7 Bb',(.315,.347,.318),('0-2-3-','0-2--3','0-24--'),leg=4.,part='pf')
    s.put('vc',97,.51,'Eb3',8.,.303,shape=LONG)
    s.strings(98,'Ab+ Cm7 Bb',(.261,.296,.286),'high',shape=SWELL)
    s.put('child',98,3.44,'Eb5',1.42,.344,pan=.09,tag='nuzzle')
    s.put('child',99,.16,'G5',2.01,.375,pan=.03,tag='nuzzle')
    s.put('hp',100,3.36,'Bb4',3.61,.294)
    s.put('gl',100,4.72,'F6',4.53,.275,tag='spark')
    s.hit('stars',101,.36,.292,p=67)
    s.put('ch',101,0,'Ab5',6.1,.382,pan=-.12,tag='pin')
    s.put('glass',101,.14,'C6',6.9,.283,shape=LONG)
    s.strings(101,'Fm9 Bbm6 Cs C9',(.312,.379,.395,.469),'all',shape=SWELL)
    s.line('solo',101,'-/2 Ab4/2 G4 F4 | Db5/3 Bb4/2 F4 | G4/2 A4 Bb4/2 C5 | D5/2 C5 Bb4 G4 E4',
           (.384,.427,.451,.473),color=.17,pan=-.23)
    s.line('cl',102,'Db5/3 Bb4/2 F4 | G4/2 A4 Bb4/2 C5 | D5/2 C5 Bb4 G4 E4',(.346,.371,.42),color=.18)
    s.weave(101,'Fm9 Bbm6 Cs C9',(.326,.351,.359,.382),
            ('12-4-5','12345d','12354d','12345de5ede-'),leg=2.63)
    s.hit('tide',105,0,.443,p=60)
    s.hit('rumble',104,0,.365,2.46,p=48,shape=BUILD)
    s.put('hn',104,0,'G3',5.84,.493,shape=BUILD)


def tide(s):
    # Whole-tone lift to F, but now the answer is sung *with* the call.
    changes='F9 Bb+ Dm7 C Am9 Bb+ C9 F6'
    s.line('vn',105,THEME,(.814,.716,.819,.756,.828,.809,.864,.69),up=14,color=1.)
    s.line('fl',105,THEME,(.571,.519,.595,.553,.643,.619,.621,.538),up=14,pan=.27)
    s.line('hn',105,THEME,(.698,.653,.728,.672,.768,.734,.748,.667),up=2,color=.71)
    s.line('tp',105,THEME,(.464,.414,.488,.423,.53,.497,.536,.513),up=2,color=.55)
    s.line('pipe',105,'C4 A4/3! G4/2 | F4/2 -/4',(.59,.558),pan=-.21,gate=.92,tag='farewell',slur=False)
    s.line('child',106,'-/3 A5 Bb5 C6 | D6/3 C6 A5 F5 | G5/3.5 -/2.5',(.487,.539,.49),
           pan=.19,gate=.82,tag='farewell',params={'reach':.47})
    s.line('mother',109,'C4/2 B3 A3/2 E3 | F3/2 D3 Bb2/2 D3',(.454,.42),pan=.36,tag='farewell')
    s.line('vn2',105,'C5/3 D5/2 C5 | Bb4/2 A4 F4/2 Bb4 | A4/2 C5 F5/2 D5 | E5/2 D5 C5/2 Bb4 | '
           'A4/3 E4/2 A4 | Bb4/2 C5 D5/2 Bb4 | G4/3 Bb4/2 C5 | A4/5 -',(.535,.571,.61,.55,.61,.598,.653,.534),color=1.,pan=.12)
    s.strings(105,changes,(.543,.538,.554,.546,.595,.567,.633,.539),'low',shape=LONG)
    s.line('tb',105,'F3/3 C4/2 - | D4/3 Bb3/2 - | A3/2 D3 F3/3 | G3/4 -/2 | E3/3 A3/2 E3 | F3/2 G3 A3 Bb3 D4 | C4/3 G3/2 E3 | F3/5 -',
           (.488,.45,.49,.46,.482,.528,.594,.51))
    s.weave(105,changes,(.433,.432,.447,.416,.465,.49,.501,.41),
            ('12345d54d543','12345ded5432','12345defed54','12354d54d54-'),leg=3.28)
    s.weave(105,changes,.344,('1-4-5-','2-3-4-'),part='pf',up=12,leg=3.76)
    s.weave(105,changes,.379,('1-31-3','1-21-3'),part='cs',leg=.59)
    s.weave(105,changes,.347,('-34-45','-35-43'),part='vs',leg=.68)
    s.hit('crash',105,0,.457,p=59)
    s.hit('stars',105,1.,.378,p=60)
    s.hit('wave',109,0,.436,p=55)
    s.hit('spray',109,0,.352,p=60)
    s.hit('rumble',110,2,.418,1.42,p=48,shape=BUILD)
    s.hit('crash',111,1,.408,p=57)
    s.hit('fall',112,0,.352,p=56)
    for j,name in enumerate(changes.split()):
        b=105+j
        k=chord(name)
        s.hit('kettle',b,0,.486 if j%2 else .558,p=k[0]+(12 if k[0]<36 else 0))
        if j%2==0:
            s.hit('boom',b,0,.569,p=56)
            s.hit('foam',b,0,.274,p=60)
        if j<7:
            s.hit('skin',b,0,.355,p=57)
            s.hit('rim',b,3,.291,p=59)
            s.hit('march',b,3,.241,p=61)
            s.hit('jangle',b,2,.236,p=58)
            s.hit('sand',b,1,.194,p=60)
            s.hit('shaker',b,5,.188,p=60)
    for b,u,p in [(105,1,'A5'),(106,0,'F5'),(107,0,'D6'),(109,0,'C6'),(110,0,'A5'),(111,1,'C6'),(112,0,'F5')]:
        s.put('ch',b,u,p,4.7,.367,pan=.43)
        s.put('gl',b,u+.025,note(p)+12,2.96,.222,pan=-.36)
    s.put('bell',112,0,'F4',8.52,.328)


def goodnight(s):
    # Last light in the distance, then the missing note in three registers.
    s.put('pf',113,.23,('Bb2','F3','D4'),6.1,.312)
    s.put('va',113,.05,'D4',5.65,.291,shape=DECAY)
    s.put('vc',113,.1,'Bb2',5.45,.32,shape=DECAY)
    s.put('hp',113,2.9,'A4',4.,.288)
    s.put('hp',113,4.5,'F4',3.81,.275)
    s.put('pf',114,0,'C3',6.3,.345)
    s.line('pipe',114,'C4 A4/3! G4/2',.492,pan=-.25,gate=.81,slur=False,tag='goodnight',params={'slip':.64})
    s.put('glass',114,4.1,'G5',3.8,.235,shape=DECAY)
    s.put('child',115,1.23,'F5',3.65,.502,pan=.37,tag='last')
    s.put('mother',115,1.18,'F3',4.04,.401,pan=.13,tag='last',
          bend=((0,-1.1),(.19,-.094),(.42,.023),(1.57,-.04),(2.3,-.25)))
    s.put('pf',115,1.22,('F2','C3','F3','A3'),5.6,.349)
    s.put('vc',115,1.23,'F3',4.8,.322,shape=DECAY)
    s.put('vn',115,1.29,'C5',4.51,.276,shape=DECAY)
    s.put('hp',115,1.94,'D4',5.07,.254)
    s.put('hp',115,2.72,'A4',4.73,.234)
    s.put('gl',115,3.51,'F6',4.21,.28)
    s.put('ch',115,3.51,'F5',5.91,.264)
    s.hit('triangle',115,3.55,.156,p=53)


def write(s):
    reply(s)
    airborne(s)
    current(s)
    promise(s)
    tide(s)
    goodnight(s)
