// The three field functions are the snippets shown on screen.
float field(vec2 p) {
    return length(p) - 1.;
}
float field(vec3 p) {
    return length(p) - 1.;
}
float lattice(vec3 p) {
    p = mod(p + 2., 4.) - 2.;
    return length(p) - 1.;
}

vec3 cyber(float a){
    return .04+1.1*pow(.5+.5*cos(TAU*(a+vec3(.19,.47,.73))),vec3(2.3));
}
vec3 envMap(vec3 d,float t){
    float a=atan(d.x,d.z)/TAU;
    float y=asin(clamp(d.y,-1.,1.));
    float m=.44+.37*sin(1.73*t);
    vec3 sky=mix(vec3(.002,.001,.013),vec3(.035,.057,.14),ss(.0,1.4,y));
    sky+=.41*mix(violet,warm,ss(.38,.91,m))*gl(y,.161);
    sky+=1.78*ice*gl(y-.34-.09*cos(a*TAU*4.+t),.047);
    sky+=4.3*gold*gl(y+.21,.062)*ss(.039,.091,arc(a+.046*t,8.));
    sky+=2.2*skyDots(vec2(a,y),96.,.0);
    float belt=arc(a+.071*t,8.);
    sky+=1.65*vec3(.72,.791,1.)*ss(.102,.079,belt)*ss(.51,.62,y)*ss(1.124,1.06,y);
    float l=gl(arc(a+.059*t,4.),.038)*gl(y+.48,.31);
    sky+=violet*1.8*l;
    sky+=.63*gl(y+1.,.19)*mix(warm,violet,m);
    return sky;
}
float distScene(vec3 p){
    return cam==2||cam==6?field(p):lattice(p);
}
vec3 sphereWorld(vec3 ro,vec3 rd,float time){
    vec3 c=vec3(.0),power=vec3(1.);
    for(int i=0;i<3;i++){
        float t=0.,d=0.,glow=0.;
        vec3 q=ro;
        for(int j=0;j<70;j++){
            q=ro+rd*t;
            d=distScene(q);
            if(d<.001*max(1.,.56*t)||t>45.)break;
            t+=d;
            glow+=.014*max(.0,.61-d);
        }
        if(d>.03||t>45.){
            c+=power*envMap(rd,time)*(cam==6?.26:.19);
            break;
        }
        vec3 local=cam==2||cam==6?q:mod(q+2.,4.)-2.;
        vec3 id=q-local;
        vec3 n=normalize(local);
        float f=1.-sat(-dot(n,rd));
        vec3 v=reflect(rd,n);
        float r=h2(id.xz+id.y*.13);
        vec3 paint=cyber(.16*time+.56*r+.079*id.x+.196*f);
        vec3 L=normalize(vec3(.11,.631,-.482));
        float key=sat(dot(n,L));
        float phase=sin(dot(n,normalize(vec3(.62,.8,.2)))*19.+r*8.+time*3.);
        vec3 refl=envMap(v,time);
        vec3 coat=mix(vec3(.199,.184,.182),paint*.52,.523);
        coat=mix(coat,vec3(1.11,.354,.02),float(cam==6)*.87);
        vec3 surf=coat*(.051+.138*key+.253*refl)+.118*refl;
        surf+=.108*paint*(1.+.81*phase)*pow(f,1.4);
        surf+=.72*gold*pow(sat(dot(v,L)),181.);
        surf+=.341*pow(f,3.5)*ice;
        // An emissive equator, its line of longitude and two registration marks.
        vec3 spin=n;
        spin.xz=R(.36*time+3.*r)*spin.xz;
        spin.xy=R(.51*sin(time+r))*spin.xy;
        float band=gl(spin.y,.006)+.47*gl(spin.y+.031,.0034);
        float bit=ss(.069,.04,arc(atan(spin.z,spin.x)/TAU,64.));
        surf+=mix(gold,mint,r)*(.46+.43*lev)*(band+.671*bit*ss(.036,.028,abs(spin.y-.053)));
        float fog=ss(6.,34.,t);
        vec3 farSky=mix(blue,warm,.55+.438*sin(time*.89))*.057;
        c+=power*(mix(surf,farSky,fog)+glow*paint*.042);
        power*=mix(.37,.75,f)*(.77+.22*paint)*(1.-fog);
        ro=q+.006*n;
        rd=v;
        if(cam==2||cam==6)break;
    }
    return c;
}
vec3 codeRain(vec2 p,float t){
    vec3 c=vec3(.0);
    for(int j=0;j<4;j++){
        float i=float(j);
        vec2 b=p*(1.-i*.14)*vec2(53.,27.);
        b.y+=.21*t;
        b.x+=4.8*t/.8;
        float row=floor(b.y);
        b.x+=floor(h(row+i*64.)*61.);
        float cell=arc(b.x,1.);
        float pixel=h2(floor(b*vec2(6.,9.)));
        float lit=ss(.677,.72,pixel)*ss(.34,.29,cell)*ss(.424,.373,arc(b.y,1.));
        float occ=ss(.31,.93,n(vec2(floor(b.x/7.),row)*27.));
        c+=mix(ice,mint,h(row))*lit*occ*.201;
    }
    return c;
}
vec3 scene(vec2 p){
    float t=T-572.;
    vec2 screen=p;
    vec3 c=vec3(.001,.003,.014)+.012*blue*bell(length(p)*1.71);
    if(cam==0){
        float r=length(p);
        vec2 v=R(.067*sin(.75*t))*p;
        v.y/=1.+v.x*.614;
        c+=codeRain(v,t*.773)*ss(.21,.76,r)*.58;
        c+=.026*mint*gl(p.y,.16)*ss(.71,.31,abs(p.x));
        c+=flare(vec2(p.x-.816+.84*u,p.y+.139),mint,.7)*.26;
        return c;
    }
    if(cam<=3){
        float sx=.364;
        p.x-=sx;
        vec2 ax=vec2(arc(p.x,15.),arc(p.y,15.));
        c+=vec3(.11,.316,.56)*(.052*ss(.028,.0,min(ax.x,ax.y)));
        c+=ice*.104*(gl(p.x,.0009)+gl(p.y,.0009));
        c+=.027*codeRain(screen*.86,t*.23);
    }
    if(cam==1){
        float r=field(p/.269);
        float theta=atan(p.y,p.x);
        float q=ss(.0,1.,s);
        float draw=ss(-.053,.053,q-(theta/TAU+.5));
        c+=draw*mint*(1.68*gl(r,.0054)+.211*gl(r,.046));
        c+=mint*.136*ss(.0,-.021,r)*ss(.76,2.91,s);
        c+=.16*ice*gl(r,.019)*gl(arc(theta/TAU,90.),.068);
        c+=flare(p-.269*vec2(cos((q-.5)*TAU),sin((q-.5)*TAU)),mint,.63);
        return c;
    }
    vec3 ro=vec3(.0,.0,-4.),target=vec3(.0);
    float roll=.0,focal=1.048;
    if(cam==2){
        float a=.89*ss(.0,4.,s);
        ro=4.*vec3(sin(a),.14*sin(s*.92),-cos(a));
    }
    if(cam==3){
        float q=ss(1.23,4.51,s);
        ro=vec3(1.99,1.94,-2.-4.9*q);
        target=vec3(.0,.0,.0);
        roll=.84*q;
        focal=.993-.24*q;
    }
    if(cam==4||cam==5){
        float e=cam==4?s:s+4.;
        float tr=-7.+e*(3.71+.82*e);
        float a=.17*sin(e*1.23);
        ro=vec3(2.+1.78*cos(.87*e),2.+1.36*sin(.87*e),tr);
        target=vec3(2.+1.7*cos(.87*e+1.),2.+1.26*sin(.87*e+1.),tr+4.56);
        roll=cam==4?e*1.29+.11*sin(2.*e):4.38-s*.62;
        focal=cam==4?.693-.196*u:.53+.3*u;
        if(cam==5)target.x-=1.88*ss(.0,.73,s);
    }
    if(cam==6){
        ro=vec3(.0,.0,-3.06+1.54*u);
        #ifdef DIRECTOR_CUT
        p-=vec2(.206*u,.075*u);
        #else
        p-=vec2(.196*u,.13*u);
        #endif
        focal=.89;
    }
    vec3 rd=look(target-ro,roll)*normalize(vec3(p,focal));
    vec3 x=sphereWorld(ro,rd,t);
    float cover=cam<4?ss(-.053,.073,screen.x):1.;
    if(cam==2){
        float circle=ss(.269,.267,length(p));
        x=mix(vec3(.027,.15,.118),x,ss(.0,1.12,s));
        cover*=ss(.298,.266,length(p));
        x+=mint*gl(length(p)-.269,.0017)*ss(1.76,.0,s);
    }
    if(cam==3)cover=mix(cover,1.,ss(4.91,5.93,s));
    if(cam==6)x*=ss(2.,1.75,s)*.77+.21;
    if(cam>=3&&cam<=5){
        x=pow(max(vec3(0.),x),vec3(1.269));
        if(cam==4)x*=vec3(.27,.88,1.32);
        if(cam==5)x*=vec3(1.21,.62,.48);
    }
    c=mix(c,x,cover);
    if(cam>=4&&cam<6){
        c+=.36*ice*ss(.38,.82,length(p))*pow(n(vec2(atan(p.y,p.x)*107.,floor(T*28.))),12.);
    }
    return c;
}
