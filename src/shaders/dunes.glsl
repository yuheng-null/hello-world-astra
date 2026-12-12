// Animated aurora over wind-carved basalt.
float heightAt(vec2 p){
    float w=f2(.31*p);
    float valley=ss(.0,9.3,abs(p.x));
    float h=sin(p.x*.58+p.y*.76+w*4.)*.34+sin(p.y*.93+w)*.41;
    return h+valley*sq(1.-abs(w-.46)*2.)*2.53+w*.35;
}
vec3 sky(vec3 d){
    vec2 v=d.xy;
    vec3 c=vec3(.002,.006,.019)+vec3(.08,.15,.18)*exp(-abs(d.y)*6.);
    c+=stars(v+T*.001)*.86;
    vec2 g=R(-.54)*v;
    float milk=f2(v*8.+T*.0016);
    c+=mix(vec3(.017,.028,.091),vec3(.28,.13,.057),milk)*bell((g.y-.125)*8.)*pow(milk,2.3);
    vec2 q=v-vec2(.236,.214);
    float r=length(q);
    vec3 moon=vec3(.028,.07,.12)*(.6+.5*f2(q*34.));
    moon+=vec3(.62,.86,1.)*pow(ss(.112,.126,length(q-vec2(-.025,-.017))),3.);
    c=mix(c,moon,ss(.117,.116,r));
    c+=.068*ice*gl(r-.116,.005);
    if(d.y>.0){
        vec3 sum=vec3(.0);
        for(int i=0;i<32;i++){
            float k=float(i)/31.;
            vec2 p=d.xz*(.86+k*.88)/(max(.024,d.y)+.055);
            float w=n(p*.77+T*.028)+.17*n(p*3.+.035*T);
            float line=gl(p.y-2.43-w*1.62-.32*cos(p.x*3.+T*.46),.076);
            float df=n(vec2(p.x*13.,p.y*.68+T*.2));
            sum+=mix(mint,violet,ss(.0,.71,k))*(.41+.82*df)*line*exp(-k*3.);
        }
        c+=sum*(cam==0?.13:.26)*ss(.0,.2,d.y)*ss(.16,1.,u+.38);
    }
    return c;
}
vec3 scene(vec2 q){
    float z=cam==0?s*.81:8.1+1.8*s;
    #ifdef DIRECTOR_CUT
    if(cam==1)z+=2.056*ss(3.73,6.12,s);
    #endif
    vec3 ro=vec3(.28*sin(z*.36),2.18+.22*sin(.46*s),z);
    vec2 p=q;
    if(cam==1)p=R(.23*u)*p;
    vec3 rd=normalize(vec3(p.x,p.y+.085+.04*u,.83));
    vec3 c=sky(rd);
    float t=.18;vec3 x;
    float d=.0;
    for(int i=0;i<101;i++){
        x=ro+rd*t;
        d=x.y-heightAt(x.xz);
        if(d<.002*t||t>75.)break;
        t+=max(.025,d*.46);
    }
    if(t<75.&&d<.01*t){
        float e=.014+.00045*t;
        vec2 a=vec2(e,.0);
        vec3 N=normalize(vec3(heightAt(x.xz-a)-heightAt(x.xz+a),2.*e,heightAt(x.xz-a.yx)-heightAt(x.xz+a.yx)));
        float light=sat(dot(N,normalize(vec3(.25,.15,1.))));
        float sand=n(x.xz*66.);
        float shine=pow(sat(dot(reflect(rd,N),normalize(vec3(.24,.21,.85)))),11.);
        vec3 rock=vec3(.028,.068,.098)*light*(.52+sand*.57)+vec3(.001,.004,.011);
        rock+=vec3(.075,.26,.29)*shine*sand;
        float ribbon=gl(x.x-.54*sin(x.z*.76),.036);
        rock+=gold*ribbon*(.24+.33*sq(sin(x.z*.4+T)));
        c=mix(rock,vec3(.11,.19,.23),1.-exp(-t*.023));
    }
    float dz=21.-z;
    float door=dz/rd.z;
    if(door<t&&door>0.){
        vec3 at=ro+door*rd;
        float boxd=box(at.xy-vec2(0,1.3),vec2(.59,1.8));
        c+=gold*(gl(boxd,.031)*2.+.15*gl(boxd,.21));
        c=mix(c,vec3(.01,.009,.027)+warm*gl(at.x,.017)*.8,ss(.0,-.042,boxd)*.87);
        #ifdef DIRECTOR_CUT
        if(cam==1&&s>3.){
            float open=ss(3.14,5.2,s);
            vec2 gate=(q+vec2(.071,-.059)*(1.-open))*(.69+.31*open);
            vec3 silk=texture(portal,gate*vec2(.5625,1.)+.5).rgb;
            c=mix(c,silk,ss(-.008,-.054,boxd)*open);
        }
        #endif
    }
    c+=flare(q-vec2(.0,-.085-.04*u-.83*.87/dz),gold,.65)*.67;
    return c;
}
