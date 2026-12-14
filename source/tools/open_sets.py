"""Prepare three stand-alone Blender scenes for the illustrated production journal.

The saved shots are never modified. The copy includes its world texture, the
actual score and every audible effects group for the duration of the shot.
Only copies that have been reopened and mixed down replace a journal entry.
"""
from pathlib import Path
import json
import os
import sys

import soundfile as sf
import numpy as np

from contactbook import ROOT,NOTES
from editorial import select,programme
from studio import BLENDER,command

TAKES='13,23,92'
LAB=ROOT/'work/open-sets'
SHELF=ROOT/'journal/Blender'


def excerpt(path,first,length):
    audio,rate=sf.read(path,start=first,frames=length,always_2d=True,dtype='float32')
    if rate!=48000 or audio.shape!=(length,2) or not np.isfinite(audio).all():
        raise ValueError('Expected 48 kHz stereo '+str(path))
    return audio


def bind(take):
    title,roll=programme([take])
    studio=ROOT/'audio' if roll[0].first==0 else ROOT/'audio'/title
    desk=LAB/take.name
    (desk/'Sound').mkdir(exist_ok=True,parents=True)
    (desk/'packed').mkdir(exist_ok=True)
    first=(take.first-roll[0].first)*2_000
    length=take.duration*2_000
    mix=json.loads((studio/'foley/mix.json').read_text(encoding='utf8'))
    tracks=[('Score',studio/mix['song'],0.)]
    tracks.extend((k,studio/'foley'/(k+'.wav'),v) for k,v in mix['fx'].items())
    cues=[]
    for name,path,gain in tracks:
        stem=excerpt(path,first,length)
        # Omit only buses below half a 24-bit step, including the roundoff
        # left by a long convolution. Check the decoded sum after packing.
        if np.max(np.abs(stem))*10.**((gain+mix['final_gain_db'])/20.)<2**-24:
            continue
        sf.write(desk/'Sound'/(name+'.wav'),stem,48000,subtype='FLOAT')
        cues.append([name,gain+mix['final_gain_db']])
    (desk/'sound.json').write_text(json.dumps(cues,indent=2),encoding='utf8')
    command([BLENDER,'-b','--factory-startup','-t','8','--python-exit-code','1',
             '-P',ROOT/'source/tools/souvenir.py','--',take.name])
    ref=excerpt(studio/mix['track'],first,length)
    got,rate=sf.read(desk/'Editor.wav',dtype='float32')
    if rate!=48000 or got.shape[1]!=2 or not length<=len(got)<=length+256:
        raise ValueError('Unexpected native mix length')
    error=np.max(np.abs(ref-got[:length]))
    # Audaspace can repeat the end of the last block to pad its verification
    # WAV. The strip and the packed files themselves end on the exact sample.
    tail=len(got)-length
    if tail and not (np.array_equal(got[length:],got[length-tail:length]) or not np.any(got[length:])):
        raise ValueError('Unrecognised mixdown padding')
    if error>1.e-6:
        raise ValueError(f'Packed mix differs by {error:.9f}')
    out=desk/'packed'/(NOTES[int(take.name[:2])][0]+'.blend')
    if out.stat().st_size>=50*2**20:
        raise ValueError('Check file size before delivery')
    SHELF.mkdir(exist_ok=True,parents=True)
    os.replace(out,SHELF/out.name)
    print('Packed',out.name,len(cues),'tracks, max stereo difference',error,flush=True)


if __name__=='__main__':
    for t in select(TAKES):
        bind(t)
