"""The carriage, the folded wings and the ticket. Three acoustic spaces around a
single uninterrupted piece of music. All cues are in the postmistress's clock.
"""
import os
import csv
import json
from room import *
from field import attached,route,close
from rail import chime,rolling
from railway import PLATFORM
from delivery import ORIGIN,END,DURATION
from wind import undercurrent
from felt import brush,flap,knock
from performers import sigh,pipes
from rushes import rush,glint,dew
from record import write_master

DESK=ROOT/'audio'/'Special Delivery'
NAME='Special Delivery'


def vellum(rng,duration=.357,formant=1.,drag=1.):
    """A broad flap, little buckling transients and the top layer of fibres."""
    t=timebase(duration)
    u=t/duration
    air=rustle(t,rng,328*formant,1654*formant,65.)
    grit=rustle(t,rng,1471*formant,7211*formant,232.)
    sharp=rustle(t,rng,6197,13209,351.)
    x=.37*air+.291*grit+.048*sharp
    for _ in range(int(7+duration*41*drag)):
        where=duration*rng.uniform(.041,.936)
        i=frames(where)
        tau=t[:min(len(t)-i,frames(.047))]
        k=rng.uniform(.687,1.571)*formant
        crack=ring(tau,712*k,.00307)+ring(tau,2048*k,.0041,.731)+ring(tau,4943*k,.00217,.414)
        crack+=np.exp(-tau/.0036)*grit[i:i+len(tau)]*.517
        x[i:i+len(tau)]+=crack*rng.uniform(.472,3.26)*drag
    s=(np.sin(pi*u)**.94)*(.753+.249*np.cos(TAU*u*2.07))
    return edge(x*s,.016,.037)


def wax(rng):
    t=timebase(.173)
    dry=rustle(t,rng,240,3114,360.)
    x=ring(t,422.,.017)+ring(t,1495.,.011,.31)+.581*dry*np.exp(-t/.0113)
    u=np.maximum(0.,t-.0078)
    x+=ring(u,743,.008,.542)+dry*np.exp(-u/.00431)*.3*(u>0)
    return edge(x,.00043,.033)


def town(room):
    rng=room.rng
    rail=attached(91,'post_00_01')
    rolling(room,rail,6200.,6380.,-36.71)
    for strike in PLATFORM:
        chime(room,attached(91,f'gong_{strike.end}'),strike.at,strike.pitch,-30.57,.273)
    # The motor coasts into a quiet platform. The return is heard through wood.
    room.put(6355.,rush(rng,.807,.74,.42,.022),-40.6,-.281,.27,label='platform')
    room.put(6367.1,knock(rng,.717),-39.42,-.173,.22,label='wooden buffer')
    room.put(6417.,knock(rng,.88),-43.21,.061,.181,label='pull away')
    for number,start,end,db in ((92,6418.,6500.,-45.74),(93,6500.,6580.,-42.56)):
        rolling(room,attached(number,'post_00_01'),start,end,db)
    for f,s in ((6220.,-1),(6271.,1),(6315.,1),(6351.,1),(6471.,-1),(6521.,-1)):
        room.put(f-4.7,rush(rng,.389,1.78,reeds=.065),-46.23 if f<6410 else -48.53,
                 [(0.,-.82*s),(.504,.0),(1.,.82*s)],.246,label='platform light')


def sorting(room):
    rng=room.rng
    dot=attached(92,'dot')
    paper=attached(92,'letter')
    for f,db,dur in ((6377.,-39.,.612),(6394.,-40.,.28),(6401.,-42.,.397),
                     (6412.,-41.3,.179),(6446.,-42.13,.27),(6458.,-40.81,.446),
                     (6472.,-41.,.314),(6480.,-37.81,.414),(6492.,-44.,.312)):
        paper.put(room,f,vellum(rng,dur,1.09,.558),db-4.58,'turn paper',.126)
    for f,dur in ((6385.,.137),(6396.,.17),(6417.,.263),(6450.,.168)):
        dot.put(room,f,sigh(rng,dur,1.617,True),-44.56,'whiskers',.163)
    for f,dur in ((6406.,.372),(6417.3,.347),(6434.,.287),(6455.,.358),(6473.,.278)):
        dot.put(room,f,brush(rng,dur,1.467),-41.41,'hat',.11)
    for f,notes,dur,db in ((6420.,[76.8,86.8,84.9],.229,-34.73),
                           (6455.7,[80.,81.9,79.7],.148,-40.04),
                           (6460.7,[79.,84.,86.],.237,-36.29)):
        # An upward question and a tiny two-syllable answer.
        y=pipes(rng,dur,((0.,notes[0]),(.47,notes[1]),(1.,notes[2])),.586)
        dot.put(room,f,y,db,'Dot',.175)
    dot.put(room,6476.79,glint(rng,1864.66,.164,-.121),-37.48,'wink',.188)
    dot.put(room,6477.2,hinge(rng,1.44),-45.91,'eyelid',.07)
    dot=attached(93,'dot')
    dot.put(room,6502.,sigh(rng,.392,1.331,True),-40.49,'draw breath',.194)
    dot.put(room,6508.,sigh(rng,.756,1.537),-35.61,'blow',.22)
    for f in (6534.56,6541.,6546.5):
        dot.put(room,f-3.,flap(rng,.25,1.22),-46.14,'wave goodbye',.164)


