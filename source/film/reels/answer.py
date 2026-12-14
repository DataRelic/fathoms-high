"""VII. The resolving note. The pupil, the lamp, the high water mark."""
from performance import *
from footwork import PAD
from touch import nuzzle
from afterlight import light_cones
from lightplay import light_thread,no_shadow,magnitude,burst,sprinkle,coverage,fin_tip,Ripple,light_ball,wake


def direct(u):
    if u.no<35:
        return (fourth,surprise)[u.no-33](u)
    if u.no in (35,36):
        return iris(u)
    return (wonder,leap)[u.no-37](u)


def listen_hard(k,f):
    foot={side:planted(steps,f) for side,steps in PAD.items()}
    jolt=land(f,3064,14.86,12.711)
    w=act(f,(3017,.533),(3054,.518),(3067,.44),(3094,.54),
          (3124,.404),(3139,.522),(3171,.472),(3258,.561),(3322,.453),
          (3363,.496),(3387,.644),(3421,.471),(3480,.451))
    root=foot[-1][0].lerp(foot[1][0],w)
    head=act(f,(3019,-.195,-.097,.144),(3043,-.219,-.117,.152),
               (3056,-.157,-.018,.112),(3064,-.078,.14,.11),(3077,-.09,.091,.134),
               (3094,-.177,-.088,.101),(3113,-.141,-.187,-.143),
               (3122,-.242,-.154,-.243),(3139,-.357,-.093,.112),
               (3159,-.398,-.053,.257),(3250,-.339,.011,.284),
               (3289,-.414,-.06,.322),(3331,-.316,-.098,.295),
               (3351,-.263,-.079,.226),(3366,-.039,.114,.124),(3384,-.249,.146,.266),
               (3400,-.291,-.071,.253),(3436,-.359,-.179,.221),(3476,-.39,-.139,.309))
    yaw=act(f,(3020,1.066),(3055,1.054),(3067,.918),(3109,.876),(3129,.607),
            (3155,.727),(3335,.841),(3361,.739),(3394,.816),(3468,.916))
    tilt=act(f,(3022,.039),(3054,.041),(3067,-.156),(3097,-.074),(3146,-.11),
               (3333,-.153),(3367,.047),(3393,-.075),(3448,-.006))
    beak=act(f,(3022,.001),(3057,.011),(3066,.133),(3091,.071),(3111,.021),
              (3137,.129),(3164,.162),(3247,.122),(3308,.277),(3351,.286),(3369,.026),
              (3382,.127),(3394,.297),(3414,.196),(3475,.091))
    arms=act(f,(3022,.054),(3060,.067),(3068,.461),(3098,.094),(3138,.358),
               (3168,.211),(3248,.166),(3336,.379),(3362,.189),(3378,.468),
               (3395,1.031),(3426,.78),(3479,.327))
    lift=act(f,(3021,.074),(3052,.145),(3066,1.201),(3085,.568),(3124,.789),
             (3150,1.078),(3238,.941),(3323,1.199),(3357,.972),(3366,.327),
             (3385,1.276),(3444,1.102))
    gaze=act(f,(3030,.93,.21),(3044,.82,-.034),(3058,.736,-.27),(3064,.981,.663),
              (3086,.918,.179),(3104,.763,.27),(3122,.614,.477),(3138,1.,.865),
              (3155,.911,.795),(3271,.891,.762),(3326,.925,.947),(3356,.957,.823),
              (3365,.774,-.237),(3378,.831,.284),(3409,.978,.979),(3480,.823,.528))
    eyes=smooth(3042,3051,f)*blink(f,3062,3099,3128,3168,3262,3318,3361,3392,3442)
    growth=act(f,(3019,.014),(3061,.012),(3066,.074),(3085,.003),(3122,.012),(3142,.073),
               (3251,.023),(3348,.053),(3368,-.037),(3395,.098),(3447,.019))
    return bird(k,f,root,yaw,head=head,eyes=eyes,look=gaze,
             worry=.109+.347*pulse(f,3047,3057,3116,3147)-.38*smooth(3361,3387,f),lift=lift,beak=beak,
             lean=(tilt,-.041*jolt+.027*sin(f*.117),.008),stretch=growth+.038*jolt,
             bounce=growth*.444+.043*jolt-.015,
             left=(.163*arms,arms+.183*thump(f,3388,13.,16.),-.106*arms),
             right=(.057,-arms*.93,.071*arms),
             cap=(.058*jolt,-.059*jolt,.024*thump(f,3068,7.,13.)),
             fluff=(.141*land(f,3067,13.,18.),.158*land(f,3069,13.,17.),.05*jolt),
             steps=foot,breath=.42,gaze_drift=.519)


