"""Special Delivery. The watch tune becomes a tiny postal rondo.
It begins on two bells on a tram. In the middle, the quavers become wingbeats.
"""
from dataclasses import asdict
import csv
from math import pi
from book import *
from record import write_master,AUDIO
from delivery import clock,DURATION,ORIGIN

STUDIO=AUDIO/'Special Delivery'
FILE=STUDIO/'Special Delivery - score.wav'


def carriage(s):
    # Let the two pitched gongs on stage introduce the interval.
    s.put('bp',1,.45,'Eb2',2.,.411)
    s.put('hp',1,.54,'Eb3',3.,.38)
    s.put('bn.',1,3.,'Bb2',1.06,.473)
    s.line('cl.',1,'- - - - F5 Eb5 | D5? Bb4 F4! - G4 Bb4',.526,gate=.673,slur=False)
    s.line('mr',1,'- - - - F5 Eb5 | D5? Bb4 F4! - G4 Bb4',.371,gate=1.28)
    s.line('cl',3,'C5/1.5! Bb4/.5 Ab4 - - - | Bb4 F5/2! Eb5 D5? F4 | G4/2! - - - -',
           [.52,.549,.49],gate=.915,pan=-.106)
    s.line('fl.',2,'- - - F5 D5 Bb4 | - - - Ab5 G5 F5? | - - - - - F5',
           .449,gate=.713,slur=False,pan=.222)
    s.line('mr',3,'- - - Ab5 G5 F5? | Bb4 - D5! Eb5 D5 C5 | Bb4 - - - - -',.428)
    s.line('bn.',2,'Bb2 - - F3 - - | Ab2 Eb3 - Ab3 Eb3 - | Bb2 - - - F3 D3 | Eb3 - - - - -',
           .464,gate=.881,slur=False)
    s.pizz(2,'Bb Ab Bb7 Eb',(.487,.492,.496,.451),triple=True)
    s.weave(2,'Bb Ab Bb7 Eb',.36,pattern=('1-3524','21354-','153524','13----'),leg=2.17)
    for b in (2,3,4):
        for q,part,v in ((0,'tick',.264),(2.5,'click',.21),(3.,'tick',.201),(4.5,'click',.19)):
            s.hit(part,b,q,v,p=57 if part=='tick' else 62)
    # All stop. A little question from the window.
    s.put('vp',5,4.23,'Eb5',.98,.324)
    s.put('pf',5,5.,'G4',1.272,.363)


def at_the_hatch(s):
    # The mouse reads, looks up, checks, then singles out the listener.
    s.line('bn.',6,'Ab3? Bb3 C4 - Eb4 - | D4 - - - - - | - - - - - Bb3',
           [.417,.393,.394],gate=.633,slur=False)
    s.line('ob.',6,'- - - - - - | - G4 - - - Eb5 | D5 - - - - -',.446,gate=.692,pan=.121)
    s.line('hp',6,'Ab2 - - C4 - - | G2 - - Bb3 - - | Bb2 - - F3 Bb3 D4',.384,gate=2.637)
    s.put('cp',6,0,'Ab2',1.12,.451)
    s.put('ap',6,3,'C4',1.,.314)
    s.put('ap',6,4,'Eb4',1.,.376)
    s.put('cp',7,0,'G2',1.,.398)
    s.put('vp',7,1,'G4',.921,.417)
    s.put('vp',7,5,'Eb5',1.08,.348)
    s.put('gl',7,4.93,'Eb6',2.9,.334)
    s.put('cl',7,3.15,'Bb4',1.16,.338,pan=-.166)
    s.put('cl',7,4.65,'G5',1.46,.447,pan=-.166)
    s.put('oc',8,.89,'F5',2.11,.414,pan=.126)
    s.put('pf',8,1.73,['F4','Bb4'],1.21,.431)
    s.put('pf',8,3.02,['D4','F4'],1.39,.416)
    s.put('gl',8,3.14,'D6',2.91,.279)
    s.put('cp',8,4.,'F3',1.63,.378)
    s.put('ap',8,4.81,'Ab3',1.13,.37)
    s.put('vp',8,5.47,'D4',.83,.39)


def the_dispatch(s):
    s.strings(9,'Cm7 Ab+ Bbs',[.292,.367,.438],desk='trem')
    s.weave(9,'Cm7 Ab+ Bbs',.418,pattern=('1234-f','23453e','1324353e5e5f'),leg=2.672)
    s.line('cl',9,'Eb5/2 D5 C5/2 Bb4 | Ab4/2 C5 Eb5/2! G5 | F5/3 D5/2 Bb4',
           [.416,.507,.563],gate=.965)
    s.line('fl',10,'- - - Eb5/2 G5 | F5/3 D5/2 Bb4',.398,pan=.31)
    s.put('ch',9,.04,'Eb5',4.,.321)
    s.put('gl',10,3.,'Eb6',3.39,.359)
    s.hit('spray',10,3.,.261)
    s.hit('wave',11,5.912,.348)
    for b in range(9,12):
        s.put('bp',b,0,['C2','Ab2','Bb2'][b-9],2.127,.426)
        s.put('cp',b,3,['G3','Eb3','F3'][b-9],1.871,.436)