def postbag(room):
    rng=room.rng
    air=attached(93,'letter')
    air.put(room,6508.41,vellum(rng,.281,.746),-34.16,'take off',.186)
    air.put(room,6513.8,vellum(rng,.882,1.138,1.19),-39.71,'concertina',.175)
    for j in range(10):
        at=6517.8+j*1.241
        room.put(at,hinge(rng,1.113+j*.029),-46.+.361*j,(-1)**j*.337,.126,label='pleat')
    for n,vol in ((93,-38.66),(94,-40.36),(95,-39.)):
        chart=route(n)
        speed=np.gradient(chart['pleat'])
        for i in dsp.find_peaks(abs(speed),height=.138,distance=4)[0]:
            at=chart['frame'][i]
            if 6593.<at<6599. and n==94:
                continue
            ratio=rng.uniform(.917,1.16)
            change=2.1 if speed[i]>0 else -1.42
            for side,label in ((-1,'near_tip'),(1,'far_tip')):
                wing=attached(n,label)
                wing.put(room,at-2.34+side*.116,sail(rng,.203,1.297*ratio),
                         vol+change-7.32,'folded wing',.197,spread=1.73)
            attached(n,'letter').put(room,at-.817,vellum(rng,.113,ratio,.469),
                                     vol-12.57,'fold',.133)
    for j,flight in close(94,'airmail',8):
        at=flight.frame[flight.distance.argmin()]
        flight.put(room,at-6.4,rush(rng,.57,1.09+1.41*rng.random(),.47,.046),
                   -42.91-5.3*np.log2(1.+flight.distance.min()),'the flight',.321,depth=1.27)
    room.put(6676.4,rush(rng,1.84,.714,.53,.061),-37.8,
             [(0.,.44),(.456,-.32),(1.,-.82)],.29,label='round the tower')
    room.put(6702.,flap(rng,.51,.872),-44.1,-.428,.39,label='Pip')
    attached(94,'pip').put(room,6698.34,pipes(rng,.32,((0.,74.),(.253,82.1),(1.,80.13)),.327),
                            -41.78,'Pip calls out',.387)
    room.put(6712.5,rush(rng,1.741,.841,.519,.171),-38.48,
             [(0.,-.83),(.64,.44),(1.,.64)],.389,label='air mail')
    room.put(6781.24,vellum(rng,.576,.831,1.13),-41.78,.133,.182,label='close pleats')


def open_letter(room):
    rng=room.rng
    seal=attached(95,'seal')
    card=attached(95,'ticket')
    seal.put(room,6808.7,wax(rng),-36.13,'wax',.233)
    seal.put(room,6809.,vellum(rng,.568,1.04,.77),-39.43,'unseal',.287)
    seal.put(room,6822.6,vellum(rng,.228,.777),-39.62,'settle',.286)
    card.put(room,6826.3,vellum(rng,.99,1.,.413),-41.11,'slip',.146)
    card.put(room,6838.71,vellum(rng,.416,.867,.922),-41.21,'stub',.182)
    card.put(room,6842.4,rush(rng,1.26,1.739,.44,.029),-42.12,'ticket',.241)
    for f,pitch,x in ((6829.61,'Bb5',-.38),(6837.1,'G6',.376),(6858.41,'F6',.56),
                      (6871.9,'Eb6',-.631)):
        dew(room,f,freq(note(pitch)),x,-44.71,4,6.72,.263)
    room.put(6872.,glint(rng,freq(note('G6')),.447),-44.2,-.431,.53,label='catch the light')


def air(room):
    rng=room.rng
    bed=np.stack([undercurrent(rng,DURATION,.876),undercurrent(rng,DURATION,.921)],axis=1)
    u=ORIGIN+np.arange(len(bed))*FPS/SR
    k=np.interp(u,[6200,6228,6290,6369,6389,6432,6498,6533,6579,6600,6656,6703,6726,
                  6745,6766,6793,6846,6892,6914],
                  [-81,-45,-44,-49,-56,-61,-54,-52,-42,-40,-46,-45,-38,-46,-54,-56,-52,-61,-92])
    room.put(ORIGIN,edge(bed*10.**(k[:,None]/20),.18,.32),-39.57,send=0.,label='soft air')


def record():
    combined=np.zeros((int((END-ORIGIN)*SR/FPS),2),dtype=np.float32)
    actions=[]
    # Hold pre-fader returns for the Blender edit. These trims also
    # drive the channel faders in the saved Video Sequencer session.
    sources=(('West line',9014,town,1.277,2.84),('Dot',7614,sorting,.92,1.23),
             ('The post',922,postbag,1.383,2.38),('Admission',7119,open_letter,1.769,1.65),
             ('Updraft',441,air,1.26,2.1))
    (DESK/'foley').mkdir(exist_ok=True)
    for name,seed,sound,decay,trim in sources:
        room=Room(ORIGIN,END,seed)
        sound(room)
        cue=edge(room.render(decay,seed=seed+91),.031,.488)
        combined+=cue*10.**(trim/20.)
        sf.write(DESK/'foley'/(name+'.wav'),cue,SR,subtype='FLOAT')
        actions.extend((*s,name) for s in room.marks)
    with (DESK/'foley'/'Cues.csv').open('w',encoding='utf8',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(('frame','duration_frames','sound','level_db','desk'))
        writer.writerows(sorted(actions))
    print(len(actions),'sounds')
    sf.write(DESK/(NAME+' - effects.wav'),combined,SR,subtype='FLOAT')
    path=DESK/(NAME+' - score.wav')
    music,rate=sf.read(path,dtype='float32')
    assert music.shape==combined.shape and rate==SR
    master=DESK/(NAME+' - soundtrack.wav')
    tmp=master.with_suffix('.incomplete.wav')
    adjust=write_master(music+combined,tmp,target=-17.21,ceiling=-1.74)
    os.replace(tmp,master)
    info=dict(song=path.name,fx={n:trim for n,*_,trim in sources},track=master.name,final_gain_db=adjust,
              fps=FPS,sample_rate=SR,seconds=DURATION)
    (DESK/'foley'/'mix.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    record()
