#version 430
// A sea in suspension. World and lens are identical to the miniature set in Cycles.
// Near-air and sky integrals are evaluated together, divided at the filtered surface depth.
layout(local_size_x=8,local_size_y=8) in;
layout(rgba32f,binding=0) uniform image2D skyImage;
layout(rgba32f,binding=1) uniform image2D aerialImage;
uniform sampler3D field;
uniform sampler2D distanceImage;
uniform vec3 eye,forward,rightward,upward,solar,lunar;
uniform float span,clockTime,night,rose,silk,sea,quality;
uniform int sphereMode;
uniform int sampleIndex;
uniform vec2 offsetPixel;
uniform float cloudLift;
uniform float beaconAngle,beaconPower,callRange,callPower;
uniform vec3 callPoint,callColor;
uniform vec4 breach;
uniform vec4 chorus;
uniform vec4 crown;
uniform vec4 nautilus;
uniform float splash;
const float pi=3.14159265359;

float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float smooth01(float x){x=sat(x);return x*x*(3.-2.*x);}
vec4 fieldAt(vec3 p){return textureLod(field,p,0.);}
vec3 hash(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
    p3+=dot(p3,p3.yxz+33.33);
    return fract((p3.xxy+p3.yzz)*p3.zyx);
}

float ocean(vec3 pos,bool fine) {
    float coast=smoothstep(35.,155.,length(pos.xy));
    float z = pos.z-cloudLift;
    if(z>-.7+coast*38. || z< -44.)return 0.;
    vec3 p = pos-vec3(clockTime*.335, .08*clockTime, cloudLift);
    float broad = fieldAt(vec3(p.xy*.00167, .313)).a;
    float bed = -14.95+4.8*(broad-.46);
    float swell = fieldAt(vec3(p.xy*.00314, .729)).r;
    float hills = smoothstep(.31,.78,.57*broad+.63*swell-.13);
    float crest = bed+2.38+6.78*swell+coast*(2.7+33.*hills)+sea*1.15;
    float height=sat((crest-z)/(crest-bed+6.3));
    if(height<=0.)return 0.;
    vec3 q=vec3(p.xy,(z+17.)*.93);
    q.z+=.071*clockTime;
    vec4 base=fieldAt(q*mix(.0108,.006,coast)+vec3(.11,.27,.37));
    vec4 mid=fieldAt(q.yzx*.021+vec3(clockTime*.0012,0.,0.));
    float isosurface = .60*base.r+.179*base.a+.208*mid.r+.083*swell-.519;
    isosurface += (height-.36)*.579;
    isosurface += .052*(1.-smoothstep(-22.,-12.,z));
    if(isosurface<-.084)return 0.;
    if(fine) {
        vec3 warp = fieldAt(q*.0167+mid.r*.019).agb-.5;
        vec4 small = fieldAt(q.zxy*.034+warp*.084+clockTime*.001);
        float nib = fieldAt(q*.083+small.r*.031).g;
        isosurface += (mid.g-.493)*.119+(small.g-.51)*.111+(nib-.492)*.042;
    } else {
        isosurface += (mid.g-.52)*.108;
    }
    // Feather the top of the density support. A high-frequency fleck can
    // otherwise end at the analytic envelope with finite optical depth.
    float cap=smoothstep(0.,.127,height);
    return smooth01((isosurface+.001)*4.39)*1.23*cap;
}

