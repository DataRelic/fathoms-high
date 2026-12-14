"""Stained-glass transoms, sash windows and the travelling sorting room."""
from atelier import *
from masonry import Pieces


def pane(m):
    glass=material('Post • opal glass','e5faff',.174,1.)
    nt=glass.node_tree
    if 'Sash' in nt.nodes:
        return glass
    p=nt.nodes['Principled BSDF']
    p.location=(-175,-292)
    trans=node(nt,'BsdfTransparent',-47,13,'Clear')
    trans.inputs[0].default_value=(.916,.893,.87,1.)
    fresnel=node(nt,'Fresnel',-847,393,'Rim',IOR=1.48)
    factor=node(nt,'Math',-523,393,'Sash')
    factor.operation='MULTIPLY_ADD'
    factor.inputs[1].default_value=.783
    factor.inputs[2].default_value=.049
    nt.links.new(fresnel.outputs[0],factor.inputs[0])
    mix=node(nt,'MixShader',225,193,'Reflect')
    nt.links.new(factor.outputs[0],mix.inputs[0])
    nt.links.new(trans.outputs[0],mix.inputs[1])
    nt.links.new(p.outputs[0],mix.inputs[2])
    # Stray golden light from the fanlight diffuses down the wavy glass.
    uv=node(nt,'TexCoord',-937,813,'Glazing')
    xyz=node(nt,'SeparateXYZ',-688,813,'Height')
    nt.links.new(uv.outputs['Generated'],xyz.inputs[0])
    fall=ramp(nt,xyz.outputs['Z'],[(.0,(.14,.04,.003)),(.31,(.052,.017,.003)),
              (.8,(.091,.029,.006)),(1.,(.655,.253,.023))],-449,837)
    silk=node(nt,'Emission',35,716,'Diffusion',Strength=1.06)
    nt.links.new(fall,silk.inputs['Color'])
    add=node(nt,'AddShader',468,328,'Veil')
    nt.links.new(mix.outputs[0],add.inputs[0])
    nt.links.new(silk.outputs[0],add.inputs[1])
    output=nt.nodes['Material Output']
    output.location=(686,301)
    nt.links.new(add.outputs[0],output.inputs[0])
    glass.cycles.emission_sampling='NONE'
    return glass


def arch(centre,r,base,crown):
    return [(centre-r,base),(centre+r,base)]+[
        (centre+r*cos(a),crown+r*.594*sin(a)) for a in np.linspace(0.,pi,17)]


def transom(hull,m,d,j):
    """A clear lower sash with a barley-sugar fan above it."""
    x=(j-2)*.564
    for y,r,w,b,c,ma in [(.629,.2818,.058,1.012,1.42,m.teal),
                    (.661,.262,.034,1.033,1.412,m.brass),
                    (.681,.236,.031,1.057,1.399,m.bone)]:
        for s in (-1,1):
            hull.block((x+s*(r-w/2),d*y,1.289),(w,.066,.607),ma)
        hull.block((x,d*y,b-w/2),(2*r,.066,w),ma)
        hull.custom(arch(x,r,c-.032,c),d*y,.066,ma)
    # Square off the jambs above the arches.
    hull.block((x,d*.619,1.498),(.564,.066,.226),m.teal)
    hull.custom(arch(x,.204,1.374,1.394),d*.713,.019,m.homes[(1,0,2,0,1)[j]])
    hull.block((x,d*.727,1.375),(.436,.032,.022),m.brass)
    hull.block((x,d*.727,1.448),(.019,.025,.139),m.brass)
    for s in (-1,1):
        centre=(x+s*.074,d*.728,1.423)
        p=V(centre)
        a=.994*s
        v=V((.087*sin(a),0.,.087*cos(a)))
        w=V((.006*cos(a),0.,-.006*sin(a)))
        hull.custom([(q.x,q.z) for q in (p-v-w,p-v+w,p+v+w,p+v-w)],centre[1],.023,m.brass)
    hull.block((x,d*.712,1.047),(.474,.081,.028),m.edge)


