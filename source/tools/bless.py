"""Build a hand-operated camera from the native views of a single moment.
A row of tuned bubbles follows the notes of the flute leading into the sneeze.
Sixteen intervals of the camera arc span seventeen tuned strings.
"""
from base64 import b64encode
from pathlib import Path
import argparse
import csv
import json
import sys

import cv2
from screen import ROOT
from editorial import ORBIT
from backstage import house_style
sys.path.insert(0,str(ROOT/'source/sound'))
from room import Room,edge,freq,SR,scale_to,gain,np,frames,sf
from droplets import drop
from orchestra import Ensemble,chamber,reverberate,add_track

PREVIEWS=ROOT/'work/previews'


def notes():
    with (ROOT/'audio/performance.csv').open(newline='') as file:
        phrase=[int(r['pitch']) for r in csv.DictReader(file)
                if r['part']=='fl' and 1258<=float(r['frame'])<=1294]
    # Echo the climb one octave lower, then in the original register.
    # The final four holes are the watch call, resolving onto E flat.
    return [p-12 for p in phrase[:-1]]+phrase+[82,91,89,87]


def glass():
    room=chamber(1.32,423)
    for i,pitch in enumerate(notes()):
        pan=.48*(i/8.-1.)
        pulse=i in (0,3,6,9,12,13,16)
        players=Ensemble()
        players.play('mr',.053,.352 if pulse else .189,pitch-12,.693,pan=pan)
        players.play('hp',.059,.353,pitch-12,.475 if pulse else .317,pan=pan-.21)
        players.play('glass',.082,.519,pitch,.38,pan=pan*.78,db=-3.)
        signal,echo=players.render(1.25)
        mix=scale_to(signal+reverberate(echo,room),gain(-25.73 if pulse else -27.35))
        spout=Room(0,30,731+i)
        spout.put(1.,drop(spout.rng,freq(pitch),.067+.016*pulse,.206,.731),
              -26.4 if pulse else -28.6,pan,.36,label='drop')
        note=edge((mix+spout.render(1.158,607))[frames(.039):],.002,.214)
        if np.max(np.abs(note))>.63:
            raise ValueError('Overload on '+str(pitch))
        yield pitch,note


def audition(path):
    take=np.zeros((SR*12,2),np.float32)
    plucks=list(glass())
    for i,(_,x) in enumerate(plucks):
        add_track(take,.24+i*.24,x)
    for i,(_,x) in enumerate(reversed(plucks)):
        add_track(take,5.17+i*.118,x)
    for i,(_,x) in enumerate(plucks):
        add_track(take,8.6+i*.064,x)
    if np.max(abs(take))>=1.:
        raise ValueError('Clipping in the string bank')
    path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,take,SR,subtype='PCM_24')
    print(len(plucks),'strings. Peak',20*np.log10(np.max(abs(take))),'dBFS',flush=True)


def b64(x):
    return b64encode(x).decode('ascii')


def build(batch,width,out,step):
    photos=[]
    if width%22 or width<220 or width>1232:
        raise ValueError('Use a width from 220 to 1232 in increments of 22')
    for f in ORBIT.frames(step):
        path=ROOT/'work'/batch/'frames'/f'{f:06}.png'
        img=cv2.imread(str(path))
        if img is None or img.shape[1]<width:
            raise ValueError(path)
        if img.shape[1]!=width:
            img=cv2.resize(img,(width,width*5//11),interpolation=cv2.INTER_AREA)
        ok,webp=cv2.imencode('.webp',img,[cv2.IMWRITE_WEBP_QUALITY,94])
        if not ok:
            raise ValueError(path)
        photos.append(b64(webp))
    tones=[dict(pitch=p,pcm=b64(np.rint(x*32767).astype('<i2').tobytes())) for p,x in glass()]
    stage=dict(width=width,photos=photos,notes=tones,rate=SR)
    template=Path(__file__).with_suffix('.html').read_text(encoding='utf8')
    page=template.replace('[[STAGE]]',json.dumps(stage,separators=(',',':')))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(house_style(page,'Bless You!',out),encoding='utf8')
    print(out,len(photos),'views,',len(tones),'notes',len(page),'bytes')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('set',nargs='?',default='picture')
    p.add_argument('--width',type=int,default=1232)
    p.add_argument('--step',type=int,choices=(1,2,3,4,6,8,12),default=1)
    p.add_argument('--out',type=Path,default=PREVIEWS/'Bless-You.html')
    p.add_argument('--listen',action='store_true')
    args=p.parse_args()
    if args.listen:
        audition(PREVIEWS/'Bubble-harp.wav')
    else:
        build(args.set,args.width,args.out,args.step)
