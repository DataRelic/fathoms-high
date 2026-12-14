"""II. A borrowed voice. The repeating gears pass a figure from desk to desk."""
from book import *


def looking(s):
    # A change of eyeline. No percussion between the last footstep and the first ratchet.
    s.put('pf',33,.32,'G3',7,.374)
    s.put('hp',33,1.12,'Bb4',5,.298)
    s.put('ch',33,1.48,'D5',6,.232)
    s.strings(33,'Cm9 Cm/Bb Ab+ G7s',(.261,.318,.338,.31),'open',shape=LONG)
    s.put('db',34,0,'Bb1',5.91,.269,shape=SWELL)
    s.put('db',35,0,'Ab1',5.91,.278,shape=SWELL)
    s.put('db',36,0,'G1',5.26,.276,shape=DECAY)
    s.put('oc',33,3,'G5',2.82,.35,shape=DECAY,pan=.23)
    s.line('child',34,'-/2 G4 Eb5/2.5! D5/.5 | -/6',.509,gate=.938,pan=.26,params={'reach':.54},tag='asking')
    s.weave(35,'Ab+ G7s',(.318,.267),('1-3-5-','1-2-4-'),part='pf',leg=4.)
    s.line('ob',35,'-/2 C5/1.5 Bb4/.5 G4 Eb4 | D4/4.5 -/1.5',(.408,.36),color=.12,shape=LONG)
    s.put('glass',36,1,'D5',4.,.263,shape=DECAY)
    s.strings(37,'Fm9 Cm/G Abm6',(.34,.328,.348),'all',shape=LONG)
    s.put('child',37,.2,'C5',.86,.496,tag='alone',pan=.26)
    s.put('child',37,1.23,'Ab5',2.76,.532,tag='alone',pan=.26,
          bend=((0,-1.6),(.135,.14),(.5,-.05),(.91,-.23),(1.27,-.87)))
    s.put('child',37,4.32,'G5',.81,.417,tag='alone',pan=.26,
          bend=((0,-.84),(.08,.036),(.239,-.38),(.53,-2.7)))
    s.put('pf',38,.07,'G2',8.,.39)
    s.put('pf',38,.18,'Eb4',4,.321)
    s.put('pf',38,2.97,'D4',4,.287)
    s.put('pf',38,4.97,'C4',4,.326)
    s.line('vc',38,'-/2 Eb4/3 D4 | Eb4/2 C4 B3/2 Ab3 | G3/4 -/2',(.42,.45,.378),color=.25,pan=.14)
    s.put('hp',39,0,'Ab2',5.87,.377)
    s.put('hp',39,1,'Eb3',5.67,.319)
    s.put('hp',39,3,'B3',4.26,.351)
    s.put('vn',40,0,'Eb4',4.79,.245,shape=DECAY)
    s.put('pf',40,0,('Eb3','Bb3'),5.,.32)
    s.put('ch',40,3.96,'G5',3.88,.322,pan=-.36,tag='idea')


