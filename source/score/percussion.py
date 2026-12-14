"""The percussion bench. All recordings are CC0 from the two local Versilian banks."""
from orchestra import *

P = 'VSCO-2-CE/Percussion/'
I = 'VCSL/Idiophones/Struck Idiophones/'
M = 'VCSL/Membranophones/Struck Membranophones/'
# The time offset in these entries is measured to the arrival, not the start of the roll.
SOUNDS = {
    'thum': (P+'BDrumNewhit_v4_rr{rr}_Sum',.026,2.,-.08,29,4400),
    'boom': (P+'BDrumNewhit_v6_rr{rr}_Sum',.024,2.2,.12,27,7600),
    'tap': (P+'Snare2-taps_v2_rr{rr}_Sum',.013,-4.6,.32,105,12300),
    'march': (P+'Snare2-HitSN_v3_rr{rr}_Sum',.018,-2.8,.34,106,12400),
    'roll': (P+'Snare2-rollSN_v3_rr1_Sum',0,-3.,.34,120,11000),
    'triangle': (P+'Triangle3-Hit_v1_rr{rr}_Sum',.013,-7.,-.49,360,16300),
    'click': (I+'Woodblock/wood_click_pp_rr{rr}',.016,-2.,.09,170,9300),
    'tick': (P+'Claves1_Hit_v1_rr{rr}_Sum',.007,-4.,-.14,330,10900),
    'ratchet': (P+'Ratchet1-Crank_v1_rr{rr}_Sum',.018,-1.,-.19,96,7900),
    'rattle': (P+'Ratchet1-Fast_v1_rr1_Sum',.008,-4.,.22,140,10100),
    'spray': (I+'Bell Tree/Stroke/BellTree_Stroke_6_Mid',.324,-6.,.34,220,15900),
    'stars': (I+'Bell Tree/Stroke/BellTree_Stroke_4_Mid',.73,-6.8,-.35,270,16500),
    'fall': (I+'Bell Tree/Stroke/BellTree_Stroke_10_Mid',1.09,-6.,.48,250,15900),
    'wave': (I+'Suspended Cymbal 1/susCymb1_cresc_1.5s',1.26,-5.,.4,260,15800),
    'tide': (I+'Suspended Cymbal 1/susCymb1_cresc_4s',3.535,-5.5,-.33,163,16000),
    'foam': (I+'Suspended Cymbal 1/susCymb1_hit_pp1',.04,-6.,.27,220,15000),
    'crash': (I+'Clash Cymbals 1/cymbal_crash1_mf2',.031,-4.8,-.33,165,15600),
    'shaker': (I+'Shaker, Small/Mid_ShakerLowFaster_Down_rr{rr}',.024,-6.1,-.43,260,14500),
    'sand': (I+'Shaker, Small/Mid_ShakerHighFaster_Up_rr{rr}',.023,-6.6,-.4,290,12400),
    'jingle': (I+'Tambourine 1/Tamb1_Hit_v1_rr1_Mid',.061,-5.4,.43,260,13700),
    'jangle': (I+'Tambourine 1/Tamb1_Shake_rr{rr}_Mid',.045,-5.7,.41,187,14200),
    'skin': (M+'Frame Drum/HDrumL_Hit_v2_rr{rr}_Sum',.024,-.35,-.24,39,12200),
    'rim': (M+'Frame Drum/HDrumS_HitMuted_v2_rr{rr}_Sum',.019,-1.,-.2,67,10900),
    'kettle': (P+'Timpani/Timpani1_Hit_v3_rr{rr}_Sum',.024,1.15,.13,31,8800),
    'rumble': (P+'Timpani/Rolls/Timpani2_Roll_v3_rr1_Sum',0.,.72,.07,35,7800),
}


@lru_cache(100)
def strike(part,rr,pitch):
    asset,lead,db,pan,lo,hi = SOUNDS[part]
    path = BANK/(asset.format(rr=rr)+'.wav')
    x,sr = sf.read(path,dtype='float32',always_2d=True)
    if x.shape[1]==1:
        x = np.repeat(x,2,axis=1)
    x = band(x,lo,hi,sr)
    steps = pitch-{'kettle':41.4,'rumble':47.6}.get(part,60.)
    return scale_to(pitch_read(x,sr,steps)), lead*2**(-steps/12.),db,pan


def play(e):
    x,lead,db,pan = strike(e.part,e.seed%2+1,e.pitch)
    x = x[:frames(lead+e.length)]
    t = np.arange(len(x))/SR
    length = t[-1]
    d = np.clip(t/.004,0.,1.)*np.clip((length-t)/min(.32,length*.26),0.,1.)
    if e.shape:
        d *= env(t/length,e.shape)
    wave = place(x,pan if e.pan is None else e.pan,.83)
    wave *= ((.076*e.dyn**1.25*gain(db+e.db))*d[:,None]).astype(np.float32)
    return e.start+e.delay-lead,wave,.45 if e.send is None else e.send
