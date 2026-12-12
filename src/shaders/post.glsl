uniform sampler2D raw;
uniform sampler2D glow;
uniform float fade;
in vec2 uv;
out vec4 frag;

vec3 curve(vec3 x){
    x=max(x,0.);
    vec3 y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
    y=pow(clamp(y,0.,1.),vec3(.48));
    return y;
}
vec3 tap(vec2 p,float m){
    return (textureLod(glow,p+vec2( .67, .85)*exp2(m)/res,m).rgb+
            textureLod(glow,p+vec2(-.85, .67)*exp2(m)/res,m).rgb+
            textureLod(glow,p+vec2(-.67,-.85)*exp2(m)/res,m).rgb+
            textureLod(glow,p+vec2( .85,-.67)*exp2(m)/res,m).rgb)*.25;
}
void main(){
    vec2 d=uv-.5;float rr=length(d);
    float burst=hit*exp(-7.*s);
    float fast=float(T>=208.&&T<240.);
    vec2 p=uv-d*(.028*burst+.0025*beat*fast);
    vec2 disp=d*(.0009+.003*dot(d,d)+burst*.012+fast*.0015);
    vec3 c=vec3(texture(raw,p+disp).r,texture(raw,p).g,texture(raw,p-disp).b);
    vec3 bl=tap(p,1.)*.125+tap(p,2.3)*.118+tap(p,3.5)*.123+tap(p,4.8)*.145+tap(p,6.4)*.135;
    c+=bl*.84;
    c*=1.05-.94*dot(d,d);
    c+=burst*vec3(.15,.18,.24)*(.95-rr)+bl*burst;
    float silence=1.;
    silence-=.92*ss(207.86,207.98,T)*step(T,207.999);
    silence-=.88*ss(223.74,223.90,T)*step(T,223.999);
    silence-=.86*ss(231.82,231.95,T)*step(T,231.999);
    silence-=.94*ss(239.78,239.93,T)*step(T,239.999);
    c=curve(c*1.04)*silence;
    c*=vec3(.993,.994,1.);
    c+=vec3(.002,.004,.009);
    float z=h2(gl_FragCoord.xy+vec2(219.12,57.32)*mod(floor(T*60.),141.));
    c+=.016*(z-.5)*(.27+1.4*sqrt(c.g));
    frag=vec4(c*fade,1.);
}