def crank(s):
    # Four interlocking patterns. The counter travels one quaver ahead of the mainspring.
    s.hit('ratchet',41,0,.36,1.36,p=57)
    s.put('bp',41,.04,'C2',2,.418)
    s.put('bp',41,3,'G2',1.67,.385)
    s.line('bn.',41,'-/3 G3 Ab3 G3 | C3 - Eb3 G3 - B3 | C4 - Bb3 G3 - F3 | Eb3 - G3 C4 - C3',
           (.4,.449,.464,.52),gate=.705,slur=False)
    s.line('mr',41,'C4 - - G4 - G3 | C4 - Eb4 G4 - D4 | C4 Eb4 G4 C5 - Bb4 | Ab4 Eb4 C4 Ab3 - Eb4',
           (.346,.39,.378,.423),gate=.83,slur=False)
    s.line('cl.',42,'-/4 D4 B3 | Eb4 - G4 - C5 - | Ab4 G4 Eb4 C4 - G4',.441,slur=False,gate=.65)
    s.pizz(42,'G/B Cm7 Ab+',(.391,.427,.47))
    s.weave(43,'Cm7 Ab+',(.258,.349),('1-3-5-','12-345'))
    s.hit('rattle',43,1,.164,1.84,p=63,shape=SWELL)
    for i in range(8):
        b = 41+i
        for u in (0,3):
            s.hit('click',b,u,.202+.022*i,p=54+(u==3)*4+i%2)
        if i>=1:
            for u in (1,2,4,5):
                s.hit('tick',b,u,.128+.013*i,p=61+(u%3))
        if i>=3:
            s.hit('skin',b,0,.342,p=58+i%3)
            s.hit('rim',b,3,.256,p=60)
            s.hit('shaker',b,2,.22,p=61)
            s.hit('sand',b,4,.217,p=59)
        if i>=5:
            s.hit('tap',b,0,.243+i*.009,p=58)
            s.hit('tap',b,4,.21+i*.008,p=60)
    ramp = 'Fm7 Bb9 Db/Eb Eb7'
    s.weave(45,ramp,(.417,.452,.497,.505),('012323','012434','012345','012345'),part='cs',leg=.58)
    s.weave(45,ramp,(.313,.325,.369,.407),('-34-45','-34-45','3-4545','3454de'),part='vs',leg=.58)
    s.weave(45,ramp,(.284,.305,.341,.388),('12345d','12345d','12345d','2345de'),leg=2.2)
    s.line('bn.',45,'F3 - C4 F3 - C4 | Bb2 - D3 F3 - Ab3 | Eb3 Bb3 Db4 Eb3 Ab3 Db4 | Eb3 G3 Bb3 Db4 C4 Bb3',
           (.412,.46,.44,.43),slur=False,gate=.558)
    s.line('cl',45,'Ab4/2 G4 F4/2 Eb4 | D4 Bb4/2 Ab4 G4 F4 | Db5/3 C5/2 Ab4 | G4 Bb4 Db5 Eb5 F5 G5',
           (.54,.59,.6,.607),color=.62)
    s.line('hn.',45,'F3/2 - C4 -/2 | Bb2/2 - D3 -/2 | Eb3 -/2 Ab3 -/2 | Eb3 - G3 Bb3 - Db4',
           .494,gate=.75,slur=False)
    s.strings(45,ramp,(.318,.351,.395,.423),'under',shape=SWELL)
    s.hit('roll',48,0,.365,1.41,p=60,shape=BUILD)
    s.hit('rumble',47,2,.357,2.24,p=39,shape=BUILD)
    s.hit('wave',49,0,.443,p=59)
    s.hit('stars',49,0,.358,p=59)


def parade(s):
    # A canon for the mouths of the organ. The first stop is a solo, the rest open in pairs.
    chords = 'Ab9 Db+ Fm7 Eb7 Cm7 Db+ Eb7 Ab6'
    s.line('pipe',49,'Eb3 C4/3! Bb3/2 | Ab3/2 - C4 Db4 Eb4 | F4/3 Eb4 C4 Ab3 | Bb3/4 - Eb3',
           (.703,.56,.597,.56),slur=False,gate=.863,tag='stops',pan=-.15)
    s.line('hn',49,THEME,(.617,.558,.631,.601,.651,.589,.686,.628),up=-7,pan=-.22)
    s.line('cl',49,THEME,(.517,.502,.514,.525,.578,.565,.612,.512),up=5,delay=.018)
    s.line('vn',49,THEME,(.488,.449,.483,.453,.557,.491,.535,.49),up=5,delay=-.012)
    s.line('pipe',53,'Eb4/2! D4 C4/2 G3 | Ab3/2 F3 Db3/2 F3 | G3 Eb4/2! Db4 C4 Bb3 | Ab3/4 -/2',
           (.603,.57,.635,.585),slur=False,gate=.829,tag='stops',pan=.18)
    s.line('tp',53,'Eb5/2 D5 C5/2 G4 | Ab4/2 F4 Db4/2 F4 | G4 Eb5/2! Db5 C5 Bb4 | Ab4/4 -/2',
           (.411,.402,.451,.423),color=.32)
    s.strings(49,chords,(.423,.409,.449,.441,.471,.473,.505,.475),'under',shape=LONG)
    s.weave(49,chords,(.436,.428,.445,.418,.442,.456,.451,.415),
            ('1-31-3','1-31-3','1-321-','1-3-24'),part='cs',leg=.67)
    s.weave(49,chords,.381,('-34-35','-34-34','-45-43','-35-4-'),part='vs',leg=.62)
    s.weave(49,chords,.346,('12354d','12345d','12345d','12453-'),leg=2.25)
    s.weave(49,chords,.358,('0--1--','0--0--'),part='tu.',leg=.89)
    s.line('fl.',50,'- Ab5 Eb5 F5 Ab5 C6 | Ab5 -/2 G5 -/2 | - Bb5 G5 Eb5 -/2',.415,
           slur=False,gate=.67,pan=.33)
    s.line('child',54,'-/3 Ab5/2 F5 | Eb5/3 -/3 | - C6/2 Bb5 Ab5 F5',(.413,.367,.46),
           gate=.774,pan=.31,tag='ride',params={'reach':.62})
    for i,name in enumerate(chords.split()):
        b=49+i
        a=chord(name)
        if i%2==0:
            s.hit('kettle',b,0,.474,p=a[0]+(12 if a[0]<36 else 0))
            s.hit('jingle',b,0,.314,p=59+i%3)
            s.put('gl',b,1,a[4]+24,2.8,.262,pan=-.38)
        s.hit('skin',b,0,.382,p=58+i%2)
        s.hit('skin',b,3,.333,p=62+i%2)
        s.hit('march',b,3,.27,p=60+i%2)
        s.hit('tap',b,5,.249,p=58)
        s.hit('sand',b,2,.217,p=61)
        s.hit('shaker',b,4,.245,p=61)
        if i in (2,5,7):
            s.hit('tap',b,5.5,.201,p=62)
    s.hit('thum',49,0,.531)
    s.hit('crash',49,0,.344,p=62)
    s.hit('spray',53,.1,.286,p=65)
    s.hit('wave',57,0,.331,p=64)


