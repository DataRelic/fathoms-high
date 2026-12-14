"""First duet. A calibration take for the octave, register, and motif."""
from calls import *
from sketches import QUESTIONS


PACE=.278
LEAD=.5
ENTRY=18
VOICES=['cl','cl','child','child','hn','oc','hn','mother']


def duet():
    s = Ensemble()
    pace = PACE
    def play(voice, b, p, d, vol, pan=0.):
        s.play(voice,LEAD+b*pace,d*pace,p,vol,pan=pan)
    for i,(pitch,d) in enumerate([('Bb3',.87),('G4',2.7),('F4',1.74)]):
        b = [0,1,4][i]
        play('pipe',b,pitch,d,[.62,.78,.61][i],-.22)
    for j,p in enumerate(['Bb4','G5','F5']):
        play('child',[9,10,12.62][j],p,[.81,2.27,1.52][j],[.53,.67,.61][j],.29)
    play('bn.',16.05,'Eb3',.34,.59,-.2)
    play('bn.',16.77,'Bb2',1.26,.52,-.2)
    for j in range(8):
        start = ENTRY+j*6
        a = QUESTIONS[1][j].split()
        offset = 0
        for p,length in zip(a[::2],a[1::2]):
            ln = float(length)
            if p!='r':
                who = VOICES[j]
                n = note(p)+[0,0,12,12,0,12,0,-12][j]
                s.play(who,LEAD+(start+offset)*pace,pace*ln*(.94 if who!='child' else .75),n,
                       .73 if offset<=1 else .64,legato=offset>1 and ln<3)
            offset += ln
        for i,p in enumerate([
            ['Eb2','Bb2','G3','F4'],['Ab2','Eb3','C4','G4'],['C3','G3','Eb4','Bb4'],
            ['Bb2','D3','F3','D4'],['G2','D3','F3','Bb3'],['Ab2','Eb3','G3','C4'],
            ['Bb2','F3','C4','D4'],['Eb2','Bb2','G3','F4']][j]):
            play(['bp','vc','va','vn'][i],start,p,5.93,[.38,.36,.315,.32][i])
            play('hp',start+[0,1,3,4][i],p,4,.28)
    audition(s,22.,ROOT/'work/readings/call.wav',synth=sound)


if __name__=='__main__':
    (ROOT/'work/readings').mkdir(parents=True,exist_ok=True)
    duet()
