"""Local lighting and lens tests, kept alongside the production rigs."""
from pathlib import Path
import sys
sys.path[:0]=[str(p) for p in Path(__file__).resolve().parents[:2]]
from craft import *
from keeper import Keeper


def studio():
    w = scene().world
    env = w.node_tree.nodes['Background']
    env.inputs[0].default_value = rgba('91c6ed')
    env.inputs[1].default_value = .27
    light('Apricot • key',(-2.8,-3.2,4.5),'ffcf91',425,3.,(0,0,1))
    light('Sky • fill',(3,-1,2.1),'82bfff',155,3.8,(0,0,1.15))
    light('Honey • rim',(1.7,2.,3.2),'ff963d',680,1.7,(0,0,1.25))
    light('Sea • rim',(-2.,1.6,1.7),'64cfff',160,1.5,(0,0,1))
    deck = material('Deck • test','654438',.52,grain=(25,.011,.41))
    box('Table',(0,0,-.081),(27,32,.162),deck)
    cyclo = material('Blue dusk','163958',.85,emit=.48)
    box('Backdrop',(0,3.5,4),(27,.05,10),cyclo)
    rng = np.random.default_rng(12)
    lights = [emissive('Glint '+str(i),col,4.) for i,col in enumerate(['ffb663','ff8935','6dfffd','ffe492'])]
    for i in range(46):
        x,y,z = rng.uniform(-4,4),rng.uniform(2.5,3.4),rng.uniform(-.2,2.2)
        ball('Lantern',(x,y,z),rng.uniform(.007,.041),lights[i%4],n=12)


def still(name):
    scene().render.filepath = str(ROOT / 'work/previews'/ (name+'.png'))
    bpy.ops.render.render(write_still=True)


def pip_study(angles):
    studio()
    pip = Keeper()
    cam = camera((.1,-5.95,1.42),(0,0,1.05),42,1.2,(0,-.45,1.2))
    pip.root.rotation_euler.z = .48
    if 'a' in angles:
        still('pip_a')
    pip.root.rotation_euler.z = 1.14
    pip.head.rotation_euler = (.08,-.14,-.21)
    pip.expression(1,(.65,.3),.55,.55,.145)
    cam.location = (0,-4.24,1.43)
    aim(cam,(.18,0,1.4))
    cam.data.lens = 54
    cam.data.dof.focus_distance = 3.715
    if 'b' in angles:
        still('pip_b')
    pip.root.rotation_euler.z = .075
    pip.head.rotation_euler = (-.18,.17,0)
    pip.expression(.001,(0,0),.13,-.36,.03)
    aim(cam,(0,0,1.4))
    if 'c' in angles:
        still('pip_c')
    if 'd' in angles:
        pip.root.rotation_euler.z = .17
        pip.head.rotation_euler = (-.15,-.21,.12)
        pip.arms[1].rotation_euler = (-.38,-1.22,.18)
        pip.arms[-1].rotation_euler = (.15,.13,.1)
        pip.expression(1.,(.7,.62),.34,.27,.16)
        cam.location = (.015,-5.94,1.32)
        cam.data.dof.focus_distance = 5.425
        cam.data.dof.aperture_fstop = .35
        cam.data.lens = 59.
        aim(cam,(.34,0,1.317))
        still('pip_d')


def purl_study(angles):
    from swimmer import Swimmer
    studio()
    root=pivot('Lift',(0,0,1.19))
    w=Swimmer('m' in angles,2,root)
    w.root.location=(-1.64,0,0)
    cam=camera((-.14,-6.1,2.4),(0,0,1.12),46.,1.3,(-1,-.36,1.27))
    if 'a' in angles:
        w.pose(4.,.8,.51,.58,glance=(-.8,.22))
        still('purl_ma' if w.adult else 'purl_a')
    if 'b' in angles:
        cam.location=(-4.36,-4.7,1.86)
        aim(cam,(-.374,0,1.26))
        cam.data.lens=48
        cam.data.dof.focus_distance=5.25
        w.pose(1.53,.88,-.23,.7,glance=(-.8,.43),chime=.39)
        still('purl_mb' if w.adult else 'purl_b')
    if 'c' in angles:
        cam.location=(-4.14,-3.45,1.02)
        aim(cam,(-1.1,0,1.18))
        cam.data.lens=53
        cam.data.dof.focus_distance=4.13
        w.pose(5.,1.,-.2,.46,open_eye=.001,chime=.31)
        still('purl_c')


