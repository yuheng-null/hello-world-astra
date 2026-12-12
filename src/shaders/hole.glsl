// Art-directed gravitational lens, emissive disc in several projected images.
vec3 gas(float x,float z,float phase){
    vec2 q=vec2(x,z);
    float r=length(q);
    float a=atan(z,x);
    vec2 uv=q/max(.01,r);
    uv=R(2.6*log(.02+r)-phase/(.09+r))*uv;
    float v=f3(vec3(uv*2.3,r*42.));
    float w=n3(vec3(uv*7.+v*3.,r*133.));
    float ring=f2(vec2(r*234.,T*.21+v*2.));
    float strength=ss(.213,.242,r)*exp(-4.9*(r-.24))*ss(1.45,.75,r);
    vec3 tint=mix(vec3(1.,.118,.022),vec3(1.25,.77,.29),ss(.8,.22,r));
    if(cam==1)tint=mix(violet,ice,ss(.78,.14,r));
    return tint*pow(max(.03,.79*v+.48*w+.47*ring),3.)*strength*(1.77+.85*uv.x)*2.79;
}
vec3 scene(vec2 p){
    float t=T*.12;
    p=R(cam==0?-.27+.49*u:.38-u)*p;
    p*=cam==0?1.21-.46*u:.91-.38*u;
    float r=length(p), a=atan(p.y,p.x);
    float rs=.192;
    vec2 v=p/max(.00001,r);
    float rr=max(.0,r-rs);
    vec2 q=v*(r-.068/(rr+.045));
    float neb=f2(q*3.+t);
    vec3 c=stars(q*.71)*.72+vec3(.003,.006,.018);
    c+=vec3(.058,.042,.09)*pow(neb,3.);
    float phi=.107+.064*sin(T*.6);
    float lower=ss(-.01,-.096,p.y);
    float R2=rs+.069*abs(v.y)-.056*lower;
    float b=(r-R2)/(.24+.51*abs(v.y));
    float disk=.296+1.4*b+.012*v.x;
    vec3 secondary=gas(v.x*disk,v.y*disk,t*.83)*ss(.001,.11,abs(p.y));
    c+=secondary;
    c*=ss(rs,rs+.009,r);
    c+=mix(cam==0?gold:ice,vec3(1.),.36)*gl(rr-.004,.0023)*1.4*ss(rs-.001,rs+.002,r);
    c+=(cam==0?warm:violet)*.32*gl(r-rs,.013);
    float z=(p.y+.026*bell(p.x*3.))/phi;
    vec3 front=gas(p.x,z,t)*ss(.084,-.09,p.y)*1.14;
    if(p.y>.0)front*=ss(rs,rs+.16,r);
    c+=front;
    c+=flare(p-vec2(-.295,-.013),cam==0?gold:ice,.69)*.41;
    return c;
}
