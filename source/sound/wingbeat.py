"""A six-second music-box variation for the articulation study.
The tail's angular rate on stage fixes the tempo. Its second harmonic plays the quavers.
"""
from room import *
from orchestra import Ensemble
from record import write_master


def four_bars():
    # A little figure in E flat. The watch interval passes between the two flutes.
    band=Ensemble()
    q=pi/(2*.314)/FPS
    start=((pi*.5+2.256)/.314)/FPS
    def put(voice,i,pitch,length,vel,**kwargs):
        band.play(voice,start+q*i,q*length,pitch,vel,**kwargs)
    tune=[(0,'Bb4',.78),(1,'G5',2.37),(4,'F5',1.13),
          (6,'Eb5',.84),(7,'D5',.81),(8,'Eb5',.78),(9,'C5',1.68),
          (11,'Bb4',.71),(12,'G4',.87),(13,'Eb5',1.61),(15,'D5',.84),
          (16,'Bb4',.77),(17,'C5',.76),(18,'Eb5',3.67)]
    for i,p,d in tune:
        vel=.492 if i%3==0 or d>1. else .428
        put('oc' if d>1. else 'fl.',i,p,d,vel,pan=.03 if i<6 else -.13)
        put('mr',i,p,d+.216,.49 if i==1 else .347,pan=.183)
        if i in (1,4,6,9,13,18):
            put('gl',i,note(p)+12,3.3,.374 if i!=18 else .493,pan=-.37)
    for b,chord in enumerate((['Eb2','Bb2','G3','Bb3','Eb4','G4'],
                              ['Ab2','Eb3','C4','Eb4','Ab4','G4'],
                              ['Bb2','D3','F3','Ab3','Bb3','F4'],
                              ['Eb2','Bb2','G3','Bb3','Eb4','G4'])):
        at=b*6
        put('bp',at,chord[0],2.686,.484)
        put('cp',at,chord[2],1.81,.421)
        for j,index in enumerate((1,2,3,5,4,3) if b<3 else (1,2,3,4,5)):
            put('hp',at+j*(.426 if b==3 else 1.),chord[index],4.,.383,pan=-.213+.083*j)
        if b<3:
            put('bn.',at+3,chord[1],1.22,.384,pan=.271)
            put('ap',at+2,chord[3],1.29,.413)
            put('vp',at+4,chord[5],1.56,.429)
        else:
            put('ch',at+2.126,'Bb5',4.,.307)
            put('hp',at+3.26,'Bb4',4.,.329)
            put('gl',at+4.117,'Eb7',3.2,.318,pan=.33)
            put('hp',at+4.107,'Eb5',3.2,.407)
    dry,sends=band.render(6.)
    return dry+reverberate(sends,chamber(1.51))


def flight():
    r=Room(end=144)
    for j in range(-1,14):
        f=(pi*.5+j*pi+2.256)/.314
        flyer(r,f,.136*sin(.039*f),-43.631+2.4*cos(.137*f),1.,[1.,.752,1.013,.802][j%4])
    # The school behind. The little mechanisms fall gradually out of step.
    for i in range(8):
        phase=r.rng.uniform(0.,6.28)
        pan=r.rng.uniform(-.86,.86)
        for j in range(14):
            f=(pi*.5+j*pi+2.256-phase)/.297
            flyer(r,f,pan,-58.+r.rng.uniform(-4.13,3.18),.93,1.+i*.068)
    for s in (-1,1):
        n=rustle(timebase(6.),r.rng,159,627,4.)
        r.put(0,n,-47.1,.811*s,0.)
    return r.render(1.38)


if __name__=='__main__':
    here=ROOT/'audio/Studies'
    here.mkdir(parents=True,exist_ok=True)
    stage=four_bars()
    fx=flight()
    print('Score',level(stage),'Flight',level(fx))
    write_master(edge(stage,.099,.574),here/'Wingbeat - score.wav',target=-17.3)
    write_master(edge(fx,.126,.556),here/'Wingbeat - mechanics.wav',target=-23.)
    write_master(edge(stage+fx,.099,.574),here/'Wingbeat - soundtrack.wav',target=-17.3)