// The plume is evaluated in the same volume as the cloud ocean. Rising and
// falling lips wrap a free-surface wave, then shear out into finer billows.
float cloud(vec3 pos,bool fine) {
    float old=ocean(pos,fine);
    if(breach.w<=0.)return old;
    vec3 x=(pos-breach.xyz)/breach.w;
    if(x.z>4.8 || x.z< -9. || abs(x.x)>10. || abs(x.y)>10.)return old;
    float t=splash;
    float lift=max(0.,t);
    x.x+=.16*lift;
    float r=length(x.xy);
    if(r>10.)return old;
    vec3 q=x+vec3(-.21*t,-.085*t,.38*t);
    float wake=smoothstep(-.17,.2,t)*exp(-.58*lift);
    vec3 noise=fieldAt(q*.044+.537).rga-.5;
    float v=fieldAt((q+noise*1.21)*.179).b-.5;
    float d=fieldAt(q*.0131+vec3(.241,.543,.142)).r-.5;
    float curl=q.z+v*.25+noise.r*.504;
    float ring=exp(-sq((r-(.451+1.953*lift))/.896));
    float p=exp(-sq((r-(.342+1.18*lift))/.578));
    float burble=exp(-sq(r/1.089))*smoothstep(-2.64,-.08,t);
    x.z+=wake*(2.12*exp(-sq(r/.813))-2.738*ring-.714*p);
    float lens=x.z+.291+.084*r*r+.563*sin(x.x*.84+t*.683)-.398*cos(x.y*1.68);
    float crest=-lens*.219+.753*noise.r+.252*noise.g+.255*d+.143*v;
    crest+=burble*(.074+.091*sin(t*12.-r*2.89));
    float outer=exp(-.188*lift)*smoothstep(-.141,.27,t)*(1.-smoothstep(1.07,3.027,lift));
    float tossed=3.98*lift-2.189*lift*lift;
    float volume=outer*exp(-sq((curl-tossed)/.84))*p;
    float rim=sin(5.4*r-7.414*t+1.81*noise.r);
    crest+=.106*rim*outer;
    if(fine) {
        vec3 mm=noise*.039+q*.37;
        crest+=(fieldAt(mm+.173).g-.5)*.117+(fieldAt(mm*2.545+.22).r-.5)*.064;
    }
    float a=smooth01(crest*4.17)*1.24+smooth01(volume*(1.31+.74*noise.g)-.062)*.98;
    a*=1.-smoothstep(6.39,9.99,r);
    a*=1.-smoothstep(4.4,4.8,x.z);
    float displaced=old*(1.-wake*exp(-1.65*r*r));
    return max(displaced,a/breach.w);
}

// Integrate the direct source through the banks toward the light.
float shadow(vec3 pos,vec3 sun) {
    float d=.45;
    float optical=0.;
    for(int j=0;j<8;j++) {
        optical += cloud(pos+sun*d,false)*(.74+d*.506);
        if(optical>10.5)break;
        d = d*1.65+.5;
    }
    return optical;
}

float hg(float cosTheta,float g){
    float b=1.+g*g-2.*g*cosTheta;
    return (1.-g*g)/(sqrt(b)*b);
}

vec3 stars(vec3 ray,float scale,float chance,float power,float pixel) {
    // Longitude tiles are periodic in the azimuth. No camera-relative texture drift.
    vec2 uv = vec2(atan(ray.x,ray.y),asin(ray.z))*scale;
    vec2 tile=floor(uv);
    vec3 r=hash(tile+vec2(51.,14.));
    if(r.z>chance)return vec3(0.);
    vec2 d = (fract(uv)-.14-.72*r.xy);
    d.x*=max(.1,sqrt(1.-ray.z*ray.z));
    float intensity=sq(1.-r.z/chance);
    float physical=.013+.038*intensity;
    float width=sqrt(sq(physical)+sq(pixel*scale*.561));
    float lobe=exp(-dot(d,d)/sq(width))*sq(physical/width);
    vec3 tint=mix(vec3(1.,.789,.428),vec3(.43,.74,1.),r.y);
    float sparkle=.784+.216*sin(clockTime*(.92+1.61*r.y)+43.*r.x);
    float spike=exp(-abs(d.x*d.y)*1464.)*exp(-length(d)*14.);
    return tint*power*(lobe+.48*spike*pow(intensity,9.))*intensity*sparkle;
}

vec3 ribbons(vec3 v) {
    if(v.z<.01 || silk<.001) return vec3(0.);
    // A curved curtain hanging at altitude. Fold spacing changes with depth.
    vec3 outLight=vec3(0.);
    float shift = clockTime*.094;
    for (int j=0;j<144;j++) {
        float h=(float(j)+.5)/144.;
        vec2 p = v.xy*((.285+.64*h)/v.z);
        float curve=.57*p.x+.268*sin(4.15*p.x-shift)+.388*sin(2.8*p.x+shift*.47);
        float d = p.y-1.24-curve;
        float d2 = p.y+.86-curve*.82;
        float k = exp(-sq(d*10.2))+.78*exp(-sq(d2*9.));
        float r = fieldAt(vec3((p.x+curve*.082)*2.1, p.y*.36,shift*.031)).b;
        float folds = .11+.89*smoothstep(.21,.78,r);
        vec3 hue=mix(vec3(.012,.976,.72),vec3(.341,.065,1.28),smoothstep(0.,.95,h));
        hue = mix(hue,vec3(.96,.124,.341),rose*.23);
        outLight+=hue*k*folds*exp(-3.1*h)*smoothstep(-.01,.128,h)*.094;
    }
    return outLight*silk*smoothstep(.015,.154,v.z);
}

