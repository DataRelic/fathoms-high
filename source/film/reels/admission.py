"""A private screening, one seat. The card slips through an actual open fold."""
from performance import *
from airmail import Letter
from atelier import flat_star


def leaf(u,ref):
    """Star-shaped punchings caught in the updraft as the paper opens."""
    rng=np.random.default_rng(1727)
    gold=material('Foil • clippings','ffbf59',.213,.823,.211,emit=.486)
    shine=material('Foil • sparks','ffdd93',.239,.647,.117,emit=4.387)
    with collection('Mail  •  Chaff'):
        for i in range(63):
            side=2*(i%2)-1
            start=rng.uniform(6821.,6844.)
            origin,q=invitation(start)[:2]
            origin+=q@V((rng.uniform(.005,.054)*side,.0,.046))
            seed=origin-ref
            velocity=V((side*rng.uniform(.04,.158),rng.uniform(.015,.19),rng.uniform(.165,.378)))
            a,b,c=rng.uniform(-1.,1.,3)
            r=.00096+.00331*(rng.random()**2)
            speed=.5+rng.random()*.83
            shape=flat_star('Invitation • punched star',ZERO,1.,.037,shine if i%3 else gold,
                            arms=4 if i%5 else 8,indent=.275,bevel=.0)
            shape.visible_shadow=False
            key(shape,round(start)-2,scale=(.0000001,)*3,location=origin)
            for f in range(round(start)-1,u.take.end+5,2):
                t=(f-start)/24.
                arc=1.-exp(-t*speed)
                dx=side*.013*sin(c*11.*t)*arc
                pos=ref+seed+velocity*(arc/speed)+V((dx,.003*sin(5.*a*t),-.0665*t*t+.08*t))
                flash=.33+.67*(.5+.5*cos(11.*t+15.*c))**5
                size=r*flash*smooth(-.046,.106,t)
                key(shape,f,location=pos,scale=(size,)*3,
                    rotation_euler=(pi*.5+a*sin(5.*b*t),a*13.*t,c*2.46*t))


def invitation(f):
    floaty=sin((f-6746.)*.117)
    depart=travel(f,(6739,-.183,.277,.033),(6756,.036,.073,.021),
                  (6779,-.021,.011,.043),(6802,.014,.0,.017),
                  (6830,-.003,.023,.022),(6874,.002,.021,.033),(6921,-.004,.023,.037))
    point=V((21.,-27.,27.))+V(depart)
    point.z+=floaty*.0072
    pitch,tilt,heading=act(f,(6739,-1.029,.287,.419),(6756,-.17,-.134,-.157),
                    (6776,.046,.112,.018),(6789,-.034,.037,.105),
                    (6808,.064,-.074,-.063),(6833,.006,.047,-.066),
                    (6845,-.011,.014,.07),(6871,-.026,-.036,-.043),(6918,.007,-.019,.021))
    # The whole envelope gathers itself for the snap. Until the wax lets go
    # the seam is closed and the signet stays tangent to the bottom fold.
    pitch+=.0473*thump(f,6805.8,7.,5.3)-.029*thump(f,6811.,4.7,5.)
    q=Euler((pitch,tilt,heading)).to_quaternion()
    wings=smooth(6797.,6761.,f)
    beat=(f-6516.)*.493+.091*sin(f*.208)
    seal=act(f,(6807,0.),(6811,.063),(6823,.912),(6830,1.026),(6839,1.))
    ticket=act(f,(6820,0.),(6830,.136),(6837,.572),(6846,.883),(6858,1.402),(6872,1.93),
               (6887,2.014),(6916,2.14))
    flutter=.774*sin(.264*(f-6846))*(1.-.722*smooth(6846.,6888.,f))+.692*land(f,6871,14.,9.)
    return point,q,wings,beat,seal,ticket,flutter


def curtain(u):
    u.set(power=.651,time=12.)
    with collection('Mail  •  Invitation'):
        letter=Letter()
        ref=V((21.,-27.,27.))
        keylight=light('Foil • side light',ref+V((-.26,-.39,.367)),'fff0d3',3.45,.292,ref,aspect=.642)
        light('Foil • edge',ref+V((.32,.131,.311)),'72e6ff',3.177,.311,ref,aspect=.262)
        light('Foil • sunset',ref+V((-.319,.221,.217)),'ffb34a',4.56,.112,ref,aspect=.783)
        soft=light('Foil • reader',ref+V((.241,-.279,.154)),'a8cffe',.798,.236,ref,aspect=.913)
    leaf(u,ref)
    for f in u.frames:
        mark=invitation(f)
        pos,q=mark[:2]
        u.play(f)
        letter.pose(f,*mark)
        card=transform(letter.ticket)@V((0,-.003,0))
        key(keylight.data,f,energy=3.45+1.56*thump(f,6809.,7.,13.)+.87*thump(f,6875.,6.,12.))
        key(soft.data,f,energy=.373+.881*smooth(6811.,6861.,f))
        # Leave the line of sight for the flap before following the card upwards.
        v=travel(f,(6739,.128,-.67,.287),(6753,.058,-.581,.127),(6770,.024,-.457,.076),
                 (6794,.005,-.336,.037),(6810,.021,-.312,.014),(6829,.027,-.3,.001),
                 (6842,.011,-.255,-.004),(6852,-.006,-.216,-.008),
                 (6875,.004,-.182,-.012),(6920,.013,-.163,-.01))
        rise=smooth(6824.,6857.,f)
        aim=pos.lerp(card,rise)
        aim.z+=.0162*pulse(f,6807,6824,6835,6852)
        aim.z+=.00242*thump(f,6806.,6.8,5.4)-.00107*thump(f,6812.,4.,6.1)
        aim.x+=.0023*cos((f-6760.)*.106)
        aim.z+=.0021*sin((f-6760.)*.14)
        eye=aim+V(v)
        mm=act(f,(6743,33.82),(6770,32.44),(6796,43.82),(6816,43.9),
               (6833,39.36),(6856,35.17),(6921,34.08))
        stop=act(f,(6741,3.71),(6802,4.36),(6839,6.11),(6864,8.53))
        focus=pos.lerp(card,smooth(6817.,6848.,f))
        u.view(f,eye,aim,mm,stop,focus,.026*sin((f-6861)*.096),night=.249,rose=.124,
            silk=.013,sea=.234,solar=(-.332,.943,.033),lunar=(.459,.875,-.153),
            exposure=-.539,bloom=.815,
            lift=.114,sat=1.124,fade=smooth(6913.,6900.,f))