def hear(w,f,k=None):
    # Start with a fraction of a beat on the same seam, before the bodies separate.
    pressure=thump(f,3033.24,5.0,15.)
    pos=V(travel(f,(3030,5.638,-1.505,1.48),(3051,5.761,-1.566,1.517),
                (3066,5.957,-1.518,1.61),(3081,6.212,-1.44,1.827),
                (3095,6.332,-1.604,1.738),(3107,6.447,-1.993,1.568),
                (3118,6.938,-2.911,1.582),(3131,7.926,-3.331,2.099),
                (3146,8.641,-3.24,2.412),(3166,9.122,-2.724,2.281),
                (3191,9.286,-2.131,2.18),(3203,9.382,-1.911,2.398),
                (3242,9.389,-1.316,2.618),(3267,9.466,-1.172,2.444),
                (3290,9.601,-.994,2.552),(3312,9.732,-.881,2.683),
                (3339,9.739,-.816,2.578),(3353,9.7,-.792,2.15),
                (3368,9.202,-1.127,1.607),(3380,8.69,-1.616,1.534),
                (3394,8.298,-1.707,1.797),(3405,8.617,-1.356,2.132),
                (3420,10.733,-.676,2.436),(3434,13.482,.237,3.152),
                (3452,17.798,1.231,4.561),(3470,21.462,2.211,5.42)))
    # Let the body turn about its centre of buoyancy. The trailing flukes clear the gallery.
    pos.x+=1.638*pulse(f,3099.,3126.,3143.,3349.)
    pos.y-=.495*pulse(f,3106.,3129.,3139.,3164.)
    if f<3062:
        anchor=k.nose+V((-.014,.015,.029))
        pos=anchor.lerp(pos,smooth(3040.,3062.,f))
    rot=act(f,(3020,.093,-.217,.091),(3035,.065,-.215,.084),(3052,-.187,-.146,.119),
             (3068,-.213,.078,.136),(3082,.113,.068,.233),(3096,.197,-.193,.467),
             (3109,.438,-.118,1.32),(3120,.517,.232,2.199),(3136,.108,.302,2.972),
             (3153,-.117,.177,3.327),(3171,.11,.108,3.441),(3195,.179,.163,3.432),
             (3239,.061,.311,3.393),(3272,-.041,.212,3.424),(3313,-.123,.27,3.377),
             (3339,.062,.214,3.506),(3358,.253,-.158,4.198),(3371,.216,-.103,5.507),
             (3384,-.113,.128,6.181),(3395,-.148,.326,6.987),
             (3408,.556,.171,8.348),(3420,.597,.125,9.285),(3431,.164,.287,9.731),
             (3448,-.282,.339,9.735),(3471,-.116,.223,9.581))
    pos=nuzzle(w,f,k,pos,rot)
    gaze=act(f,(3017,-.85,.152),(3044,-.73,-.126),(3060,-.857,.378),
              (3076,-.987,.041),(3095,.41,.395),(3101,.769,.526),
              (3123,.831,.881),(3143,.662,.639),(3290,.811,.816),
              (3357,-.796,-.363),(3385,-.838,.035),(3401,.096,.614),(3426,.723,.673))
    eyes=blink(f,3065,3091,3113,3131,3199,3282,3357,3389,3412,3447,down=2.96,up=3.6)
    eyes*=smooth(3039.,3048.,f)
    push=act(f,(3019,.247),(3048,.348),(3075,.619),(3102,.86),(3119,1.034),(3150,.72),
             (3226,.436),(3307,.44),(3342,.646),(3361,1.14),(3385,.73),(3409,1.141),
             (3428,1.314),(3469,.932))
    phase=3.8+(f-2836)*.0586+.13*sin((f-2836)*.0586)+1.24*smooth(3093,3134,f)+3.6*smooth(3339,3445,f)
    spread=act(f,(3021,.274),(3041,.336),(3060,-.116),(3069,.431),(3099,-.089),(3123,.772),
               (3148,.164),(3221,.196),(3325,.241),(3358,.775),(3382,.272),(3398,-.365),
               (3421,.718),(3439,-.34),(3457,.339),(3474,.513))
    return swim(w,f,pos,rot,.954,phase,push=push,bank=.23+rot[0]*1.519,
            spread=spread,twist=-.22+.478*sin(.046*f),eyes=eyes,look=gaze,
            chime=.14+.797*sing(f,'look jump',2.,8.,.464)+.463*pressure+.169*sing(f,'mother'))


