"""Build a portable version of Pip's 16-note wind chest. All sound and picture
data are embedded into one offline file, including the individual playable notes.
"""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import subprocess
import sys

import cv2
from screen import ROOT,encode
from backstage import house_style
sys.path[:0]=[str(ROOT/'source/sound'),str(ROOT/'source')]
from soundtrack import DESKS,MUSIC
from room import SR,FPS,Room,level,edge,gain,sf,np,frames,scale_to
from orchestra import Ensemble,chamber,reverberate
from machines import pin,pallet
from cues import CHANNELS,PINS
from mechanics import bellows_pressure,reed_light
from editorial import select


NOTES='C D♭ D E♭ E F G♭ G A♭ A B♭ B'.split()
LETTERS='ASDFGHJKQWERTYUI'
FRAME=SR//FPS
WORK=ROOT/'work/previews'


def data(binary):
    return b64encode(binary).decode('ascii')


def note_bank():
    """Play each follower with the same harp, pad, spring and room as in the film.
    Leave headroom for chords. The transport doesn't have to decode audio on touch.
    """
    stops=[]
    ir=chamber(1.56,1481)
    for i,pitch in enumerate(CHANNELS):
        pan=(i-7.5)*.054
        harp=Ensemble()
        harp.play('hp',.0595,.843,pitch,.76,pan=pan)
        dry,send=harp.render(1.747)
        string=dry+reverberate(send,ir)
        take=Room(0,42,seed=15273+i)
        take.put(1.173,pin(take.rng,i),-33.,pan,.354,label='contact')
        take.put(3.9,pallet(take.rng,.527+.0117*i),-40.81,pan,.228,label='return')
        key=take.render(1.47,15273)
        signal=scale_to(string,gain(-25.5))+key[:len(string)]
        signal=edge(signal[frames(.038):],.002,.271)
        assert abs(signal).max()<.69
        sample=np.round(signal*32767).astype('<i2')
        stops.append(dict(key=LETTERS[i],pitch=pitch,name=NOTES[pitch%12]+str(pitch//12-1),
                          pcm=data(sample.tobytes())))
    return stops


def excerpt(track,first,end):
    x,sr=sf.read(track,start=first*FRAME,stop=end*FRAME,dtype='float32')
    if sr!=SR or x.shape!=((end-first)*FRAME,2):
        raise ValueError(track)
    return x


def instrument(name,width,out):
    a,b=select('23-24')
    first,end=a.first,b.end
    WORK.mkdir(exist_ok=True,parents=True)
    # Keep only the orchestra and mechanism on this stage.
    sound=excerpt(MUSIC,first,end)+excerpt(DESKS[3].wave,first,end)*gain(DESKS[3].trim)
    if abs(sound).max()>1:
        raise ValueError('Overload on wind chest')
    sf.write(WORK/'Pinboard.wav',edge(sound,.052,.177),SR,subtype='PCM_24')
    cut=WORK/'The-Wind-Chest.mp4'
    encode(name,'23-24',cut,WORK/'Pinboard.wav',crf=12.,preset='slow',audio_first=first)
    filename=WORK/'The-Wind-Chest-inline.mp4'
    size=(width,round(width/2.2))
    if width==1232:
        filename=cut
    else:
        subprocess.run(['ffmpeg','-v','error','-y','-i',cut,'-vf',f'scale={width}:{size[1]}:flags=lanczos',
            '-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p',
            '-c:a','copy','-movflags','+faststart',filename],check=True)
    keyframe=ROOT/'work'/name/'frames/001908.png'
    cover=cv2.resize(cv2.imread(str(keyframe)),size,interpolation=cv2.INTER_AREA)
    jpg=cv2.imencode('.jpg',cover,[cv2.IMWRITE_JPEG_QUALITY,94])[1]
    punches=[[round((n.start-first)/FPS,6),CHANNELS.index(n.pitch)] for n in PINS]
    valves=[]
    for f in range(first,end):
        row=[]
        for k,p in enumerate(CHANNELS):
            light=reed_light(f,p)
            height=bellows_pressure(f,k)[0]
            row.append([round(light,3),round((height-.691)/1.64,3)])
        valves.append(row)
    instrument=dict(fps=FPS,samplerate=SR,keys=note_bank(),pins=punches,valves=valves)
    template=Path(__file__).with_name('windchest.html').read_text(encoding='utf8')
    page=template.replace('[[SCORE]]',json.dumps(instrument,separators=(',',':'),ensure_ascii=False))
    page=page.replace('[[POSTER]]',data(jpg)).replace('[[FILM]]',data(filename.read_bytes()))
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(house_style(page,'The Wind Chest',out),encoding='utf8')
    print(out,len(instrument['keys']),'keys,',len(punches),'pins,',len(page),'bytes')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('set')
    p.add_argument('--width',type=int,default=726)
    p.add_argument('--out',type=Path,default=WORK/'The-Wind-Chest.html')
    args=p.parse_args()
    if args.width%22 or not 220<=args.width<=1232:
        p.error('Select a multiple of 22 up to 1232')
    instrument(args.set,args.width,args.out)
