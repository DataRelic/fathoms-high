"""V. At full stretch. The sound leaves the mechanism and goes out across the isles."""
from performance import *
from footwork import foot_score
from lightplay import light_thread,no_shadow,magnitude,burst,sprinkle,coverage,fin_tip,Ripple,light_ball,wake
from atelier import rpos,flat_star
from harbour import ISLANDS


def direct(u):
    if u.no==25:
        return flower(u)
    if u.no==26:
        return dancer(u)
    return chase(u)



def showman(p,f):
    # Transfer on the dotted quarter. Feet stay in world space while the wooden valves sink.
    weight=pulse(f,2109,2118,2121,2131)
    pts={s:planted(foot_score(s),f) for s in (-1,1)}
    pressed=pedal_notes(f)
    for side,(co,yaw,rotx) in pts.items():
        idx=round((co.x-KEYS[0][0])/.452)
        floating=clamp((co.z-.166)*13.)
        co.z-=(1.-floating)*.061*pressed[idx]
        if side<0:
            co.x-=.026*weight
            co.z+=.146*weight
            rotx+=.283*weight
        pts[side]=(co,yaw,rotx)
    apex,anchor=pts[-1][0],pts[1][0]
    tap=beats(f,'stops',2.1,3.73)
    a=(quavers(f)-288.)*pi/3.
    settle=sum(land(f,n.start,8.6,5.43) for n in events('stops') if 0.<f-n.start<23.)
    centre=apex.lerp(anchor,clamp(.5+.447*(apex.z-anchor.z)+.15*weight))
    # Counterbalance to clear the brass rim when the left foot crosses.
    centre.x+=.047*sin(a*.91)+.027*cos(a*2.37)+.102*thump(f,2136,8.,8.)+.045*thump(f,2123,5.,5.)
    centre.x+=.183*pulse(f,2180,2188,2197,2206)+.076*thump(f,2251,8.,7.)
    centre.y+=.014*cos(a*.71)
    centre.z=.166-.028*tap
    lift=act(f,(2005,.24),(2019,.773),(2038,.484),(2047,.379),(2082,.691),
           (2103,.246),(2112,.918),(2130,.579),(2139,.332),(2146,.798),
           (2158,.139),(2170,.53),(2182,.846),(2195,.511),(2230,.794),(2268,.976))
    spin=act(f,(2009,-.11),(2023,.186),(2058,-.268),(2078,.328),(2111,-.141),
             (2125,.192),(2139,-.151),(2156,.313),(2178,-.117),(2198,.197),
             (2242,-.022),(2266,-.242))
    look=act(f,(2009,.181),(2024,.521),(2042,-.527),(2057,-.583),(2078,.679),
                (2109,.271),(2117,.65),(2129,.776),(2141,.074),
                (2149,-.427),(2161,-.024),(2174,.522),(2192,.776),
                (2218,.143),(2247,-.318),(2269,-.91))
    nod=act(f,(2009,.351),(2019,-.257),(2035,.184),(2051,-.063),(2061,.32),
              (2078,-.243),(2097,.148),(2108,-.037),(2116,-.291),(2125,-.112),
              (2134,.328),(2145,-.128),(2152,.132),(2161,-.029),(2169,.179),
              (2180,-.232),(2194,.056),(2216,-.317),(2246,-.198),(2274,-.417))
    tilt=.116*cos(a+.41)+.237*weight-.16*thump(f,2148,7.,9.)+.218*thump(f,2164,9.,9.)
    eye=blink(f,2021,2057,2075,2091,2129,2153,2171,2186,2215,2263)*(1.-pulse(f,2104,2109,2117,2122))
    w=act(f,(2009,.26),(2020,1.392),(2041,.486),(2079,1.111),
           (2095,.717),(2108,1.406),(2119,1.689),(2133,.329),(2144,1.193),
           (2161,.772),(2174,.519),(2189,1.275),(2221,.636),(2247,1.338),(2271,.585))
    return bird(p,f,centre,spin,head=(nod+.029*settle,tilt,look),
          eyes=eye,look=(look*1.207,-nod*2.7),worry=-.171+.132*weight,lift=lift,
          beak=.051+.037*tap+.15*weight+.131*thump(f,2145,6.,9.)+.071*lift,
          lean=(.08*nod,.117*sin(a+.364)+.072*settle,0.),
          bounce=.0164-.05*tap+.018*cos(a),stretch=-.062*settle+.038*cos(a*1.15),steps=pts,
          loads=cushion(f,foot_score(-1),foot_score(1)),
          left=(.154*cos(a),w+.254*sin(a),-.136*w),right=(-.008+.189*sin(a),-w+.178*cos(a),.093*w),
          cap=(.064*settle,.083*land(f,2112),.012),fluff=(.283*settle,.227*sin(a),.191*weight))


