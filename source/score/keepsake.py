"""The Watch Call. A two-hand reduction of the flight and a new four-bar coda.

The right hand is taken from the same two melodies the orchestra plays.
Time is notated in quavers. Pedalling and the pianist's agogics live in
the performance, independently of how tied notes divide across a beat.
"""
from dataclasses import dataclass
from itertools import accumulate
import mido

from book import THEME, ANSWER, notes, note, Ensemble, SR, ROOT, gain, chamber, reverberate, sf, np
from record import write_master


NAME='The Watch Call'
OUT=ROOT/'audio'/NAME
# Hold a singing line over a lilt with two gently different weights per bar.
# The LH takes the original call from the horns alone in bar 17.
LOW=(
    'Eb2 Bb2 G3 Eb3/2 Bb2 | Ab2 Eb3 G3 C3/2 Eb3 | '
    'C3 G3 Bb3 C4/2 G3 | Bb2 F3 Bb3 D3/2 F3 | '
    'G2 D3 F3 Bb3/2 D3 | Ab2 C3 Eb3 F3 Eb3 C3 | '
    'Bb2 F3 Ab3 D3 F3 Ab3 | Eb2 Bb2 G3 C4/2 Bb3 | '
    'G2 D3 Bb3 F3 D3 Bb2 | C3 G3 Eb4 Bb3 G3 Eb3 | '
    'F2 C3 Ab3 Eb3 C3 Ab2 | Bb2 D3 Ab3 C4/2 Bb3 | '
    'Ab2 Eb3 C4 G3 Eb3 C3 | C3 G3 Eb4 Bb3 G3 Eb4 | '
    'Bb2 F3 C4 Ab3 F3 D3 | Ab2 Eb3 Cb4 F3/2 - | '
    'Bb2 G3/3 F3/2 | Eb3/3 Bb2/2 - | Ab2 Eb3 C4 Bb2 F3 Ab3 | Eb2 Bb2 Eb3 G3/3'
)
HIGH=(
    '-/3 Bb4 G5/2 | F5/2 Eb5 Bb4/2 - | C5/2 Eb5 D5/2 Bb4 | G4+Eb5/6'
)
# Quarter-note rests in the orchestra represent take-offs and breaths. Here
# the wrist releases a little early instead of notating a tiny extra rest.
RATE=(61,64,66,61,65,66,63,57,65,68,68,62,65,66,59,50,53,53,49,36)
N=tuple(120./r for r in RATE)
PICKUP=.199
BARS=np.array(list(accumulate(N,initial=PICKUP)))
LENGTH=BARS[-1]+2.7
STRENGTH=(.62,.534,.67,.52,.687,.615,.691,.49,
          .561,.524,.568,.48,.605,.685,.72,.433,.52,.425,.495,.361)
# A complete crotchet of resonance isn't right for the passing notes in 15.
PEDAL=(6,6,6,3,3,3,3,6,6,6,6,3,6,6,3,6,6,3,3,6)
WARP=(0.,1.042,2.013,3.039,4.066,5.014,6.)
PPQ=960


@dataclass(frozen=True)
class Stroke:
    hand: int
    bar: int
    u: float
    span: float
    keys: tuple[str,...]
    weight: float
    gate: float=1.

    @property
    def label(self):
        return f'h{self.hand}m{self.bar}q{int(self.u*2)}'

    @property
    def start(self):
        return when(self.bar,self.u)

    @property
    def stop(self):
        return when(self.bar,self.u+self.span)

    @property
    def power(self):
        dyn=STRENGTH[self.bar-1]*self.weight
        if self.hand==1:
            return dyn*(1.09 if self.u==0 else 1.006 if self.u==3 else .949)
        if self.bar==17 or self.bar==18 and self.u==0:
            return dyn*1.036
        return dyn*(.831 if self.u==0 else .68 if self.u==3 else .565)


def when(bar,u=0):
    return float(BARS[bar-1]+N[bar-1]*np.interp(u,range(7),WARP)/6)


def upper():
    for first,line,lift in ((1,THEME,0),(9,ANSWER,1),(17,HIGH,0)):
        for j,u,p,d,w in notes(line):
            names=tuple(q[:-1]+str(int(q[-1])+lift) for q in p.split('+'))
            gate=1.
            if j+first==2 and u==0:
                gate=d/3
                d=3
            yield Stroke(1,j+first,u,d,names,w,gate)


