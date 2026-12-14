"""Fathoms High. Mix the private screening soundtrack locally at 48 kHz.
The desk prints include the acoustic return specific to each family of sounds.
Like the score tracks, all WAVs have their first sample at exposure zero.
"""
from dataclasses import dataclass
from typing import Callable
import argparse
import csv
import json
import os

from room import ROOT,SR,FRAMES,FPS,Room,sf,np,gain,level,edge,band
from record import write_master
from tide import SECONDS
import wind
import machines
import felt
import performers
import droplets
import rushes
import rail
import ocean
import voyage
import north

AUDIO=ROOT/'audio'
FOLEY=AUDIO/'foley'
MUSIC=AUDIO/'Fathoms High - score.wav'
MASTER=AUDIO/'Fathoms High - soundtrack.wav'
SIZE=int(FRAMES*(SR//FPS))


@dataclass(frozen=True)
class Stem:
    name:str
    seed:int
    decay:float
    actions:tuple[Callable,...]
    trim:float=0.

    @property
    def wave(self):
        return FOLEY/(self.name+'.wav')

    @property
    def marks(self):
        return FOLEY/(self.name+'.csv')

    def bounce(self):
        print('RECORD',self.name,flush=True)
        room=Room(seed=self.seed)
        for action in self.actions:
            action(room)
        fx=room.render(self.decay,self.seed+39)
        fx=band(fx,32.,order=2)
        fx=edge(fx,.103,.852)
        if not np.isfinite(fx).all() or not np.any(fx):
            raise ValueError(self.name+' failed to print')
        tmp=self.wave.with_suffix('.incomplete.wav')
        sf.write(tmp,fx,SR,subtype='FLOAT')
        os.replace(tmp,self.wave)
        with self.marks.open('w',encoding='utf-8',newline='') as file:
            table=csv.writer(file)
            table.writerow(('frame','duration_frames','event','spot_dbfs'))
            table.writerows(sorted(room.marks))
        print('WRAP',self.name,len(room.marks),'marks',f'{20*np.log10(level(fx)):.2f} dB',flush=True)


DESKS=(
    Stem('01 Wind in the rigging',213,1.54,(wind.wind,)),
    Stem('02 Feet and valves',7539,1.37,(felt.board,),1.63),
    Stem('03 The watch',3173,1.317,(machines.clock,)),
    Stem('04 The works',15273,1.76,(machines.works,),2.68),
    Stem('05 Wool and feathers',382,1.23,(performers.mime,performers.together),1.73),
    Stem('06 Close voices',917,1.36,(performers.breathing,),1.25),
    Stem('07 The sneeze',7539,1.23,(droplets.sneeze,),1.56),
    Stem('08 Over the roofs',882,1.37,(rushes.signals,rushes.racing,rail.crossings),3.44),
    Stem('09 The sea',882,1.47,(ocean.dive,ocean.playing,ocean.hailing),1.72),
    Stem('10 The current',882,1.391,(voyage.found,voyage.flotilla,voyage.updraft),2.78),
    Stem('11 True north',882,1.447,(north.parcel,north.migration,north.compass,north.one_last_watch),1.23),
)


def read(path):
    data,sr=sf.read(path,dtype='float32',always_2d=True)
    if data.shape!=(SIZE,2) or sr!=SR or not np.isfinite(data).all():
        raise ValueError(f'Expected {SIZE} stereo frames at {SR} Hz in {path}')
    return data


def mix():
    original=read(MUSIC)
    effects=np.zeros_like(original)
    faders={}
    for stem in DESKS:
        effects+=read(stem.wave)*gain(stem.trim)
        faders[stem.name]=stem.trim
    # Store the linear premix as well. Its sum with the 24-bit music master
    # is the exact input to a single final gain change, with no compression.
    sf.write(AUDIO/'Fathoms High - effects.wav',effects,SR,subtype='FLOAT')
    full=original+effects
    tmp=MASTER.with_suffix('.incomplete.wav')
    adjustment=write_master(full,tmp,target=-16.94,ceiling=-1.71)
    os.replace(tmp,MASTER)
    notes=dict(song=MUSIC.name,fx=faders,track=MASTER.name,final_gain_db=adjustment,
               fps=FPS,sample_rate=SR,seconds=SECONDS)
    (FOLEY/'mix.json').write_text(json.dumps(notes,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--desks',nargs='+',type=int,help='Re-record by desk number, then mix')
    group.add_argument('--remix',action='store_true',help='Mix existing recordings only')
    parser.add_argument('--record-only',action='store_true',help='Leave the screening mix untouched')
    options=parser.parse_args()
    FOLEY.mkdir(exist_ok=True,parents=True)
    if options.remix and options.record_only:
        parser.error('Select recording or mixing')
    if not options.remix:
        selection=options.desks or range(1,len(DESKS)+1)
        for number in selection:
            if not 1<=number<=len(DESKS):
                parser.error('Invalid desk number')
            DESKS[number-1].bounce()
    if not options.record_only:
        mix()