def discovery(u):
    u.set(tower='deck',pip=1.12,calf=3,power=.42,portrait=((5.548,-1.294,1.561),.784,.836,1.098))
    with collection('Return  •  Lighting'):
        sea=light('Lamp • the answer',ZERO,'6efbff',.31,.127,kind='POINT')
        reflection=light('Light • setting',ZERO,'ff964e',1.7,.113,kind='POINT')
        ember=light('Breath',ZERO,'ffb862',5.,.219,kind='POINT')
        light('A voice • afar',(11.312,-5.063,7.196),'4ce4ff',241.,4.383,(7.462,-2.091,1.72))
    for f in u.frames:
        u.play(f,lamp=.021)
        k=listen_hard(u.pip,f)
        p=hear(u.purl,f,k)
        gem=p.mat@u.purl.landmark(3)
        key(sea,f,location=gem+V((-.023,-.17,.116)))
        key(sea.data,f,energy=.014+1.37*smooth(3026,3036,f)+2.618*thump(f,3038,7.,22.)+
                      3.714*sing(f,'look',1.,6.,.34))
        key(reflection,f,location=gem+V((.187,-.207,.104)))
        key(reflection.data,f,energy=.364+1.306*thump(f,3036,13.,19.))
        key(ember,f,location=k.nose+V((-.067,-.383,.138)))
        key(ember.data,f,energy=1.42+3.921*smooth(3052,3022,f))
        yield f,k,p,gem


def fourth(u):
    surface={}
    for f,k,p,gem in discovery(u):
        surface[f]=gem
        recoil=land(f,3036,19.,19.)
        pos0=gem+V((-.081,-.983,.414))*(.839+.011*recoil)
        pos1=V(travel(f,(3021,7.441,-2.713,2.638),(3043,7.312,-3.013,2.452),
                    (3061,7.002,-4.28,2.176),(3079,6.389,-5.883,1.765),
                    (3094,6.039,-6.763,1.932),(3124,5.424,-8.089,2.291)))
        gather=smooth(3035,3073,f)
        pos=pos0.lerp(pos1,gather)
        at=gem.lerp(p.eye.lerp(k.eye,.194),smooth(3044,3086,f))
        at=at.lerp(V((6.442,-1.942,1.62)),.639*smooth(3085,3123,f))
        mm=act(f,(3023,66.7),(3032,66.6),(3047,55.614),(3087,49.632),(3123,43.196))
        stop=act(f,(3022,6.27),(3043,5.032),(3078,1.707),(3119,1.324))
        focus=gem.lerp(p.eye,smooth(3051,3079,f))
        u.view(f,pos,at,mm,stop,focus,-.028+.047*gather+.016*recoil,
           exposure=-.549-.42*thump(f,3037,5.,24.)+.396*gather,
           bloom=.672+.306*gather,callPoint=gem,callRange=.178+.156*gather,
           callColor=(.218,1.126,1.356),callPower=.164*smooth(3027,3036,f)+.784*thump(f,3038,7.,27.))
    with collection('Music  •  Filled with light'):
        lamplight=light_ball('Home • the fourth point',.104,'a6fff9',8.456)
        for f,point in surface.items():
            t=f-3028.
            size=.0001+1.159*thump(f,3038.,8.,17.)
            key(lamplight,f,location=point,rotation_euler=(.245,-.175+.0123*t,-.134),scale=(size,)*3)
        n=V((-.118,-.903,.377))
        for j,t in enumerate((3037,3043,3053)):
            Ripple('The quiet bell '+str(j),t,surface[t],n,529+j,29.,.0113,.083,.0136,
                   ('93fffd','fff4ab','7ae8ff')[j],.77,rich=j==0).animate(3023,3122)
        burst('A new light',3036,surface[3036],n,3029,3083,318,.188,156,.013,.00031,
              1.141,26.,5.9,tints=('ffec94','d9fcff','66efff'),power=8.18)