def gust(w,f):
    xyz=travel(f,(1996,14.498,-.313,1.677),(2013,14.376,-.574,1.651),
                 (2038,13.617,-1.411,2.337),(2053,12.931,-1.619,2.163),
                 (2076,12.016,-1.689,2.472),(2102,11.672,-1.941,2.976),
                 (2143,11.087,-2.183,2.722),(2164,10.79,-2.394,2.609),
                 (2181,9.603,-3.659,2.814),(2195,7.511,-5.822,3.427),
                 (2214,3.65,-7.419,4.11),(2232,-1.672,-7.934,3.122),
                 (2249,-5.198,-6.847,3.729),(2269,-9.474,-4.936,4.611),
                 (2283,-12.573,-4.615,4.031),(2299,-15.398,-5.672,3.761),
                 (2312,-17.169,-7.427,4.09),(2326,-17.484,-10.382,5.178),
                 (2342,-14.843,-12.486,4.913),(2366,-10.868,-9.684,4.156))
    rot=act(f,(2009,-.184,-.074,.249),(2024,.244,.143,.176),
              (2043,-.414,.108,.381),(2063,.145,-.126,.123),(2076,-.26,.194,.211),
              (2110,.39,.101,.323),(2140,-.157,-.149,.096),(2168,-.35,-.127,.483),
              (2188,-.556,.292,.795),(2200,.012,.233,.606),(2215,.592,-.12,.269),
              (2231,.41,-.247,-.037),(2249,.023,.316,-.44),(2263,-.29,.228,-.447),
              (2284,-.681,-.318,.164),(2303,-.273,.077,.531),(2317,.428,.363,1.063),
              (2332,.654,.082,2.157),(2354,.134,-.286,3.583),(2371,.019,-.33,4.072))
    phase=f*.099+.175*sin(f*.041)+.006*max(0.,f-2160)
    laugh=sing(f,'ride',1.57,6.1,.43)
    return swim(w,f,xyz,rot,.969,phase,push=.88+.45*smooth(2153,2223,f),bank=rot[0]*1.247,
         spread=.274+.496*sin(f*.159)+.41*laugh,twist=.41*cos(f*.063),
         eyes=blink(f,2016,2055,2078,2096,2167,2185,2217,2239,2275,2310,2344),
         look=(-.773,-.437+.33*cos(f*.081)),chime=.396+1.146*laugh)


def footlights(tower):
    lights=[]
    for i,(_,slot) in enumerate(tower.organ.hinges):
        length,r=tower.organ.sizes[i%4]
        g=light('Voice • warm interior '+str(i),(0.,0.,length*.856),'ff921d',24.,r*.31,
                kind='POINT',parent=slot)
        lights.append(g)
    return lights


def mouths(tower,f,lights):
    data={}
    org=tower.organ
    _,levels,call,_=organ_state(f)
    for i,(_,slot) in enumerate(org.hinges):
        length,r=org.sizes[i%4]
        key(lights[i].data,f,energy=1.17+length*(14.*levels[i]+1.29*call))
        m=transform(slot)
        data[i]=(m@V((0,0,length)),m.to_3x3().col[2].normalized(),r)
    m=transform(org.main)
    data['post']=(m@V((0.,0.,3.95)),m.to_3x3().col[2].normalized(),1.353)
    return data


