"""Check lens clearance where the second camera crosses the choral waves."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'film'),str(Path(__file__).resolve().parents[1])]
from reels.brass import *


def measure():
    for j,n in enumerate(events('beacon')):
        t=n.start
        axis=(message(t+1.)-message(t-1.)).normalized()
        o=message(t)
        best=[]
        for dt in np.arange(0.,23.13,.125):
            rel=V(WEST(t+dt))-o
            along=rel.dot(axis)
            lateral=(rel-axis*along).length
            z=along-.123*dt
            r=.307+swell(t)*dt
            q=lateral-r
            best.append((sqrt(z*z+q*q),t+dt,round(q,2),z,r))
        d,at,miss,z,r=min(best)
        print(f'{j:2d} at {t:.3f}, closest {at:.3f}: {d:.3f}   delta {miss:.3f}, depth {z:.3f}, R {r:.3f}')


if __name__=='__main__':
    measure()