vec3 atmosphere(vec3 d,float px) {
    float z=d.z;
    float mu=dot(d,solar);
    float ml=dot(d,lunar);
    float warm=sat(mu*.5+.5);
    float nightGlow=sat(ml*.5+.5);
    float a=sat(z);
    vec3 edge=mix(vec3(.413,.132,.184),vec3(2.46,.651,.143),pow(warm,8.));
    vec3 mid=mix(vec3(.074,.152,.359),vec3(.277,.108,.233),pow(warm,5.));
    vec3 dusk=mix(edge,mid,smoothstep(-.018,.234,a));
    dusk=mix(dusk,vec3(.019,.054,.14),smoothstep(.061,.434,a));
    float sd=length(d-solar);
    float md=length(d-lunar);
    dusk+=vec3(1.34,.789,.171)*exp(-sd*9.5)+vec3(4.2,2.537,.591)*exp(-sd*25.);
    vec3 sun=vec3(22.,12.5,4.9)*(1.-smoothstep(.0395-px,.0395+px,sd));
    dusk+=sun;
    vec3 twilight=mix(vec3(.018,.062,.166),vec3(.054,.214,.426),pow(nightGlow,12.));
    twilight+=rose*(vec3(.384,.043,.092)+vec3(1.07,.292,.07)*pow(warm,8.));
    vec3 indigo=mix(vec3(.002,.007,.037),vec3(.004,.027,.073),nightGlow);
    indigo+=vec3(.026,.004,.067)*rose;
    vec3 deep = mix(twilight,indigo,smoothstep(-.024,.249+.045*rose,a));
    deep=mix(deep,vec3(.0014,.0037,.017),smoothstep(.187,.825,a));
    // Fine honey and ultramarine strata, as in a wash on paper.
    vec3 q=d*vec3(.31,.31,1.83)+vec3(.00051*clockTime,0.,0.);
    float streak=.65*fieldAt(q).a+.24*fieldAt(q*2.84).r+.11*fieldAt(q*5.2).b;
    float ice=smoothstep(.503,.77,streak)*smoothstep(.042,.24,z);
    vec3 sky=mix(dusk,deep,night);
    if(crown.x>.0001) {
        // In the last wash of light, long paths in the ice give the low sun
        // an apricot corona. Keep the centre hot even at the blue end of dusk.
        float horizon=smoothstep(0.,.178,crown.x);
        sky+=horizon*(vec3(.913,.339,.103)*exp(-10.4*sd)+.115*sun
                     +vec3(.116,.054,.019)*exp(-sq((sd-.131)*114.)));
    }
    sky+=ice*mix(vec3(.79,.307,.192),vec3(.04,.037,.083),night)*.44;
    float arch=exp(-sq((z-.422-.22*d.x+.139*sin(d.y*6.))/.185));
    float dust=fieldAt(d*.732+.087).a*.69+fieldAt(d*1.823).g*.19+fieldAt(d*4.7).b*.12;
    float cloudlet=max(0.,dust-.225)*arch*night;
    sky+=mix(vec3(.046,.046,.185),vec3(.37,.166,.314),rose)*cloudlet*cloudlet*1.64;
    float starFade=(night*night*.955+.045)*smoothstep(-.035,.193,z);
    if(starFade>0.001 && md>.085) {
        vec3 points=stars(d,34.,.123,5.3,px)+stars(d,89.,.132,2.8,px)
                   + stars(d,203.,.127,.61+7.86*cloudlet,px);
        sky+=points*starFade;
    }
    sky+=ribbons(d);
    if(night>.001) {
        vec3 lunarGlow=mix(vec3(.31,.608,1.06),vec3(1.23,.754,.484),rose);
        sky+=lunarGlow*(.29*exp(-md*7.2)+.136*exp(-abs(md-.087)*44.))*night;
        float radius=.082;
        if(md<radius+px*1.1) {
            vec3 u=normalize(cross(lunar,vec3(0,0,1)));
            vec3 v=cross(u,lunar);
            vec2 q=vec2(dot(d,u),dot(d,v))/radius;
            float inside=sqrt(sat(1.-dot(q,q)));
            vec3 marble=vec3(q,inside);
            vec4 rough=fieldAt(marble*.244+.06);
            float island=.62*rough.a+.247*rough.r+.131*fieldAt(marble*.947).g;
            float pits=smoothstep(.44,.734,island);
            float m = (.81+.19*inside)-.55*pits-.096*rough.b;
            float face=smoothstep(-.31,.2,dot(marble,vec3(-.27,.135,1.)));
            vec3 moon=mix(vec3(2.18,2.48,2.76),vec3(3.18,2.21,1.26),.36+rose*.56)*m*face;
            sky=mix(sky,moon,night*(1.-smoothstep(radius-px*.71,radius+px*.71,md)));
        }
    }
    return sky;
}

