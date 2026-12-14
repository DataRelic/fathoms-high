"""From the pit. An offline listening desk from the eleven original stereo
faders, the conductor's track and the musicians' actual entrance times.

All stems go through the same linear master moves. The only gain reduction
after those moves is a constant safety trim for arbitrary solo combinations.
Split the tapes at movement boundaries, so the browser can run a full night
at the desk while keeping only two sections of audio in memory.
"""
import argparse
from base64 import b64encode
from io import BytesIO
from pathlib import Path
import csv
import hashlib
import json
import re
import sys
from urllib.parse import quote

import numpy as np
import soundfile as sf

from programme import ROOT,HOUSE,FEATURE,FILE,photo
from screen import encode as film
from pen import lettering,star
sys.path.insert(0,str(ROOT/'source/score'))
from record import GROUPS,STEMS,AUDIO,SR,ride
from tide import FPS,FRAMES,STARTS,MOVEMENTS

ROOM='11 Lantern room'
TITLE='From the Pit'
TARGET=HOUSE/(TITLE+'.html')
EXCERPT=ROOT/'journal/A visitor.html'
TAPES=ROOT/'work'/'pit'
SAMPLES=SR//FPS
# The first three lines form a single conversation. The same ordering is
# used by print, playback, the Voices switch and the keyboard controls.
ROWS=(
    ('08 The lighthouse','Lighthouse','eaae62'),
    ('09 The calf','Purl','7bd1e9'),
    ('10 The deep','Atlas','899fee'),
    ('03 Woodwind','Woodwind','89d6b6'),
    ('04 Brass','Brass','f0a077'),
    ('01 Strings','Strings','f1c56e'),
    ('02 Short strings','Short strings','db9e77'),
    ('05 Keys and harp','Keys & harp','84caff'),
    ('06 Glass and bells','Glass & bells','c7b1ef'),
    ('07 Skins and metal','Percussion','f38989'),
    (ROOM,'Lantern room','91b3c7'),
)
NOTES=(
    'The first instrument you hear on the gallery is glass. Listen for a low piano note underneath it. The bassoon arrives feet first.',
    'Sing B flat, up to G, down one step to F. Give it a moment. The same three notes come back an octave higher, from the other side of the picture.',
    'The clarinet finishes the phrase. Listen for the little catch in Purl’s breath as the calf tries a new tune.',
    'The music tips into three pairs of eighth notes. Two little rebounds on the marimba put a spring in the hat.',
    'Take away the percussion and leave a very long view. The horizon stays empty for a little longer with each bar.',
    'Four patterns mesh. One of them runs a quaver ahead of the other. The pins on the barrel lift to the harp part.',
    'The horn and the tower make the leap together. Four bars later the trumpet joins in, an octave above the tower.',
    'The melody has left the tower. Pick out the quick little string strokes under the long notes as the camera drops between the roofs.',
    'Give the phrase its own room. The last bar here takes 75 frames, more than twice as long as a bar in the chase.',
    'Down in the bass, an E flat arrives before we see the singer. Listen to the way the low voice bends up to pitch.',
    'Follow the harp and the bottom of the strings. They pull in opposite directions as the two whales meet.',
    'Hear three beats against two as the city turns over. Listen for the oboe taking over the high part of the conversation.',
    'The piano has space to breathe again. A few bright sounds carry through the silence after the star lands.',
    'The whole tune rises a tone. The last twelve harp notes send the lights, four at a time, towards the rim of the compass.',
    'This time the tower plays C, A, G. Purl and Atlas give the same answer two octaves apart. Listen to what stays in the room.',
)


def movements():
    first=0
    for (name,bars),note in zip(MOVEMENTS,NOTES,strict=True):
        last=first+len(bars)
        yield dict(name=name,note=note,bar=first+1,start=STARTS[first],
                   end=STARTS[last],poles=STARTS[first:last+1])
        first=last


def entrances():
    player={part:j for j,(stem,_,_) in enumerate(ROWS) for part in GROUPS.get(stem,'').split()}
    notes=[[] for _ in ROWS]
    with (AUDIO/'performance.csv').open(encoding='utf8',newline='') as source:
        for row in csv.DictReader(source):
            lane=player[row['part']]
            notes[lane].append([round(float(row['frame']),3),round(FPS*float(row['length']),3),
                                round(float(row['pitch'])),round(100*float(row['dyn']))])
    return notes


