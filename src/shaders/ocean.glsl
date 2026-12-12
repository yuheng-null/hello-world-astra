vec3 sun;
float waves(vec2 p,int count){
    float f=.72,amp=.48,a=.0;
    float tt=T*.79;
    for(int i=0;i<count;i++){
        float j=float(i);
        vec2 w=vec2(sin(j*2.47+.27),cos(j*2.47+.27));
        float x=dot(w,p)*f+tt*(.54+sqrt(f));
        float v=exp(sin(x)-1.);
        p-=.65*w*amp*cos(x)*v;
        a+=v*amp;
        f*=1.87;amp*=.561;
    }
    return a;
}
vec3 sunset(vec3 d,bool details){
    float y=max(.0,d.y);
    float sd=length(d-sun),dotS=sat(dot(d,sun));
    float a=pow(1.-y,5.);
    vec3 haze=mix(vec3(.009,.023,.088),vec3(.31,.175,.215),a);
    haze+=vec3(1.,.28,.092)*pow(dotS,6.)*exp(-5.*y)*.46;
    haze+=vec3(1.,.57,.26)*.093/(.024+sd);
    vec2 q=d.xy-sun.xy;
    if(details){
        vec2 p=d.xz/(d.y+.047);
        float c=f2(p*.85+tanh(T*.018)+vec2(.024*T,0.));
        float c2=f2(p*1.8+vec2(.035*T,0.));
        haze=mix(haze,haze*mix(vec3(.25,.24,.49),vec3(1.55,.94,.74),ss(.81,.4,c+.19*c2)),ss(.48,.74,c+.14*c2)*ss(.0,.07,y));
        float ring=length(q);
        haze+=.18*gold*(gl(ring-.162,.0008)+gl(ring-.177,.00047)+gl(ring-.296,.0006))*(.56+.36*sin(2.1*q.y));
        haze+=stars(d.xy)*ss(.16,.5,y)*.32;
    }
    haze+=ss(.083,.081,sd)*vec3(3.6,2.25,1.3);
    haze+=vec3(.42,.23,.12)*gl(sd,.101);
    return haze;
}
vec3 scene(vec2 p){
    if(cam==1)p=R(-.11+.24*u)*p;
    vec3 ro=vec3(.12*T,1.27+.12*sin(s),1.71*T);
    vec3 rd=normalize(vec3(p.x,p.y-.064+.054*u,.855));
    sun=normalize(vec3(.294-.165*u,.086+.07*u,1.));
    vec3 c;
    if(rd.y>=-.001)c=sunset(rd,true);
    else{
        float v=(ro.y-.65)/(-rd.y);
        for(int i=0;i<7;i++){
            vec3 x=ro+rd*v;
            float w=waves(x.xz,6);
            v+=clamp((x.y-w)/(.25-rd.y),-1.,2.);
        }
        vec3 x=ro+rd*v;
        float eps=clamp(.0045*v,.009,.41);
        float w=waves(x.xz,10);
        vec3 N=normalize(vec3(w-waves(x.xz+vec2(eps,0),10),eps,w-waves(x.xz+vec2(0,eps),10)));
        vec3 refl=reflect(rd,N);
        refl.y=abs(refl.y);
        float fres=pow(sat(1.+dot(rd,N)),3.7);
        c=sunset(refl,false)*(.24+.77*fres)*vec3(.66,.83,1.);
        c+=pow(sat(dot(refl,sun)),64.)*gold*3.;
        c+=vec3(.006,.038,.066)*(1.+w*.66)*(.82+.27*N.y);
        c=mix(c,vec3(.68,.32,.2),ss(50.,260.,v)*.74);
    }
    c+=flare(p-vec2(.855*sun.x/sun.z,.855*sun.y/sun.z+.064-.054*u),gold,1.8)*.64;
    if(cam==1)c=c.bgr*1.15;
    return c;
}
