// An observatory of steerable parabolic dishes and a journey towards a star.
vec3 milky(vec2 q,float t){
    vec2 p=R(-.76)*q+vec2(.067,-.131);
    float clumps=f2(p*vec2(2.,6.63)+t*.015);
    float gas=f2(p*vec2(3.19,11.41)+2.78*clumps);
    float dust=f2(p*vec2(8.7,23.)+gas*3.16);
    float lane=p.y+.39*(clumps-.477);
    float cloud=gl(lane,.147)*(.51+.49*bell(p.x*1.69));
    float streak=ss(.39,.793,gas+.13*dust);
    vec3 tint=mix(vec3(.127,.084,.39),vec3(.971,.239,.123),ss(.39,.63,clumps));
    tint=mix(tint,vec3(.07,.59,.73),ss(-.49,.37,p.x+.3*gas));
    vec3 c=vec3(.001,.004,.019)+.039*blue*gl(q.y,.168);
    c+=tint*cloud*(.22*gas+.81*streak)*(.044+1.33*dust);
    c+=vec3(.918,.639,.349)*.251*gl(lane+.047,.058)*streak*gas;
    c*=.28+.72*ss(.32,.7,dust+.171*gas);
    c+=stars(p*.736)*.97+skyDots(p,287.,14.)*cloud*1.8;
    c+=skyDots(p,172.,19.)*cloud*1.54;
    return c;
}
vec2 dish(vec3 p){
    // A low pedestal, azimuth and elevation mounts, and a ribbed shell.
    float y=p.y;
    p.xz=mod(p.xz+vec2(2.81),5.62)-vec2(2.81);
    float r=length(p.xz);
    float d=box(vec2(r,y-.184),vec2(.851,.196))-.039;
    d=min(d,max(r-.437+.123*y,abs(y-.86)-.771));
    d=min(d,box(vec2(r,y-1.391),vec2(.501,.16))-.03);
    vec2 result=vec2(d,1.);
    vec3 q=p-vec3(.0,1.97,.0);
    q.xz=R(.82+.62*u)*q.xz;
    q.yz=R(.551+.526*u)*q.yz;
    float radial=length(q.xz);
    float shell=q.y-.211*radial*radial;
    float bowl=max(.76*abs(shell)-.043,radial-1.831);
    if(bowl<result.x)result=vec2(bowl,2.);
    float rim=length(vec2(radial-1.831,q.y-.709))-.052;
    if(rim<result.x)result=vec2(rim,3.);
    d=box3(q-vec3(.0,1.412,.0),vec3(.148,.17,.154))-.016;
    float leg=abs(max(abs(q.x),abs(q.z))-.899*(1.48-q.y))-.027;
    leg=max(leg,min(abs(q.x),abs(q.z))-.021);
    d=min(d,max(.71*leg,abs(q.y-.857)-.63));
    if(d<result.x)result=vec2(d,3.);
    float marker=length(q-vec3(.0,1.67,.0))-.074;
    if(marker<result.x)result=vec2(marker,4.);
    return result;
}
vec3 lookout(vec2 p){
    vec3 ro=vec3(-2.79+.49*s,.84+.62*u,-3.72);
    vec3 to=vec3(-1.76,2.61,.0);
    vec3 rd=look(to-ro,.021-.056*u)*normalize(vec3(p,.778));
    vec2 coord=vec2(atan(rd.x,rd.z),asin(rd.y));
    vec3 background=milky(coord-vec2(.0,.36),s);
    float horizon=.156*f2(vec2(coord.x*4.,.87))+.086*f2(vec2(33.*coord.x,.6))-.09;
    background+=mix(blue,violet,.48)*gl(coord.y-horizon,.075)*.21;
    background=mix(background,vec3(.002,.004,.011),ss(horizon+.012,horizon-.005,coord.y));
    vec3 c=background;
    float ray=.0;
    vec2 hitD=vec2(1.);
    vec3 q=ro;
    for(int i=0;i<96;i++){
        q=ro+rd*ray;
        hitD=dish(q);
        if(q.y<hitD.x)hitD=vec2(q.y,.0);
        if(q.y>5.48||ray>31.||hitD.x<.0023)break;
        ray+=min(hitD.x*.841,1.16);
    }
    if(hitD.x<.0037&&ray<31.){
        vec2 e=vec2(.003,.0);
        vec3 N=normalize(vec3(dish(q+e.xyy).x,dish(q+e.yxy).x,dish(q+e.yyx).x)-hitD.xxx);
        vec3 light=normalize(vec3(-.71,.28,.42));
        float lit=sat(dot(N,light));
        float fres=pow(sat(1.+dot(rd,N)),3.);
        vec3 albedo=vec3(.034,.068,.112);
        if(hitD.y<.1){
            c=vec3(.006,.011,.016)*(.57+.51*f2(q.xz*9.));
            c+=.117*warm*gl(arc(q.x,1./5.62)-.44,.011)*ss(.21,.61,n(q.xz));
        }else{
            if(hitD.y==2.){
                vec3 b=q-vec3(.0,1.97,.0);
                b.xz=mod(b.xz+2.81,5.62)-2.81;
                b.xz=R(.82+.62*u)*b.xz;b.yz=R(.551+.526*u)*b.yz;
                float tile=gl(arc(atan(b.x,b.z)/TAU,54.),.044)+gl(arc(length(b.xz),6.),.034);
                albedo=vec3(.474,.569,.68)*(.93-.41*tile);
            }
            c=albedo*(.043+ice*.52*lit+.091*sat(N.y));
            c+=vec3(.033,.107,.194)*fres;
            c+=.145*violet*sat(dot(N,normalize(vec3(.41,.16,-.82))));
            if(hitD.y==3.)c+=.073*ice;
            if(hitD.y==4.)c+=red*3.37*(.47+.61*beat);
        }
        c=mix(c,background,ss(6.,31.,ray));
    }
    return c;
}
vec3 launch(vec2 p){
    float t=s;
    float v=ss(.17,5.7,s);
    float speed=v*5.+.046;
    float travel=t*.24+11.*v;
    vec2 o=vec2(.272-.2*u,.066-.07*u);
    vec2 d=R(-.184*s)*(p-o);
    vec3 c=milky(d*(.92-.68*u),s+8.);
    for(int j=0;j<31;j++){
        float i=float(j);
        float z=mod(i-travel,31.)+.246;
        float angle=atan(d.y,d.x)/TAU;
        vec2 q=vec2(angle*106.,length(d)*z);
        vec2 id=floor(q);
        vec3 seed=hash3(vec3(id,i));
        vec2 b=fract(q)-.5-(seed.xy-.5)*.73;
        float amp=ss(.262,3.,z)*ss(31.,9.,z);
        float size=.038+seed.z*.05;
        float trail=.058+.066*speed*ss(.01,.58,length(d));
        float intensity=bell(b.y/trail)*gl(b.x,size*.69);
        c+=mix(ice,warm,seed.x)*intensity*amp*pow(seed.z,7.)*.95;
    }
    float r=length(p-o);
    float radius=.018+.253*ss(4.44,8.7,s);
    c+=vec3(1.67,.61,.182)*gl(r,radius*1.59);
    c+=vec3(2.1,1.68,1.32)*ss(radius,radius-.003,r);
    c+=flare(p-o,vec3(1.44,.857,.54),1.1+.63*u);
    c+=.165*gold*gl(r-radius*1.38,.0036);
    // A slow transit against the stellar disc.
    float orbit=length(p-o-vec2(.37-.066*t,.045-.014*t));
    float planet=.014+.063*u;
    c=mix(c,vec3(.002,.011,.029),ss(planet+.001,planet-.001,orbit));
    c+=ice*gl(orbit-planet,.0017)*.48;
    return c;
}
vec3 scene(vec2 p){return cam==0?lookout(p):launch(p);}