def surprise(u):
    for f,k,p,gem in discovery(u):
        pos=travel(f,(3114,6.468,-9.883,1.251),(3129,6.588,-10.841,.938),
                  (3151,6.167,-11.913,.519))
        at=travel(f,(3114,6.484,-1.667,1.438),(3129,7.181,-1.298,1.917),
                 (3152,7.689,-1.177,2.379))
        mm=act(f,(3117,34.26),(3132,33.83),(3151,36.244))
        focus=k.eye.lerp(p.mat@V((.53,.56,.041)),.574)
        u.view(f,pos,at,mm,1.486,focus,.033+.048*smooth(3116,3149,f),
              exposure=-.146,bloom=.866,callPoint=(11.,-.2,5.4),callRange=3.171,callPower=.237,
              callColor=(.209,.889,1.206),silk=.427)


ATLAS_SIZE=14.813


def immensity(w,f):
    """One slow stroke, heard long before we see her. The rostrum waits for the calf."""
    point=travel(f,(3138,26.014,4.294,3.324),(3169,24.921,3.857,3.642),
               (3202,23.476,3.125,4.141),(3255,21.329,2.289,4.57),
               (3291,20.012,1.963,5.296),(3332,19.419,1.651,5.71),
               (3378,19.187,1.464,5.451),(3422,19.136,1.414,5.221),
               (3454,18.881,1.486,4.738),(3487,18.467,1.892,4.671),
               (3528,17.898,2.019,5.244),(3569,16.411,1.724,6.279))
    rot=act(f,(3144,.052,.011,.289),(3170,.037,.007,.318),
           (3205,-.047,-.024,.374),(3257,-.117,-.073,.464),
           (3299,-.071,-.016,.378),(3330,.049,.082,.311),(3354,.129,.074,.269),
           (3399,.098,.011,.239),(3449,-.072,-.123,.216),(3473,-.111,-.126,.196),
           (3504,-.172,-.192,.126),(3538,-.206,-.017,.168),(3576,-.157,.193,.237))
    phase=1.218+.0261*(f-3148)+.319*sin(.022*(f-3194))
    eyes=act(f,(3140,0.),(3151,0.),(3158,.184),(3166,.669),(3183,.987),
               (3198,1.),(3211,.927),(3224,.967),(3274,1.),
               (3322,.906),(3356,1.),(3430,.872),(3459,.998),
               (3471,.861),(3485,0.),(3504,0.),(3519,.836),(3531,.948),(3569,1.))
    eyes*=blink(f,3308,3419,down=6.14,up=9.81,hold=2.42)
    gaze=act(f,(3151,-.936,.043),(3162,-.716,.116),(3177,-.599,-.16),
              (3198,-.596,-.177),(3203,-.421,-.059),(3214,-.263,-.241),
              (3247,-.57,-.352),(3291,-.751,-.413),(3368,-.703,-.546),
              (3441,-.827,-.439),(3465,-.671,.062),(3518,-.61,.614),(3567,-.834,.138))
    spread=act(f,(3141,-.544),(3202,-.38),(3255,-.074),(3301,.34),
              (3338,.629),(3372,.273),(3427,-.121),(3476,.087),(3528,.451),(3572,.74))
    note=sing(f,'mother answer',2.919,13.63,.616)
    return swim(w,f,point,rot,ATLAS_SIZE,phase,push=.619+.142*note,bank=rot[0]*2.183,
            spread=spread,twist=.302*sin(.031*f),eyes=eyes,look=gaze,chime=.17+.754*note)