def carillon(u,history):
    """The pressure wave itself, a short shower of light and a string of sparks on each crest."""
    with collection('Score  •  The bell mouths'):
        a,b=u.take.first-2,u.take.end+2
        for j,n in enumerate(events('stops')):
            hit=round(n.start)
            if not 2038<=hit or hit<a-44 or hit>b:
                continue
            index=bell_index(n.pitch)
            if hit in history:
                point,direction,r=history[hit][index]
            else:
                # The horns have been fully extended since the first phrase.
                point,direction,r=history[a][index]
            life=30.+min(15,n.length*.671)
            if hit+life<a-1 or direction.z<.081:
                continue
            # One pressure front overtakes the lens at the bottom of Purl's swoop.
            near=hit==2189
            ripple=Ripple('Bell • note '+str(j),n.start,point,direction,382+j,life,.288+.038*(j%3),
                  r,.057 if j%2 else .084,['ffd774','ffc262','fff6b7','ff9a4a'][j%4],.822 if near else 1.491,
                  rich=bool(j%3),drift=(0.,0.,1.523))
            ripple.animate(a-1,b+1)
            if hit+24>a:
                burst('Bell • foam '+str(j),n.start,point,direction,a,b,731+j,1.482,
                   97,.293,.0043,.461,27.,5.3,power=4.721 if near else 8.357,tints=('ffb057','ffe29b','ffe694'))


def fountains(u,views):
    """Sixteen curved flower stamens carried on the attack of the organ."""
    with collection('Score  •  Fire lilies'):
        for i in range(16):
            start=round(register_open(i))
            origin,axis,r=views[start][i]
            normal=V((axis.x,axis.y,0.)).normalized()
            tangent=V((-normal.y,normal.x,0.))
            gold=['ffe8a2','ffa447','fff2b9','ffcc74'][i%4]
            life=[46,41,44,38][i%4]
            h=[10.98,7.2,12.75,9.4][i%4]
            path={}
            for j in range(life+1):
                s=j/life
                a=3.44*s
                d=9.17*s-5.01*s*s+1.363*sin(a)*s
                corner=smooth(.016,1.,s)
                tt=corner*10.18+1.36*sin(5.77*s)*s
                z=h*s*(.571+.687*sin(2.157*s))+.353*sin(a)
                path[start+j]=origin+normal*d+tangent*tt+V((0.,0.,z))
            wake('Reed '+str(i+1),path,life=25.,size=1.74,power=8.322,tints=(gold,'ff993e','ffffba'),
                  seed=814+i,last=u.take.end+2,count=158,strands=3,braid=1.541,dust=1.563,spacing=.634)
            flare=light_ball('Tongue '+str(i+1),.206,gold,12.)
            for f in coverage(start-2,min(start+life+2,u.take.end+2),1):
                size=.0001+pulse(f,start-1.,start+3.,start+life-7.,start+life)
                key(flare,f,location=path[min(start+life,max(f,start))],
                    scale=(size,)*3,rotation_euler=(f*.088,i*.57,.087*f))


