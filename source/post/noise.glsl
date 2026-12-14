#version 430
// Four periodic density bases: billows, erosion, fine wisps and soft weather noise.
layout(local_size_x=4, local_size_y=4, local_size_z=4) in;
layout(rgba8,binding=0) writeonly uniform image3D field;
uniform int size;

vec3 rand3(ivec3 p, int n) {
    uvec3 v=uvec3((p+ivec3(n))%n);
    v = v*1664525u+1013904223u;
    v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y;
    v ^= v>>16u;
    v.x+=v.y*v.z; v.y+=v.z*v.x; v.z+=v.x*v.y;
    return vec3(v)/4294967296.;
}

float soft(vec3 point,int n) {
    vec3 p=point*float(n);
    ivec3 i=ivec3(floor(p));
    vec3 f=fract(p);
    vec3 k=f*f*(3.-2.*f);
    float a = mix(mix(rand3(i,n).x, rand3(i+ivec3(1,0,0),n).x,k.x),
                  mix(rand3(i+ivec3(0,1,0),n).x,rand3(i+ivec3(1,1,0),n).x,k.x),k.y);
    float b = mix(mix(rand3(i+ivec3(0,0,1),n).x,rand3(i+ivec3(1,0,1),n).x,k.x),
                  mix(rand3(i+ivec3(0,1,1),n).x,rand3(i+ivec3(1,1,1),n).x,k.x),k.y);
    return mix(a,b,k.z);
}

float worley(vec3 point,int n) {
    vec3 p=point*float(n);
    ivec3 i=ivec3(floor(p));
    vec3 f=fract(p);
    float best=2.;
    for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) for(int z=-1;z<=1;z++) {
        ivec3 c=ivec3(x,y,z);
        vec3 d=vec3(c)-f+mix(vec3(.5),rand3(i+c,n),.85);
        best=min(best,dot(d,d));
    }
    return 1.-sqrt(best);
}

void main() {
    ivec3 pix=ivec3(gl_GlobalInvocationID);
    if(any(greaterThanEqual(pix,ivec3(size)))) return;
    vec3 q=(vec3(pix)+.5)/float(size);
    float a=soft(q,4), b=soft(q,9), c=soft(q,18), d=soft(q,38);
    float home=worley(q+.072*vec3(b,c*.36,a),5);
    float w=worley(q,11);
    float l=worley(q,23);
    float k=worley(q,44);
    vec4 color = vec4(.61*home+.27*a+.12*b, .63*w+.27*l+.10*k,
                      .56*c+.29*d+.15*soft(q,77), .67*a+.21*b+.12*c);
    imageStore(field,pix,color);
}