def eye_frame(atlas):
    # Position, tangents and size of the near eye before dependency graph evaluation.
    mat=transform(atlas.eyes[-1][0].eye.parent)
    return mat.translation,mat.to_quaternion(),mat.to_scale().x


def reflection_stage(u):
    """A practical reflection set on a compressed scale. Only seen via the curved pupil.
    All the geometry, including the calf and turning lamp, moves in that reflection.
    """
    immensity(u.atlas,3193)
    eye,q,r=eye_frame(u.atlas)
    root=pivot('Reflection • at the horizon',eye+q@V((-4.62,-9.671,-2.246)),
               rot=q@Quaternion((0,0,1),.461))
    for ob in (u.tower.root,u.pip.root,u.purl.root):
        ob.parent=root
        for part in [ob,*ob.children_recursive]:
            if part.type not in ('ARMATURE','LIGHT'):
                key(part,3272,visible_camera=False)
                key(part,3273,visible_camera=True)
    light('Reflection • amber',(3.993,4.17,4.291),'ffaf57',575.,3.1,(4.,-1.,1.4),parent=root)
    light('Reflection • Purl',(9.734,2.728,3.99),'87deff',891.,3.67,(8.83,-1.76,2.121),parent=root)
    light('Reflection • cap',(1.37,3.461,7.41),'ff9551',421.,2.312,(0.,0.,5.4),parent=root)
    sweep=light_cones(u.tower.lens)
    fog=bpy.data.materials.new('Reflection • in cloud')
    fog.use_nodes=True
    nt=fog.node_tree
    nt.nodes.clear()
    tex=node(nt,'TexCoord',-1016,286)
    height=node(nt,'SeparateXYZ',-812,15)
    nt.links.new(tex.outputs['Generated'],height.inputs[0])
    shape=node(nt,'VectorMath',-842,412,'Rolling hills')
    shape.operation='MULTIPLY'
    shape.inputs[1].default_value=(1.31,1.,.417)
    nt.links.new(tex.outputs['Generated'],shape.inputs[0])
    noise=node(nt,'TexNoise',-652,384,'Low cloud',Scale=10.039,Detail=5.27,Roughness=.547,Distortion=.095)
    nt.links.new(shape.outputs[0],noise.inputs[0])
    crest=node(nt,'Math',-579,256,'Sea level')
    crest.operation='MULTIPLY_ADD'
    nt.links.new(noise.outputs['Fac'],crest.inputs[0])
    crest.inputs[1].default_value=1.059
    crest.inputs[2].default_value=.326
    depth=node(nt,'Math',-367,296,'Depth')
    depth.operation='SUBTRACT'
    depth.use_clamp=True
    nt.links.new(crest.outputs[0],depth.inputs[0])
    nt.links.new(height.outputs['Z'],depth.inputs[1])
    cloud=node(nt,'VolumePrincipled',125,258,'Scattered light')
    cloud.inputs['Color'].default_value=rgba('7c91aa')
    cloud.inputs['Anisotropy'].default_value=.217
    ocean=node(nt,'Math',-158,312)
    ocean.operation='MULTIPLY'
    ocean.inputs[1].default_value=11.26
    nt.links.new(depth.outputs[0],ocean.inputs[0])
    nt.links.new(ocean.outputs[0],cloud.inputs['Density'])
    scatter=node(nt,'Math',-142,128)
    scatter.operation='MULTIPLY'
    scatter.inputs[1].default_value=3.41
    nt.links.new(depth.outputs[0],scatter.inputs[0])
    nt.links.new(scatter.outputs[0],cloud.inputs['Emission Strength'])
    tint=ramp(nt,height.outputs['Z'],[(.663,'171b47'),(.743,'333e73'),(.841,'8796be'),(.936,'e5f8ff')],
              -143,-221,name='Light on the foam')
    nt.links.new(tint,cloud.inputs['Emission Color'])
    result=node(nt,'OutputMaterial',429,99,'Volume')
    nt.links.new(cloud.outputs[0],result.inputs['Volume'])
    bank=box('Reflection • the bank',(0.,0.,-7.793),(52.,40.,14.),fog,root)
    moon=light('Reflection • the high sea',(3.54,-8.71,2.41),'d0e0ff',5155.,7.23,
               (6.,-3.79,-3.517),parent=root)
    foam=bpy.data.collections.new('Receivers  •  Cloud only')
    foam.objects.link(bank)
    moon.light_linking.receiver_collection=foam
    moon.visible_glossy=False
    bank.visible_camera=False
    key(bank,3263,hide_render=False)
    key(bank,3264,hide_render=True)
    return root,sweep