def flower(u):
    u.set(tower='wide',pip=.61,calf=2,city=(0,1,2,3,4,5,7,8,9,10,11,12,15,16,17))
    with collection('Light  •  Brass'):
        fills=footlights(u.tower)
        light('Sun • low strip',(5.571,-8.062,5.733),'ffca86',741.,5.114,(.582,-2.546,.733),aspect=.211)
        light('Sky • strip',(-11.019,-3.18,1.846),'49caff',535.,5.194,(-6.832,0.,.716),aspect=.31)
        light('Dial • gilt',(.239,-1.733,7.138),'ffba48',47.,.418,kind='POINT')
        lamp=light('Lantern • blast',(0.,-1.681,6.923),'ffca4b',214.,.71,kind='POINT')
        crest=light_ball('Compass • Polaris',.626,'fff0be',12.891,bulb=16.8)
    with collection('Signal  •  A new voice'):
        burst('Vane • the first downbeat',2011,(0.,-.103,6.951),(0.,-.825,.21),
               2009,2046,885,1.041,224,.187,.0081,1.16,32.,4.,tints=('ffe8a5','ffa541'),power=8.069)
    views={}
    for f in u.frames:
        energy=sing(f,'stops',1.44,8.,.521)
        u.play(f,lamp=(.288+.123*energy)*(1.-.773*thump(f,2072,9.,8.)))
        showman(u.pip,f)
        gust(u.purl,f)
        views[f]=mouths(u.tower,f,fills)
        key(lamp.data,f,energy=4.+637.*smooth(2026,2012,f))
        key(crest,f,location=(0,-.091,6.951),scale=(.0001+smooth(2022,2013,f),)*3,
            rotation_euler=(0,-.15+.071*(f-2013),0))
        pos=travel(f,(2009,.166,-.877,6.947),(2013,.064,-1.484,6.947),
                (2019,-.46,-4.868,6.851),(2029,-2.037,-12.393,5.517),
                (2045,-6.311,-20.552,2.207),(2060,-10.481,-22.556,1.428),
                (2076,-15.244,-22.503,5.662),(2091,-19.538,-19.711,12.732),
                (2117,-24.278,-8.374,21.967))
        at=act(f,(2011,0.,0.,6.951),(2016,.02,.0,6.957),(2022,.093,.0,6.086),
             (2032,.34,.0,3.017),(2047,-.082,-.184,1.384),(2067,-.283,.0,1.442),
             (2086,-.051,.0,1.116),(2114,.541,.0,.739))
        mm=act(f,(2009,29.5),(2016,29.1),(2037,24.42),(2052,25.637),(2077,26.863),(2116,27.661))
        roll=act(f,(2009,-.19),(2015,-.094),(2032,.069),(2051,.016),(2083,-.079),(2113,.174))
        u.view(f,pos,at,mm,1.61,at,roll,bloom=1.12+.41*smooth(2025,2013,f),
             exposure=-.201+.507*smooth(2021,2012,f),callPoint=(0,0,1.283),callRange=6.557,
             callPower=.184*energy,callColor=(1.15,.456,.107))
    carillon(u,views)
    fountains(u,views)


def dancer(u):
    u.set(tower='deck',pip=1.123,portrait=((3.79,-1.165,1.48),.763,.945,1.198))
    with collection('Brass  •  The footlights'):
        spill=light('Manual • return',ZERO,'ff9f38',43.,.611,kind='POINT')
        for j,(n,(leg,i)) in enumerate(zip(events('stops'),STEPS,strict=True)):
            if not 2102<n.start<2173:
                continue
            start=V(KEYS[i])+V((0.,-.416,.022))
            burst('Pedal • notes '+str(j),n.start,start,(0,-.16,1.),2106,2177,
                   182+j,.334,29,.067,.0063,.823,18.,3.52,tints=('fff398','ffbe4a'),power=6.52)
    for f in u.frames:
        u.play(f,lamp=.037)
        k=showman(u.pip,f)
        q=quavers(f)
        pos=travel(f,(2101,5.411,-6.446,.921),(2124,4.632,-6.283,1.096),
                  (2142,3.957,-6.176,1.443),(2161,3.233,-6.048,1.942),(2177,2.825,-5.736,2.471))
        at=act(f,(2101,3.778,-1.122,1.284),(2117,3.85,-1.19,1.211),(2130,3.741,-1.173,1.176),
                  (2142,3.68,-1.14,1.113),(2156,4.005,-1.13,1.179),(2176,3.836,-1.126,1.174))
        focus=k.eye.lerp(V((at[0],-1.27,.246)),.404*pulse(f,2123,2138,2146,2161))
        mm=act(f,(2102,32.12),(2125,30.73),(2143,29.02),(2176,31.017))
        key(spill,f,location=(3.971+.873*sin(q*.641),-2.142,.127))
        key(spill.data,f,energy=2.622+13.81*sing(f,'stops',1.,5.2,.322))
        u.view(f,pos,at,mm,1.557,focus,.04*sin(q*.497),exposure=-.269,bloom=.788)


