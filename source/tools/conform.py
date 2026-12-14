"""Compare the reopened Blender cut and rendered samples against picture and stereo."""
from pathlib import Path
import argparse
import sys
import numpy as np
import cv2
import soundfile as sf
import json

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import programme,select


def print16(p):
    a=cv2.imread(str(p),cv2.IMREAD_UNCHANGED)
    if a is None or a.ndim!=3 or a.shape[2]!=3:
        raise ValueError(str(p)+' is not a colour frame')
    return a.astype(np.int32)*(257 if a.dtype==np.uint8 else 1)


def compare(stock,cut):
    title,shots=programme(select(cut))
    media=ROOT/'work'/stock
    folder=media/'conform'/title
    lab=ROOT/'audio' if cut=='all' else ROOT/'audio'/title
    mix=json.loads((lab/'foley/mix.json').read_text(encoding='utf8'))
    differences=[]
    for shot in shots:
        f=(shot.first+shot.end-1)//2
        im=print16(media/'frames'/f'{f:06}.png')
        test=print16(folder/f'{f:06}.png')
        if test.shape!=im.shape:
            raise AssertionError(f'Geometry mismatch at {f}')
        peak=np.max(abs(im-test))
        if peak>3:
            raise AssertionError(f'Print changed by {peak} levels in {shot.name}')
        differences.append(int(peak))
    frames=(shots[-1].end-shots[0].first)*2000
    with sf.SoundFile(folder/'Editor.wav') as proof,sf.SoundFile(lab/mix['track']) as master:
        if not (proof.samplerate==master.samplerate==48000 and proof.channels==master.channels==2
                and master.frames==frames and frames<=proof.frames<=frames+256):
            raise ValueError('Bad duration or audio format')
        audio_error=0.
        while master.tell()<frames:
            a=master.read(96000)
            b=proof.read(len(a))
            audio_error=max(audio_error,float(np.max(np.abs(a-b))))
        tail=proof.read()
        if len(tail):
            audio_error=max(audio_error,float(np.max(np.abs(tail))))
        if audio_error>1.e-6:
            raise AssertionError(f'Editor mix error {audio_error:.8f}')
    out={'film':title,'examined_pictures':len(differences),'maximum_16_bit_error':max(differences),
         'stereo_samples':frames,'maximum_audio_error':audio_error,'mixdown_padding':len(tail)}
    print(json.dumps(out,indent=2))
    (folder/'verified.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cut',choices=('all','postal'))
    p.add_argument('--set',default='picture',dest='stock')
    args=p.parse_args()
    compare(args.stock,args.cut)