def iris(u):
    """Two separate reels share one camera move. The reflection stage travels back
    to its true position before entering the field of view, in the wash of moonlight.
    """
    u.set(tower='wide',pip=.644,calf=3,mother=3,power=.279,time=134.85)
    u.s.cycles.transparent_max_bounces=48
    with collection('The pupil  •  A reflection set') as inner:
        root,sweep=reflection_stage(u)
    start=root.location.copy()
    rotation=root.rotation_quaternion.copy()
    distant=floodlights(u)
    outer=[*distant.objects,*bpy.data.collections['Light  •  Horizon'].objects]
    lights={o:o.data.energy for o in [*outer,*inner.objects] if o.type=='LIGHT'}
    with collection('The pupil  •  North light'):
        warm=light('Sunrise',ZERO,'ffc36c',64.,2.177,kind='POINT')
        cyan=light('Above',ZERO,'7de0ff',172.,1.893,kind='POINT')
        cool=light('Ink',ZERO,'4ea8ff',53.,1.443,kind='POINT')
        for ob in (warm,cyan,cool):
            ob.visible_glossy=False
    tips={-1:{},1:{}}
    for f in u.frames:
        real=smooth(3257,3273,f)
        t=smooth(3253,3304,f)
        key(root,f,location=start*(1.-real),rotation_quaternion=rotation.slerp(Quaternion(),real))
        for o,power in lights.items():
            k=smooth(3253,3279,f) if o in outer else 1.-smooth(3244,3264,f)
            key(o.data,f,energy=power*k)
        u.play(f,lamp=.211*real)
        k=listen_hard(u.pip,f)
        p=hear(u.purl,f,k)
        a=immensity(u.atlas,f)
        if u.no==36:
            for side,path in tips.items():
                path[f]=fin_tip(u.atlas,side)
        eye,q,r=eye_frame(u.atlas)
        sweep(f,eye)
        note=sing(f,'mother',1.81,8.,.393)
        dilation=act(f,(3141,.978),(3168,1.027),(3184,.936),(3202,.818),(3221,.876),(3259,.982))
        for lid,look in u.atlas.eyes.values():
            key(look,f,scale=(dilation,1.,dilation))
        key(warm,f,location=eye+q@V((-2.241,-3.417,-.793)))
        key(warm.data,f,energy=5.76+61.*smooth(3151,3189,f)+note*39.)
        key(cyan,f,location=eye+q@V((1.453,-1.675,2.41)))
        key(cyan.data,f,energy=9.43+116.*smooth(3147,3191,f))
        key(cool,f,location=eye+q@V((-2.941,-2.213,-.37)))
        key(cool.data,f,energy=16.+46.21*smooth(3154,3194,f))
        delta=V(travel(f,(3143,-.533,-2.873,.393),(3156,-.383,-2.927,.337),
                    (3173,-.129,-3.232,.197),(3194,.312,-3.469,-.019),
                    (3213,.467,-4.281,-.159),(3235,.357,-5.24,-.378),
                    (3261,-1.472,-9.487,-1.418)))
        at=V(travel(f,(3144,-.484,-.26,.082),(3159,-.216,-.237,.039),
               (3182,-.056,-.41,.034),(3206,-.051,-.441,.021),
               (3238,.014,-.367,-.011),(3258,.349,-.146,-.531)))
        mm=act(f,(3146,46.312),(3159,43.619),(3184,40.813),(3213,36.431),(3259,30.297))
        fstop=act(f,(3146,4.628),(3161,4.266),(3202,5.515),(3259,2.414))
        focus=eye+q@V((-.062,-.443,.018))*r
        pos2,at2,mm2,roll2=withdraw(f)
        g=smooth(3247,3261,f)
        pos=(eye+q@delta).lerp(V(pos2),g)
        at=(eye+q@at).lerp(V(at2),g)
        focus=focus.lerp(p.nose,.519*smooth(3270,3338,f))
        roll0=-.041+.061*smooth(3154,3238,f)
        u.view(f,pos,at,mm+g*(mm2-mm),fstop+g*(2.43-1.243*t-fstop),focus,roll0+g*(roll2-roll0),
               exposure=-.486+.28*smooth(3151,3174,f)-.035*t,bloom=1.02,night=.974,
               silk=.784+.757*t,rose=.076+.067*t,lift=1.28,lunar=(.177,.947,.263),
               callPoint=a.nose+V((1.392,-.847,-4.418)),callRange=6.842,callPower=.318*t,
               callColor=(.079,.613,1.438),breach=(51.,9.21,-5.87,5.4),splash=(f-3259)/48.)
    if u.no==36:
        with collection('A great tide  •  The deep'):
            for side,path in tips.items():
                wake('Whistling • '+str(side),path,41.,4.186,3.643,('52caff','fff3b8','82fff8'),
                     seed=813+side,drift=(.027,.022,-.048),count=395,first=u.frames[0],last=u.frames[-1],
                     braid=1.813,dust=1.224,duration=1.327)


