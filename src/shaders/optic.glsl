// A study in coaxial machining. Cast rays against the caps, bores and flanks
// of ten moving rings. All positions are analytic in the local lens frame.
float blueprint,sep,spinA;
vec3 casing=vec3(.064,.073,.086);
vec3 brass=vec3(.91,.42,.132);
vec3 drawing=vec3(.36,.74,1.09);
vec3 envOpt(vec3 p){
    float phi=atan(p.x,-p.z);
    float side=gl(sin(phi*1.5+spinA*.19),.22)*ss(.0,.62,abs(p.y));
    float lamp=gl(p.y-.36,.13)+.39*gl(p.y+.55,.06);
    float light=gl(sin(phi+spinA*.17+.42),.094);
    return vec3(.027,.034,.062)+vec3(.94,1.03,1.17)*(lamp*.66+1.69*side)+
        vec3(1.92,1.15,.72)*light+vec3(.13,.58,.93)*gl(sin(phi+.42*spinA-1.7),.14);
}
float radPoly(vec2 p,float count){
    float a=atan(p.y,p.x);
    return length(p)*cos((fract(a/TAU*count+.5)-.5)*TAU/count);
}
vec3 irisOpt(vec2 p,float time){
    float amount=(.31+.165*sin(time*1.63))*ss(2.5,5.42,time)+.39*ss(5.42,2.5,time);
    if(cam==4)amount=(.324+.148*cos(2.03*s))*ss(5.645,5.49,s);
    p=R(.16*time+amount)*p;
    float r=length(p);
    float polygon=radPoly(p,10.);
    float b=atan(p.y,p.x)/TAU-asin(clamp(amount/max(r,.001),.0,1.))/TAU;
    float a=fract(b*10.);
    vec3 blade=vec3(.069,.085,.112)*(.34+.76*a);
    blade*=.52+.48*ss(.0,.08,a);
    blade+=ice*.076*gl(a-.96,.021);
    blade+=vec3(.37,.23,.14)*gl(polygon-amount,.0035);
    float e=ss(amount-.003,amount+.002,polygon);
    if(blueprint>.5){
        vec3 b=vec3(.008,.023,.061);
        b+=drawing*(gl(a-.02,.016)*e+.74*gl(polygon-amount,.004));
        return b;
    }
    vec3 pupil=vec3(.001,.002,.006)*(.63+1.3*r);
    pupil+=mix(violet,blue,.6)*.046*gl(r-.22,.038)+mint*.041*gl(r-.157,.021);
    #ifdef DIRECTOR_CUT
    if(cam==4){
        // A real second linear render is visible between the individual leaves.
        vec2 glass=R(-.16*time-amount+.68*u)*p;
        vec2 location=glass*1.18+vec2(-.006,-.047);
        vec3 image=texture(portal,location*vec2(.5625,1.)+.5).rgb;
        float transmission=ss(.71,1.72,s);
        pupil=mix(pupil,image*1.34,transmission);
    }
    #endif
    return mix(pupil,blade,e);
}
vec3 opticalGlass(vec2 p,vec3 rd,float time,vec3 c){
    float r=length(p);
    vec3 n=normalize(vec3(p*.87,-sqrt(max(.012,1.-.7569*r*r))));
    vec3 v=reflect(rd,n);
    c*=.63+.08*ss(.56,.11,r);
    c+=.032*envOpt(v);
    float a=atan(v.y,v.x);
    float glint=1.3+.63*cos(a-3.1);
    c+=mix(blue,violet,.43)*.136*gl(r-.56,.038)*glint;
    c+=ice*.35*gl(r-.578,.0034);
    c+=vec3(1.13,.29,.027)*.35*gl(r-.533,.003)*ss(.05,.81,-v.x);
    vec2 uv=R(.47+.19*sin(time*.68))*v.xy;
    vec2 lamp=uv-vec2(.453+.15*sin(.84*time),.48);
    c+=vec3(.19,.81,.89)*gl(box(lamp,vec2(.171,.038)),.014)*.14;
    c+=ice*ss(.047,.034,abs(lamp.y))*ss(.24,.19,abs(lamp.x))*.65;
    c+=violet*.54*gl(length(v.xy+vec2(.36,.76)),.173);
    c+=warm*.65*gl(length(v.xy+vec2(.34,.59)),.049);
    c+=vec3(.16,.041,.246)*gl(v.y+.46,.079)*gl(v.x-.52,.36);
    c+=.3*mint*gl(length(uv+vec2(.089,.10)),.032);
    return c;
}
float panel(vec2 p,float r,float d){
    float phi=atan(p.y,p.x);
    float a=arc(phi/TAU+spinA*.074,80.);
    float ticks=ss(.12,.0,a)*ss(.0,.014,r-.787)*ss(.901,.896,r);
    float wide=ss(.025,.016,arc(phi/TAU+spinA*.074,16.));
    ticks*=ss(.843-.051*wide,.864-.041*wide,r);
    return ticks;
}
vec3 lens(vec3 ro,vec3 rd,vec3 bg,float ti){
    vec3 c=bg;
    float depth=1e4;
    float glassZ=1e4;
    vec2 glassXY=vec2(0.);
    float spec=0.;
    for(int i=9;i>=0;i--){
        float j=float(i);
        float ridges=i==3||i==6?1.:.0;
        bool copper=i==1||i==5||i==9;
        float radius=1.005-.064*float(i>=6)-.073*float(i>7)+.045*ridges;
        float inner=.632-.023*j+.056*float(i==0);
        float thick=(i==3||i==6)?.193:(copper?.049:.094);
        float at=-1.04+j*.237;
        if(i==0)at-=.0;
        if(i==1)at-=.066;
        if(i==2)at-=.124;
        if(i==7)at+=.10;
        if(i==8)at+=.05;
        if(cam==2){
            float closeAt=1.95*floor((9.-j)*.5)+.041*mod(j,2.);
            float close=ss(closeAt-.61,closeAt+.027,s);
            at+=.51*(j-4.5)*sep*(1.-close);
        }else at+=.51*(j-4.5)*sep;
        float nearZ=(at-thick-ro.z)/rd.z,back=(at+thick-ro.z)/rd.z;
        vec3 front=ro+nearZ*rd;
        float d=length(front.xy);
        // The aperture itself and a separate optical surface are recessed.
        if(i==5&&d<inner&&nearZ<depth){
            c=irisOpt(front.xy,ti);
            depth=nearZ;
        }
        if(i==2&&d<inner&&nearZ<depth){glassZ=nearZ;glassXY=front.xy;}
        // Side-wall roots of the coaxial cylinders.
        float k=dot(rd.xy,rd.xy)+.0000001;
        float h=dot(rd.xy,ro.xy)/k;
        float disc=h*h+(radius*radius-dot(ro.xy,ro.xy))/k;
        if(disc<=.0)continue;
        float outer=-h-sqrt(disc);
        float enter=max(outer,nearZ);
        bool inside=d<inner;
        if(inside){
            float q=h*h+(inner*inner-dot(ro.xy,ro.xy))/k;
            if(q>.0)enter=-h+sqrt(q);
        }
        if(enter>back||enter>depth||enter>-h+sqrt(disc))continue;
        vec3 p=ro+rd*enter;
        float r=length(p.xy);
        float a=atan(p.y,p.x);
        float edgeDepth=abs(p.z-at);
        float distAx=thick-edgeDepth;
        float rim=min(radius-r,r-inner);
        float distEdge=abs(distAx-rim);
        float chamfer=ss(-.015,.014,distAx-rim);
        float id=a/TAU+.5+.025*spinA*(.6+.9*h2(vec2(j,7.)));
        float flute=arc(id,152.);
        float knurl=ridges*ss(.02,.033,distAx)*ss(.69,.96,r);
        vec3 radial=normalize(vec3(p.xy,.00001))*(inside?-1.:1.);
        vec3 N=normalize(mix(vec3(.0,.0,sign(p.z-at)),radial,chamfer));
        vec3 tangent=vec3(-radial.y,radial.x,.0);
        N=normalize(N+tangent*(knurl*.57*sin(id*TAU*152.)));
        vec3 light=normalize(vec3(-.69,.71,-.65));
        float lambert=sat(dot(N,light));
        vec3 X=reflect(rd,N);
        vec3 env=envOpt(X);
        float grazing=.14+.82*pow(sat(1.+dot(rd,N)),3.);
        vec3 pat=copper?brass:casing;
        if(i==0)pat*=.61;
        if(i==2||i==8)pat=vec3(.33,.36,.43);
        vec3 base=pat*(.13+.43*lambert+.82*env);
        base+=grazing*env*(copper?brass:vec3(.63,.8,1.))*mix(.38,.168,knurl);
        base*=1.-.62*knurl*ss(.42,.31,flute);
        base*=.91+.09*n(vec2(301.8*r,56.*id));
        base+=gold*float(i==1)*gl(distAx-.027,.009)*.98;
        if(r<inner+.006)base*=.29;
        float edge=gl(distEdge,.007);
        base+=vec3(.34,.43,.57)*edge*(.29+.8*lambert);
        if(i==0){
            float mask=panel(p.xy,r,.0);
            float g=gl(r-.927,.004)+.56*gl(r-.733,.004);
            float mark=gl(arc(id+.078,1.),.003)*ss(.806,.831,r);
            vec2 b=vec2((fract(8.*id+.5)-.5)*.71,r-.962);
            float screw=length(b);
            base+=mask*.46+g*vec3(.48,.28,.17)+red*mark*.74;
            base=mix(base,vec3(.003,.008,.026)+vec3(.21)*gl(b.y,.0021),ss(.023,.019,screw));
            base+=.25*gl(screw-.023,.0016)*ice;
            spec=mask+g+mark+gl(screw-.023,.0035);
        }
        if(blueprint>.5){
            float hatch=.21*ss(.138,.0,arc(p.z+p.y,20.))*chamfer;
            float line=edge+.39*hatch+.14*knurl*ss(.16,.0,flute);
            line+=.174*float(copper)+.2*gl(p.z-at,.006)*chamfer;
            if(i==0)line+=spec*.56;
            base=bg*.81+vec3(.013,.057,.098)+line*(copper?gold:drawing);
        }
        c=base;
        depth=enter;
    }
    if(glassZ<depth&&blueprint<.5)c=opticalGlass(glassXY,rd,ti,c);
    return c;
}
vec3 scene(vec2 p){
    vec2 orig=p;
    float ti=T-396.;
    blueprint=cam<2?1.:0.;
    spinA=.51*ti+.36*sin(1.67*ti);
    sep=cam==0?.0:cam==1?ss(.09,3.38,s):cam==2?1.:.0;
    vec3 bg=vec3(.004,.006,.013)+.026*ice*bell(length(p-vec2(.6,.08))*1.4);
    bg+=.017*warm*bell(length(p-vec2(-.56,-.2))*2.85);
    if(cam<2){
        vec2 grid=vec2(arc(p.x,27.),arc(p.y,27.));
        vec2 grid2=vec2(arc(p.x,5.4),arc(p.y,5.4));
        bg=vec3(.004,.024,.072)+drawing*(.038*gl(min(grid.x,grid.y),.028)+.033*gl(min(grid2.x,grid2.y),.011));
        bg+=ice*.066*bell(length(p-vec2(.39,.0))*1.69);
    }
    float theta=.026*sin(.74*ti),phi=.0,roll=.0;
    float dist=6.12,f=1.52;
    if(cam==0){
        p.x-=.332;f=1.69+.19*u;
        float r=length(p);
        float a=atan(p.y,p.x);
        bg+=drawing*.37*(gl(p.x,.00082)+gl(p.y,.00082));
        bg+=drawing*.36*(gl(r-.426,.00086)+gl(r-.403,.00073)+gl(r-.387,.00085));
        bg+=gold*.7*gl(arc(a/TAU,72.),.059)*ss(.399,.409,r)*ss(.439,.432,r);
        bg+=drawing*.39*gl(abs(p.x)-.421,.00084)*ss(.44,.41,abs(p.y));
    }
    if(cam==1){
        theta=.69+.54*u;phi=.22+.11*u;roll=-.2;
        p.y-=.065;dist=8.63;f=1.59;
        bg+=drawing*.36*gl(p.y-.31*p.x,.0009)*ss(.36,.11,arc(p.x,13.));
    }
    if(cam==2){
        theta=1.18-.44*u;phi=.078+.24*u;roll=.16-.69*u;
        dist=8.78-3.93*u;f=1.59;
        p.y-=.049;
    }
    if(cam==3){
        theta=.91-.74*ss(.2,6.,s);phi=.238*cos(s*.78);roll=-.24;
        p.x-=.294;dist=5.01+.6*u;f=1.36;
    }
    if(cam==4){
        theta=.16*ss(2.1,.0,s);phi=.04*(1.-u);
        dist=4.53-2.13*u;f=1.69+.25*u;
        roll=.68*u;
    }
    vec3 ro=dist*vec3(sin(theta)*cos(phi),sin(phi),-cos(theta)*cos(phi));
    vec3 rd=look(-ro,roll)*normalize(vec3(p,f));
    vec3 c=lens(ro,rd,bg,ti);
    if(cam==2){
        float impulse=exp(-9.*mod(s,2.));
        c+=flare(p-vec2(.15*sin(ti*1.74),-.081),gold*impulse*.83,1.52);
    }
    if(cam==4){
        float flareUp=bell((s-4.)*12.);
        c+=flare(p,mint*flareUp*2.81,1.);
        c*=ss(5.96,5.7,s)*.97+.03;
    }
    return c;
}