// Integrate a soft-edged, expanding pencil of light. The bounds of the cone
// against the ray are analytic, so the narrow end stays still while it rotates.
float shaft(vec3 origin,vec3 ray,vec3 axis,float lim) {
    const float slope=.075;
    const float start=1.384;
    const float len=111.;
    float u=dot(origin,axis);
    float v=dot(ray,axis);
    vec3 p=origin-u*axis;
    vec3 q=ray-v*axis;
    float w=.63+slope*u;
    float k=slope*v;
    float a=dot(q,q)-k*k;
    float b=dot(p,q)-w*k;
    float c=dot(p,p)-w*w;
    float det=b*b-a*c;
    if(det<=0.)return 0.;
    float low=0.,high=lim;
    if(abs(v)<.0001) {
        if(u<start || u>len)return 0.;
    }else{
        float s=(start-u)/v;
        float t=(len-u)/v;
        low=max(low,min(s,t));high=min(high,max(s,t));
    }
    if(high<=low)return 0.;
    float r=sqrt(det);
    float left=(-b-r)/a, right=(-b+r)/a;
    if(a>0.) {
        low=max(low,left);
        high=min(high,right);
    } else if(v>0.) {
        low=max(low,left);
    } else {
        high=min(high,right);
    }
    if(high<=low)return 0.;
    float ds=(high-low)/14.;
    float energy=0.;
    for(int j=0;j<14;j++) {
        float s=low+(float(j)+.5)*ds;
        float d=u+s*v;
        float size=w+k*s;
        float fall=length(p+q*s)/size;
        float profile=(1.-smoothstep(.69,1.,fall))*(.673+.32*(1.-fall));
        float textureLight=fieldAt((eye+ray*s)*.073-clockTime*.01).a;
        energy+=profile*(.64+.73*textureLight)*exp(-.024*d)/sq(size+.219);
    }
    return energy*ds*(.19+.263*hg(-v,.616));
}

vec3 localLight(vec3 d,float limit) {
    vec3 glow=vec3(0.);
    if(beaconPower>.0001) {
        vec3 axis=vec3(sin(beaconAngle),-cos(beaconAngle),0.);
        vec3 pos=eye-vec3(0.,0.,2.423);
        float l=shaft(pos,d,axis,limit)+shaft(pos,d,-axis,limit);
        glow+=vec3(1.,.548,.183)*beaconPower*l;
    }
    if(callPower>.0001 && callRange>.001) {
        vec3 o=callPoint-eye;
        float distance=dot(o,d);
        vec3 delta=o-d*distance;
        float s=smoothstep(-1.,.67,(limit-distance)/callRange)*smoothstep(-1.,.67,distance/callRange);
        float rad=dot(delta,delta)/sq(callRange);
        glow+=callColor*(exp(-rad*2.7)+.083*exp(-rad*.34))*callPower*s;
    }
    return glow;
}

