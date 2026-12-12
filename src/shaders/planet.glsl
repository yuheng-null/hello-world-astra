// A fictional planet at blue hour. Ray / sphere intersection. Cloud and city layers.
vec3 scene(vec2 q){
    float age=T-240.;
    vec2 p=R(cam==0?-.19+.083*u:.175-.15*u)*q;
    float radius=cam==0?1.74-.42*u:1.17+.46*u;
    vec2 center=vec2(.0,-radius+.074-.17*ss(.0,10.,age));
    vec2 v=(p-center)/radius;
    float l=length(v);
    float h=(l-1.)*radius;
    float day=ss(.0,6.,age);
    float x=cam==0?-.35+.45*u:.1+.43*u;
    vec3 axis=normalize(vec3(x,1.,-.32));
    vec2 dir=v/l;
    float k=sat(dot(axis.xy,dir)+.04);
    vec3 c=stars(R(.012*age)*q)*.98;
    float milk=f3(vec3(p*3.,age*.021));
    c+=vec3(.019,.052,.108)*milk*milk*exp(-abs(.31-p.y+.21*p.x)*6.);
    if(h<.0){
        vec3 N=vec3(v,sqrt(max(.0,1.-l*l)));
        vec3 z=N;
        z.xz=R(.042*age)*z.xz;
        float land=f3(z*6.2+2.);
        float ridges=f3(z*37.3+f3(z*11.));
        float fine=n3(z*252.);
        float continent=ss(.472,.50,land+.13*(ridges-.5));
        float m=dot(axis,N);
        float light=ss(.04,.82,m);
        vec3 rock=mix(vec3(.006,.023,.076),vec3(.032,.058,.064)*(1.+ridges),continent);
        float urban=pow(sat(f3(z*54.)+.44*fine-.18),9.);
        urban+=pow(sat(fine),12.)*ridges*.13;
        urban*=continent*ss(.6,.24,m);
        float spec=pow(sat(dot(normalize(vec3(.0,.0,1.)+axis),N)),22.);
        c=rock*(.18+light*2.13)+vec3(.63,.92,1.)*spec*.38*(1.-continent);
        c+=gold*urban*2.1;
        z.xz=R(.007*age)*z.xz;
        float storms=f3(z*20.);
        float humidity=f3(z*30.+storms*3.);
        float clouds=ss(.46,.78,.66*humidity+.31*storms+.16*ridges);
        c=mix(c,vec3(.54,.76,.92)*light*(.56+fine*.23),clouds*.91);
        c+=vec3(.038,.24,.79)*ss(.66,.0,-h)*(.18+.82*k)*.43;
    }
    float sunangle=length(dir-normalize(axis.xy));
    c+=mix(blue,ice,k)*(.22*gl(h,.035)+.9*gl(h,.006)+.042*gl(h,.14))*sq(k);
    vec2 star=center+normalize(axis.xy)*(radius+mix(-.056,.027,day));
    c+=warm*gl(sunangle,.104)*gl(h,.018)*day*1.8;
    c+=flare(p-star,mix(gold,vec3(1.),.37),2.4)*day*1.63;
    c+=vec3(.43,.23,.081)*gl(sunangle,.09)*bell(h*8.)*day;
    if(cam==1)c*=1.-.95*ss(4.,6.,s);
    return c;
}