def two_shot(angles):
    from swimmer import Swimmer
    import stage
    stage.film_settings(42,100,0.)
    t=117.5
    stage.world(t)
    stage.portrait((.18,0,1.3),.87)
    pip=Keeper()
    pip.root.location=(-1.08,0,0)
    pip.root.rotation_euler.z=1.04
    pip.head.rotation_euler=(-.141,.039,.223)
    pip.expression(1.,(.84,.54),.32,.36,.106)
    w=Swimmer()
    w.root.location=(.152,0.,1.48)
    w.root.rotation_euler=(.16,-.116,.158)
    w.root.scale=(.882,)*3
    w.pose(.45,.86,.16,-.22,glance=(-.8,-.27),chime=.41)
    camera((-.34,-6.72,1.145),(.44,0,1.318),47.,1.04,(-.6,-.348,1.3),.024)
    if 'a' in angles:
        stage.render_plate(ROOT/'work/previews/together_a',t)
    if 'b' in angles:
        pip.root.rotation_euler.z=1.08
        pip.head.rotation_euler=(-.204,-.09,.133)
        pip.expression(0.)
        bpy.context.view_layer.update()
        tip=pip.head.matrix_world @ V((0,-.924,-.172))
        w.root.location=tip+V((-.024,.004,.03))
        w.root.rotation_euler=(.1,-.21,.09)
        w.pose(3.8,.68,.53,.37,open_eye=.0,chime=.623)
        light('Breath',tip+V((-.068,-.38,.14)),'ffb661',7.,.21,kind='POINT')
        camera((-.4,-5.93,.74),(-.23,0,1.372),58.,.742,tip,-.026)
        stage.render_plate(ROOT/'work/previews/together_b',t)


def tower_test(angles):
    import stage
    from lighthouse import Beacon
    stage.film_settings(28,100,0.)
    t=88.2 if 'o' in angles else 7.2
    stage.world(t)
    b=Beacon()
    b.gauge.pose(1,.341,.231)
    b.manual.state(1,(0.,.96,0.,0.,0.))
    b.organ.pose(1,1. if 'o' in angles else .0,(.32,.96,.04,.46),.84)
    b.wind(1,t)
    pip=Keeper(detail=.75)
    pip.root.location=(3.696,-1.06,.162)
    pip.root.rotation_euler.z=.74
    if 'a' in angles:
        camera((-7.5,-38,4.332),(1.,0,-2.684),25.51,4.,(0,-3.,2.))
        stage.render_plate(ROOT/'work/previews'/('tower_oa' if 'o' in angles else 'tower_a'),t)
    if 'b' in angles:
        camera((-17.5,-20.52,9.13),(-.63,0,.542),24.4,1.65,(-2.,-3.,2.),-.051)
        stage.render_plate(ROOT/'work/previews'/('tower_ob' if 'o' in angles else 'tower_b'),t)
    if 'c' in angles:
        stage.portrait((3.8,-.85,1.433),.75)
        camera((4.93,-7.32,2.27),(3.89,-1.,1.18),34.39,1.47,(3.69,-1.485,1.39))
        stage.render_plate(ROOT/'work/previews'/('tower_oc' if 'o' in angles else 'tower_c'),t)
    if 'd' in angles:
        camera((4.08,-4.07,1.8),(2.09,-1.68,1.3),44.4,1.54,(2.26,-1.696,1.451))
        stage.render_plate(ROOT/'work/previews/tower_d',t)
    if 'e' in angles:
        camera((4.,-4.,.927),(3.81,-1.17,.372),42.,1.08,(3.73,-1.56,.225))
        stage.render_plate(ROOT/'work/previews/tower_e',t)


def town_test(angles):
    import stage
    from harbour import Harbour
    from lighthouse import Beacon
    stage.film_settings(32,100,0.)
    t=94.0 if 'n' in angles else 4.3
    stage.world(t)
    h=Harbour()
    if 'a' in angles or 'e' in angles:
        b=Beacon()
        b.gauge.pose(1,.341,.231)
        b.organ.pose(1,1. if 'n' in angles else 0.,(.32,.96,.04,.46),.84)
        b.wind(1,t)
    for i,xyz,to,lens,stop,focus,roll in [
        ('a',(-28,-60,13.34),(-7.5,0,-2.684),28.89,2.,(0,-3.,2.),-.03),
        ('b',(-32,-9.86,.331),(-52,-9,-.11),21.75,1.62,(-52,-8.8,-1.),.127),
        ('c',(-76,-10.,3.4),(-93,3.,1.516),19.1,2.,(-93,6.,2.),.106),
        ('d',(-99,-21.5,12.21),(-119,-4.,2.851),27.5,2.3,(-118,-6.,2.),-.148),
        ('e',(15,-32,3.549),(-14.,8.,.691),28.96,1.4,(0,-3.,2.),-.031)]:
        if i in angles:
            h.wave(1,0. if 'n' not in angles else V(xyz).length+12)
            camera(xyz,to,lens,stop,focus,roll)
            stage.render_plate(ROOT/'work/previews'/('town_'+('n' if 'n' in angles else '')+i),t)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:]
    reset()
    configure(int(args[2]) if len(args)>2 else 20,100,0,True,False)
    optix()
    if args[0]=='pip':
        pip_study(args[1])
    if args[0]=='purl':
        purl_study(args[1])
    if args[0]=='pair':
        two_shot(args[1])
    if args[0]=='tower':
        tower_test(args[1])
    if args[0]=='town':
        town_test(args[1])