def rooftops(s):
    chords = 'Fm9 Db+ Ab/C Eb7 Fm G/B Cm9 G7s'
    s.strings(57,chords,(.45,.431,.465,.484,.503,.553,.595,.528),'under',shape=LONG)
    s.line('vn',57,'C5 F5/2! Eb5 C5 Ab4 | F4 Ab4/2 C5 Db5 Eb5 | F5/3 Eb5/2 C5 | Bb4/2 G4 Bb4/2 C5 | '
           'Ab5/2! G5 F5 Eb5 C5 | D5/2 B4 G4 B4 D5 | G5/2! Eb5 D5 C5 G4 | C5/4.75 -/1.25',
           (.659,.58,.683,.611,.753,.69,.797,.677),color=.89)
    s.line('fl',57,'C5 F5/2! Eb5 C5 Ab4 | F4 Ab4/2 C5 Db5 Eb5 | F5/3 Eb5/2 C5 | Bb4/2 G4 Bb4/2 C5 | '
           'Ab5/2! G5 F5 Eb5 C5 | D5/2 B4 G4 B4 D5 | G5/2! Eb5 D5 C5 G4 | C5/4.75 -/1.25',
           (.557,.458,.574,.508,.623,.558,.674,.567),delay=.012)
    s.line('hn',57,'C4 F4/2 Eb4 C4 Ab3 | F3 Ab3/2 C4 Db4 Eb4 | F4/3 Eb4/2 C4 | Bb3/2 G3 Bb3/2 C4 | '
           'Ab4/2 G4 F4 Eb4 C4 | D4/2 B3 G3 B3 D4 | G4/2! Eb4 D4 C4 G3 | C4/5 -',
           (.55,.468,.585,.519,.647,.581,.713,.677))
    s.line('tb',57,'F3/3 - Ab3 G3 | F3/3 -/3 | C3/3 - Eb3 F3 | G3/3 -/3 | F3/3 Ab3/3 | G3/2 F3 D3/2 B2 | C3/3 Eb3/3 | D3/5 -',
           (.432,.457,.479,.44,.532,.499,.556,.565))
    s.line('tp',61,'C5/3! Ab4/2 F4 | G4/3 -/2 D4 | Eb4 G4/2 C5/2 Eb5 | D5/3 C5/2 -',(.483,.463,.538,.451),color=.43)
    s.weave(57,chords,.389,('123454','123434','123543','123-45'),part='as',leg=.667)
    s.weave(57,chords,.395,('3-4534','3-5434','3-4534','3-4-5-'),part='vs',leg=.663)
    s.weave(57,chords,.351,('12345d54d543','12345defed54','1345d543d545','1234d54de543'),leg=2.88)
    s.weave(57,chords,.426,('01-1--','01-1-1'),part='bs',leg=.59)
    s.line('pipe',61,'C4 Ab4/3! G4/2 | D4 B4/3! G4/2 | G3 Eb4/3! D4/2 | C4/5 -',
           (.55,.575,.684,.615),gate=.954,slur=False,tag='beacon')
    for i,k in enumerate(chords.split()):
        b=57+i
        s.hit('skin',b,0,.401,p=57+i%2)
        if i<7:
            s.hit('skin',b,3,.341,p=60+i%2)
            s.hit('jangle',b,3,.251,p=61+i%2)
            s.hit('tap',b,1,.246,p=61)
            s.hit('march',b,3,.29,p=58)
            s.hit('tap',b,5,.27,p=60)
        if i%2==0:
            s.hit('kettle',b,0,.497,p=chord(k)[0]+(12 if chord(k)[0]<36 else 0))
            s.hit('thum',b,0,.438,p=58)
    s.hit('foam',57,0,.427,p=62)
    s.hit('spray',59,0,.306,p=61)
    s.hit('tide',63,0,.46,p=58)
    s.hit('roll',62,0,.461,1.52,p=59,shape=BUILD)
    s.hit('rumble',61,.2,.452,2.6,p=43,shape=BUILD)
    s.hit('crash',63,0,.43,p=57)
    s.hit('boom',63,0,.606,p=57)
    s.hit('fall',64,0,.4,p=54)
    s.put('bell',64,0,'C4',7.5,.37,shape=DECAY)


