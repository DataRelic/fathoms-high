"""Special Delivery. Twenty bars in the same world on a separate clock."""
from itertools import accumulate
from math import floor
from tide import FPS

ORIGIN=6200
LENGTHS=(36,36,36,36,36, 40,40,40, 32,32,32, 30,30,30,30,30, 42,42,42,42)
STARTS=tuple(accumulate(LENGTHS,initial=ORIGIN))
END=STARTS[-1]
DURATION=(END-ORIGIN)/FPS
CUTS=(('91_sky_post',1),('92_dot',6),('93_the_dispatch',9),('94_air_mail',12),('95_admit_one',17))


def exposure(bar,eighth=0.):
    position=bar-1+eighth/6.
    j=min(max(floor(position),0),len(LENGTHS)-1)
    return STARTS[j]+(position-j)*LENGTHS[j]


def clock(bar,eighth=0.):
    return (exposure(bar,eighth)-ORIGIN)/FPS
