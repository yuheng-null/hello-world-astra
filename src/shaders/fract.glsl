// A flight through five octaves of nested cubes.
vec2 sponge(vec3 p){
    float outer=box3(p,vec3(1.));
    float n=1.,depth=0.;
    for(int i=0;i<5;i++){
        vec3 q=mod(p*n,2.)-1.;
        n*=3.;
        vec3 v=abs(1.-abs(q)*3.);
        float gap=(min(max(v.x,v.y),min(max(v.y,v.z),max(v.z,v.x)))-1.)/n;
        if(gap>outer){outer=gap;depth=float(i);}
    }
    return vec2(outer,depth);
}
vec3 scene(vec2 p){
    vec3 rd=normalize(vec3(p,.73));
    rd.xy=R(u*1.87-.49)*rd.xy;
    float k=1.-pow(1.-u,1.53);
    vec3 ro=vec3(.17*sin(3.*s),.082*cos(T*5.),-2.35+2.41*k);
    vec2 a=vec2(.00023,.0);
    float d=.0,light=.0,steps=.0;
    vec2 f;
    for(int i=0;i<98;i++){
        vec3 x=ro+d*rd;
        f=sponge(x);
        if(f.x<.00016||d>4.1)break;
        light+=.00045/(f.x+.003);
        d+=f.x;
        steps+=1.;
    }
    vec3 col=stars(p)*.68+flare(p,ice,1.98)*2.;
    if(d<=4.1&&f.x<.00018){
        vec3 x=ro+d*rd;
        vec3 n=normalize(vec3(sponge(x+a.xyy).x-sponge(x-a.xyy).x,sponge(x+a.yxy).x-sponge(x-a.yxy).x,sponge(x+a.yyx).x-sponge(x-a.yyx).x));
        vec3 reflected=reflect(rd,n);
        float li=.16+.46*abs(n.x)+.21*n.y;
        float m=3.*f.y+8.*x.z-T*2.;
        vec3 metal=mix(ice,warm,ss(-.28,.69,sin(m)));
        float b=pow(sat(.5+.5*reflected.x),5.);
        col=metal*(.071+.26*li+1.1*b)*exp(-steps*.039);
        col+=metal*gl(arc(m,1.),.082)*.64*ss(.0,.72,f.y);
        col+=vec3(.04,.067,.13)*gl(f.y-2.,.17);
    }
    return col+light*.046*ice;
}