def floodlights(u):
    """The amber of the lantern only reaches the very front of her face."""
    with collection('A great tide  •  Crown light') as rig:
        light('Gallery • distant return',(9.1,-4.82,6.814),'ffb467',3841.,7.78,(20.016,.811,4.328))
        light('Moon • across the brow',(30.1,10.13,20.31),'a5fff9',6872.,11.481,(26.416,.939,6.192),aspect=.258)
        light('Return • from the sea',(25.235,-6.601,-9.897),'56d8ff',3921.,13.7,(29.618,2.158,6.11)).visible_glossy=False
        light('Midnight • out of doors',(15.13,-16.137,12.964),'587fff',3452.,13.27,(29.015,.912,5.248)).visible_glossy=False
        light('Amber • last bell',(2.376,-8.018,6.397),'ffb569',918.,5.212,(2.13,-.866,1.443))
        light('Out of the wind',(8.59,-2.799,5.892),'7ddfff',341.,2.67,(8.167,-.814,2.411))
    return rig


def withdraw(f):
    pos=travel(f,(3247,34.918,-5.462,7.213),(3255,34.655,-6.998,7.263),
                 (3263,33.585,-10.351,6.951),(3276,27.721,-19.611,4.339),
                 (3291,19.532,-29.357,.569),(3310,13.137,-34.176,-.671),
                 (3334,9.447,-35.487,-.314),(3359,7.316,-34.775,.876))
    at=travel(f,(3247,33.091,1.532,6.376),(3255,33.404,1.396,6.445),
                (3263,31.78,1.661,6.186),(3276,26.098,2.078,5.346),
                (3291,21.212,2.14,4.729),(3310,19.482,1.721,4.302),
                (3334,19.354,1.399,4.119),(3359,19.981,.944,4.073))
    mm=act(f,(3247,30.772),(3255,30.368),(3274,26.063),(3308,24.955),(3356,26.943))
    roll=act(f,(3255,.019),(3278,.074),(3314,-.045),(3355,-.021))
    return pos,at,mm,roll


