// Voxel traversal through a city growing from a circuit.
float tower(vec2 id){
    float h=h2(id*1.8);
    float edge=ss(.2,2.1,abs(id.x+.5));
    float rise=cam==0?ss(.0,2.4,s+.6*h):1.;
    return .03+rise*edge*(1.34+.8*h+8.4*pow(h,3.7));
}
vec3 scene(vec2 q){
    float time=cam==0?s:cam==1?s+4.:cam==2?s+13.:s*3.;
    float turn=cam==0?-.36+.32*u:cam==1?-.04+.19*u:cam==2?.96-.76*u:1.45-3.1*u;
    q=R(turn)*q;
    float el=cam==0?mix(12.,4.2,u):cam==1?4.2-u*1.8:cam==2?8.-5.*u:3.7;
    vec3 ro=vec3(.16*sin(time),el,time*4.15);
    vec3 rd=normalize(vec3(q,.76));
    rd.yz=R(cam==0?.75-.56*u:cam==1?.19-.41*u:cam==2?.45-u*.51:.08)*rd.yz;
    rd.xz=R(.023*sin(time))*rd.xz;
    vec2 cell=floor(ro.xz),stepdir=sign(rd.xz),inv=1./max(abs(rd.xz),vec2(.00001));
    vec2 edge=(.5+stepdir*(cell+.5-ro.xz))*inv;
    vec3 fog=cam==2?vec3(.76,.26,.061):vec3(.082,.32,.62);
    float v=sat(rd.y*.42+.4);
    vec3 c=fog*.35*exp(-4.*abs(rd.y))+vec3(.006,.012,.028);
    c+=stars(rd.xy)*v*.5;
    vec3 farcol=c;
    float dst=70.;
    for(int i=0;i<73;i++){
        float H=tower(cell);
        float ran=h2(cell+.25);
        vec3 mid=vec3(cell.x+.5,H*.5,cell.y+.5);
        vec3 b=vec3(.28+.16*ran,H*.5,.366);
        vec3 a1=(mid-ro-b)/rd,a2=(mid-ro+b)/rd;
        vec3 near=min(a1,a2),far=max(a1,a2);
        float t=max(near.x,max(near.y,near.z));
        if(t>0.&&t<min(far.x,min(far.y,far.z))){
            vec3 x=ro+t*rd-mid;
            bool roof=near.y==t;
            float X=near.x==t?x.z:x.x;
            float Y=roof?x.z:x.y;
            vec2 f=vec2(X,Y);
            float face=near.x==t?.38:near.y==t?.75:.18;
            float e=roof?min(b.x-abs(x.x),b.z-abs(x.z)):min(near.x==t?b.z-abs(X):b.x-abs(X),b.y-abs(x.y));
            vec3 accent=ran>.76?gold:mix(ice,mint,ran*.62);
            c=vec3(.011,.027,.06)*face+fog*face*(.084+.15*ran);
            c*=.57+.55*(x.y/b.y);
            float lights=h2(floor(f*vec2(16,11))+cell*11.);
            float slots=ss(.37,.27,arc(X,16.))*ss(.31,.14,arc(Y,11.));
            float line=gl(e,.006);
            if(roof){
                float ring=length(f);
                c+=accent*(.36*gl(ring-.21,.008)*step(.46,ran)+.11*gl(max(abs(f.x),abs(f.y))-.19,.005));
                c+=.43*accent*gl(ring,.034)*step(.35,ran);
            }else{
                c+=mix(accent,vec3(1.),.42)*ss(.68,.93,lights)*slots*(.24+ran)*ss(29.,8.,t);
                c+=.87*accent*gl(abs(x.y)-b.y+.085,.014)*step(.47,ran);
                c+=.43*accent*ss(.29,.04,arc(X,2.))*step(.95,ran);
            }
            c+=accent*line*(.11+.64*step(.61,ran));
            c+=accent*gl(fract((x.y+mid.y)*.14-T*.83+ran)-.5,.042)*line*2.;
            c*=.44+.52*ss(.0,4.,x.y+mid.y);
            dst=t;break;
        }
        if(edge.x<edge.y){edge.x+=inv.x;cell.x+=stepdir.x;}
        else{edge.y+=inv.y;cell.y+=stepdir.y;}
    }
    if(rd.y<-.001 && -ro.y/rd.y<dst){
        float v=-ro.y/rd.y;
        vec2 p=ro.xz+rd.xz*v;
        vec2 grid=abs(fract(p)-.5);
        c=.05*fog+.44*ice*gl(grid.x-.48,.006)+.36*ice*gl(grid.y-.48,.006);
        c+=.77*warm*gl(abs(p.x)-.43,.012)*(.35+2.*gl(fract(p.y*.13-T*1.8)-.5,.09));
        dst=v;
    }
    c=mix(c,farcol,1.-exp(-.0017*dst*dst));
    c+=fog*pow(max(0.,rd.z),23.)*.45;
    return c;
}