def encode(x):
    if not np.any(x):
        return ''
    out=BytesIO()
    sf.write(out,x,SR,format='FLAC',subtype='PCM_16',compression_level=.94)
    if not np.array_equal(x,sf.read(BytesIO(out.getvalue()),dtype='int16')[0]):
        raise ValueError('Lossless packing error')
    return b64encode(out.getvalue()).decode('ascii')


def waveform(data):
    # One peak for each exposure. Compress with a square root just for the
    # envelope drawn on the transport, leaving the performance untouched.
    peak=np.max(abs(data).reshape(FRAMES,-1),axis=1)
    return np.rint(255*np.sqrt(peak/peak.max())).astype(int).tolist()


def source_stamp():
    h=hashlib.sha256()
    for path in [Path(__file__),ROOT/'source/score/record.py',ROOT/'source/tide.py',
                 AUDIO/'Fathoms High - score.wav',*(STEMS/(name+'.wav') for name,_,_ in ROWS)]:
        with path.open('rb') as stream:
            h.update(hashlib.file_digest(stream,'sha256').digest())
    return h.hexdigest()


def print_session():
    TAPES.mkdir(parents=True,exist_ok=True)
    pages=list(movements())
    ref,sr=sf.read(AUDIO/'Fathoms High - score.wav',dtype='float32')
    if (sr,ref.shape)!=(SR,(SAMPLES*FRAMES,2)):
        raise ValueError('The album and the cut have different clocks')
    mix=np.zeros_like(ref)
    absolute=np.zeros_like(ref)
    playback=np.zeros_like(ref)
    rng=np.random.default_rng(58307)
    gains=[]
    bank=[[] for _ in pages]
    for name,*_ in ROWS:
        tape,sr=sf.read(STEMS/(name+'.wav'),dtype='float32')
        if (sr,tape.shape)!=(SR,ref.shape):
            raise ValueError(name)
        tape=ride(tape)
        if name==ROOM:
            room=waveform(tape)
        mix+=tape
        absolute+=abs(tape)
        # Use the same conversion throughout each strip. Keep true digital
        # black silent. Dither the final 16-bit audition where a signal exists.
        scale=31800./abs(tape).max()
        pcm=tape*scale
        noise=rng.random(pcm.shape,dtype=np.float32)-rng.random(pcm.shape,dtype=np.float32)
        pcm+=noise*np.minimum(abs(pcm)*2.,1.)
        pcm=np.rint(pcm).astype(np.int16)
        gains.append(float(32768./scale))
        playback+=pcm/scale
        count=0
        for section,row in zip(pages,bank,strict=True):
            clip=encode(pcm[section['start']*SAMPLES:section['end']*SAMPLES])
            row.append(clip)
            count+=len(clip)
        print(name,round(count/2**20,2),'MiB',flush=True)
    # The extremal possible signed subset sum at each sample is
    # (sum of absolute values + absolute value of the sum) / 2.
    bound=.5*np.max(absolute+abs(mix))
    gain=np.sum(ref*mix,dtype=np.float64)/np.sum(mix*mix,dtype=np.float64)
    error=np.max(np.abs(mix*gain-ref))
    snr=10*np.log10(np.sum(ref**2,dtype=np.float64)/np.sum((playback*gain-ref)**2,dtype=np.float64))
    if error>4e-6 or snr<73.:
        raise ValueError((error,snr))
    trim=min(gain,.807/bound)
    info=dict(levels=[round(float(trim*g),10) for g in gains],signal=waveform(ref),room=room,
              reference=round(float(snr),3),trim=round(float(20*np.log10(trim/gain)),3))
    for j,tracks in enumerate(bank):
        (TAPES/f'{j:02}.json').write_text(json.dumps(tracks,separators=(',',':')),encoding='ascii')
    info['source']=source_stamp()
    (TAPES/'master.json').write_text(json.dumps(info,separators=(',',':')),encoding='utf8')
    print('Desk',round(float(snr),2),'dB SNR, trim',info['trim'],'dB',
          sum(sum(map(len,row)) for row in bank)/2**20,'MiB',flush=True)


