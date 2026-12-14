"""Bind the actual opening-night recordings to their original eight-bar scores."""
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path
import re
import sys

import numpy as np
import soundfile as sf

from pen import lettering,star
from bookplate import keeper
from screen import ROOT
sys.path.insert(0,str(ROOT/'source/score'))
from sketches import QUESTIONS,READINGS,PICKUP
from duet import PACE,LEAD,ENTRY,VOICES
from orchestra import note,SR

BIN=ROOT/'journal/tapes'
DEST=ROOT/'journal/Three ways to ask.html'


def tape(path,seconds):
    data,sr=sf.read(path,always_2d=True,dtype='float64')
    if sr!=SR or data.shape!=(round(seconds*SR),2):
        raise ValueError(f'Sketch time does not match score {path}')
    # TPDF for a single 16-bit reduction of the dry 24-bit tape.
    rng=np.random.default_rng(1367)
    data*=32768
    data+=rng.random(data.shape)-rng.random(data.shape)
    if abs(data).max()>32766:
        raise ValueError('Overloaded tape')
    buf=BytesIO()
    x=np.rint(data).astype('int16')
    sf.write(buf,x,SR,format='FLAC',subtype='PCM_16')
    if not np.array_equal(sf.read(BytesIO(buf.getvalue()),dtype='int16')[0],x):
        raise ValueError('Lossless packing')
    return b64encode(buf.getvalue()).decode('ascii')


def contour(phrase):
    notes=[]
    for i,bar in enumerate(phrase):
        pos=0
        words=bar.split()
        for p,n in zip(words[::2],words[1::2],strict=True):
            if p!='r':
                notes.append([6*i+pos,note(p),int(n)])
            pos+=int(n)
        if pos!=6:
            raise ValueError('Irregular bar')
    return notes


def bind():
    names=['Clarinet','Horn','Ocarina']
    material=[]
    for j,(inst,speed,transpose) in enumerate(READINGS):
        duration=48*speed+1.65
        material.append(dict(name=names[j],lead=PICKUP,q=speed,seconds=duration,
                             melody=contour(QUESTIONS[j]),octave=transpose//12,
                             audio=tape(BIN/(names[j]+'.flac'),duration)))
    names={'cl':'Clarinet','hn':'Horn','child':'Purl','oc':'Ocarina','mother':'Low voice'}
    material.append(dict(name='First duet',lead=LEAD+ENTRY*PACE,q=PACE,seconds=22.,
                         players=[names[s] for s in VOICES],
                         exchange=[(0.,'Lighthouse'),(LEAD+9*PACE,'Purl'),(LEAD+16.05*PACE,'Bassoon')],
                         audio=tape(BIN/'First duet.flac',22.)))
    fields=dict(DEVICE=lettering(),PIP=keeper().svg('sketch'),STAR=star(17),
                PARTS=json.dumps(material,separators=(',',':')))
    template=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    html=re.sub(r'@@([A-Z]+)@@',lambda m:fields[m[1]],template)
    DEST.parent.mkdir(exist_ok=True)
    DEST.write_text(html,encoding='utf8')
    print(DEST,len(html),'characters',flush=True)


if __name__=='__main__':
    bind()
