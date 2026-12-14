"""Small Steps. One picture clock with three isolated stereo sources.
The web player ramps between the exact PCM tracks without seeking the film.
"""
import argparse
from base64 import b64encode
import csv
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
import soundfile as sf

from screen import ROOT,encode
from backstage import house_style
from editorial import select,FPS


def excerpt(file,a,b):
    signal,rate=sf.read(file,dtype='float32',start=a*2000,stop=b*2000)
    if rate!=48000 or signal.shape!=((b-a)*2000,2):
        raise ValueError(file)
    n=round(.188*rate)
    signal[-n:]*=np.cos(np.linspace(0.,np.pi*.5,n))[:,None]**2
    signal[:240]*=np.linspace(0.,1.,240)[:,None]
    return signal


def session(a,b):
    audio=ROOT/'audio'
    foley=audio/'foley'
    steps='02 Feet and valves'
    with (foley/(steps+'.csv')).open(encoding='utf8') as log:
        hits=[round((float(row['frame'])-a+.148)/FPS,5)
              for row in csv.DictReader(log)
              if row['event']=='touch' and a-.1481<=float(row['frame'])<b]
    mix=excerpt(audio/'Fathoms High - soundtrack.wav',a,b)
    score=excerpt(audio/'Fathoms High - score.wav',a,b)
    dry=excerpt(foley/(steps+'.wav'),a,b)
    # Let the small sounds stand up when heard alone.
    dry*=min(.612/np.max(np.abs(dry)),10.**(.6))
    combined=np.column_stack((mix,score,dry))
    if abs(combined).max()>=1.:
        raise ValueError('Clipping')
    raw=np.rint(combined*32767.).astype('<i2')
    return dict(pcm=b64encode(raw.tobytes()).decode(),hits=hits,rate=48000,duration=(b-a)/FPS)


def walkthrough(name,width,out):
    a=select('3')[0].first
    b=394
    score=session(a,b)
    directory=ROOT/'work/previews'
    directory.mkdir(exist_ok=True,parents=True)
    silent=directory/'Small-Steps-picture.mp4'
    encode(name,'3-5',silent,crf=12.,preset='slow',fade_out=.19,end=b,title='Small Steps')
    if width!=1232:
        short=directory/'Small-Steps-scaled.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-i',silent,
            '-vf',f'scale={width}:{width*5//11}:flags=lanczos','-c:v','libx264',
            '-crf','17','-preset','medium','-pix_fmt','yuv420p','-movflags','+faststart',short],check=True)
        silent=short
    source=ROOT/'work'/name/'frames/000268.png'
    cover=cv2.resize(cv2.imread(str(source)),(width,width*5//11),interpolation=cv2.INTER_AREA)
    jpg=cv2.imencode('.jpg',cover,[cv2.IMWRITE_JPEG_QUALITY,94])[1]
    template=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    page=template.replace('[[POSTER]]',b64encode(jpg).decode())
    page=page.replace('[[FILM]]',b64encode(silent.read_bytes()).decode())
    page=page.replace('[[SESSION]]',json.dumps(score,separators=(',',':')))
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(house_style(page,'Small Steps',out),encoding='utf8')
    print(out,len(score['hits']),'contacts',len(page),'bytes')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('set')
    p.add_argument('--width',type=int,default=726)
    p.add_argument('--out',type=Path,default=ROOT/'work/previews/Small-Steps.html')
    args=p.parse_args()
    if args.width%22 or not 220<=args.width<=1232:
        p.error('Select a multiple of 22 up to 1232')
    walkthrough(args.set,args.width,args.out)