def separate(session,j):
    """Make the first meeting playable away from the theatre. Keep bar
    numbers and room tone. Only occupied channels travel with the excerpt.
    """
    passage=session['pages'][j]
    start,end=passage['start'],passage['end']
    data=json.loads((TAPES/f'{j:02}.json').read_text(encoding='ascii'))
    active=[i for i,row in enumerate(data) if row]
    for attr in ('parts','levels'):
        session[attr]=[session[attr][i] for i in active]
    session['voices']=[n for n,i in enumerate(active) if i in session['voices']]
    session['events']=[[[round(f-start,3),d,p,v] for f,d,p,v in session['events'][i]
                         if f<end and f+d>start] for i in active]
    for attr in ('signal','room'):
        session[attr]=session[attr][start:end]
    session['frames']=end-start
    session['pages']=[dict(passage,start=0,end=end-start,poles=[p-start for p in passage['poles']])]
    clip=TAPES/'Visitor.mp4'
    film('picture','all',clip,crf=17.,first=start,end=end,title=passage['name'],width=726)
    screen='data:video/mp4;base64,'+b64encode(clip.read_bytes()).decode('ascii')
    cover=photo('picture',850,726,96)
    return screen,cover,json.dumps([data[i] for i in active],separators=(',',':'))


def cover(path,session):
    """The six middle rows of bar 17 on the programme, in stage colours."""
    artwork=path.parent/'Artwork'
    artwork.mkdir(exist_ok=True,parents=True)
    f,b=STARTS[16],STARTS[20]
    def x(t):
        return 440.*(t-f)/(b-f)
    items=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 200" role="img" '
           'aria-label="The score of A visitor, bars 17 through 20">',
           '<rect width="440" height="200" fill="#172c3d"/>']
    for k in range(16,20):
        for j in range(6):
            xx=x(STARTS[k]+j*(STARTS[k+1]-STARTS[k])/6)
            colour='40566b' if not j else '263d52'
            items.append(f'<path d="M{xx:.2f} 0v200" stroke="#{colour}"/>')
    for lane,index in enumerate((1,3,5,6,7,8)):
        _,colour=session['parts'][index]
        events=[p for p in session['events'][index] if p[0]+p[1]>f and p[0]<b]
        pitches=[p[2] for p in events]
        top,low=max(pitches),min(pitches)
        for t,d,p,v in events:
            xx=x(t)
            w=max(2.4,x(t+d)-xx-1.8)
            yy=8+lane*32+17*(top-p)/max(1,top-low)
            items.append(f'<rect x="{xx:.2f}" y="{yy:.2f}" width="{w:.2f}" height="6" '
                         f'rx="2.5" fill="#{colour}" opacity="{min(1,.49+v/120):.3f}"/>')
    items.append(f'<path d="M{x(850):.2f} 0v200" stroke="#ffe8ac" stroke-width="2"/></svg>')
    (artwork/'A visitor.svg').write_text('\n'.join(items),encoding='utf8',newline='\n')


def bind(path,excerpt=False):
    session=json.loads((TAPES/'master.json').read_text(encoding='utf8'))
    if session.pop('source')!=source_stamp():
        raise ValueError('Reprint the faders before binding')
    pages=list(movements())
    session.update(fps=FPS,sr=SR,frames=FRAMES,bars=len(STARTS)-1,pages=pages,parts=[row[1:] for row in ROWS],
                   voices=[0,1,2],events=entrances())
    movie,poster=quote(FEATURE+'.mp4'),'Book/000153-print.webp'
    if excerpt:
        movie,poster,clip=separate(session,2)
    else:
        cover(path,session)
    layout=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    assets=dict(LOGO=lettering(),STAR=star(19),BACK=quote(FILE) if not excerpt else '#',
                MOVIE=movie,POSTER=poster,SIZE='sampler' if excerpt else 'complete',
                ALBUM=quote('Music/'+FEATURE+'.flac') if not excerpt else '#',
                DATA=json.dumps(session,separators=(',',':'),ensure_ascii=False))
    before,after=layout.split('@@RECORDINGS@@')
    def insert(s):
        return re.sub(r'@@([A-Z]+)@@',lambda m:assets[m[1]],s)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.incomplete.html')
    with tmp.open('w',encoding='utf8',newline='\n') as out:
        out.write(insert(before))
        for j in range(len(session['pages'])):
            data=clip if excerpt else (TAPES/f'{j:02}.json').read_text(encoding='ascii')
            out.write(f'<script id="reel{j}" type="application/json">{data}</script>\n')
        out.write(insert(after))
    if tmp.stat().st_size>=100*2**20:
        raise ValueError('Desk exceeds album file budget')
    tmp.replace(path)
    print(path,path.stat().st_size,'bytes',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=TARGET)
    action=parser.add_mutually_exclusive_group()
    action.add_argument('--sound-only',action='store_true')
    action.add_argument('--bind-only',action='store_true')
    opt=parser.parse_args()
    if not opt.bind_only:
        print_session()
    if not opt.sound_only:
        bind(opt.output)
        bind(EXCERPT,True)
