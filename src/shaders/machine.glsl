float phase,spread;
mat3 axes[5];
vec2 map(vec3 p){
    float shell=length(p);
    vec2 best=vec2(shell-.34,0.);
    for(int j=0;j<5;j++){
        vec3 a=axes[j]*p;
        float rad=.55+float(j)*(.147+spread);
        float r=length(a.xz)-rad;
        float band=(j%2==0)?.045:.019;
        float solid=box(vec2(r,a.y),vec2(.022,band))-.008;
        if(solid<best.x)best=vec2(solid,float(j)+1.);
    }
    return best;
}
vec3 normal(vec3 p){
    vec2 b=vec2(.001,0.);
    return normalize(vec3(map(p+b.xyy).x-map(p-b.xyy).x,map(p+b.yxy).x-map(p-b.yxy).x,map(p+b.yyx).x-map(p-b.yyx).x));
}
vec3 env(vec3 ray){
    float h=ray.y;
    vec3 c=vec3(.018,.027,.054)*(.7+.4*h);
    c+=vec3(.74,.9,1.)*2.8*bell((h-.64)*8.);
    c+=warm*2.*bell((h+.39)*10.);
    c+=vec3(2.)*ss(.85,.96,ray.x);
    c+=ice*.86*ss(.84,.93,-ray.x);
    c+=gold*3.*pow(max(.0,dot(normalize(vec3(.1,-1.,.3)),ray)),24.);
    return c;
}
vec3 scene(vec2 p){
    phase=T*.48;
    if(cam==3)phase=87.+s*.087;
    spread=cam==2?.024+.135*u:cam==3?.15:.0;
    if(cam==4)spread=.11*u;
    for(int j=0;j<5;j++){
        float m=float(j);
        float o=phase*.79+m*1.23;
        vec3 x=vec3(1,0,0),y=vec3(0,1,0),z=vec3(0,0,1);
        y.yz=R(o)*y.yz;z.yz=R(o)*z.yz;
        float f=phase*(mod(m,2.)-.45)+.57*m;
        x.xy=R(f)*x.xy;y.xy=R(f)*y.xy;z.xy=R(f)*z.xy;
        axes[j]=mat3(x,y,z);
    }
    vec2 q=p;
    if(cam==0)q.x-=.34*ss(.0,1.7,s);
    if(cam==2||cam==3)q.x+=.28;
    if(cam==4)q=R(2.*u)*q;
    float dist=cam==0?3.38-.62*exp(-s*.94):cam==1?1.67+.3*u:cam==2?3.9:cam==3?4.3:2.7-u;
    vec3 ro=vec3(.0,.0,-dist);
    vec3 rd=normalize(vec3(q,.97));
    vec3 bg=stars(p+T*.003)*.3+vec3(.002,.006,.013)+blue*.045*bell(length(q)*3.);
    bg+=vec3(.012,.021,.045)*pow(f2(p*4.+.1*T),2.);
    float d=.01;vec2 result;
    for(int i=0;i<90;i++){
        result=map(ro+rd*d);
        if(result.x<.00065 || d>dist+2.4)break;
        d+=result.x*.9;
    }
    vec3 c=bg;
    if(d<dist+2.4 && result.x<.0025){
        vec3 x=ro+rd*d,N=normal(x),r=reflect(rd,N);
        float fr=pow(1.-abs(dot(rd,N)),3.);
        float illum=sat(dot(-normalize(x),N));
        vec3 radiance=env(r);
        if(result.y<.5){
            vec3 a=normalize(x);
            a.xz=R(phase)*a.xz;
            float noi=f3(a*4.+phase*.6);
            float g=n3(a*42.+2.*noi);
            float nodes=arc(atan(a.x,a.z)/TAU,22.)*.18;
            float tr=gl(abs(fract(9.*a.y)-.5),.025);
            c=radiance*(.021+fr*.52);
            c+=mix(ice,warm,ss(.37,.66,noi))*((.1+lev*.4)*pow(noi*1.7,6.)*g+tr*nodes*5.);
            c+=ice*fr*.83;
            c+=vec3(1.1,.7,.35)*pow(max(0.,dot(r,normalize(vec3(.7,.3,-.35)))),64.)*4.;
        }else{
            int j=int(result.y-.5);
            vec3 a=axes[j]*x;
            float theta=atan(a.x,a.z)/TAU+.085*phase*(.3+float(j));
            float r1=arc(theta,80.+float(j)*24.);
            vec3 metal=(j%2==0)?vec3(.9,.88,.81):vec3(1.,.53,.19);
            float dark=ss(.43,.48,r1);
            float strips=gl(a.y,.002)*ss(.13,.18,arc(theta,6.));
            float e=gl(a.y-.03,.008)*ss(.19,.14,r1);
            c=metal*((.062+.61*fr)*radiance+.018)*(1.-.82*dark);
            c+=metal*illum*illum*(.23+.4*lev);
            c+=(j%2==0?ice:gold)*(strips*2.+e*1.2);
        }
    }
    c+=flare(q+vec2(.054,-.053)*(3./dist),ice,.43)*.23;
    return c;
}