// A second aurora at the elevation of the flight path. These are folded, luminous
// sheets in world space, integrated to the same depth as the clouds. Ridges
// in the folds carry finer filaments. The lower edge moves to the soloist.
vec3 curtain(vec3 p, out float safe) {
    float t=clockTime-159.;
    float x=p.x+107.+.116*(p.z-28.)+.37*sin(.083*p.z+t*.387);
    float fold=.048*x+t*.216;
    float floorZ=19.6+4.87*sin(fold*1.76)+4.71*sin(fold*.81-.74);
    float v=p.z-floorZ;
    float h=v/85.;
    float across=p.y+72.-19.18*sin(fold)-5.91*sin(3.61*fold+.329)
                 -.597*sin(fold*12.73+t*.628)-.108*v;
    float back=across-43.3-10.7*cos(2.1*fold)-.37*x;
    float middle=across+34.2-13.81*cos(1.16*fold)-.19*x;
    float dist=min(abs(across),min(abs(back),abs(middle)));
    safe=max(max(0.,dist-3.)*.163,max(0.,-v-3.)*.378);
    if(dist>9.4 || v< -3. || v>112. || abs(x)>172.)return vec3(0.);
    vec4 ribbon=fieldAt(vec3(.00741*x+.002*t,.051*fold,.391+.023*h));
    float pulse=.5+.5*sin(.126*x+t*2.61);
    float rung=smoothstep(.23,.824,ribbon.b+.133*ribbon.r);
    float foot=.034+.059*rung+.088*(1.-ribbon.g)+.032*pulse;
    float low=h-foot;
    float age=max(0.,low);
    float rim=exp(-sq((low-.021)*61.87));
    float glow=exp(-age*5.013);
    float filament=fieldAt(vec3(x*.0392+.0011*t,.0181*x,.18+.147*h)).g;
    float reed=.5+.5*sin(x*4.897+4.73*ribbon.g+.746*t+1.13*filament);
    float chord=(.036+1.03*sq(rung))*(.197+.803*smoothstep(.207,.796,filament))
              *(.748+.252*sin(x*1.514+1.31*ribbon.g+.413*t))*(.687+sq(reed)*.908);
    float support=smoothstep(-.018,.015,low)*(1.-smoothstep(.831,1.3,h))
                 *(1.-smoothstep(92.,165.,abs(x)));
    float thickness=.617+.839*age;
    float broad=exp(-sq(dist*.255));
    float first=exp(-sq(across/thickness));
    float second=exp(-sq(back/(thickness*1.3)));
    float leading=exp(-sq(middle/(thickness*.861)));
    vec3 teal=mix(vec3(.007,1.391,.827),vec3(.027,.147,1.274),smoothstep(.019,.291,age));
    vec3 pink=mix(vec3(1.671,.117,.435),vec3(.381,.016,1.131),smoothstep(.018,.246,age));
    vec3 light=(teal*first+mix(teal,pink,.873)*second*.79+mix(teal,pink,.103)*leading*.46);
    light=light*glow*chord*(.736+.39*chorus.y+.196*chorus.z);
    light+=rim*(chord+.217)*(vec3(.034,.71,.391)*(first+.272*leading)+vec3(.826,.107,.319)*second);
    light+=vec3(.012,.042,.109)*broad*glow*(.087+rung*.197);
    return light*support*chorus.x*(.741+.273*chorus.w);
}

// A continuous polar curtain, crossed in perspective and finally seen from
// above. The two voices excite opposite standing waves in the same sheet.
vec3 longTide(vec3 p, out float safe) {
    float t=clockTime-188.25;
    float r=length(p.xy);
    float a=atan(p.y,p.x)-t*.044;
    float k=a*8.;
    float rise=crown.w;
    float roll=sin(k+.34*t-.61);
    float little=sin(2.*k-1.413*t+.171*sin(a*27.));
    float wave=sin(a*11.+.642*t+.74*roll);
    float toes=88.6+14.7*wave+9.7*roll+7.216*little+2.26*sin(89.*a-.938*t);
    float base=toes-21.*rise-7.1*crown.y-3.2*crown.z;
    float h=p.z-base;
    float low=281.+31.*roll+13.87*little+7.247*wave;
    float edge=low+.147*h+2.083*sin(78.*a+h*.018-.678*t)+.811*sin(176.*a+.72*t);
    float first=r-edge;
    float back=first-44.+12.94*wave-.211*h;
    float near=first+43.51+17.293*sin(k+t*.647-.7)+.271*h;
    float dist=min(abs(near),min(abs(back),abs(first)));
    safe=max(max(0.,dist-5.4)*.175,max(max(0.,-h-9.)*.266,max(0.,197.-r)*.424));
    if(h< -9. || h>173. || dist>29. || r<146.)return vec3(0.);
    float u=a+.012*t-.0072*wave+.000048*h;
    // The coordinates wrap at two pi and keep the granularity of a silk filament.
    vec2 coil=vec2(cos(u),sin(u));
    vec4 reed=fieldAt(vec3(coil*2.04,.239+.00089*h+.024*t));
    float thread=fieldAt(vec3(coil*8.3,.379+.00112*h+.022*t)).b;
    float amplitude=smoothstep(.176,.826,reed.g+.129*reed.r);
    float e=4.2*reed.r+1.37*sin(77.*u-1.38*t);
    float x=h-3.16*e;
    float v=max(0.,x*.0096);
    float seam=exp(-sq((x-1.9)*.217));
    float on=smoothstep(-6.,3.,x)*(1.-smoothstep(1.,1.55,v));
    float width=2.44+2.53*v;
    float spine=exp(-sq(first/width));
    float tail=exp(-sq(back/(width*1.31)));
    float fin=exp(-sq(near/(width*.861)));
    float ridges=.21+.79*sq(sin(u*218.+e+.57*t));
    float filaments=(.147+.853*thread)*ridges*(.186+.814*amplitude);
    vec3 blue=mix(vec3(.008,.934,1.24),vec3(.188,.041,.839),smoothstep(0.,.783,v));
    vec3 green=mix(vec3(.038,1.562,.702),vec3(.023,.197,.97),smoothstep(.01,.542,v));
    vec3 pink=mix(vec3(1.754,.157,.413),vec3(.371,.031,.617),smoothstep(.014,.458,v));
    vec3 color=mix(blue,green,smoothstep(-.641,.78,roll+.34*wave))*spine;
    color+=mix(blue,pink,.796)*tail*.749+mix(blue,pink,.223)*fin*.441;
    float chord=.63+.27*crown.y+.47*crown.z;
    vec3 light=color*chord*filaments*exp(-3.164*v);
    light+=color*(.037+.034*amplitude)*seam+.007*blue*exp(-sq(dist*.107)-3.1*v);
    return light*(on*crown.x);
}

