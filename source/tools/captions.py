"""Descriptive sound captions. Authored against the cut's global frame numbers.
An entry stops on the first silent exposure. Gaps are part of the performance.
"""
from pathlib import Path
from screen import ROOT,FPS

FEATURE=(
    (3,54,'[Metal ticks in the wind]'),
    (60,126,'[A bell rings over soft strings]'),
    (130,202,'[Harp ripples into a shimmer]'),
    (212,291,'[A bassoon bounces along\nto the patter of feet]'),
    (302,362,'[Wood creaks. Strings pluck.]'),
    (365,393,'[Ratchet whirs]'),
    (394,482,'[A brass horn calls]\n[B flat, up to G, down to F]'),
    (506,564,'[Two soft piano notes]'),
    (582,639,'[A distant whistle copies the call]'),
    (642,681,'[Bassoon stutters]'),
    (703,756,'[Bubbles gurgle. Strings rise.]'),
    (757,827,'[Clarinet carries the tune\ndown to E flat]'),
    (831,905,'[Purl, the calf, whistles back]'),
    (918,989,'[Soft shuffling and a little creak]'),
    (1002,1078,'[The tune rocks back and forth]'),
    (1094,1168,'[Purl chuckles in short whistles]'),
    (1174,1239,'[Flute and bassoon give chase]'),
    (1243,1286,'[Air draws in]'),
    (1287,1324,'[A squeaky sneeze!]'),
    (1326,1386,'[A clunk, then a soft thud]'),
    (1401,1478,'[Purl whistles a question]'),
    (1490,1527,'[Faint wind]'),
    (1532,1599,'[The question comes again, softer]'),
    (1603,1688,'[Low strings hang in the air]'),
    (1706,1755,'[Tiny squeak. A click.]'),
    (1760,1820,'[Quick, plucked notes]'),
    (1826,1885,'[A spring snaps into gear]'),
    (1887,1948,'[Pins tick faster and faster]'),
    (1952,2011,'[Bellows wheeze under the strings]'),
    (2013,2097,'[A bank of horns takes up\nthe three-note call]'),
    (2111,2182,'[Pedals clack in rhythm]'),
    (2189,2277,'[Purl sings above the brass]'),
    (2289,2337,'[Wind rushes past]'),
    (2344,2398,'[Tiny bells pass overhead]'),
    (2400,2479,'[The horns call higher each time]'),
    (2499,2560,'[One last note rings out]'),
    (2610,2659,'[Only the wind]'),
    (2670,2726,'[A hesitant piano phrase]'),
    (2732,2768,'[Purl sighs]'),
    (2770,2839,'[Feathers brush. Wood creaks.]'),
    (2840,2884,'[A soft chime]'),
    (2890,2965,'[Almost a whisper now]\n[B flat, G, F]'),
    (3025,3106,'[A deep voice answers on E flat]'),
    (3119,3147,'[Purl chirps]'),
    (3148,3246,'[The low voice sings all four notes]'),
    (3254,3365,'[Strings swell beneath a long,\nresonant hum]'),
    (3376,3444,'[Purl whistles up the scale]'),
    (3446,3505,'[Cymbal crash. Soaring strings.]'),
    (3509,3594,'[The high voice flies over\na sweep of violins]'),
    (3600,3684,'[A soft roar gathers underneath]'),
    (3693,3756,'[Tiny wings whir]'),
    (3765,3841,'[The deep voice rolls down the scale]'),
    (3844,3918,'[Purl answers high above]'),
    (3924,3990,'[Wind and strings race together]'),
    (3996,4075,'[Brass and bells come tumbling in]'),
    (4100,4177,'[The orchestra falls away to piano]'),
    (4180,4242,'[Two tender whistles]'),
    (4251,4301,'[A bubble quivers]'),
    (4304,4360,'[A bright ping rings on]'),
    (4370,4444,'[A rustle. A quiet breath.]'),
    (4451,4513,'[Harp and strings climb]'),
    (4518,4580,'[The call returns a tone higher]'),
    (4582,4667,'[Purl sings over the full orchestra]'),
    (4683,4767,'[A deeper harmony joins in]'),
    (4772,4852,'[Brass swells. A shower of bells.]'),
    (4856,4904,'[A chime dies away]'),
    (4908,4965,'[One last call from the tower]'),
    (4976,5050,'[High and low voices answer together]'),
    (5054,5100,'[The wind fades]'),
)