def glazing(m):
    panels=Pieces()
    for j in range(5):
        for d in (-1,1):
            x=(j-2)*.564
            y=d*.665
            if j==2 and d<0:
                # The lower half of the dispatch hatch slides up into the headboard.
                for s in (-1,1):
                    box('Post • hatch latch',(.211*s,-.713,1.277),(.021,.028,.133),m.edge,bevel=.005)
                box('Post • sash handle',(0.,-.734,1.366),(.093,.031,.014),m.brass,bevel=.004)
                continue
            panels.insert([(x+a,y,z) for a,z in ((-.222,1.033),(.222,1.033),(.222,1.393),(-.222,1.393))],
                          [(0,1,2,3) if d<0 else (3,2,1,0)],pane(m))
    panels.bake('Post • clear sashes').visible_shadow=False


def sorting_room(m):
    rng=np.random.default_rng(1920)
    tray=Pieces()
    boxwood=material('Post • honey wood','c77833',.437,grain=(87,.001,.24))
    shades=[material('Post • paper '+str(j),colour,.594,grain=(116.,.001,.064))
            for j,colour in enumerate(('ffeac5','eab278','fa775d','6da69f','b53e27','a56a38','ffeac5'))]
    tray.block((0,0,1.001),(2.937,1.279,.033),m.wood[3])
    tray.block((0,0,1.581),(2.98,1.31,.041),boxwood)
    for j in range(17):
        tray.block(((j-8)*.172,0,1.018),(.168,1.249,.011),boxwood)
    for d in (-1,1):
        # Brass rack with letters and tied brown-paper parcels.
        x=d*1.148
        tray.block((d*1.068,0,1.294),(.677,.054,.528),m.homes[0])
        tray.block((d*1.422,0,1.294),(.093,1.245,.53),m.wood[2])
        tray.block((d*.751,0,1.285),(.043,.556,.539),boxwood)
        for col in range(4):
            u=d*(.756+col*.219)
            tray.block((u,0,1.293),(.024,.452,.542),boxwood)
        for i in range(5):
            z=1.042+.117*i
            tray.block((d*1.081,0,z),(.696,.465,.017),boxwood)
            tray.block((d*1.081,0,z+.014),(.668,.453,.006),m.edge)
            if i==4:
                break
            for col in range(3):
                u=d*(.862+col*.217)
                for side in (-1,1):
                    for k in range(int(rng.integers(1,6))):
                        tray.block((u+rng.uniform(-.012,.012),side*rng.uniform(.134,.189),z+.024+.0151*k),
                                   (.159,.206,.0147),shades[int(rng.choice([0,1,3,4,6,6,6]))],
                                   rng.uniform(-.067,.067))
        for side in (-1,1):
            tray.block((x,side*.434,1.058),(.682,.366,.076),m.wood[1])
            for col in range(3):
                xx=d*(.858+col*.211)
                n=int(rng.integers(1,4))
                base=1.096
                for j in range(n):
                    h=rng.uniform(.064,.107)
                    w=rng.uniform(.114,.174)
                    y=side*rng.uniform(.416,.471)
                    z=base+h/2
                    tray.block((xx,y,z),(w,.168,h),shades[int(rng.integers(0,6))])
                    tray.block((xx,y,z),(.023,.171,h+.003),m.bone if j==1 else m.red)
                    tray.block((xx,y,z),(w+.003,.023,h+.006),m.red if j==1 else m.bone)
                    base+=h+.006
        for i in (-1,1):
            x0=d*.481
            y=i*.477
            tray.block((x0,y,1.064),(.323,.262,.03),m.wood[2])
            for j in range(int(rng.integers(5,12))):
                tray.block((x0+rng.uniform(-.021,.018),y,1.085+.0111*j),(.249,.152,.01),
                           shades[int(rng.choice([0,1,3,6,6,6]))],rng.uniform(-.168,.127))
    tray.bake('Post • pigeonholes, parcels and letters',bevel=.002)
    # Two drop lights in the centre of the through aisle.
    for x in (-.493,.493):
        bar('Post • brass pull',(x,0,1.528),(x,0,1.392),.012,m.brass,n=12)
        cylinder('Post • shade',(x,0,1.393),.087,.037,m.teal,bevel=.011,n=22)
        ball('Post • lantern',(x,0,1.368),(.068,.068,.053),m.homes[2],n=20)
    for x in (-1.02,1.02):
        for d in (-1,1):
            light('Post • shelves',(x,.552*d,1.511),'ffba59',3.68,.59,(x,d*.31,1.14),aspect=.176)
    light('Post • filament',(0.,0.,1.521),'ffcb85',5.71,.71,(0.,0.,1.04),aspect=.322)