def wonder(u):
    u.set(tower='deck',pip=1.087,calf=3,portrait=((5.233,-1.211,1.512),.789,.847,1.09),power=.453)
    with collection('A last glance  •  Light'):
        light('Lamp • the little one',(8.432,-3.661,3.216),'96efff',147.,2.66,(9.161,-1.116,1.731))
        light('Wind • banked',(9.793,2.869,4.716),'9eefff',314.,3.61,(8.976,-1.461,1.728))
    for f in u.frames:
        u.play(f,lamp=.019)
        k=listen_hard(u.pip,f)
        p=hear(u.purl,f,k)
        pos=travel(f,(3349,6.291,-6.992,1.409),(3364,6.019,-7.428,1.423),
                   (3383,5.666,-7.819,1.414),(3404,5.254,-7.869,1.174))
        at=travel(f,(3349,5.118,-1.177,1.539),(3363,6.357,-1.073,1.484),
                  (3381,6.814,-1.341,1.426),(3404,6.992,-1.341,1.612))
        mm=act(f,(3348,49.001),(3361,37.145),(3376,31.006),(3404,32.161))
        focus=k.eye.lerp(p.eye,.621*pulse(f,3355,3373,3383,3397))
        u.view(f,pos,at,mm,1.668,focus,.037-.052*smooth(3352,3399,f),
               exposure=-.168,bloom=.818,night=.953,silk=1.14,rose=.163,lift=.884,lunar=(.162,.967,.172))


def leap(u):
    u.set(tower='wide',pip=.977,calf=3,mother=3,power=.371)
    floodlights(u)
    paths={-1:{},1:{}}
    with collection('Flight  •  Gold rim'):
        light('Kick • gallery',(5.238,-3.889,5.361),'ffb06f',315.,4.16,(8.913,-1.213,2.314))
        edge=light('Kick • moon',ZERO,'8aefff',48.,.637,kind='POINT')
    for f in u.frames:
        u.play(f,lamp=.08)
        k=listen_hard(u.pip,f)
        p=hear(u.purl,f,k)
        a=immensity(u.atlas,f)
        key(edge,f,location=p.nose+V((1.743,.381,1.427)))
        key(edge.data,f,energy=43.+68.*sing(f,'jump',2.,11.,.567))
        for side,path in paths.items():
            path[f]=fin_tip(u.purl,side)
        pos=travel(f,(3395,7.413,-6.895,1.159),(3406,7.211,-6.312,1.803),
                   (3417,7.212,-6.075,3.616),(3432,10.146,-5.029,5.134),
                   (3449,13.587,-5.931,5.749))
        at=travel(f,(3395,8.487,-1.362,1.844),(3405,8.908,-1.138,2.104),
                  (3418,9.664,-.552,2.214),(3433,12.976,.116,3.211),
                  (3449,17.692,1.014,4.781))
        mm=act(f,(3396,36.163),(3416,30.615),(3449,40.23))
        roll=act(f,(3396,-.028),(3408,-.074),(3423,.159),(3449,.037))
        u.view(f,pos,at,mm,1.585,p.mat@V((.758,.238,.192)),roll,
               exposure=-.476,bloom=.843,night=.941,silk=1.09,rose=.178,lift=1.21,lunar=(-.037,.959,.236),
               callPoint=p.nose,callRange=.946,callPower=.108,
               callColor=(.171,1.023,1.341))
    with collection('Flight  •  Unfurling'):
        for side,path in paths.items():
            wake('First flight • '+str(side),path,24.,.883,4.616,('87eaff','ffeda5'),seed=522+side,
                 first=u.frames[0],last=u.frames[-1],drift=(-.004,.002,-.008),count=149)
