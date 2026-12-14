"""Listening tests for the answer intervals and the contour of the migration theme."""
from orchestra import *

READINGS=(('cl',.296,0),('hn',.26,0),('oc',.275,12))
PICKUP=.35

QUESTIONS = [
    ('Bb3 1 G4 3 F4 2', 'Eb4 3 C4 2 Bb3 1', 'G3 1 Eb4 2 D4 1 C4 2','Bb3 3 A3 1 Bb3 1 C4 1',
     'D4 1 Bb4 3 A4 2','G4 2 Eb4 1 C4 2 Eb4 1','F4 2 G4 1 Eb4 2 D4 1','Eb4 4 r 2'),
    ('Bb3 1 G4 3 F4 2','Eb4 2 r 1 G4 1 Ab4 1 Bb4 1','C5 3 Bb4 1 G4 1 Eb4 1','F4 4 r 1 Bb3 1',
     'Bb4 2 A4 1 G4 2 D4 1','Eb4 2 C4 1 Ab3 2 C4 1','D4 1 Bb4 2 Ab4 1 G4 1 F4 1','Eb4 4 r 2'),
    ('G4 2 F4 1 Bb4 3','G4 1 F4 1 Eb4 1 C4 2 Bb3 1','Eb4 2 G4 1 C5 2 Bb4 1','F4 4 D4 1 Eb4 1',
     'F4 2 D4 1 Bb4 3','G4 1 Eb4 1 F4 1 C4 2 D4 1','Eb4 1 F4 1 G4 1 Ab4 2 D4 1','Eb4 4 r 2')
]
VOICING = ['Eb2 Bb2 G3 Bb3 Eb4 G4','Ab2 Eb3 G3 C4 Eb4 Ab4','C2 G2 Eb3 Bb3 D4 G4','Bb1 F2 D3 Ab3 C4 F4',
           'G2 D3 F3 Bb3 D4 A4','Ab2 Eb3 C4 Eb4 G4 C5','Bb1 F2 C3 Bb3 D4 F4','Eb2 Bb2 G3 C4 F4 G4']


def phrase(ix,part,tempo,transpose=0):
    score = Ensemble()
    for bar,s in enumerate(QUESTIONS[ix]):
        start = PICKUP+bar*6*tempo
        t = 0
        raw = s.split()
        for pitch,d in zip(raw[::2],raw[1::2]):
            if pitch!='r':
                score.play(part,start+t*tempo,float(d)*tempo*.99,note(pitch)+transpose,.705 if t<2 else .62,legato=t>1)
            t += float(d)
        harmony = VOICING[bar].split()
        score.play('cp',start,.56,harmony[0],.49)
        for i,j in enumerate([1,2,4,3,5,4]):
            score.play('hp',start+i*tempo,.88,harmony[j],.38-(i%3)*.052)
        if bar>3:
            score.play('va',start,5.7*tempo,harmony[3],.32)
            score.play('vc',start,5.7*tempo,harmony[1],.33)
            score.play('vn',start,5.76*tempo,harmony[4],.27)
    audition(score,bar*6*tempo+6*tempo+1.65,ROOT/f'work/readings/motif{ix}.wav')


if __name__=='__main__':
    (ROOT/'work/readings').mkdir(parents=True,exist_ok=True)
    for i,cast in enumerate(READINGS):
        phrase(i,*cast)
