"""Fly a test camera through the distant lights. The harp comes forward
in this variation with woodwind and a little bowed string beneath it.
"""
import sys
from pathlib import Path
import json
import argparse
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/name) for name in ('sound','score','post','')]
from room import *
from air import Sky,lens,normalized
from grade import process
from record import write_master,score,Ensemble,play_effect
from dataclasses import replace
from atmosphere import smooth
from scipy.interpolate import CubicSpline
from printing import save_rgb

AUDIO=ROOT/'audio/Studies'
FIRST=4302
END=4518
CUES=json.loads((ROOT/'audio/cues.json').read_text())


def tracks():
    # Three bars of the farewell, re-seated for the sky.
    recital=Ensemble()
    seat={'hp':1.3,'pf':1.3,'ch':.773,'glass':.773,'cl':.883,
          'vn':.27,'vn2':.27,'va':.27,'vc':.27,'db':.27,'solo':.27}
    for e in score().events:
        if e.part not in seat or e.start>=(4458-.15)/24 or (e.start+e.length+3.)<FIRST/24:continue
        length=min(e.length,max(.05,(4480/24)-e.start)) if e.part in ('vc','db','vn','vn2','va') else e.length
        recital.events.append(replace(e,start=e.start-FIRST/24,length=length,db=e.db+20*np.log10(seat[e.part])))
    def play(part,f,pitch,n,dyn,pan,**kw):
        recital.play(part,(f-FIRST)/24,n/24,pitch,dyn,pan=pan,**kw)
    # The lights still answer each of the eleven plucks of this bar.
    # The last veil changes colour here. Settle in F major as it clears.
    third=69
    land=4483
    final=[41,60,third,72,77,84]
    rise=[43,52,58,62,67]
    for j,pitch in enumerate(rise):
        f=4458+5*j
        play('hp',f,pitch,min(19,land-f+2),.455-.018*j,-.36+.093*j)
    for j,pitch in enumerate(final):
        play('hp',land+5*j,pitch,39,[.471,.405,.376,.318,.275,.237][j],.17-.082*j)
    for part,pan,pitch in [('vc',.16,48),('va',-.13,52),('vn',-.39,58)]:
        play(part,4456,pitch,land-4458,.237,pan,db=-8)
    for part,pitch in [('vc',53),('va',60),('vn',third)]:
        play(part,land-2,pitch,20,.254,{'vc':.17,'va':.05,'vn':-.2}[part],db=-7)
    for j,p in enumerate([74,72,70,64]):
        a=4458+(land-4458)*[0,.34,.60,.8][j]
        b=4458+(land-4458)*[.34,.6,.8,1.][j]
        play('cl',a,p,b-a,.409-j*.029,.149,legato=True)
        play('solo',a,p,b-a,.45-j*.021,-.23,legato=True,db=-12.)
    play('cl',land,65,20,.38,.14,legato=True)
    play('pf',land,['F2','C3','F4'],34,.316,-.134,db=-2.7)
    play('ch',land+.24,77,33,.256,.31,db=-6.4)
    play('gl',land+4.,84,36,.26,-.26,db=-6.7)
    original=[t-FIRST for t,_,p,*_ in CUES if FIRST<=t<END and p=='hp']
    arranged=[e.start*24 for e in recital.events if e.part=='hp' and 0<=e.start*24<END-FIRST]
    if not np.allclose(sorted(original),sorted(arranged),atol=.001):
        raise ValueError('Harp and light drifted apart')
    dry,_=recital.render((END-FIRST)/24,synth=play_effect)
    mix=dry+.421*reverberate(dry,chamber(2.66,4318))
    AUDIO.mkdir(exist_ok=True,parents=True)
    write_master(edge(mix,.197,.832),AUDIO/'Pavilion - score.wav',-18.)


move=CubicSpline([0.,.249,.5,.78,1.],
    [(21.,-4.,49.,-.663,.763,.154,.03),(30.,80.,68.,-.666,.793,.191,.083),
     (24.,176.,84.,-.717,.696,.211,-.094),(-31.,291.,112.,-.711,.684,.107,-.158),
     (-137.,383.,118.,-.413,.891,-.097,.029)],bc_type='natural')


def weather(f):
    q=(f-FIRST)/(END-FIRST-1)
    state=move(q)
    loc=state[:3]
    at=loc+state[3:6]
    harp=sum(np.exp(-((f-t)/3.7)**2) for t,_,p,*_ in CUES if p=='hp' and abs(f-t)<23.)
    c=lens(loc,at,17.651+.983*np.cos(q*pi*2.),state[6])
    crown=.467+.113*harp-.079*smooth(.427,.798,q)
    sky=dict(crown=(crown,.37+.27*np.sin(8.3*q),.72*harp,.38*q),lunar=tuple(normalized((-.618,.759,.252))),
          solar=tuple(normalized((-.227,.977,-.079))),rose=.127+.101*np.sin(q*pi),
          silk=.648,night=.971)
    return c,sky,189.73+9.*q


def render(daily,width):
    sky=Sky(width,width*5//11)
    output=ROOT/'work'/('pavilion_checks' if daily else 'pavilion')/'frames'
    for f in (range(FIRST,END,19) if daily else range(FIRST,END)):
        dest=output/f'{f:06d}.png'
        meta,w,t=weather(f)
        print('LIGHT',f,flush=True)
        cin=weather(f-.193)[0]
        cout=weather(f+.193)[0]
        air=sky.render(meta,t,samples=3 if daily else 13,quality=2.41 if daily else 4.87,lift=-1.876,
                       changes=w,shutter=dict(early=cin,late=cout,width=.386))[0]
        rgb=process(air,-.693+.16*smooth(4361,4441,f),1.03,1.188,grain=.417,seed=f)
        save_rgb(dest,np.rint(rgb*65535.).astype(np.uint16))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--size',type=int,default=1232)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--strip',action='store_true')
    mode.add_argument('--mix-only',action='store_true')
    args=p.parse_args()
    if args.size%22 or args.size<88:
        p.error('Use a multiple of 22 for an even 11:5 frame')
    tracks()
    if not args.mix_only:
        render(args.strip,args.size)
