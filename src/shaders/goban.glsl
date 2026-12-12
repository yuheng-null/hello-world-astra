// Seoul 2016, game two. SGF axes are reversed in Z to align the top of
// the board with the far end. The first 37 moves involve no captures.
const vec2 moves[37]=vec2[37](
 vec2(6,-6),vec2(-6,6),vec2(-7,-6),vec2(7,6),vec2(5,6),vec2(5,7),vec2(4,7),vec2(6,7),vec2(-7,4),vec2(-4,7),
 vec2(3,6),vec2(7,4),vec2(-1,-7),vec2(-6,0),vec2(6,5),vec2(7,5),vec2(-7,6),vec2(-7,7),vec2(-8,7),vec2(-7,5),
 vec2(-8,6),vec2(-8,5),vec2(-6,5),vec2(-8,4),vec2(-6,7),vec2(-5,6),vec2(-6,8),vec2(-7,3),vec2(0,6),vec2(-7,-3),
 vec2(-5,-6),vec2(7,-4),vec2(7,-5),vec2(6,-4),vec2(4,-6),vec2(6,-1),vec2(5,0));
vec3 scene(vec2 p){
    float t=T-548.;
    vec3 ro=vec3(3.21-4.66*u,27.1-3.1*u,-7.21+6.3*u);
    vec3 target=vec3(.0,.0,.0);
    float focal=1.066;
    if(cam==0)p.x-=.294;
    if(cam==1){
        p.x-=.215;
        float a=-.48+1.42*u;
        ro=vec3(5.+sin(a)*3.49,2.78-2.04*u,-cos(a)*3.49);
        target=vec3(5.,.128,.0);
        focal=1.44+.65*u;
    }
    vec3 rd=look(target-ro,cam==0?.086-.16*u:.184-.37*u)*normalize(vec3(p,focal));
    vec3 col=vec3(.003,.002,.004)+.027*warm*bell(p.x*1.36);
    float tb=rd.y<-.00001?-ro.y/rd.y:1e4;
    vec3 q=ro+rd*tb;
    vec2 wood=q.xz;
    float outer=box(wood,vec2(9.57));
    if(outer<.0){
        float striations=n(vec2(wood.x*34.3+.72*sin(wood.y*1.4)+.5*f2(wood*.63),wood.y*.622));
        float fine=n(wood*vec2(267.,1.91));
        col=vec3(.45,.203,.058)*(.69+.15*striations+.13*fine+.28*n(wood*vec2(7.,.14)));
        col*=.686+.32*ss(-9.,8.,wood.x);
        float tol=cam==0?.019:.009;
        float line=ss(tol+.005,.003,min(arc(wood.x,1.),arc(wood.y,1.)))*ss(9.018,9.,max(abs(wood.x),abs(wood.y)));
        float hoshi=ss(.106,.088,length(mod(wood+3.,6.)-3.));
        col*=1.-.94*max(line,hoshi);
        col+=gold*.23*gl(outer+.038,.026);
        col+=.081*gl(wood.x-5.6,1.26)*vec3(1.,.58,.29);
        col+=.25*vec3(1.,.54,.27)*pow(sat(dot(reflect(rd,vec3(0.,1.,0.)),normalize(vec3(.13,.42,.84)))),18.);
        col*=.31+.69*ss(-9.,.0,wood.x);
    }
    float nearest=tb;
    vec3 N=vec3(.0);
    int chosen=-1;
    vec3 scale=vec3(1.,2.157,1.);
    for(int j=0;j<37;j++){
        float at=j==36?6.:float(j)*.125;
        float dt=t-at;
        if(dt<-.119)break;
        vec2 k=moves[j]*vec2(1.,-1.);
        vec3 center=vec3(k.x,.215+2.13*sq(sat(-dt*8.36)),k.y);
        float shade=length(wood-k-vec2(-.073,-.092));
        col*=1.-.76*ss(.7,.32,shade)*ss(-.114,.0,dt);
        if(cam==1&&j==36){
            float ring=length(wood-k);
            col+=.7*gold*gl(ring-.46-s*1.39,.021)*exp(-1.47*s);
        }
        vec3 d=rd*scale,b=(ro-center)*scale;
        float A=dot(d,d),B=dot(b,d);
        float disc=B*B-A*(dot(b,b)-.472*.472);
        if(disc<.0)continue;
        float dist=(-B-sqrt(disc))/A;
        if(dist>nearest||dist<0.)continue;
        nearest=dist;
        N=normalize((b+dist*d)*scale);
        chosen=j;
    }
    if(chosen>=0){
        vec3 v=reflect(rd,N),key=normalize(vec3(.36,.66,.42));
        float brightness=.24+.65*sat(dot(key,N))+.131*N.y;
        vec3 white=vec3(.829,.721,.57);
        col=brightness*((chosen%2==0)?vec3(.009,.009,.018):white);
        vec3 a=normalize(vec3(-.53,.73,-.11));
        col+=white*pow(sat(dot(v,key)),27.)*.66;
        col+=vec3(.73,.87,1.23)*pow(sat(dot(v,a)),51.)*.53;
        col+=ice*.23*gl(v.x-.74,.094)*ss(.136,.47,v.y);
        col+=vec3(1.,.62,.21)*gl(v.y+.21,.143)*.27;
        col+=.21*warm*pow(1.-sat(-dot(rd,N)),4.);
        if(chosen==36){
            vec3 spot=ro+rd*nearest-vec3(5.,.0,.0);
            col+=gold*.96*gl(length(spot.xz)-.17,.012);
        }
    }
    return col;
}
