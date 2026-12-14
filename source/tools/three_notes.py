"""Cut the 24-second invitation from the original 16-bit exposures and rescore it."""
from dataclasses import replace
import subprocess
import sys

import cv2
import numpy as np
import soundfile as sf

import pen
from captions import timeline, webvtt
from screen import ROOT, FPS, inspect, rec709, roll

sys.path[:0] = [str(ROOT / 'source' / part) for part in ('score', 'sound')]
from record import Ensemble, play_effect, score, write_master
from orchestra import SR, band, chamber, norm, reverberate
from room import edge

OUT = ROOT / 'masters/Launch'
NAME = 'Fathoms High - Three Notes'
CUTS = ((321, 484), (545, 624), (706, 831), (906, 1053))
TITLE = sum(b - a for a, b in CUTS)
LENGTH = 24 * FPS
SPF = SR // FPS
GLINT = 15


def sound():
    source = score()
    session = Ensemble()
    foley, rate = sf.read(ROOT / 'audio/Fathoms High - effects.wav', frames=CUTS[-1][1] * SPF,
                          dtype='float32')
    if rate != SR or foley.shape != (CUTS[-1][1] * SPF, 2):
        raise ValueError('Expected original stereo effects mix')
    fx = np.zeros((LENGTH * SPF, 2), np.float32)
    mark = 0
    for a, b in CUTS:
        # Move note attacks with their corresponding pictures. Sustain and room
        # tails are performed through each join rather than spliced from the mix.
        for e in source.events:
            f = e.start * FPS
            if (a if mark else a - 60) - .001 <= f < b - .001:
                session.events.append(replace(e, start=(mark + f - a) / FPS))
            elif 507 < f < 511 and e.part == 'pf' and a == 545:
                session.events.append(replace(e, start=(mark + f - 504) / FPS))
        end = mark + b - a
        fx[mark*SPF:end*SPF] = edge(foley[a*SPF:b*SPF], .012, .018)
        mark = end

    # One more answer, up the strings of the harp. The top E-flat lights
    # the little compass rose over the i in High.
    session.play('pf', TITLE/FPS, 1.7, ['Eb2', 'Bb2', 'Eb4'], .34, pan=-.11)
    for i, pitch in enumerate((39, 46, 55, 63, 70, 75)):
        session.play('hp', (TITLE+3*i)/FPS, 1.24, pitch, .445-.026*i, pan=-.27+.087*i)
    session.play('ch', TITLE/FPS, 1.5, 75, .26, pan=.29)
    session.play('gl', (TITLE+GLINT)/FPS, 1.28, 87, .31, pan=-.23)
    dry, send = session.render(LENGTH/FPS, synth=play_effect)
    orchestra = band(dry + reverberate(send, chamber()), 26.)
    mix = orchestra * (.079 / norm(orchestra[:TITLE*SPF])) + fx
    path = OUT / (NAME+'.wav')
    write_master(edge(mix, .018, .51), path, target=-16., ceiling=-1.85)
    print(len(session.events), 'events,', len(mix), 'sample frames', flush=True)
    return path


def titles():
    # A genuine moving sky from Pavilion. The lettering and its star are
    # generated from the same pen paths used in the film, at the delivery size.
    sky = ROOT / 'work/pavilion/frames'
    first = cv2.imread(str(sky / '004302.png'), cv2.IMREAD_UNCHANGED)
    if first is None or first.dtype != np.uint16 or first.shape != (560, 1232, 3):
        raise ValueError('Missing 16-bit sky exposures')
    h, w = first.shape[:2]
    mark = pen.mark()
    width, cy = .68, .638
    ink = pen.imprint(np.zeros_like(first), mark, .5, cy, width)[:, :, 2].astype('f') / 65535
    x, y = (mark[2][-1].mean(axis=0) - np.array(mark[:2])/2) * w*width/mark[0] + [w/2, h*cy]
    yy, xx = np.indices((h,w), dtype='f')
    shade = np.clip(.90 - .30*((xx-w*.5)/(w*.5))**2 - .16*((yy-h*.47)/(h*.5))**2, .4, 1)
    shade *= 1 - .47*np.exp(-((yy-h*cy)/(h*.225))**2)
    shadow = np.roll(cv2.GaussianBlur(ink,(0,0),3.1), 3, axis=0)
    dx, dy = xx-x, yy-y
    glint = (.73*np.exp(-.5*((dx/47)**2+(dy/1.22)**2)) +
             .72*np.exp(-.5*((dy/29)**2+(dx/1.11)**2)) +
             .69*np.exp(-.5*(dx*dx+dy*dy)/156.) + .26*np.exp(-.5*(dx*dx+dy*dy)/1340.))
    for j in range(LENGTH - TITLE):
        plate = cv2.imread(str(sky / f'{4302+j:06}.png'), cv2.IMREAD_UNCHANGED)
        image = plate.astype('f') / 65535 * shade[:,:,None] * np.array([1.,.91,.83], 'f')
        reveal = np.clip(.5+(.105+j*.052-xx/w)*6,0,1)
        reveal = reveal*reveal*(3.-2*reveal)
        light = np.exp(-((j-GLINT)/(2.55 if j<GLINT else 5.1))**2)
        image *= (1.-shadow*.87*reveal)[:,:,None]
        image += (ink*reveal)[:,:,None]*(np.array([.79,.945,1.],'f')-image)
        image += (glint*light)[:,:,None]*np.array([.88,.97,1.],'f')
        frame = np.rint(np.clip(image,0,1)*65535).astype('uint16')
        ok, encoded = cv2.imencode('.png',frame,[cv2.IMWRITE_PNG_COMPRESSION,1])
        if not ok:
            raise RuntimeError('Title exposure failed')
        yield encoded.tobytes()


def cut():
    OUT.mkdir(parents=True,exist_ok=True)
    cues = timeline(journal=True)['Three Notes']
    (OUT / (NAME+'.en.vtt')).write_text(webvtt(cues),encoding='utf8',newline='\n')
    wav = sound()
    part = OUT / (NAME+'.incomplete.mp4')
    dest = OUT / (NAME+'.mp4')
    cmd = ['ffmpeg','-y','-hide_banner','-nostdin','-v','error','-xerror',*roll(),'-i',str(wav),
           '-vf',rec709(LENGTH/FPS),'-c:v','libx264','-preset','slow','-crf','14','-threads','10',
           '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
           '-profile:v','high','-g','48','-c:a','aac','-b:a','320k','-ar','48000',
           '-metadata','title=Fathoms High · Three Notes','-metadata','artist=Astra',
           '-movflags','+faststart',str(part)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        with proc.stdin as feed:
            for a,b in CUTS:
                for f in range(a,b):
                    feed.write((ROOT / 'work/picture/frames' / f'{f:06}.png').read_bytes())
            for frame in titles():
                feed.write(frame)
        if proc.wait():
            raise subprocess.CalledProcessError(proc.returncode,cmd)
    stream = inspect(part)
    v, a = stream['video'], stream['audio']
    if ((v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))!=(1232,560,'24/1',LENGTH)
            or a['channels']!=2 or int(a['sample_rate'])!=SR or abs(float(a['duration'])-LENGTH/FPS)>.001):
        raise ValueError('Check teaser length and stream formats')
    part.replace(dest)
    print(dest, dest.stat().st_size, 'bytes')


if __name__ == '__main__':
    cut()