// The last call casts light out of the school and through a shallow layer
// of cold vapour. The low layer is integrated before the shoal, as it lies
// below the fish. Warm and cold traces cross at their two true elevations.
float segment(vec2 p, vec2 a, vec2 b) {
    vec2 d=b-a;
    float u=sat(dot(p-a,d)/dot(d,d));
    return length(p-a-u*d);
}

vec3 compassLight(vec2 p, float t, float r) {
    float a=atan(p.y,p.x)-nautilus.y;
    float k=cos(4.*a);
    float sector=abs(mod(a+pi*.25,pi*.5)-pi*.25);
    vec2 xy=r*vec2(cos(sector),sin(sector));
    vec2 elbow=vec2(22.390,9.275);
    float edge=min(segment(xy,vec2(93.21,0.),elbow),segment(xy,elbow,vec2(40.865)));
    float spoke=min(xy.y,abs(xy.x-xy.y)*.707);
    float cut=mix(52.,88.,smoothstep(-.97,.97,k));
    float beam=exp(-spoke/(2.42+.057*r)-r*.024);
    float line=exp(-spoke*.692)*(1.-smoothstep(cut-24.,cut+5.,r));
    float mist=exp(-sq(edge/11.1));
    float rays=sin(a*19.+t*4.69+.071*r+1.36*sin(a*17.+t));
    float ember=max(0.,cos(47.*a-5.*t+.019*r+2.57*rays));
    float silk=exp(-sq((r-145.)/9.7));
    float foam=exp(-sq((r-130.)/6.9));
    float salt=exp(-sq((r-145.17)/1.344));
    float sparkle=pow(ember,5.)*(.51+.49*rays);
    float bell=nautilus.w;
    float rise=nautilus.z;
    float backlit=exp(-sq((r-144.)/25.))*(.47+sparkle);
    vec3 fire=vec3(1.584,.484,.074);
    vec3 white=vec3(.683,1.136,1.339);
    vec3 gold=vec3(1.438,.943,.363);
    vec3 cold=vec3(.019,.685,1.474);
    vec3 halo=fire*(.26*silk+.213*salt+.082*backlit)+cold*foam*.162;
    vec3 starlight=gold*(.926*exp(-edge*.738)+.196*mist)+white*(beam*.917+line*.84);
    starlight+=cold*exp(-sq((r-33.)/34.))*(.271+.056*rays+.079*ember);
    starlight+=white*(1.157+.814*bell)*exp(-sq(r/16.671));
    // An outward pulse and its refracted tail, two pitches, one bar apart.
    float wave1=r-((t+1.53)*104.);
    float wave2=r-(t*146.);
    float wave=exp(-sq(wave1/23.))+.497*exp(-sq(wave2/35.));
    float leading=exp(-sq(wave1/2.68))+.87*exp(-sq(wave2/4.16));
    vec3 crest=mix(cold,gold,smoothstep(-1.7,.12,t))*(.146*wave+.317*leading)*(.78+.33*ember);
    crest*=smoothstep(-1.712,-1.357,t);
    halo=halo*(.669+.331*rise)*(.832+.278*bell);
    return nautilus.x*(halo+crest+starlight*rise*(.73+.527*bell));
}

