"""Linkages shared by the instrument makers and recording engineer."""
from math import sin,cos,tau
from movement import act,smooth,land,quavers,beats,sing,thump
from cues import PINS,CHANNELS


def stop_depth(f):
    return act(f,(1812.,0.),(1816.,1.),(1823.,1.),(1829.,.71),(2508.,.71),(2531.,0.))


def rotor(f):
    # The lantern takes 8.8 seconds for a full turn, winding faster through the overture.
    return -.81+f*.0297+2.6*smooth(1821,2266,f)-2.78*smooth(2520,2901,f)


def pressure(f):
    q=quavers(f)
    hand=act(f,(-8,-2.11),(15,-2.01),(30,-1.53),(44,-1.25),(46,-.712),(57,-.736),
             (206,-.414),(248,-.361),(337,.241),(348,.417),(369,.438),(380,1.741),
             (388,1.86),(394,1.65),(402,.91),(423,.449),(438,-1.342),(463,-1.124),(579,-1.237),
             (581,-1.136),(589,-.231),(597,-.854),(612,-.379),(634,-1.044),(1254,-.82),
             (1286,-.93),(1292,.593),(1304,-1.241),(1339,-1.12),(1660,-.864),(1721,-.476),
             (1741,.024),(1802,.21),(1818,1.537),(1984,2.173),(2018,1.422),(2477,2.03),
             (2532,-1.78),(3013,-1.947),(3034,.64),(3060,.091),(3151,1.364),(3244,.368),
             (4504,.528),(4545,1.325),(4840,-.179),(4904,1.702),(4953,-.73),(4977,.663),(5055,.08))
    hand+=.066*sin(f*.191)+.034*sin(f*.687)+.012*sin(f*2.441)
    hand+=.28*land(f,45,9,10)+.14*beats(f,'click',1.,5.)+.296*land(f,379,8,12)
    hand+=.356*land(f,1291,7.,15)+.225*sing(f,'stops',1.,5.,.13)
    gears=-.011*f-.174*q-.31*hand-31.*smooth(1740.,2127.,f)-23.*smooth(2013.,2558.,f)
    return hand,gears


def register_open(i):
    return 1998.5+(i%4)*6.62+((i//4)%4)*1.83+49.7


def spindle(f):
    return tau*(quavers(f)-44*6.)/24.


def reed_light(f,pitch):
    return max(thump(f,n.start,2.66,9.34) for n in PINS if n.pitch==pitch)


def bellows_pressure(f,i):
    # The shutters follow their own notes. The two final banks close together on the roll.
    notes=[n for n in PINS if n.pitch==CHANNELS[i]]
    arm=max(thump(f,n.start+1,5.4,11.) for n in notes)
    charge=smooth(1973.+(i%4)*1.297,1997.,f)
    cut=smooth(1998.+(i%4)*1.371,2011.+(i%4)*.41,f)
    phase=spindle(f)*3.-tau*i*3/16.
    pulse=.746*(.5+.5*sin(phase))+.254*(.5+.5*cos(phase*2.3))
    motion=.888+.962*pulse+.347*cos(i*4.23)-.39*arm
    height=((1.-charge)*max(.711,motion)+charge*(2.33-.567*arm))*(1.-cut)+.691*cut
    glow=.147+.42*pulse+.72*arm+.32*charge+.37*cut
    return height,glow

def iris_opening(f):
    return act(f,(1866.,.0),(1868.,.056),(1870.,.206),(1872.,.287),
                 (1875.,.362),(1877.,.447),(1880.,.806),(1883.,1.))
