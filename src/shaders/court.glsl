// A tracked bounce. 24 cm diameter, 1 second between contacts.
float tick;
float flight(float t){float k=fract(t);return .12+4.905*k*(1.-k);}
vec3 ball(float t){return vec3(2.3*(t-.5),flight(t),.0);}
float sphere(vec3 o,vec3 d,vec3 p,float r){
    vec3 v=p-o;
    float t=dot(v,d);
    float discr=t*t-dot(v,v)+r*r;
    if(discr<0. || t<0.)return 1e3;
    return t-sqrt(discr);
}
vec3 palace(vec3 o,vec3 d){
    float r=atan(d.z,d.x)/TAU;
    float b=d.y+.046;
    float a=r*24.;
    vec3 c=vec3(.002,.006,.017);
    float light=gl(b-.33,.077)*gl(arc(a,.25),.094);
    c+=mix(ice,warm,.41+.4*sin(6.*r))*light*1.64;
    c+=.68*ice*gl(b-.388,.004)*step(.13,arc(a,1.));
    c+=.29*ice*gl(b-.103,.002);
    c+=.34*gold*ss(.006,.0,abs(abs(b-.182)-.028))*ss(.09,.17,arc(a,2.));
    c+=vec3(.006,.014,.024)*ss(.10,.07,b);
    float dotlights=h2(floor(vec2(a*17.,b*71.)));
    c+=vec3(1.,.76,.5)*pow(dotlights,14.)*ss(.084,.068,abs(b-.207))*ss(.41,.24,arc(a,17.))*ss(.46,.2,arc(b,71.));
    c+=vec3(2.,2.,2.4)*ss(.18,.08,arc(a,1.))*ss(.031,.007,abs(b-.335));
    return c;
}
vec3 floorAt(vec3 o,vec3 d,vec3 P,float dt){
    vec3 x=o+d*dt;
    vec2 p=x.xz;
    vec2 tex=vec2(p.x*.83,p.y*8.);
    tex.x+=.37*floor(tex.y);
    float grain=f2(tex*vec2(.92,5.67))-.5;
    float wood=h2(floor(tex));
    float gap=ss(.006,.019,arc(tex.y+.5,1.))*ss(.0,.004,arc(tex.x+.5,1.));
    vec3 paint=mix(vec3(.088,.032,.018),vec3(.32,.116,.039),.21+wood*.52+grain);
    vec3 colour=paint*gap*(.22+.75*bell(length(x.xz-P.xz)*.48));
    float r=length(p);
    float mark=min(abs(r-1.81),min(abs(p.x),abs(abs(p.y)-2.54)));
    colour=mix(colour,vec3(.58,.73,.69)*.62,ss(.028,.019,mark));
    float shadow=exp(-length(x.xz-P.xz)*4.8/(.25+P.y));
    colour*=1.-.94*shadow;
    vec3 refl=reflect(d,vec3(.0,1.,.0));
    refl.y+=grain*.074;
    vec3 reflection=palace(x,refl);
    float dist=sphere(x,refl,P,.12);
    if(dist<100.)reflection=warm*.46;
    colour+=reflection*(.18+.63*pow(sat(1.+d.y),4.));
    if(cam>0){
        float k=fract(tick);
        float ring=length(x.xz-ball(floor(tick)).xz);
        colour+=mint*(gl(ring-k*2.52,.009)+.16*gl(ring-k*2.52,.05))*1.9*exp(-3.44*k);
        colour+=gold*gl(ring,.024)*.71;
        if(cam>=2){
            colour*=.34;
            colour+=.061*ice*(gl(arc(p.x,2.),.014)+gl(arc(p.y,2.),.014));
        }
    }
    return mix(colour,vec3(.009,.018,.052),1.-exp(-dt*.087));
}
vec3 leather(vec3 pt,vec3 d,vec3 center){
    vec3 N=normalize(pt-center);
    vec3 local=N;
    local.xy=R(tick*3.19+.9)*local.xy;
    local.yz=R(.37+tick*.28)*local.yz;
    local.xz=R(.58)*local.xz;
    float seam=min(min(abs(local.x),abs(local.y)),abs(abs(local.z)-.54-.36*sq(local.x)));
    float dark=ss(.036,.015,seam);
    float k=n3(local*154.);
    float pores=f3(local*46.);
    vec3 nn=normalize(N+.13*(vec3(k,pores,n3(local*157.+22.))-.5));
    float edge=pow(sat(1.+dot(N,d)),2.7);
    float key=sat(dot(nn,normalize(vec3(-1.,1.1,-.92))));
    float fill=sat(dot(nn,normalize(vec3(1.,.52,.4))));
    vec3 orange=vec3(.84,.116,.019)*(.56+.51*k+.27*pores);
    vec3 c=mix(orange,vec3(.003,.002,.003),dark)*(.085+1.26*key+.043*fill);
    c+=mix(vec3(1.,.45,.1),ice,ss(-.1,.71,N.x))*edge*(.28+1.27*fill);
    c+=vec3(1.,.71,.51)*.29*pow(key,12.)*(.19+k)*(.86-.76*dark);
    c+=.11*ice*gl(seam-.032,.006)*key;
    c+=gold*.14*ss(-.1,-.98,N.y);
    return c;
}
vec3 scene(vec2 p){
    vec3 ro,go;
    float lens=.92,roll=.0;
    float b=1.;
    if(cam==0){
        tick=.12+.33*u;
        vec3 P=ball(tick);
        ro=P+vec3(.23*sin(u*1.2),.051-.12*u,-.202-.181*u);
        go=P+vec3(-.113,.005,.0);
        #ifdef DIRECTOR_CUT
        go.x+=.067*ss(.96,0.,s);
        #endif
        lens=.93;
    }else if(cam==1){
        tick=s;
        vec3 P=ball(tick);
        ro=vec3(P.x-.57+.5*u,.47,-1.03-.74*u);
        go=vec3(P.x,.55+.27*P.y,.0);
        lens=.69;roll=.14*sin(1.57*s);
    }else if(cam==2){
        tick=-1.+s*.5;
        ro=vec3(.35*sin(u*2.1),1.67,-4.39);
        go=vec3(.08,.997,.0);lens=.77;
    }else if(cam==3){
        tick=.0+.48*ss(.0,1.68,s)+.024*s;
        vec3 P=ball(tick);
        float a=3.94*u-1.53;
        ro=vec3(2.36*sin(a),1.12+.92*sin(u*PI),-2.36*cos(a));
        go=vec3(.0,1.07,.0);
        lens=.91;
    }else{
        tick=s*.25;
        float k=ss(.0,4.,s);
        ro=vec3(.13-.73*(1.-k),2.2-.84*k,-2.65+2.21*k);
        go=vec3(.0,1.16,.0);
        roll=k*1.44;
    }
    vec3 P=ball(tick);
    vec3 rd=look(go-ro,roll)*normalize(vec3(p,lens));
    float f=rd.y<-.0001?-ro.y/rd.y:1e3;
    float h=sphere(ro,rd,P,.12);
    vec3 col=f<1e3?floorAt(ro,rd,P,f):palace(ro,rd);
    if(cam==0)col*=.25;
    if(h<f){
        col=leather(ro+rd*h,rd,P);
    }
    if(cam>=2){
        // Parabolic trail drawn on the vertical plane of motion.
        float dt=-ro.z/rd.z;
        vec3 at=ro+rd*dt;
        if(dt>.0 && dt<f && dt<h){
            float moment=at.x/2.3+.5;
            float diff=abs(at.y-flight(moment))/sqrt(1.+sq(4.905*(1.-2.*fract(moment))/2.3));
            float fade=cam==2?ss(.06,-.02,moment-tick):1.;
            fade*=ss(1.63,1.07,abs(moment-.5));
            col+=mix(ice,gold,ss(.04,.56,fract(moment)))*fade*(gl(diff,.006)*1.93+.27*gl(diff,.025));
            float v=arc(moment,16.);
            col+=.95*vec3(1.)*gl(v,.082)*gl(diff,.029)*fade;
            if(cam==3){
                float g=round(moment*8.)/8.;
                float r=length(at.xy-ball(g).xy);
                col+=ice*(.44*gl(r-.105,.004)+.075*gl(r,.116))*fade;
            }
        }
    }
    if(cam>0)col+=gold*.044*exp(-fract(tick)*16.);
    return col;
}
