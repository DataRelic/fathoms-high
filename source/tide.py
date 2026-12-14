"""Shared conductor's track. In the studio, bar 1 starts at frame 0.
Each bar has six quavers. Accents move from two groups of three to three groups of two.
The integer lengths let the animation land on the intended exposure, even at a ritardando.
"""
from bisect import bisect_right
from itertools import accumulate
from math import floor

FPS = 24
MOVEMENTS = (
    ('Last light',           (60,54,50,48, 46,44,44,48)),
    ('On watch',             (44,46,48,50, 42,40,42,48)),
    ('A visitor',            (39,38,37,38, 37,36,36,38)),
    ('Hat trick',            (35,34,34,34, 34,34,36,46)),
    ('Looking out',          (46,46,48,50, 49,51,54,56)),
    ('Full steam',           (39,37,35,34, 33,32,31,32)),
    ('The fan',              (32,32,32,32, 32,32,33,34)),
    ('Over the roofs',       (33,32,32,31, 31,32,36,48)),
    ('Just us',              (57,54,54,56, 56,60,66,75)),
    ('The answer',           (65,58,54,53, 50,48,46,48)),
    ('Fathoms high',         (42,40,39,40, 38,38,39,42)),
    ('Two in the current',   (40,39,38,39, 40,41,44,53)),
    ('A promise',            (52,51,50,50, 50,52,54,60)),
    ('The returning tide',   (43,42,40,40, 40,41,44,48)),
    ('Good night',           (52,56,62,78)),
)
LENGTHS = tuple(x for _,bars in MOVEMENTS for x in bars)
STARTS = (0,*accumulate(LENGTHS))
FRAMES = STARTS[-1]
SECONDS = FRAMES/FPS


def frame(bar, eighth=0.):
    b = bar-1+eighth/6.
    i = floor(b)
    if i<0:
        return b*LENGTHS[0]
    if i>=len(LENGTHS):
        return FRAMES+(b-len(LENGTHS))*LENGTHS[-1]
    return STARTS[i]+(b-i)*LENGTHS[i]


def tick(bar,eighth=0.):
    return frame(bar,eighth)/FPS


def position(f):
    i = min(len(LENGTHS)-1,max(0,bisect_right(STARTS,f)-1))
    return (i+1,(f-STARTS[i])*6./LENGTHS[i])


if __name__=='__main__':
    b = 1
    for name,bars in MOVEMENTS:
        print(f'{b:3d}  {frame(b):4.0f}   {int(tick(b))//60}:{tick(b)%60:05.2f}  {name}')
        b+=len(bars)
    print(FRAMES,SECONDS)
