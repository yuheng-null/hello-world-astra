// A hypothetical ocean under a striped giant. Rays reflected by the moving
// surface use the same celestial geometry as the unobstructed sky.
vec3 world(vec2 q,bool detail){
    float y=max(.0,q.y);
    float t=s;
    vec3 c=mix(vec3(.083,.041,.136),vec3(.003,.012,.061),ss(.0,.48,y));
    c+=vec3(.66,.124,.138)*gl(y,.074);
    c+=vec3(.85,.249,.131)*gl(length((q-vec2(.164,.04))*vec2(.63,1.41)),.193);
    if(detail){
        c+=stars(q*.53-vec2(.0,t*.0026))*.81;
        float veil=0.;
        for(int j=0;j<14;j++){
            float a=float(j);
            float curve=.32+.146*sin(4.*q.x+.411*s+.18*a)+.059*sin(q.x*11.+s*.66);
            float noise=n(vec2(q.x*46.+s*.81+a*.21,1.149*a));
            veil+=.038*noise*gl(q.y-curve,.082)*ss(.05,.29,q.y);
        }
        c+=mix(ice,mint,ss(-.63,.625,q.x))*veil;
    }
    vec2 planet=R(.39)*(q-vec2(.327,.251));
    float rr=length(planet);
    float radius=.205;
    float ring=length(planet*vec2(1.,4.18));
    float signedR=ring-.33;
    float haze=gl(signedR,.045);
    float iceBands=n(vec2(ring*446.,5.1));
    float belt=ss(.054,.041,abs(signedR))*(.57+.5*iceBands)*ss(.004,.01,abs(signedR+.016));
    if(rr<radius){
        vec3 N=normalize(vec3(planet,sqrt(max(.0,radius*radius-rr*rr))));
        float y1=N.y+.031*f2(planet*41.+.036*t);
        float gas=n(vec2(46.*y1,5.));
        float storm=f2(vec2(5.*N.x,28.*y1)+.43*gas+.06*t);
        vec3 gasC=mix(vec3(.16,.096,.25),vec3(.876,.372,.199),storm+.193*gas);
        float l=dot(N,normalize(vec3(-.79,-.514,-.413)));
        c=gasC*(.063+.82*ss(.0,.81,l));
        c+=ice*.23*pow(1.-N.z,3.);
        c+=vec3(.113,.059,.108)*gl(q.y,.11);
    }
    c+=vec3(.21,.51,1.)*gl(rr-radius,.0023)*.31;
    if(planet.y<0.||rr>radius)c+=vec3(.314,.215,.172)*(.16*haze+belt);
    float moon=length(q-vec2(.034,.245));
    c=mix(c,vec3(.067,.046,.117),ss(.028,.026,moon));
    c+=warm*.49*gl(moon-.027,.0019);
    c+=ss(.024,.022,length(q-vec2(.121,.044)))*vec3(2.5,1.3,.51);
    return c;
}
float wave(vec2 p){
    float f=.74,amp=.56,h=.0;
    for(int j=0;j<8;j++){
        float a=float(j)*2.36;
        vec2 dir=vec2(cos(a),sin(a));
        float x=dot(dir,p)*f+s*(.49+.74*sqrt(f));
        float w=exp(sin(x)-1.);
        h+=amp*w;
        p-=dir*(.54*cos(x)*amp*w);
        f*=1.84;amp*=.55;
    }
    return h;
}
uniform float coverPan;
vec3 scene(vec2 p){
    vec2 q=p+vec2(.068*u-coverPan,.089-.043*u);
    vec3 col;
    if(q.y>.0){
        col=world(q,true);
        float ridges=.121*(f2(vec2(q.x*5.,.0))+.27*n(vec2(q.x*121.,1.)))*ss(.28,.81,abs(q.x));
        if(q.y<ridges)col=mix(vec3(.103,.051,.081),vec3(.006,.005,.017),ss(.34,.751,abs(q.x)));
    }else{
        float d=-1./q.y;
        vec2 pos=vec2(q.x,1.)*d+vec2(.0,s*.44);
        float e=clamp(d*.004,.013,.24);
        float z=wave(pos);
        vec2 slope=vec2(wave(pos+vec2(e,.0)),wave(pos+vec2(.0,e)))-z;
        vec2 rd=vec2(q.x,-q.y)+slope*(.374/e)*ss(88.,3.,d);
        rd.y=abs(rd.y);
        col=world(rd,false)*vec3(.39,.581,.76)*(.61+.31*z);
        col+=mint*.216*ss(.865,1.119,z)*ss(.0,.331,-q.y);
        col+=.66*gold*gl(rd.x-.121,.026)*gl(rd.y-.048,.081);
        col=mix(col,vec3(.259,.077,.098),ss(49.,438.,d));
    }
    col+=flare(q-vec2(.121,.044),vec3(1.21,.54,.216),.931)*.83;
    #ifdef DIRECTOR_CUT
    return col+vec3(.006,.011,.033);
    #else
    return col*ss(8.06,7.03,s)+vec3(.006,.011,.033);
    #endif
}