def shelter(s):
    # Hold the breath for a complete bar. Everything below can be played by four hands.
    s.put('pf',66,.3,'G3',5,.361)
    s.put('pf',66,1.41,'Eb4',5.64,.335)
    s.put('pf',66,4.1,'D4',6.22,.292)
    s.put('pf',67,0,'Ab2',7.6,.357)
    s.put('pf',67,.2,'C4',7.6,.311)
    s.put('va',67,1,'Eb4',8.2,.225,shape=SWELL)
    s.put('vc',67,3,'C3',7.91,.287,shape=SWELL)
    s.put('pf',68,.05,'F2',6.05,.365)
    s.put('pf',68,.27,'Ab3',5.84,.315)
    s.put('pf',68,.4,'C4',5.5,.261)
    s.put('child',68,2.14,'G4',1.03,.34,pan=.154,tag='sigh',
          bend=((0,-.8),(.12,.013),(.35,-.7),(.64,-2.3)))
    s.put('hp',68,4.15,'C4',4.,.225)
    s.put('hp',68,5.14,'Eb4',3.7,.238)
    s.put('pf',69,0,('Bb2','Eb3','G3'),7.83,.318)
    s.line('cl',69,'-/1.5 Bb3/.91 G4/2.43 F4/1.16 | Eb4/3.8 -/2.2',(.395,.341),
           color=0.,shape=LONG,pan=-.13,tag='whisper')
    s.put('pf',69,2.48,'G4',4.85,.235)
    s.put('pf',69,5.05,'F4',4.4,.227)
    s.put('pf',70,0,('Ab2','Eb3','C4','Eb4'),8.5,.284)
    s.put('vc',69,0.,'G3',5.87,.263,shape=LONG)
    s.put('vc',70,0,'Ab3',6.15,.248,shape=DECAY,legato=True)
    s.put('vn',69,1.,'Bb4',6.65,.175,shape=SWELL)
    s.put('gl',70,1.18,'Eb6',5.8,.205,pan=.03,tag='touch')
    s.put('glass',70,.92,'Eb5',8.52,.209,shape=SWELL)
    s.put('pf',71,0.,('Bb2','F3'),8.1,.263)
    s.put('child',71,.56,'Bb4',.89,.408,pan=.14,params={'reach':.62},tag='listen')
    s.put('child',71,1.65,'G5',2.49,.476,pan=.14,params={'reach':.51},tag='listen')
    s.put('child',71,4.63,'F5',1.97,.373,pan=.14,params={'reach':.62},tag='listen')
    s.put('ch',71,4.8,'F5',6.46,.176,pan=.02)
    s.put('db',72,3.36,'Bb1',2.62,.264,shape=BUILD)
    s.put('ct',72,3.94,'Bb2',2.06,.233,shape=BUILD)


def write(s):
    looking(s)
    crank(s)
    parade(s)
    rooftops(s)
    shelter(s)