def into_the_sun(s):
    run='Eb9 Ab/C Fm9 Bb7 Bbs'
    s.weave(12,run,.437,pattern=('12354e','12354e','1324354e5e4d','124354','2334e5'),leg=2.317)
    s.strings(12,run,[.406,.434,.41,.399,.32],desk='under')
    # A long bow above five quick bars of dancing. The postal tune turns inside out.
    tune='Bb4 G5/2! F5/2 Eb5 | C5 Eb5 Ab5/3! G5 | F5/2 Eb5 C5 Ab4 C5 | D5/2 F5 Bb5/2! Ab5 | G5/2 F5 Eb5/2 D5'
    s.line('vn',12,tune,[.622,.648,.612,.676,.598])
    s.line('fl',12,tune,[.519,.56,.468,.539,.491],pan=.273)
    s.line('hn',12,tune,[.497,.57,.482,.577,.514],up=-12,pan=-.122)
    s.line('gl',12,'- G6/2 F6/2 - | - - Ab6/2 - - | -/6 | - - - Bb6/2 - | G6/2 - Eb6/2 -',.307)
    s.line('mr',12,'Eb4 G4 Bb4 - F4 G4 | Ab4 - - C5 Ab4 - | F4 C5 Eb5 F5 - C5 | Bb4 D5 F5 - Ab5 - | G5 - F5 Eb5 D5 -',.404)
    for j,k in enumerate(run.split()):
        key=chord(k)
        b=12+j
        s.put('bs',b,0,key[0],1.82,.386)
        s.put('cs',b,0,key[1],1.13,.429)
        s.put('cs',b,3,key[1],1.179,.377)
        for i in (1,2,4,5):
            s.put('as',b,i,key[(i%3)+1],.877,.387 if i%2==0 else .284)
        s.hit('thum',b,0,.313)
        s.hit('sand',b,2,.228)
        s.hit('tap',b,3,.264)
        s.hit('shaker',b,5,.231)
    s.hit('triangle',12,1,.346)
    s.hit('stars',15,3,.269)
    s.hit('jangle',15,3,.263)


def admit_one(s):
    s.strings(17,'Eb/G Ab6 Bb7 Eb6',(.329,.322,.363,.297),desk='open')
    s.weave(17,'Eb/G Ab6 Bb7 Eb6',.369,pattern=('1--35-','2-3-5-','1234-3','135---'),leg=2.456)
    s.line('pf',17,'Eb5/2.25! Bb4/.75 G4/2 - | C5/2 Ab4 Eb5/3 | D5/2 F5 Bb4/2 D5 | Eb5/4 -/2',
           (.466,.484,.437,.509),gate=1.113)
    s.line('oc',17,'Eb5/3! -/3 | -/3 Eb5/2 C5 | Bb4 G5/3 F5/2 | Eb5/3 -/3',
           (.362,.363,.456,.422),gate=.896)
    s.put('ch',17,.04,'Eb6',4.98,.392)
    s.put('glass',17,1.16,'Bb5',7.96,.213)
    s.put('gl',18,3.092,'Eb6',4.2,.361)
    for i,p in enumerate(('Bb5','G6','F6','Eb6')):
        s.put('gl',19,(.02,1.04,4.02,6.)[i],p,3.496,.302 if i<3 else .387)
    for i,p in enumerate(('Eb2','Bb2','G3','Bb3','Eb4','G4')):
        s.put('hp',20,i*.187,p,4.,.431-.011*i,pan=-.273+i*.113)
    s.put('pf',20,0.,['Eb2','Bb2'],4.,.354)
    s.put('ch',20,1.02,'G5',4.,.329)
    s.put('gl',20,1.926,'Eb7',3.824,.252,pan=.259)


def score():
    s=Book(clock)
    carriage(s)
    at_the_hatch(s)
    the_dispatch(s)
    into_the_sun(s)
    admit_one(s)
    return s


def record(target=STUDIO):
    s=score()
    target.mkdir(exist_ok=True,parents=True)
    out=target/'Performance.csv'
    with out.open('w',encoding='utf8',newline='') as fp:
        table=csv.writer(fp)
        table.writerow(['frame',*asdict(s.events[0]).keys()])
        for e in sorted(s.events,key=lambda x:x.start):
            table.writerow([round(ORIGIN+e.start*FPS,5),*asdict(e).values()])
    dry,room=s.render(DURATION,synth=play_effect)
    wet=reverberate(room,chamber(1.817))
    print(len(s.events),'events in',DURATION,'seconds')
    for name,x in [('Instruments',dry),('Room',wet)]:
        sf.write(target/(name+'.wav'),x,SR,subtype='FLOAT')
    mix=band(dry+wet,26.,order=2)
    mix*=np.interp(np.arange(len(mix)),[frames(clock(i)) for i in (1,5,6,7,9,12,16,18,20)],
                   [1.,1.03,1.19,1.23,1.06,.885,.917,1.07,1.14]).astype('float32')[:,None]
    n=frames(.735)
    mix[-n:]*=np.cos(np.linspace(0,pi*.5,n))[:,None]**2
    write_master(mix,target/FILE.name,target=-17.4)


if __name__=='__main__':
    record()