# The call becomes a shooting star. The first few metres are shared by both camera angles.
# The camera and the three parts of the chord each take a different route under the bridge.
MESSENGER=Track(
    (2235,-5.784,-2.172,2.762),(2238,-6.184,-2.338,2.839),
    (2246,-7.139,-2.779,2.608),(2257,-8.217,-3.241,2.279),
    (2271,-10.221,-3.532,3.149),(2286,-14.769,-3.632,4.881),
    (2300,-19.291,-3.493,5.711),(2319,-25.339,-5.63,3.961),
    (2334,-32.239,-9.293,1.263),(2346,-37.856,-10.872,.557),
    (2358,-45.437,-9.963,-.779),(2368,-52.315,-8.981,-1.694),
    (2378,-59.781,-7.728,-1.893),(2391,-69.359,-6.488,-1.196),
    (2400,-75.321,-7.167,-.353),(2410,-81.429,-8.185,1.836),
    (2421,-88.167,-6.346,2.579),(2431,-94.468,-2.895,4.441),
    (2442,-101.556,1.955,6.276),(2453,-108.178,3.126,6.719),
    (2463,-115.309,.928,7.875),(2471,-121.592,.249,10.592),
    (2482,-131.436,-1.893,15.473),(2499,-149.448,-5.451,17.652),
    (2515,-172.324,-10.392,19.725),(2531,-206.584,-20.185,22.128),
    (2549,-253.423,-29.595,22.463),free=True)


def message(f,voice=0):
    centre=V(MESSENGER(f))
    if not voice:
        return centre
    a=.1138*(f-2238)+voice*tau/3.+.603*sin(f*.0419)
    expand=act(f,(2238.,0.),(2257.,.67),(2285.,.58),(2304.,1.48),(2333.,1.133),
               (2353.,2.124),(2369.,1.243),(2383.,1.87),(2405.,2.14),(2423.,1.583),
               (2444.,1.11),(2457.,1.721),(2474.,2.044),(2500.,4.1),(2511.,2.379),
               (2539.,.112))
    t=(V(MESSENGER(f+1.41))-V(MESSENGER(f-1.41))).normalized()
    u=t.cross(V((0.,0.,1.))).normalized()
    v=u.cross(t)
    return centre+(u*cos(a)+v*sin(a)*.779)*expand-t*(.674+.387*cos(a*.693))*expand


def intensity(f):
    return .83+.337*sing(f,'beacon',1.,4.13,.583)+.524*thump(f,2244,5.,11.)+.358*thump(f,2499,3.,21.)


def swell(start):
    """The last crescendo widens by a third as it clears the roof of the campanile."""
    return .227+.079*pulse(start,2440.,2462.,2471.,2501.)


def messenger(u):
    """One incandescent heart and three voices wound about it. The spin reads across the cut."""
    with collection('Score  •  Westing'):
        first=u.take.first-2
        last=u.take.end+2
        star=light_ball('Note • an octave out',.376,'fff5c1',17.71,bulb=25.)
        pearl=light('Note • halo',ZERO,'ffb23e',86.,.619,kind='POINT')
        petals=[]
        pigments=['ffe89a','ff9551','fff4c4','86edff']
        for i,hue in enumerate(pigments):
            if i:
                petals.append(light_ball('Note • round '+str(i),.111,hue,10.141))
            path={f:message(f,i) for f in range(2238,2534)}
            wake('Call • voice '+str(i),path,life=13.8 if i==0 else 12.9,size=1.148 if not i else .739,
                 power=7.143 if not i else 5.279,tints=(hue,'ffbb65' if not i else hue),
                 seed=81337+i,first=first,last=last,count=1611 if not i else 775,
                 strands=3 if not i else 2,step=1,spacing=.694,braid=1.98,dust=1.631)
        for f in u.frames:
            gain=pulse(f,2235,2241,2531,2540)
            size=.0001+gain*intensity(f)*(1.+.653*smooth(2474,2531,f))
            rot=(.094*f,.045*f,.162*sin(f*.066))
            key(star,f,location=message(f),rotation_euler=rot,scale=(size,)*3)
            key(pearl,f,location=message(f))
            key(pearl.data,f,energy=105.*size)
            for j,p in enumerate(petals):
                s=size*(.769+.263*cos(f*.211+j*4.))
                key(p,f,location=message(f,j+1),rotation_euler=(.222*f,.094*f,-.061*f),scale=(s,)*3)
        for j,n in enumerate(events('beacon')):
            t=n.start
            if t>last:
                break
            axis=message(t+1.)-message(t-1.)
            tone=['ffe993','ffa051','8ceafb'][j%3]
            ripple=Ripple('Chorus • '+str(j),t,message(t),axis,2614+j,23.1,.123,
                      .307,swell(t),tone,2.176,rich=(j%3==0))
            ripple.animate(first,last)
            if j%3==0:
                burst('Chorus • coda '+str(j),t,message(t),axis,first,last,149+j,1.164,
                      153,.29,.0009,1.228,29.,3.322,tints=('ffffce',tone),power=11.74)


