// Refractive archive. Every plane is a distinct layer in depth.
vec3 scene(vec2 uv){
    float t=T*1.95;
    vec2 p=uv;
    if(cam==0)p=R(.19-.29*u)*p;
    if(cam==1)p.x-=.31;
    if(cam==2)p=R(.23*u)*p;
    vec3 c=stars(p)*.46+vec3(.0015,.004,.011);
    float clock=t*(cam==1?.42:1.);
    for(int j=21;j>=1;j--){
        float z=float(j)-fract(clock);
        float idx=float(j)+floor(clock);
        vec2 q=p*z;
        float h=h(idx);
        float width=cam==2?.76:1.14;
        q.x=abs(q.x)-width;
        float line=abs(q.x);
        float v=ss(.0,.48,z)*exp(-.115*z);
        vec3 tint=mix(ice,blue,h);
        if(h>.81)tint=gold;
        float signpost=ss(.67,.71,fract(q.y*.67+h));
        float top=ss(1.94,.52,abs(q.y));
        c*=1.-ss(.024,.0,line)*v*.92;
        c+=tint*v*(.046*gl(line,.026)+1.1*gl(line,.003));
        c+=.035*tint*v*gl(line,.18);
        c+=tint*v*ss(.43,.2,line)*gl(q.y,.006);
        c+=.32*tint*v*gl(abs(q.y)-1.34,.003)*ss(.06,.0,q.x);
        if(line<.48 && top>.01){
            float k=q.y*44.+3.*T;
            float rows=ss(.42,.18,arc(k,1.));
            float d=h2(vec2(floor(k),idx));
            float words=ss(.49,.31,arc(q.x+d,18.))*ss(.38*d,.29*d,line);
            c+=v*top*tint*(.21*rows*words*step(.14,d)+.034*words);
            c+=.39*v*signpost*gold*gl(line-.088,.009)*step(.78,h);
        }
    }
    c+=flare(p,cam==1?gold:ice,1.17)*.58;
    return c;
}
