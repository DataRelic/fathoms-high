"""A live camera on a held exposure from Hat Trick. All actions, including
the bubbles, material animation and fur, take their values from the same instant.
The original keys stay in shot 16. This scene retains fully editable poses.
"""
from performance import *
from editorial import select
from reels.visitor import sneeze


HOLD=1296
START=-.88
TRAVEL=1.963


def orbit(t):
    """An arc which dips down behind the gauge then lifts over the wing.
    Follow the angular extremes of the bobble, feet and nearest fluke.
    """
    az=START+TRAVEL*t
    h=act(t,(0.,2.983),(.105,2.577),(.25,1.531),(.443,1.899),(.738,3.816),(1.,5.134))
    d=act(t,(0.,6.411),(.227,6.017),(.626,6.572),(1.,7.493))
    x,y=travel(t,(0.,5.136,-1.42),(.4,5.787,-1.211),(.738,5.747,-1.115),(1.,5.796,-.967))
    station=V((x+d*sin(az),y-d*cos(az),h))
    at=V(travel(t,(0.,5.107,-1.409,1.705),(.18,5.497,-1.338,1.764),
          (.308,5.74,-1.268,1.753),(.443,5.944,-1.196,1.716),
          (.572,6.033,-1.087,1.739),(.746,6.018,-.834,1.872),
          (.878,5.971,-.683,1.821),(1.,5.902,-.631,1.765)))
    mm=act(t,(0.,25.623),(.179,23.77),(.29,24.509),(.444,27.173),
             (.563,29.413),(.744,32.314),(.874,33.39),(1.,31.81))
    return station,at,mm,.017-.052*t


def hold_actions(exposure,at):
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        value=curve.evaluate(exposure)
                        curve.keyframe_points.clear()
                        curve.keyframe_points.insert(at,value)
                        curve.update()


def direct(u):
    original=select('16')[0]
    u.s['Film']='Fathoms High   •   Bless you!'
    u.s['Hold exposure']=HOLD
    u.s['Conductor']='A camera orbit around exposure '+str(HOLD)+' of Hat Trick.'
    u.s.render.use_motion_blur=False
    views,centre=u.frames,u.mid
    u.frames=original.frames(handles=2)
    u.mid=round((original.first+original.end-1)/2)
    sneeze(u)
    hold_actions(HOLD,views[0])
    u.frames,u.mid=views,centre
    u.s.timeline_markers.clear()
    u.s.timeline_markers.new('Profile',frame=u.take.first+round(-START/TRAVEL*(u.take.duration-1)))
    for f in views:
        t=(f-u.take.first)/(u.take.duration-1)
        station,at,mm,roll=orbit(t)
        u.view(f,station,at,mm,3.613,at+V((.029,-.016,.147)),roll=roll,
               exposure=-.142,bloom=.947,grain=.263)
