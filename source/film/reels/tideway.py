"""X. The tide and the watch. Compass bearings, from one heart to the whole sky."""
from performance import *
from reels.migration import chase,above,calf,adult
from reels.promise import goodbye,North
from reels.watch_again import last_watch
from reels.northern import main as northern
from reels.pod import rides
from reels.rose import rose as rose_of_fins,light_from_below
from lightplay import fin_tip,wake


def direct(u):
    if u.no in (48,49):
        passage(u)
    if u.no==50:
        last_watch(u)
    if u.no==51:
        northern(u)


def north_wind(u):
    with collection('High water  •  Reflected dawn'):
        pearl=light('Silver on cobalt',ZERO,'a1f8ff',271.,1.518,kind='POINT')
        amber=light('Gold on cobalt',ZERO,'ffac68',241.,1.516,kind='POINT')
        cove=light('Cool half',ZERO,'6edcff',17172.,9.591,kind='POINT')
        blush=light('Warm half',ZERO,'ffb167',15826.,8.347,kind='POINT')
        for ob in (amber,cove):
            ob.visible_glossy=False
        light('Before the sun',(-.693,.718,.186),'ff9847',4.649,.195,ZERO,'SUN')
        light('Last light of the moon',(.394,-.474,.761),'55dfff',1.193,.415,ZERO,'SUN')
    def play(f,p,a,pos):
        v=(pos-p.nose).normalized()
        key(pearl,f,location=p.nose+v*2.438+V((.273,-.06,-.041)))
        key(amber,f,location=p.nose+V((-.616,1.672,1.969)))
        key(pearl.data,f,energy=141.+133.*sing(f,'child',1.8,9.,.551))
        key(cove,f,location=a.mat@V((1.436,.611,-.662)))
        key(blush,f,location=a.nose+V((-7.083,-8.813,9.416)))
        key(blush.data,f,energy=16591.+10000.*sing(f,'mother',2.7,13.,.467))
    return play


def passage(u):
    u.set(tower='wide',city='all',calf=3,mother=2,pip=.514,power=.395,time=194.)
    u.s.cycles.transparent_max_bounces=42
    u.s.world.mist_settings.depth=1050.
    rides(u)
    if u.no==49:
        rose_of_fins(u)
    track=north_wind(u)
    mark=North(u.pip)
    lines={(name,s):{} for name in ('Purl','Atlas') for s in (-1,1)}
    for f in range(u.frames[0]-41,u.frames[-1]+1):
        a=adult(u.atlas,f)
        p=calf(u.purl,f)
        for s in (-1,1):
            lines['Purl',s][f]=fin_tip(u.purl,s)
            lines['Atlas',s][f]=fin_tip(u.atlas,s)
        if f<u.frames[0]:
            continue
        u.play(f,lamp=.46+.36*sing(f,'pipe')+1.27*thump(f,4723,17.,25.),
               radius=max(0.,f-4723.)*3.831)
        goodbye(u.pip,f)
        mark.turn(f)
        pos,at,roll,mm=(chase(f) if u.no==48 else above(f))
        track(f,p,a,pos)
        onset=smooth(4518,4658,f)
        high=smooth(4674,4786,f)
        night=.953-.119*onset+.162*high
        rose=.143+.182*onset-.253*high
        hook=sing(f,'farewell',2.5,9.,.573)
        crown=(.191+.277*onset-.283*high,
               sing(f,'mother pipe',4.74,14.2,.71),sing(f,'child',3.1,12.1,.68),high)
        u.view(f,pos,at,mm,.659+1.758*smooth(4533,4563,f)+1.16*high,
               p.nose.lerp(a.eye,smooth(4537,4616,f)*.51),roll,
               night=night,rose=rose,silk=.247+.22*onset,lunar=(-.588,.487,.645),crown=crown,
               solar=(-.334,.935,.12),lift=-1.876,sat=1.209,sea=.738,
               exposure=-.512-.016*onset-.149*high,bloom=1.016+.148*high,
               nautilus=light_from_below(f),
               callPoint=p.nose,callRange=2.738,callPower=.006+.035*hook,callColor=(.477,.943,1.462))
    with collection('High water  •  The duet'):
        for (name,s),path in lines.items():
            big=name=='Atlas'
            tint=('8bfcff','ffe896','b3e6ff') if big else ('ffeca3','8effff','ffb876')
            wake(name+' • farewell '+str(s),path,43. if big else 33.,
                4.638 if big else 1.094,6.291,tint,seed=(1972 if big else 1411)+s,
                first=u.frames[0],last=u.frames[-1],drift=(.006,.004,-.009),
                count=len(path)*6,strands=3 if big else 2,braid=1.713,dust=1.83)