def draught(u):
    """The calf catches a gust. The two wakes are attached to the articulated wing tips."""
    with collection('Purl  •  Wind'):
        first=u.take.first-2
        last=u.take.end+2
        tips={-1:{},1:{}}
        poses={}
        for f in range(2154,2374):
            poses[f]=gust(u.purl,f)
            for s in tips:
                tips[s][f]=fin_tip(u.purl,s)
        for s in tips:
            wake('Singing fin '+str(s),tips[s],life=18.5,size=.68,power=5.472,
                 seed=82539+s,tints=('59cfff','f7ffdf'),first=first,last=last,
                 count=541,strands=2,step=2,spacing=.916,braid=1.476,dust=1.552)
        return poses


WEST=Track(
    (2237,-4.949,-14.487,6.684),(2252,-9.965,-13.849,5.417),
    (2263,-11.218,-12.474,3.591),(2274,-11.311,-11.487,2.751),
    (2286,-11.276,-10.45,3.391),(2298,-12.187,-9.793,4.469),
    (2310,-14.428,-6.676,6.38),(2322,-18.822,-2.077,6.448),
    (2334,-24.682,-4.747,4.469),(2345,-30.094,-9.129,2.864),
    (2359,-38.14,-12.949,1.113),(2371,-46.115,-11.176,-1.189),
    (2380,-52.454,-9.437,-1.484),(2391,-60.323,-6.404,-1.583),
    (2401,-67.91,-5.359,-1.139),(2414,-76.583,-8.634,.21),
    (2424,-82.431,-10.015,2.472),(2433,-88.421,-9.227,2.46),
    (2446,-96.184,-2.118,4.497),(2456,-102.285,3.725,5.784),
    (2465,-108.28,5.726,7.333),(2475,-116.127,3.336,8.98),
    (2484,-123.594,1.029,12.774),(2499,-137.132,-.958,17.192),
    (2515,-146.006,-4.292,18.82),(2532,-150.641,-5.917,19.574),
    (2556,-152.517,-6.781,19.732),free=True)


def whip(u,f,p,s):
    """A single camera throughout the two reels. Carry the eye from the keeper to the call."""
    if f<=2281:
        pos=travel(f,(2166,15.386,-6.768,5.631),(2176,14.455,-8.444,4.963),
                 (2191,12.488,-10.521,3.729),(2208,6.187,-12.382,3.581),
                 (2224,-.148,-13.818,4.359),(2237,-4.949,-14.487,6.684),
                 (2252,-9.965,-13.849,5.417),(2263,-11.218,-12.474,3.591),
                 (2274,-11.311,-11.487,2.751),(2286,-11.276,-10.45,3.391))
        at=travel(f,(2167,8.544,-2.476,2.781),(2177,8.15,-3.057,2.477),
                (2193,6.415,-4.585,2.956),(2206,4.454,-5.515,3.441),
                (2219,2.166,-6.784,3.437),(2230,-.799,-6.164,2.942),
                (2244,-4.428,-5.181,2.993),(2256,-6.649,-5.671,3.394),
                (2271,-9.68,-4.42,3.971),(2284,-13.473,-4.031,4.474))
        mm=act(f,(2163,24.509),(2179,26.482),(2198,21.063),(2226,22.162),
               (2242,25.898),(2255,23.492),(2274,29.513))
        roll=act(f,(2169,.084),(2196,-.123),(2220,.091),(2241,.182),(2258,-.059),(2277,-.129))
        focus=p.eye.lerp(s,smooth(2231,2249,f)*.718)
    if f>=2264:
        if f<=2281:
            previous=(V(at),mm,roll,focus)
        pos=WEST(f)
        wb=act(f,(2268,.481),(2285,.411),(2297,.289),(2311,0.))
        look=act(f,(2268,.116),(2308,.177),(2324,.321),(2352,.238),(2371,.419),
                 (2392,.291),(2419,.317),(2433,.212),(2459,.224),(2487,.316),(2529,.03))
        at=s.lerp(message(f+8.1),look)
        if wb>0.:
            at=at.lerp(p.eye,wb)
        at.z+=act(f,(2270,.21),(2294,-.117),(2321,-.059),(2357,.511),(2383,.313),
                 (2419,.597),(2447,.528),(2460,.409),(2480,-.172),(2494,-.694),(2539,-1.387))
        mm=act(f,(2267,23.317),(2291,26.41),(2327,24.637),(2365,19.37),
               (2380,17.146),(2409,22.816),(2433,23.689),(2458,19.945),
               (2484,24.684),(2509,32.977),(2547,40.461))
        roll=act(f,(2267,-.104),(2282,.067),(2306,.098),(2336,-.13),(2359,-.208),
             (2378,.113),(2399,.079),(2416,-.105),(2447,.233),(2462,-.194),
             (2479,-.143),(2497,.051),(2526,.003),(2549,0.))
        focus=s.lerp(p.eye,wb) if wb>0. else s
        if f<=2281:
            k=smooth(2264,2281,f)
            at=previous[0].lerp(at,k)
            mm=previous[1]*(1.-k)+mm*k
            roll=previous[2]*(1.-k)+roll*k
            focus=previous[3].lerp(focus,k)
    u.view(f,pos,at,mm,1.411+.31*smooth(2262,2324,f),focus,roll,
          bloom=.951,exposure=-.142,callPoint=s,
          callPower=(.288*intensity(f)+.267*thump(f,2499,4.,10.))*pulse(f,2236,2242,2530,2543),
          callRange=1.451+.53*sing(f,'beacon')+4.31*smooth(2499,2532,f),
          callColor=(1.46,.712,.127))


