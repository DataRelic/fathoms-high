"""Print a synchronized 48 kHz session with dry desk groups and one stereo return.
The performance CSV is also the lamp, key, breath and star cue sheet for Blender.
"""
from dataclasses import asdict
import csv
import json
import mido

from book import *
import first_light
import full_steam
import high_tide

AUDIO = ROOT/'audio'
STEMS = AUDIO/'stems'
GROUPS = {
    '01 Strings': 'vn vn2 va vc db solo at ct vt',
    '02 Short strings': 'vp ap cp bp vs as cs bs',
    '03 Woodwind': 'bn bn. cl cl. ob ob. fl fl. oc mouth',
    '04 Brass': 'hn hn. tb tp tu tu.',
    '05 Keys and harp': 'pf hp mr',
    '06 Glass and bells': 'gl ch bell glass',
    '07 Skins and metal': ' '.join(percussion.SOUNDS),
    '08 The lighthouse': 'pipe',
    '09 The calf': 'child',
    '10 The deep': 'mother',
}
GM = {'vn':48,'vn2':48,'va':48,'vc':48,'db':43,'solo':40,'at':44,'vt':44,'ct':44,
      'vp':45,'ap':45,'cp':45,'bp':45,'vs':48,'as':48,'cs':48,'bs':48,'hp':46,'pf':0,
      'mr':12,'gl':9,'oc':79,'ch':8,'glass':98,'bell':14,'bn':70,'cl':71,'ob':68,'fl':73,
      'mouth':22,'hn':60,'tb':57,'tp':56,'tu':58,'pipe':20,'child':79,'mother':53}
KIT = {'thum':35,'boom':36,'tap':37,'march':38,'roll':40,'triangle':81,'click':76,'tick':75,
       'ratchet':58,'rattle':73,'spray':84,'stars':84,'fall':84,'wave':49,'tide':49,
       'foam':51,'crash':57,'shaker':70,'sand':69,'jingle':54,'jangle':54,'skin':64,'rim':65,
       'kettle':43,'rumble':41}


def score():
    s = Book()
    first_light.write(s)
    full_steam.write(s)
    high_tide.write(s)
    return s


