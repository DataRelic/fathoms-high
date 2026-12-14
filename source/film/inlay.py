"""The keeper's badge, in the local coordinates of the metal blank.

Both the engraver and the swimming school work to these dimensions. The
stroke ends follow a shallow ellipsoid. Negative Y faces the audience.
"""
from math import sqrt

GOLD=.061
SCALE=1.08
GILT_Y=-.029
LIGHT=.054
LIGHT_Y=-.0334
RIM=.086
PIPE=.07831
PIPE_Y=-.0089
GLASS=.073
PEARL=.06617
EDGE=.0681
MINUTES=48


def arm(i):
    return .26 if i%2 else .62 if i%4 else 1.


def start(i):
    return .0641 if i%6==0 else .0577 if i%3==0 else .0638


def enamel(r):
    return -.009-.017*sqrt(max(0.,1.-(r/GLASS)**2))