def chase(u):
    home=u.no==27
    # The radiation of the moving rings is recorded outside the beauty pass.
    # Set an independent floor to avoid under-sampling the fast transparent arcs.
    u.s['Filament samples']=128 if home else 274
    u.set(tower='wide' if home else None,pip=.704 if home else 0.,calf=3 if home else -1,
          city='all' if home else (0,1,2,3,4,5,6,7,14,15,16,18),power=.571,time=96.2)
    if home:
        poses=draught(u)
    messenger(u)
    with collection('Light  •  Racing'):
        if home:
            fills=footlights(u.tower)
            kicker=light('Sheet • moonlight',ZERO,'5be9ff',179.,2.343,kind='POINT')
            scoop=light('Sheet • gold',ZERO,'ffcf91',48.,2.147,kind='POINT')
            light('Sheet • glare',(5.862,-5.207,6.311),'ffce97',689.,4.612,(3.7,-1.223,1.6))
        light('Bridge • high water',(-49.274,-10.402,-2.312),'ffbd76',171.,.842,kind='POINT')
        light('Bridge • low water',(-54.725,-7.257,-2.741),'66b5ff',116.,.65,kind='POINT')
        light('Harbour • lantern',(-109.288,5.625,12.283),'ff9756',611.,6.212,(-121.,-4.,8.1))
        light('Mill • a cool wind',(-94.11,-.244,12.013),'5de0ff',878.,7.461,(-93.,11.,5.))
    views={}
    for f in u.frames:
        s=message(f)
        u.play(f,radius=s.length+6.552,lamp=(.146-.077*thump(f,2194,6.,8.))*smooth(2327,2294,f))
        if home:
            showman(u.pip,f)
            views[f]=mouths(u.tower,f,fills)
            p=poses[f]
            key(kicker,f,location=p.nose+V((1.51,1.99,2.027)))
            key(scoop,f,location=p.nose+V((-1.53,-2.317,.819)))
            key(scoop.data,f,energy=47.+46.*sing(f,'ride'))
        else:
            p=None
        whip(u,f,p,s)
    if not home:
        return
    origin,axis,r=views[2238]['post']
    with collection('Call  •  Off the lip'):
        burst('Throat • release',2237,origin,axis,2233,2276,1471,1.268,258,.217,.00183,
               .614,31.,4.316,tints=('ffa93a','fff0c6'),power=7.76)
        Ripple('The leap',2238,origin,axis,147,37.,.146,r,.057,'ffde80',2.684).animate(2235,2274)
    carillon(u,views)
