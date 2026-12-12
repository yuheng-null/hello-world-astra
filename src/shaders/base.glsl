#version 430
uniform vec2 res;
uniform float T,s,u,hit,beat,lev;
uniform int cam;
uniform sampler2D rng;
const float PI=3.14159265,TAU=6.28318531;
const vec3 ice=vec3(.12,.61,1.25), mint=vec3(.17,1.,.85), blue=vec3(.055,.22,.94),
    warm=vec3(1.3,.34,.066), gold=vec3(1.2,.65,.18), red=vec3(1.,.06,.008), violet=vec3(.48,.10,1.3);
float sat(float x){return clamp(x,0.,1.);}
float ss(float a,float b,float t){float f=sat((t-a)/(b-a));return f*f*(3.-2.*f);}
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
mat2 R(float a){float c=cos(a),b=sin(a);return mat2(c,b,-b,c);}
float h(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){ vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 hash3(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float n(vec2 p){return textureLod(rng,(p+.5)/256.,0.).r;}
float n3(vec3 p){vec3 q=floor(p),a=fract(p);a=a*a*(3.-2.*a);vec2 b=textureLod(rng,(q.xy+vec2(37,17)*q.z+a.xy+.5)/256.,0.).rg;return mix(b.x,b.y,a.z);}
float f2(vec2 p){float v=0.,a=.51;for(int i=0;i<6;i++){v+=a*n(p);p=mat2(1.69,1.16,-1.16,1.69)*p+4.2;a*=.493;}return v;}
float f3(vec3 p){float v=0.,a=.52;for(int i=0;i<5;i++){v+=a*n3(p);p=p*2.05+31.73;a*=.49;}return v;}
float box(vec2 p,vec2 b){vec2 d=abs(p)-b;return min(0.,max(d.x,d.y))+length(max(d,0.));}
float box3(vec3 p,vec3 b){vec3 d=abs(p)-b;return min(0.,max(max(d.x,d.y),d.z))+length(max(d,0.));}
float stripe(float d,float width){return 1.-ss(width-.65/res.y,width+.75/res.y,abs(d));}
float gl(float x,float r){return 1./(1.+sq(x/r));}
vec3 skyDots(vec2 q,float sz,float seed){
    vec2 k=floor(q*sz),p=fract(q*sz)-.5;
    vec3 rnd=hash3(vec3(k,seed));
    float d=length(p-(rnd.xy-.5)*.84);
    float li=pow(rnd.z,14.)*(.72+.28*sin(T*1.5+seed+rnd.x*127.));
    float size=max(.012+.023*li,sz/res.y*.55);
    return mix(vec3(.34,.62,1.),vec3(1.,.8,.6),rnd.y)*li*(bell(d/size)*1.8+.1*gl(d,size*1.6));
}
vec3 stars(vec2 q){return skyDots(q,42.,5.)*.7+skyDots(q,92.,8.)*.27+skyDots(q,168.,42.)*.095;}
vec3 flare(vec2 p,vec3 c,float w){
    p/=w;
    return c*(.004/(.001+length(p))+.35*bell(length(p)*34.)+.39*gl(p.y,.0017)*bell(p.x*3.)+.22*gl(p.x,.0014)*bell(p.y*9.));
}
mat3 look(vec3 dir,float roll){
    vec3 z=normalize(dir),x=normalize(cross(vec3(sin(roll),cos(roll),0.),z));
    return mat3(x,cross(z,x),z);
}
float arc(float x,float a){return abs(fract(x*a+.5)-.5);}