void wheelOfLight(vec3 d,float limit,inout vec3 light,inout float through) {
    if(d.z>=-.018)return;
    float at=(81.5-eye.z)/d.z;
    if(at<=0. || at>limit+18.)return;
    float t=clockTime-4808./24.;
    float below=(53.4-eye.z)/d.z;
    vec2 q=eye.xy+below*d.xy;
    float r=length(q);
    float marbling=fieldAt(vec3(q*.0027,.793+.011*t)).r;
    float fold=.5+.5*sin(12.*atan(q.y,q.x)-.028*r+1.473*t+marbling);
    float angle=smoothstep(.53,.99,-d.z);
    float base=exp(-sq(r*.00531));
    float entry=smoothstep(-11.,14.,limit-below);
    float fog=nautilus.x*angle*entry*(1.-smoothstep(139.,237.,r+14.1*marbling));
    float exposure=exp(-fog*(1.063+1.469*base+.142*fold));
    vec3 ink=vec3(.0035,.021,.060)+vec3(.002,.042,.077)*(.42*marbling+.17*fold);
    light=mix(ink,light,exposure);
    through*=exposure;
    vec2 p=eye.xy+at*d.xy;
    vec3 glow=compassLight(p,t,length(p));
    light+=glow*smoothstep(-13.,12.,limit-at)*exp(-at*.00093);
}