def strokes():
    a=list(upper())
    b=[Stroke(2,j+1,u,d,(p,),w) for j,u,p,d,w in notes(LOW)]
    for s in a+b:
        lo=min(map(note,s.keys))
        hi=max(map(note,s.keys))
        if hi-lo>12 or s.u+s.span>6 or s.span<=0:
            raise ValueError(s)
        for other in b if s.hand==1 else ():
            if other.start<s.stop-.001 and s.start<other.stop-.001 and lo<=max(map(note,other.keys)):
                raise ValueError(('Hands crossed',s,other))
    return a+b


def play(staff,hand):
    s=Ensemble()
    for key in staff:
        if key.hand!=hand:
            continue
        beat=PEDAL[key.bar-1]
        pedal=key.u//beat*beat+beat
        lift=when(key.bar,pedal)-.096
        phrase=(key.stop-key.start)*key.gate
        hold=max(phrase*.957,(lift-key.start)*(.857 if hand==2 else .68))
        if key.bar==20:
            hold=LENGTH-key.start-2.04
        for k,label in enumerate(key.keys):
            p=note(label)
            power=key.power*(.74 if k+1<len(key.keys) else 1.)
            pan=float(np.clip((p-58)/73,-.31,.31))
            # Carry the singing tone of the soft hammers up to the top C.
            # The offbeat high notes linger a few ms behind the left thumb.
            lag=.011*(1-hand+k)+(.009 if p>=70 and key.span>=2. else 0.)
            weight=1.-.057*np.clip((p-62)/14,0.,1.)
            s.play('pf',key.start,hold,p,power*weight,pan=pan,delay=lag,
                   color=.114 if hand==1 else .066,send=.399)
    dry,send=s.render(LENGTH)
    mix=dry+reverberate(send,chamber(1.68,72305))
    tail=round(.871*SR)
    mix[-tail:]*=np.linspace(1.,0.,tail,dtype=np.float32)[:,None]**1.5
    return mix


def midi(staff,path):
    """Quantized score with two independently editable staves and tempo map."""
    mid=mido.MidiFile(ticks_per_beat=PPQ)
    track=mido.MidiTrack()
    mid.tracks.append(track)
    track.append(mido.MetaMessage('track_name',name=NAME))
    track.append(mido.MetaMessage('key_signature',key='Eb'))
    track.append(mido.MetaMessage('time_signature',numerator=6,denominator=8,clocks_per_click=36))
    for bar,t in enumerate(N):
        track.append(mido.MetaMessage('set_tempo',tempo=round(t*1e6/3),time=3*PPQ if bar else 0))
    for hand in (1,2):
        track=mido.MidiTrack()
        mid.tracks.append(track)
        track.append(mido.MetaMessage('track_name',name='Right hand' if hand==1 else 'Left hand'))
        track.append(mido.Message('program_change',channel=hand-1,program=0))
        ev=[]
        for s in staff:
            if s.hand!=hand:
                continue
            start=(s.bar-1)*6+s.u
            for k in s.keys:
                ev.append((start,round(14+99*s.power),note(k)))
                ev.append((start+s.span,0,note(k)))
        previous=0
        for u,v,n in sorted(ev):
            timestamp=round(PPQ*u/2)
            track.append(mido.Message('note_on' if v else 'note_off',channel=hand-1,note=n,velocity=v,
                                      time=timestamp-previous))
            previous=timestamp
    mid.save(path)
    if abs(mido.MidiFile(path).length-sum(N))>.001:
        raise ValueError('MIDI duration')


def session():
    staff=strokes()
    OUT.mkdir(parents=True,exist_ok=True)
    midi(staff,OUT/(NAME+'.mid'))
    a,b=play(staff,1),play(staff,2)
    trim=gain(write_master(a+b,OUT/(NAME+'.wav'),target=-18.,ceiling=-1.9))
    for label,x in [('Right',a),('Left',b)]:
        mix=x*trim
        if abs(mix).max()>.99:
            raise ValueError('Clipping at '+label)
        sf.write(OUT/(label+'.wav'),mix,SR,subtype='PCM_24')
    print(len(staff),'attacks',round(LENGTH,2),'seconds')


if __name__=='__main__':
    session()
