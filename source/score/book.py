"""The short score. Bar numbers are shared with the camera and mechanical choreography."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

from tide import FPS, LENGTHS, FRAMES, SECONDS, frame, tick, position, MOVEMENTS
from orchestra import *
import calls
import percussion

# From double bass to high violin. Chords have explicit inversions and open strings.
CHORDS = {
    'Eb': 'Eb2 Bb2 G3 Bb3 Eb4 G4',
    'Eb9': 'Eb2 Bb2 G3 Bb3 F4 G4',
    'Eb6': 'Eb2 Bb2 G3 C4 F4 G4',
    'Eb/G': 'G2 Bb2 Eb3 Bb3 Eb4 G4',
    'Eb/Bb': 'Bb1 Bb2 Eb3 G3 Eb4 F4',
    'Eb/D': 'D2 Bb2 F3 G3 D4 Eb4',
    'Eb7': 'Eb2 Bb2 G3 Db4 Eb4 G4',
    'Eb+': 'Eb2 Bb2 G3 Bb3 D4 G4',
    'Ab': 'Ab1 Eb3 Ab3 C4 Eb4 Ab4',
    'Ab+': 'Ab1 Eb3 G3 C4 Eb4 Ab4',
    'Ab6': 'Ab1 Eb3 F3 C4 Eb4 Ab4',
    'Ab9': 'Ab1 Eb3 G3 C4 Eb4 Bb4',
    'Ab/C': 'C2 Eb3 Ab3 C4 Eb4 Ab4',
    'Ab/Eb': 'Eb2 Ab2 C3 Ab3 Eb4 G4',
    'Ab/Bb': 'Bb1 F2 Ab3 C4 Eb4 Ab4',
    'Abm': 'Ab1 Eb3 B3 Eb4 Gb4 Ab4',
    'Abm6': 'Ab1 Eb3 F3 B3 Eb4 Ab4',
    'Bb': 'Bb1 F2 D3 Bb3 D4 F4',
    'Bb9': 'Bb1 F2 D3 Ab3 C4 F4',
    'Bb7': 'Bb1 F2 D3 Ab3 D4 F4',
    'Bb/D': 'D2 Bb2 F3 Bb3 D4 F4',
    'Bbs': 'Bb1 F2 Eb3 Bb3 C4 F4',
    'Bm7b5': 'B1 F2 D3 A3 D4 F4',
    'Cm': 'C2 G2 Eb3 G3 C4 Eb4',
    'Cm7': 'C2 G2 Eb3 Bb3 Eb4 G4',
    'Cm9': 'C2 G2 Eb3 Bb3 D4 G4',
    'Cm/Bb': 'Bb1 G2 Eb3 Bb3 C4 G4',
    'Cm/G': 'G1 G2 Eb3 C4 Eb4 G4',
    'C7': 'C2 G2 E3 Bb3 C4 G4',
    'C/E': 'E2 G2 E3 Bb3 C4 G4',
    'Fm': 'F2 C3 F3 Ab3 C4 F4',
    'Fm6': 'F2 C3 D3 Ab3 C4 F4',
    'Fm9': 'F2 C3 Eb3 Ab3 C4 G4',
    'Fm7': 'F2 C3 Eb3 Ab3 C4 F4',
    'Fm/Ab': 'Ab1 C3 F3 Ab3 C4 F4',
    'Fm/C': 'C2 C3 F3 Ab3 C4 F4',
    'F7': 'F2 C3 F3 A3 Eb4 F4',
    'F/A': 'A1 F2 C3 A3 Eb4 F4',
    'Gm': 'G1 D3 G3 Bb3 D4 G4',
    'Gm7': 'G1 D3 F3 Bb3 D4 G4',
    'Gm9': 'G1 D3 F3 Bb3 D4 A4',
    'G7': 'G1 D3 F3 B3 D4 G4',
    'G/B': 'B1 G2 F3 B3 D4 G4',
    'G7s': 'G1 D3 F3 C4 D4 G4',
    'Db': 'Db2 Ab2 F3 Ab3 Db4 F4',
    'Db+': 'Db2 Ab2 F3 C4 Db4 Ab4',
    'Db/F': 'F2 Ab2 Db3 Ab3 Db4 F4',
    'Db/Eb': 'Eb2 Ab2 F3 Ab3 Db4 F4',
    'Ddim': 'D2 Ab2 F3 B3 D4 F4',
    'Ebdim': 'Eb2 A2 Gb3 C4 Eb4 Gb4',
    'Gb': 'Gb1 Db3 Gb3 Bb3 Db4 Gb4',
    'B+': 'B1 Gb2 Eb3 Bb3 Eb4 Gb4',
    'F': 'F2 C3 F3 A3 C4 F4',
    'F9': 'F2 C3 A3 C4 F4 G4',
    'F6': 'F2 C3 A3 D4 G4 A4',
    'Fdom': 'F2 C3 A3 Eb4 F4 C5',
    'Bb+': 'Bb1 F3 A3 D4 F4 Bb4',
    'Bb6': 'Bb1 F3 G3 D4 F4 Bb4',
    'Bbm6': 'Bb1 F3 G3 Db4 F4 Bb4',
    'Bb/F': 'F2 Bb2 D3 Bb3 F4 G4',
    'Dm': 'D2 A2 F3 C4 F4 A4',
    'Dm7': 'D2 A2 F3 A3 C4 F4',
    'Am7': 'A1 E3 G3 C4 E4 A4',
    'Am9': 'A1 E3 G3 C4 E4 B4',
    'C': 'C2 G2 E3 G3 E4 G4',
    'Cs': 'C2 G2 F3 Bb3 D4 G4',
    'C9': 'C2 G2 E3 Bb3 D4 G4',
    'D7': 'D2 A2 F#3 C4 D4 A4',
    'Dm/A': 'A1 D3 F3 A3 D4 F4',
}

THEME = (
    'Bb3 G4/3! F4/2 | Eb4/2.5 -/.5 G4 Ab4 Bb4 | C5/3! Bb4 G4 Eb4 | F4/4 - Bb3 | '
    'Bb4/2! A4 G4/2 D4 | Eb4/2 C4 Ab3/2 C4 | D4 Bb4/2! Ab4 G4 F4 | Eb4/5 -'
)
THEME_HARMONY = 'Eb9 Ab+ Cm7 Bb Gm9 Ab+ Bb7 Eb6'
ANSWER = (
    'Bb4/2.5 Ab4/.5 G4/2! F4 | Eb4/2 D4 C4/2 - | Ab4/2 G4 F4/2 Eb4 | D4/4 - Bb3 | '
    'C4 G4/2 F4 Eb4 D4 | Eb4/2 F4 G4/2 C5 | Bb4/2 Ab4 G4 F4 D4 | Eb4/5 -'
)
SWELL = ((0.,.28),(.38,.68),(.72,1.07),(1.,.84))
LONG = ((0.,.68),(.28,.98),(.48,.89),(.79,1.06),(1.,.55))
DECAY = ((0.,1.),(.28,.79),(.63,.57),(1.,.14))
BUILD = ((0.,.07),(.42,.24),(.76,.58),(.94,.9),(1.,1.))


def chord(key,up=0):
    return tuple(note(p)+up for p in CHORDS[key].split())


def play_effect(e):
    if e.part in percussion.SOUNDS:
        return percussion.play(e)
    return calls.sound(e)


def notes(line):
    for j,bar in enumerate(line.split('|')):
        offset = 0.
        for token in bar.split():
            accent = 1.13 if '!' in token else .79 if '?' in token else 1.
            name,_,amt = token.rstrip('!?').partition('/')
            d = float(amt or 1.)
            if name!='-':
                yield j,offset,name,d,accent
            offset+=d
        if abs(offset-6)>.0001:
            raise ValueError(f'{bar} has {offset} quavers')


class Book(Ensemble):
    def __init__(self,clock=tick):
        super().__init__()
        self.clock=clock

    def put(self,part,b,u,p,d,v,**kw):
        self.play(part,self.clock(b,u),self.clock(b,u+d)-self.clock(b,u),p,v,**kw)

    def line(self,part,first,music,vol,up=0,gate=.96,slur=True,**kw):
        last = -50.
        for j,u,p,d,accent in notes(music):
            b = first+j
            linked = abs(last-(b*6+u))<.01 and slur
            v = vol[j] if isinstance(vol,(list,tuple)) else vol
            v *= accent*(1.028 if u==0. else .969 if u%3 else 1.)
            n = note(p)+up
            length = d*gate
            if slur and d>2.9:
                length -= .055
            self.put(part,b,u,n,length,v,legato=linked,**kw)
            last = b*6+u+d

    def hit(self,part,b,u,v,length=None,p=60,**kw):
        if length is None:
            length = {'stars':4.1,'spray':4.,'fall':4.4,'crash':7.,'foam':5.2,'tide':6.4,
                      'wave':4.2,'triangle':3.,'boom':3.,'thum':2.4,'kettle':2.1}.get(part,1.35)
        self.play(part,self.clock(b,u),length,p,v,**kw)

    def strings(self,b,names,vol,desk='all',up=0,shape=LONG,join=True,**kw):
        """Re-articulate on a new bow or slur identical pitches across bar lines."""
        names = names.split()
        keys = [chord(name,up) for name in names]
        layout = {
            'all': (('db',0,.72),('vc',1,1.),('va',2,.89),('vn2',3,.94),('vn',4,1.06)),
            'open': (('vc',1,.98),('va',3,.92),('vn',5,.84)),
            'under': (('db',0,.78),('vc',1,.98),('va',2,.85),('vn2',3,.93)),
            'high': (('va',3,.9),('vn2',4,.92),('vn',5,1.)),
            'low': (('db',0,.79),('vc',1,1.),('va',2,.94)),
            'trem': (('ct',1,.94),('at',3,.88),('vt',5,.92)),
            'halo': (('vn2',4,.87),('vn',5,1.)),
        }[desk]
        for part,k,mult in layout:
            i=0
            while i<len(keys):
                v = vol[i] if isinstance(vol,(list,tuple)) else vol
                length = 1
                if join and i<len(keys)-1 and keys[i][k]==keys[i+1][k]:
                    length = 2
                self.put(part,b+i,0,keys[i][k],6*length-.07,v*mult,shape=shape,legato=i>0,**kw)
                i+=length

    def weave(self,b,names,vol,pattern='012354',part='hp',up=0,leg=1.13,**kw):
        """Each digit chooses a voice of a chord. a..f are the same voices an octave up."""
        for i,name in enumerate(names.split()):
            key = chord(name,up)
            pat = pattern[i%len(pattern)] if isinstance(pattern,(list,tuple)) else pattern
            step = 6./len(pat)
            v = vol[i] if isinstance(vol,(list,tuple)) else vol
            for j,tok in enumerate(pat):
                if tok=='-':
                    continue
                pitch = key[int(tok)] if tok.isnumeric() else key[ord(tok)-97]+12
                dynamic = (1.,.77,.85,.93,.78,.72) if len(pat)==6 else (1.,.69,.76,.88,.75,.82)
                self.put(part,b+i,j*step,pitch,step*leg,v*dynamic[j%6],**kw)

    def pizz(self,b,names,vol,triple=False,**kw):
        for i,name in enumerate(names.split()):
            k = chord(name)
            v = vol[i] if isinstance(vol,(tuple,list)) else vol
            self.put('bp',b+i,0,k[0],1.75,v*.91,**kw)
            self.put('cp',b+i,0,k[1],1.22,v*.94,**kw)
            if triple:
                for u,w in ((2,1.),(4,.79)):
                    self.put('ap',b+i,u,k[3],.86,v*w*.87,**kw)
                    self.put('vp',b+i,u,k[4],.81,v*w*.93,**kw)
            else:
                self.put('ap',b+i,2,k[2],.92,v*.79,**kw)
                self.put('cp',b+i,3,k[1],1.46,v*.84,**kw)
                self.put('vp',b+i,4,k[4],1.,v*.71,**kw)