POSTAL=(
    (6205,6246,'[Two tram bells ring]'),
    (6250,6326,'[Wheels turn to a skipping tune]'),
    (6330,6377,'[Wheels slow. Two more dings.]'),
    (6380,6419,'[Paper rustles]'),
    (6420,6472,'[A questioning squeak repeats]'),
    (6476,6510,'[A tiny chime]'),
    (6513,6572,'[Pleats snap open and flutter]'),
    (6576,6651,'[Flute and clarinet catch the wind]'),
    (6696,6725,'[A quick chirrup]'),
    (6727,6785,'[A flurry of wings, then piano]'),
    (6808,6833,'[Wax cracks]'),
    (6834,6899,'[Paper slides. Bells ring.]'),
)

TIMES={
    'Fathoms High':(0,5104,FEATURE),
    'Special Delivery':(6200,6914,POSTAL),
    'Wingbeat':(6000,6144,(
        (6000,6067,'[Little gears click to a quick tune]'),
        (6069,6134,'[Brass wings beat under bright bells]'))),
    'Pavilion':(4302,4518,(
        (4302,4383,'[Piano and harp trade notes]'),
        (4389,4483,'[Harp rises above soft strings]'),
        (4483,4514,'[A bright bell rings]'))),
}


INVITATION = (
    (0, 42, '[Wood creaks. Strings pluck.]'),
    (44, 72, '[Ratchet whirs]'),
    (73, 161, '[A brass horn calls\nB flat, up to G, down to F]'),
    (165, 198, '[Two soft piano notes]'),
    (200, 241, '[A whistle copies the call]'),
    (243, 290, '[Bubbles gurgle. Strings rise.]'),
    (292, 367, '[A clarinet finishes the tune]'),
    (375, 440, '[Soft shuffling and a little creak]'),
    (442, 512, '[Horn and ocarina sing together]'),
    (514, 573, '[A shimmer of harp and bells]'),
)


def timeline(*,journal=False):
    result={}
    tracks=TIMES.copy()
    if journal:
        tracks['Three Notes']=(0,24*FPS,INVITATION)
    for name,(zero,limit,track) in tracks.items():
        end=zero
        result[name]=[]
        for a,b,line in track:
            rows=line.splitlines()
            if a<end or b>limit or b-a<FPS or len(rows)>2 or max(map(len,rows))>40:
                raise ValueError((name,a,b,line))
            if len(line)*FPS/(b-a)>17.:
                raise ValueError(f'Too fast at {a} {line}')
            result[name].append([round((a-zero)/FPS,6),round((b-zero)/FPS,6),line])
            end=b
    return result


def timestamp(t):
    minutes,ms=divmod(round(t*1000),60000)
    return f'{minutes//60:02}:{minutes%60:02}:{ms//1000:02}.{ms%1000:03}'


def webvtt(lines):
    items=[f'{timestamp(a)} --> {timestamp(b)}\n{text}' for a,b,text in lines]
    return 'WEBVTT\n\n'+'\n\n'.join(items)+'\n'


def export(folder):
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    tracks=timeline()
    for title,lines in tracks.items():
        (folder/(title+'.en.vtt')).write_text(webvtt(lines),encoding='utf8',newline='\n')
        print(title,len(lines),'cues',flush=True)
    return tracks


if __name__=='__main__':
    export(ROOT/'screening/Captions')