void main() {
    ivec2 pix=ivec2(gl_GlobalInvocationID.xy);
    ivec2 sz=imageSize(skyImage);
    if(any(greaterThanEqual(pix,sz)))return;
    vec2 xy=vec2(pix)+.5+offsetPixel;
    vec2 uv=(xy-vec2(sz)*.5)/float(sz.x);
    float pixel=span/float(sz.x);
    vec3 dir=normalize(forward+span*(rightward*uv.x-upward*uv.y));
    if(sphereMode!=0) {
        float a=uv.x*2.*pi;
        float b=-uv.y*2.*pi;
        dir=vec3(cos(a)*cos(b),-sin(a)*cos(b),sin(b));
        pixel=2.*pi/float(sz.x);
    }
    vec3 sky=atmosphere(dir,pixel);
    vec2 stops=texelFetch(distanceImage,pix,0).rg;
    float stop=stops.x;
    float endFX=stops.y;
    float through=1.;
    bool fxDone=endFX<=0.;
    vec4 nearLight=vec4(0.,0.,0.,1.);
    bool nearDone=false;
    vec3 sun=normalize(vec3(mix(solar.xy,lunar.xy,night),.154+night*.13));
    float angle=dot(dir,sun);
    float primary=.29+.23*hg(angle,.63)+.22*hg(angle,-.24);
    float scatter=.62+.4*hg(angle,.28);
    vec3 side=mix(vec3(2.88,1.264,.461),vec3(.277,.595,1.063),night);
    side+=rose*vec3(2.051,.476,.164);
    vec3 cool=mix(vec3(.087,.092,.237),vec3(.006,.017,.073),night);
    cool+=rose*vec3(.047,.009,.071);
    vec3 haze=mix(vec3(.65,.232,.223),vec3(.018,.082,.189),night);
    haze+=rose*vec3(.273,.041,.127);
    // Above the weather the air is very thin. Integrate only the fractional
    // column through which we see the town on the high crane move.
    float rare=smoothstep(66.,370.,eye.z);
    float hazeExtinction=.0038*mix(1.,.221,rare);
    float farLimit=mix(564.,985.,rare);
    float air=.921+.279*max(0.,dir.z);
    vec3 radiance=vec3(0.);
    float trans=1.;
    float jitter=fract(52.982*.999*fract(dot(xy,vec2(.06711056,.00583715))));
    float depth=0.;
    float dt=.21;
    float low=-42.+cloudLift;
    bool auroral=chorus.x>.0001;
    bool tide=crown.x>.0001;
    float high=tide ? 301. : auroral ? 149. : 36.+cloudLift;
    float entry=eye.z>high && dir.z<0. ? (high-eye.z)/dir.z : 0.;
    depth=max(depth,entry);
    for(int i=0;i<1792;i++) {
        vec3 pos=eye+dir*(depth+dt*jitter);
        bool clearSky=(pos.z>high && dir.z>=0.);
        if(clearSky || depth>farLimit || pos.z<low || trans<.003)break;
        float dist=length(pos.xy);
        float gated=-.7+38.*smoothstep(35.,155.,dist)+cloudLift;
        float localRadius=distance(pos.xy,breach.xy);
        bool local=breach.w>0. && (localRadius<breach.w*10.9+1.4);
        if(local)gated=max(gated,breach.z+4.87*breach.w);
        bool highAir=pos.z>gated;
        float density=highAir ? 0. : cloud(pos,true);
        float stepLen=(.347+min(depth,369.)*.0098)/quality;
        if(density<.0001) stepLen*=1.92;
        if(local && !highAir)stepLen=min(stepLen,.225*breach.w/quality);
        if(highAir)stepLen=max(stepLen,min(14.,(pos.z-gated)*.54+.5));
        vec3 emitted=vec3(0.);
        if(auroral) {
            float safe;
            emitted=curtain(pos,safe)*trans*exp(-.0028*depth);
            stepLen=min(stepLen,max(safe,(.597+.0045*depth)/quality));
        }
        if(tide) {
            float gap;
            emitted+=longTide(pos,gap)*trans*exp(-.00187*depth);
            stepLen=min(stepLen,max(gap,(1.641+.0077*depth)/quality));
        }
        bool split=!nearDone && stop<depth+stepLen;
        vec3 cell=vec3(0.);
        if(density>.0001) {
            float oa=exp(-hazeExtinction*depth*air);
            float thick=shadow(pos,sun);
            float direct=exp(-thick*1.29);
            float secondary=exp(-thick*.287);
            float bounce=exp(-thick*.071);
            float rim = 1.-exp(-density*4.1);
            float h = smoothstep(-18.6,3.9,pos.z-cloudLift);
            vec3 ambient=cool*(.59+.84*h+.52*bounce);
            vec3 light=ambient+side*(direct*primary*.972+secondary*scatter*.196+bounce*.039);
            if(local && callPower>.001) {
                float lightDist=length(pos-callPoint)/max(.01,callRange);
                light+=callColor*(callPower*2.31)*exp(-1.428*lightDist*lightDist);
            }
            light*=.728+.272*rim;
            cell=mix(haze,light,oa);
        }
        if(split) {
            float partial=exp(-density*max(0.,stop-depth)*1.112);
            float oa=exp(-hazeExtinction*stop*air);
            nearLight=vec4(radiance+emitted*max(0.,stop-depth)+trans*cell*(1.-partial)+trans*partial*haze*(1.-oa),trans*partial*oa);
            nearDone=true;
        }
        if(!fxDone && endFX<depth+stepLen) {
            through=trans*exp(-density*max(0.,endFX-depth)*1.112-hazeExtinction*endFX*air);
            fxDone=true;
        }
        float beer=exp(-density*stepLen*1.112);
        radiance+=trans*cell*(1.-beer)+emitted*stepLen;
        trans*=beer;
        dt=stepLen;
        depth+=dt;
    }
    if(!nearDone) {
        float oa = exp(-hazeExtinction*stop*air);
        nearLight=vec4(radiance+trans*haze*(1.-oa),trans*oa);
    }
    // The last stretch of open sky is already included in the horizon gradient.
    radiance+=localLight(dir,456.);
    nearLight.rgb+=localLight(dir,stop);
    if(!fxDone)through=trans*exp(-hazeExtinction*endFX*air);
    vec4 distant=vec4(radiance+trans*sky,through);
    if(nautilus.x>.0001) {
        float openPath=1.;
        wheelOfLight(dir,1000.,distant.rgb,openPath);
        wheelOfLight(dir,stop,nearLight.rgb,nearLight.a);
        if(endFX>(56.-eye.z)/min(-.01,dir.z))
            distant.a*=openPath;
    }
    if(sampleIndex>0) {
        distant+=imageLoad(skyImage,pix);
        nearLight+=imageLoad(aerialImage,pix);
    }
    imageStore(skyImage,pix,distant);
    imageStore(aerialImage,pix,nearLight);
}
