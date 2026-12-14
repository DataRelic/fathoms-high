"""The contact sheet. Shared by the two puppeteers' feet, the keys and the sound stage.
Tuples give touchdown frame, world XYZ, yaw, maximum lift and the length of the swing.
"""
from math import sin,cos
from functools import lru_cache

from cues import events
from gestures import PIROUETTE

KEYS = tuple((3.025+.452*i,-1.072,.166) for i in range(5))
STOP = (2.634,-1.34,.338)


# Foot, valve. The same contacts drive the oak pedalboard and the dance above it.
STEPS=((-1,1),(1,3),(-1,2),(-1,1),(1,2),(1,3),(-1,2),(1,4),
       (-1,3),(-1,2),(-1,1),(1,2),(-1,0),(1,3),(-1,2),(1,3),
       (-1,1),(1,2),(-1,1),(-1,0),(1,2),(-1,1),(1,4),(1,3),
       (-1,2),(-1,1),(1,2))


# Footstep positions follow the gallery in a shallow arc, ending on the two centre keys.
L_STEPS=(
    (137,2.716,3.371,0.,.43,0.),(180,2.804,3.276,0.,.367,.115,17.),
    (212,2.97,2.732,0.,.27,.162,16.),(235,3.129,2.111,0.,.162,.183,11.),
    (258,3.263,1.46,0.,.093,.192,9.),(294.667,3.361,.753,0.,.079,.185,14.),
    (316.667,3.429,.157,0.,.023,.159,15.),(338.667,3.477,-.973,.166,-.044,.255,16.),
    (423.33,3.929,-1.126,.166,-.011,.165,16.))
R_STEPS=(
    (137,3.099,3.474,0.,.687,0.),(197,3.327,3.124,0.,.563,.163,17.),
    (227.333,3.508,2.439,0.,.452,.178,16.),(250.333,3.632,1.802,0.,.322,.186,14.),
    (287.33,3.713,1.117,0.,.29,.174,17.),(302,3.773,.476,0.,.255,.146,10.),
    (331.33,3.86,-.042,0.,.247,.154,14.),(346,3.929,-1.067,.166,.176,.271,12.),
    (401.333,4.381,-1.024,.166,.289,.147,13.))


# Turn towards the echo. Keep a wide stance on the two porcelain keys when
# the head changes direction. The shuffled reply fits the bassoon's two staccati.
PIVOT={
 -1:(L_STEPS[-1],
     (609.15,3.994,-1.214,.166,.317,.082,12.18),
     (629.28,3.979,-1.168,.166,-.051,.084,7.41),
     (647.2,4.059,-1.276,.166,.775,.112,10.93)),
  1:(R_STEPS[-1],
     (597.61,4.394,-.941,.166,.611,.087,11.58),
     (634.52,4.42,-.995,.166,.437,.078,6.41),
     (659.7,4.305,-.876,.166,1.143,.111,12.28))}


# The short second step over the centre of gravity is just enough to keep
# both soles clear of one another as Pip turns back to the control.
LAND={
 -1:((PIROUETTE[1],4.023,-1.279,.166,.816,.16),
     (1730.54,3.944,-1.017,.166,-.433,.102,11.24)),
  1:((PIROUETTE[1],4.243,-.873,.166,1.191,.096),
     (1737.41,4.304,-1.107,.166,-.117,.085,8.61))}


# First turn on one heel, then launch the right foot up to the stop.
HEEL={
 -1:(LAND[-1][-1],
     (1757,3.724,-1.029,.166,-1.312,.127,13),
     (1791,3.491,-1.161,.166,-1.194,.121,14),
     (1847,3.489,-1.098,.166,-.673,.116,12)),
  1:(LAND[1][-1],
     (1746,4.313,-1.269,.166,-.593,.104,9),
     (1772,3.813,-1.401,.166,-.883,.128,15),
     (1812,2.842,-1.362,.425,-1.493,.254,19),
     (1835,3.862,-1.449,.166,-.776,.162,11),
     (1861,4.017,-1.206,.166,-.154,.124,15))
}


def position_for(i,side,j):
    x,y,z=KEYS[i]
    if i==0:
        # On the bottom key the toe points between the stop and the neighbour,
        # a third of a metre farther up the key than on the unguarded notes.
        return (x+.019,y+.309+.013*cos(j),z,-.031+.019*cos(j*1.21))
    return (x-.052*side,y+.084*sin(j*1.21)+.016*side,z,.193*side+.072*cos(j*.733))


@lru_cache(8)
def foot_score(side):
    i=1 if side<0 else 3
    chart=[(1992,*position_for(i,side,0),0.)]
    for j,(n,(s,i)) in enumerate(zip(events('stops'),STEPS,strict=True)):
        if side==s:
            lift=max(.077,min(.171,.126+.039*sin(j*2.17)))
            swing=min(n.start-chart[-1][0]-1.52,7.783)
            chart.append((n.start,*position_for(i,s,j),lift,swing))
    return tuple(chart)


def pedal(i,at,y,yaw,height=0.,swing=0.):
    x,_,z=KEYS[i]
    return (at,x,y,z,yaw,height,swing)


LEFT=(pedal(1,4848,-1.132,.021),pedal(1,4907.5,-1.161,-.071,.089,11.5),
      pedal(2,4944.8,-1.196,.231,.121,28.6))
RIGHT=(pedal(2,4848,-1.021,.227),pedal(3,4917.,-1.04,.104,.189,16.7),
       pedal(3,4963.,-.903,.806,.094,13.6))


# Left and right in the unset middle position, a pivot and two steps across the manual.
PAD={
   -1:((2520,4.153,-.796,.166,-1.326,0.),
       (2686,4.116,-1.164,.166,.242,.104,14.977),
       (2749,4.409,-1.332,.166,.951,.118,17.813)),
    1:((2520,4.307,-1.199,.166,-.817,0.),
       (2668,4.385,-.786,.166,.491,.107,16.456),
       (2713,4.615,-.907,.166,1.24,.116,15.083))}
