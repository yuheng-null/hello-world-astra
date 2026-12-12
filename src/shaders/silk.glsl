// Folded vermilion silk, backlit by a cyclorama. Two moves, six seconds each.
vec3 fabric(vec2 p,float j,float time,vec3 c){
    float f=j*2.046;
    vec2 b=R((cam==0?.62:.11)+.31*sin(f+.54*time))*p;
    float x=b.x;
    float flow=(x*3.13-time*1.17+f);
    float center=.16*sin(flow)+.064*sin(flow*1.73+.6*sin(flow)+f);
    float w=.025+.115*(1.+cos(2.43*x+f-.96*time))+.055*(1.+sin(flow+f+.68));
    w*=cam==1?.49:.84;
    center+=cam==0?(j-1.)*.217-.05:-.29+.084*(j-1.)+.046*sin(flow*2.);
    float y=(b.y-center)/w;
    float a=flow+sin(.6*x+y*1.7+f);
    float wrink=sin(5.52*y+.74*cos(1.73*flow+2.54*y+f)+.56*sin(12.*y+flow))*.077;
    float layer=sin(1.77*a+2.17*y+wrink)+.161*sin(5.12*a+12.32*y+wrink*2.);
    float fold=.031*sin(27.83*y+2.1*x+2.77*layer)+.008*sin(61.2*y+1.2*flow+3.55*layer);
    float z=(.45*layer+wrink*1.78+fold*.7)*w;
    // Screen-space differentials preserve the tangent direction of the warp.
    vec3 normal=normalize(vec3(-dFdx(z)*res.y,-dFdy(z)*res.y,1.));
    float mask=ss(1.+.0016/w,1.-.00065/w,abs(y));
    if(mask<.001)return c;
    vec3 L=normalize(vec3(-.64,.53,.38));
    float diffuse=.09+.91*sat(dot(normal,L));
    vec3 H=normalize(L+vec3(.0,.0,1.));
    float shine=pow(sat(dot(normal,H)),12.);
    float glint=pow(sat(dot(normal,H)),72.);
    float rim=pow(1.-normal.z,2.);
    float thread=sin(1240.*y*w+43.*z+3.*fold)*.02+.98;
    vec3 cloth=vec3(.71,.008,.017)*diffuse*thread+vec3(.017,.0009,.001);
    cloth+=vec3(.91,.073,.043)*shine+vec3(.43,.127,.075)*glint;
    cloth+=vec3(.42,.073,.054)*rim;
    float stitch=gl(abs(y)-.986,.0012/w)+.64*gl(abs(y)-.952,.00061/w);
    stitch+=.16*gl(arc(y,23.),.071)*ss(.78,.9,abs(y));
    cloth+=gold*stitch*(.33+.52*shine);
    cloth*=.54+j*.24;
    return mix(c,cloth,mask);
}
vec3 scene(vec2 p){
    float time=T-364.;
    float light=ss(5.36,6.14,time);
    vec2 q=(p-vec2(.28,.0))*(.84+.24*u);
    if(cam==1)q=p*(.9+.4*u)+vec2(.18*u,.0);
    vec3 paper=vec3(1.,.871,.66)*(.923+.24*f2(p*7.)+.125*n(p*988.));
    vec3 c=mix(vec3(.002,.001,.006)+vec3(.068,.008,.01)*bell(length(p-vec2(.34,.18))*1.91),paper,light);
    for(int i=0;i<3;i++)c=fabric(q,float(i),time,c);
    for(int i=0;i<3;i++){
        float j=float(i);
        vec2 b=vec2(q.x-.11*time*(.64+.41*j),q.y+.16*sin(.98*time-q.x*3.7+j));
        b=R(j*.31)*b;
        vec2 cell=b*(21.-4.7*j);
        vec3 rnd=hash3(vec3(floor(cell),j+8.));
        vec2 k=fract(cell)-.5-(rnd.xy-.5)*.72;
        k=R(rnd.x*8.+2.78*time)*k;
        float flake=ss(.054,.0,length(k*vec2(1.,2.44)))*ss(.72,.91,rnd.z);
        c=mix(c,mix(vec3(2.5,1.28,.24),vec3(.38,.082,.014),light),flake);
    }
    if(cam==0)c=mix(c,paper,ss(5.63,6.19,s)*.37);
    if(cam==1)c=mix(c,paper,ss(4.3,6.,s)*.99);
    return c;
}
