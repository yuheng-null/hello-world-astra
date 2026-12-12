// Glass thermionic valves. The concentric electrodes have independent radii.
vec3 valve(vec3 ro,vec3 rd,vec3 col,float seed,float dim){
    float A=dot(rd.xz,rd.xz);
    float B=dot(ro.xz,rd.xz);
    float disc=B*B-A*(dot(ro.xz,ro.xz)-.45*.45);
    if(disc<.0)return col;
    float dst=(-B-sqrt(disc))/A;
    if(dst<=.0)return col;
    vec3 q=ro+rd*dst;
    if(abs(q.y)>1.14)return col;
    float br=ss(.16,.71,h(seed+11.)+.04*sin(T*4.8+seed))*.83+.19;
    float lit=(.83+.27*lev)*br*dim;
    vec3 c=col;
    vec3 glass=vec3(.004,.006,.01);
    vec3 fire=vec3(1.49,.237,.009);
    float edge=sqrt(disc)*2.22;
    float e=ss(1.14,.91,abs(q.y));
    float bore=(ro.x*rd.z-ro.z*rd.x)/sqrt(A);
    float z=abs(bore);
    vec3 hitP=ro-rd*B/A;
    float y=hitP.y;
    c=mix(c,glass,.6*e);
    float halo=gl(bore,.246)*ss(.88,.29,abs(y));
    c+=fire*halo*.098*lit;
    // Wire, grid, and an emissive folded filament.
    float ly=clamp(y,-.61,.63);
    float coil=sin(ly*42.3+seed)*.039+.092;
    float strand=gl(z-coil,.009)*ss(.68,.6,abs(y));
    c+=lit*(vec3(3.56,1.72,.33)*strand+fire*.47*gl(z-coil,.041))*ss(.68,.63,abs(y));
    c+=fire*lit*gl(z-.09,.103)*ss(.71,.21,abs(y))*.36;
    for(int i=0;i<3;i++){
        float j=float(i);
        float r=.192+.071*j;
        float d=r*r-z*z;
        if(d<=.0)continue;
        vec3 p=hitP-rd*sqrt(d/A);
        float ang=atan(p.z,p.x)/TAU;
        float g=gl(arc(ang,14.+j*5.),.076);
        float wire=gl(arc(p.y+.042*ang,24.),.087)*ss(.78,.68,abs(p.y));
        float support=gl(abs(p.y)-(.674+j*.056),.019);
        float mask=.0;
        if(i==1)mask=.76*wire+.43*g;
        if(i==0)mask=.39*g;
        vec3 refl=vec3(.025,.016,.012)+fire*.083*lit+vec3(.297,.229,.132)*gl(p.x+.13,.051);
        c=mix(c,refl,sat(mask+support)*ss(.86,.8,abs(p.y)));
        c+=vec3(.36,.103,.014)*lit*support;
    }
    // Rounded shoulder with a tungsten reflection and ceramic foot.
    float cut=length(vec2(z,max(q.y-.69,.0)));
    if(cut>.455)return col;
    vec3 N=normalize(vec3(q.x,max(.0,q.y-.69),q.z));
    vec3 rv=reflect(rd,N);
    float angle=atan(rv.x,rv.z);
    float shine=.69*gl(angle-2.3,.084)+gl(angle+.63,.176)+.21*gl(angle-1.41,.057);
    float wall=ss(.73,.92,abs(q.y+.14));
    c+=vec3(.49,.65,.94)*shine*(.49+.42*lit)*ss(1.19,.52,abs(q.y))*.31;
    c+=vec3(.91,.57,.32)*(.142*gl(cut-.448,.007)+.169*gl(rv.y-.56,.04));
    c+=.28*fire*lit*gl(angle+1.81,.12);
    if(q.y<-.79){
        c=vec3(.015,.012,.026)+.047*fire*br+vec3(.42,.35,.28)*shine;
        c*=.26+.74*ss(.27,.02,arc(q.y,11.));
        c+=vec3(.49,.27,.104)*gl(q.y+.81,.013);
    }
    return c;
}
vec3 scene(vec2 p){
    float t=T-504.;
    float shift=cam==0?.189*sin(.68*t):s*.43;
    vec3 ro=cam==0?vec3(shift,.47-u*.58,-3.62+.53*u):vec3(shift,1.23+.23*s,-3.73+.62*u);
    vec3 target=cam==0?vec3(-1.17,.0,.06):vec3(shift,.0,1.7);
    float roll=cam==0?-.12+.08*u:.12-.23*u;
    vec3 rd=look(target-ro,roll)*normalize(vec3(p,1.31));
    vec3 col=vec3(.002,.002,.005)+.011*warm*bell(p.y*2.);
    if(rd.y<-.001){
        float k=(-1.128-ro.y)/rd.y;
        vec2 p0=(ro+k*rd).xz;
        float base=length(vec2(arc(p0.x,1./1.42)*1.42,arc(p0.y,1./1.33)*1.33));
        vec3 floorC=vec3(.026,.021,.022)*(.558+.29*n(p0*20.));
        floorC+=vec3(.088,.053,.021)*gl(base-.49,.011);
        floorC+=.129*warm*gl(arc(p0.x,1./1.42),.076)*gl(base-.44,.51);
        floorC+=.023*ice*gl(arc(p0.y,1./1.33)-.44,.01);
        col=mix(col,floorC,ss(11.,5.,k)*ss(-2.3,-.45,p0.y));
    }
    for(int iz=4;iz>=0;iz--){
        float z=float(iz)*1.33;
        float x=ro.x+(z-ro.z)/max(.01,rd.z)*rd.x;
        float ix=floor(x/1.42+.5);
        if(cam==0&&iz<2&&ix<.0)continue;
        if(cam==1&&iz<1)continue;
        vec3 center=vec3(ix*1.42,.0,z);
        float seed=ix*2.143+z;
        col=valve(ro-center,rd,col,seed,.9/(1.+.33*z));
    }
    if(cam==0)col+=.16*warm*bell(length(p-vec2(.38,.05))*3.75)*(.47+.53*lev);
    col+=skyDots(p+vec2(.0,-.024*t),49.,4.)*.34;
    return col*.86;
}
