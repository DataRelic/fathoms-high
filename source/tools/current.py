"""Inspect the swept space of all nine migration currents in the camera interval.
Uses the native rig's analytical poses and the same casting decisions as the film.
"""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/n) for n in ('film','')]
from reels.pod import company,centres,DATES,np,clear
from harbour import ISLANDS


def proximity(a,b):
    # The shoulders are broad side-to-side but shallow. Enclose head, pectoral
    # root, tapering spine and flukes in yaw-oriented ellipsoids.
    loc=[.58,1.12,1.92,2.88,3.51]
    def tissue(w):
        axis=np.gradient(w.loc,axis=0)
        axis/=np.linalg.norm(axis,axis=1,keepdims=True)
        v=w.loc[:,None,:]-axis[:,None,:]*(np.array(loc)[None,:,None]*w.size)
        d=w.size*np.array([[.73,.56,.7],[.59,.537,.59],[.57,.476,.526],
                           [.647,.511,.446],[.511,.85,.673]])
        return v,d
    va,ra=tissue(a)
    vb,rb=tissue(b)
    # Shared local swimming direction.
    t=np.gradient(va[:,0,:]+vb[:,0,:],axis=0)
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    n=np.cross(t,(0.,0.,1.))
    n/=np.linalg.norm(n,axis=1,keepdims=True)
    basis=np.stack([t,n,np.cross(n,t)],axis=1)
    delta=va[:,:,None,:]-vb[:,None,:,:]
    local=np.einsum('fijc,fac->fija',delta,basis)
    gap=np.linalg.norm(local/(ra[None,:,None,:]+rb[None,None,:,:]),axis=3)
    closest=np.unravel_index(np.argmin(gap),gap.shape)
    return float(gap[closest]),int(DATES[closest[0]])


def run():
    c=company()
    print('CAST',len(c),'camera gap',round(min(w.near for w in c),3))
    problems=[]
    gaps=[]
    for i,a in enumerate(c):
        for b in c[i+1:]:
            size=a.size+b.size
            if np.min(np.sum((a.loc[::6]-b.loc[::6])**2,axis=-1))>(size*4.81+4.)**2:
                continue
            gap,f=proximity(a,b)
            gaps.append((gap,f,a.name,b.name))
    print('POSSIBLE TOUCHES',sum(g[0]<1. for g in gaps))
    for gap,f,a,b in sorted(gaps)[:12]:
        print('HULL',round(gap,3),f,a,b)
    for w in c:
        if w.loc[:,2].min()-1.89*w.size>20:
            continue
        pts,_=centres(w.loc,w.size)
        widths=np.array((.865,1.452,.982))[None,:]*w.size
        for j,(x,y,z,r,h,kind) in enumerate(ISLANDS):
            d=np.hypot(pts[:,:,0]-x,pts[:,:,1]-y)
            if d.min()>r+widths.max()+2:
                continue
            for radius,top in ((r+1.57,z+.5*h+8.62),(3.32,z+h+18.14)):
                gap=np.maximum(d-radius,pts[:,:,2]-top)-widths
                if gap.min()<0.:
                    problems.append((float(gap.min()),w.name,j,DATES[gap.min(1).argmin()]))
    print('TOWN possible approaches',len(problems))
    for d,n,j,f in sorted(problems)[:16]:
        print('TOWN',j,n,round(d,3),int(f))


if __name__=='__main__':
    run()
