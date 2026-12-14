"""Action marks for the two performers, with time in exposures."""
from math import cos
from movement import thump,pulse,act,land
from tide import frame

# Preparation, first contact, final settling of the hat.
HAT=(1292,1322,1326)
PIROUETTE=(1135.85,1156.08)
# The raised seam grazes the tip before the pressure spreads across the glaze.
# Frame of first touch, then the glockenspiel on the compression of the nose.
NUZZLE=(2831.5,frame(70,1.18))
FALTER=(1646.,1671.,2944.)
FLARE_DELAY=4.71


def hiccup(f):
    return thump(f,1196,6.,12.)*.41+thump(f,1230,7.,13.)*.67+pulse(f,1253,1284,1286,1290)


def stubborn(f):
    return act(f,(1186,.0001),(1191,.001),(1197,.131),(1203,.119),(1217,.094),(1224,.115),
           (1230,.239),(1238,.194),(1251,.172),(1259,.188),(1271,.259),(1285,.381),(1290,.438),(1291,.0001))


def flutters(f):
    """Radius and oval distortion of the second bubble."""
    r=act(f,(4196,.0001),(4202,.061),(4208,.137),(4212,.129),(4219,.172),
             (4231,.154),(4256,.162),(4274,.136),(4284,.116),(4289,.106),
             (4290,.118),(4291.34,.0001))
    stretch=.072*cos(.391*f)+.081*land(f,4206,8.46,11.)+.157*land(f,4219,8.617,7.)
    return r,stretch