def write_events(s):
    path = AUDIO/'performance.csv'
    rows = []
    cues = []
    for e in sorted(s.events,key=lambda v:v.start):
        bar,u = position(e.start*FPS)
        row = {'frame':round(e.start*FPS,4),'bar':bar,'eighth':round(u,4),**asdict(e)}
        rows.append(row)
        if e.tag or e.part in ('gl','ch','bell','hp','click','kettle','skin','mr','ratchet','march','spray','boom'):
            cues.append([round(e.start*FPS,4),round(e.length*FPS,4),e.part,e.pitch,round(e.dyn,5),e.tag])
    with path.open('w',newline='') as fp:
        w = csv.DictWriter(fp,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    (AUDIO/'cues.json').write_text(json.dumps(cues,indent=None,separators=(',',':')))
    print(len(s.events),'notes and strokes,',len(cues),'animation cues')


def midi(s):
    """A tempo map and a track for each player, for re-orchestration.
    The custom voices are represented by their concert pitches.
    """
    mf = mido.MidiFile(type=1,ticks_per_beat=960)
    conductor = mf.add_track('Fathoms High | Astra')
    conductor.append(mido.MetaMessage('time_signature',numerator=6,denominator=8,clocks_per_click=36))
    i=0
    for movement,bars in MOVEMENTS:
        for j,n in enumerate(bars):
            conductor.append(mido.MetaMessage('set_tempo',tempo=round(n*1e6/(FPS*3)),time=2880 if i else 0))
            if j==0:
                conductor.append(mido.MetaMessage('marker',text=movement))
            i+=1
    conductor.append(mido.MetaMessage('end_of_track',time=2880))
    def pulse(seconds):
        b,u = position(seconds*FPS)
        return max(0,round(((b-1)*6+u)*480))
    roster = sorted({e.part for e in s.events})
    channels = [c for c in range(16) if c!=9]
    for i,part in enumerate(roster):
        track=mf.add_track(part)
        perc = part in KIT
        channel = 9 if perc else channels[i%len(channels)]
        track.append(mido.MetaMessage('midi_port',port=i//len(channels)))
        if not perc:
            track.append(mido.Message('program_change',program=GM[part.rstrip('.')],channel=channel))
        data=[]
        for e in s.events:
            if e.part!=part:
                continue
            n = KIT[part] if perc else round(e.pitch)
            start,end = pulse(e.start+e.delay),pulse(e.start+e.delay+e.length)
            data.append((start,1,n,int(np.clip(127*e.dyn,1,127))))
            data.append((max(start+1,end),0,n,0))
        prev=0
        for t,on,n,v in sorted(data):
            track.append(mido.Message('note_on' if on else 'note_off',note=n,velocity=v,channel=channel,time=t-prev))
            prev=t
    mf.save(AUDIO/'Fathoms High.mid')


def print_session(s):
    STEMS.mkdir(exist_ok=True,parents=True)
    active = {e.part for e in s.events}
    listed = [part for group in GROUPS.values() for part in group.split()]
    assert len(listed)==len(set(listed)) and active.issubset(listed),active-set(listed)
    total = np.zeros((frames(SECONDS),2),np.float32)
    effects = np.zeros_like(total)
    for label,group in GROUPS.items():
        print(label,flush=True)
        dry,send = s.render(SECONDS,set(group.split()),synth=play_effect)
        sf.write(STEMS/(label+'.wav'),dry,SR,subtype='FLOAT')
        total+=dry
        effects+=send
        del dry,send
    print('Room',flush=True)
    wet=reverberate(effects,chamber())
    sf.write(STEMS/'11 Lantern room.wav',wet,SR,subtype='FLOAT')
    total+=wet
    return total


def sum_stems():
    total = np.zeros((frames(SECONDS),2),np.float32)
    for label in [*GROUPS,'11 Lantern room']:
        a,sr = sf.read(STEMS/(label+'.wav'),dtype='float32')
        assert sr==SR and a.shape==total.shape
        total += a
    return total


def ride(x):
    # Preserve air between phrases and make room for wind and foley.
    moves = [(1,2.7),(4,2.5),(8,2.3),(9,.6),(10,1.7),(12,2.8),(15,2.4),(18,1.65),
             (25,1.46),(31,.84),(33,2.34),(39,2.48),(42,1.96),(47,.4),(50,-.63),
             (54,-.78),(56,-.82),(58,.62),(62,.29),(64,-.66),(66,2.8),(69,3.1),
             (72,2.59),(73,-.58),(76,-.95),(77,1.),(81,.6),(87,.83),(89,-.38),
             (91,.8),(96,1.1),(97,2.5),(101,2.41),(104,1.43),(105,-.2),(108,.12),
             (109,-.54),(111,.4),(112,.3),(113,1.74),(114,1.23),(116,1.25)]
    p = [frames(tick(b)) for b,_ in moves]
    v = [gain(db) for _,db in moves]
    x = band(x,26.,order=2)
    x *= np.interp(np.arange(len(x)),p,v).astype('float32')[:,None]
    x[-frames(.7):] *= np.linspace(1.,0.,frames(.7),dtype='float32')[:,None]
    return x


def write_master(x,path,target=-17.,ceiling=-1.65):
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    raw = meter.integrated_loudness(x)
    # Oversampled measurement in overlapping windows avoids allocating a 4x master.
    tp = max(abs(soxr.resample(x[max(0,i-100):i+SR*4+100],SR,SR*4)).max()
             for i in range(0,len(x),SR*4))
    advance = min(gain(target-raw),gain(ceiling)/tp)
    print(f'{path.name}: {raw+20*np.log10(advance):.2f} LUFS, {20*np.log10(tp*advance):.2f} dBTP')
    sf.write(path,x*advance,SR,subtype='PCM_24')
    return float(20*np.log10(advance))


if __name__=='__main__':
    AUDIO.mkdir(exist_ok=True)
    session=score()
    write_events(session)
    midi(session)
    if '--cues' not in sys.argv:
        x = sum_stems() if '--remix' in sys.argv else print_session(session)
        write_master(ride(x),AUDIO/'Fathoms High - score.wav')
