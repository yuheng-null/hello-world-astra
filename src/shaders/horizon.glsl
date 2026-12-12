// The future: a ring city and a clockwork solar system on a desk.
vec3 dawn=normalize(vec3(-.64,.24,.76));
vec3 highSky(vec3 d){
    vec3 tint=mix(vec3(.057,.177,.413),vec3(.47,.262,.184),ss(.441,-.094,d.y));
    float sd=length(d-dawn);
    tint+=vec3(1.61,.662,.207)*gl(sd,.233);
    tint+=vec3(2.31,1.66,.58)*ss(.058,.054,sd);
    if(d.y>.0){
        vec2 p=d.xz/(.051+d.y);
        float clouds=f2(.87*p+.033*s);
        tint=mix(tint,tint*.34+vec3(.74,.61,.46),ss(.51,.72,clouds));
    }
    if(d.y<.0){
        vec2 p=-d.xz/(d.y-.0031);
        float layers=f2(p*2.02+s*.016);
        tint=mix(tint,mix(vec3(.079,.096,.186),vec3(.672,.52,.47),ss(.31,.647,layers)),ss(.0,-.27,d.y));
    }
    return tint;
}
vec3 ringCity(vec2 p){
    vec3 ro=vec3(-4.48+4.27*u,2.42+2.61*u,-10.77+3.01*u);
    vec3 target=vec3(-2.49,2.43,1.6);
    vec3 rd=look(target-ro,-.11+.165*u)*normalize(vec3(p,.829));
    vec3 sky=highSky(rd);
    vec3 c=sky;
    float depth=2e5;
    for(int j=0;j<145;j++){
        float i=float(j);
        float a=i*2.39996;
        vec3 rnd=hash3(vec3(i,4.,113.));
        float r=2.97+1.96*sqrt(i);
        vec2 anchor=vec2(r*sin(a),r*cos(a)+3.);
        float width=.226+.593*rnd.x;
        float base=-2.7;
        float height=.13+4.46*rnd.y;
        if(j<=2){
            anchor=j==0?vec2(.0,.0):j==1?vec2(1.85,2.36):vec2(-1.67,2.12);
            width=j==0?.996:.66;
            height=j==0?6.69:j==1?4.73:3.89;
        }
        vec2 b=ro.xz-anchor;
        float A=dot(rd.xz,rd.xz);
        float B=dot(rd.xz,b);
        float dis=B*B-A*(dot(b,b)-width*width);
        if(dis<.0)continue;
        float t=(-B-sqrt(dis))/A;
        bool roof=rd.y<-.001&&ro.y+rd.y*t>height;
        if(roof)t=(height-ro.y)/rd.y;
        if(t<.0||t>depth||t>(-B+sqrt(dis))/A)continue;
        vec3 q=ro+rd*t;
        if(q.y>height+.001||q.y<base)continue;
        vec2 xz=q.xz-anchor;
        vec3 N=roof?vec3(.0,1.,.0):vec3(xz.x,.0,xz.y)/width;
        vec3 rv=reflect(rd,N);
        float id=atan(xz.x,xz.y)/TAU;
        float rib=arc(id,96.);
        float level=arc(q.y+.017*rnd.x,9.);
        float facade=ss(.07,.19,rib)*ss(.12,.23,level);
        float shine=pow(sat(dot(rv,dawn)),11.);
        vec3 paint=vec3(.318,.264,.231)*(.41+.75*sat(dot(N,dawn)));
        vec3 glass=mix(vec3(.009,.048,.071),vec3(.123,.286,.381),ss(-.341,.71,rv.y));
        glass+=vec3(1.26,.51,.135)*shine;
        glass+=vec3(.72,.34,.067)*ss(.806,.89,h2(vec2(floor(id*96.),floor(q.y*9.))));
        vec3 surf=mix(paint,glass,facade);
        surf+=.18*ice*gl(arc(q.y,1.8),.021);
        float spiral=arc(id*2.-q.y*.21,3.);
        surf=mix(surf,paint*2.1,ss(.127,.079,spiral));
        if(roof)surf=vec3(.021,.094,.054)*(.4+.86*n(q.xz*48.));
        if(q.y>height-.078)surf+=.51*gold;
        if(q.y<.13)surf*=.67;
        depth=t;
        c=surf;
    }
    // Six stacked monorails with glowing banks of windows travelling on them.
    for(int j=0;j<7;j++){
        float i=float(j);
        float height=5.751-.904*i;
        float radius=1.51+.49*i+.306*sin(i*4.12);
        float k=(height-ro.y)/rd.y;
        if(k<.0||k>depth)continue;
        vec2 q=ro.xz+rd.xz*k;
        float d=length(q)-radius;
        float a=atan(q.x,q.y)/TAU;
        float size=.111+.038*i;
        if(abs(d)<size){
            depth=k;
            float rt=abs(d);
            c=vec3(.421,.397,.352)*(.379+.44*sign(-rd.y))+.026*ice;
            c+=vec3(.127,.086,.057)*gl(arc(a,110.),.125);
            c+=.65*gold*gl(rt-size+.039,.026);
            c+=ice*.318*gl(d+.05,.021);
            c+=gl(arc(a+.08*s*sign(sin(i+1.)),4.),.027)*vec3(2.5);
        }
    }
    c=mix(c,sky,ss(5.,31.,depth)*.89+ss(.51,-2.8,ro.y+rd.y*depth)*.111*step(depth,1e4));
    c+=vec3(.74,.35,.17)*gl(length(rd-dawn),.144)*.36;
    c+=gold*gl(rd.y-dawn.y,.0014)*gl(rd.x-dawn.x,.441)*.359;
    return c*vec3(.682,.697,.829);
}
float globeHit(vec3 o,vec3 d,float r){
    float a=dot(o,d),f=a*a-dot(o,o)+r*r;
    return f<0.?1e4:-a-sqrt(f);
}
vec3 orrery(vec2 p){
    vec3 ro=vec3(1.53-1.8*u,2.12+.64*sin(3.14*u),-5.07+.811*u);
    vec3 rd=look(vec3(.0,.94,.0)-ro,.04-.067*u)*normalize(vec3(p-vec2(.26,.0),1.084));
    vec3 lamp=vec3(.0,1.36,.0);
    vec3 c=vec3(.001,.009,.026);
    float zWindow=(4.-ro.z)/rd.z;
    vec3 shelf=ro+rd*zWindow;
    c+=stars(rd.xy*.89)*.74;
    c+=.023*ice*gl(rd.y,.24);
    c+=ice*.17*gl(length(rd.xy-vec2(.36,.154)),.12);
    c+=.228*mix(gold,ice,h(floor(shelf.x*3.)))*ss(.71,.994,h2(floor(shelf.xy*16.)))*ss(-.103,-.291,rd.y)*ss(.42,.31,arc(shelf.x,16.))*ss(.42,.29,arc(shelf.y,16.));
    c*=.19+.81*ss(.013,.019,arc(shelf.x,1./3.01))*ss(.054,.14,shelf.y);
    float depth=zWindow;
    float plane=-ro.y/rd.y;
    if(plane>.0&&plane<zWindow){
        depth=plane;
        vec3 q=ro+rd*plane;
        float l=length(q.xz);
        float oak=n(q.xz*vec2(2.,79.)+.57*sin(q.z*6.12+q.x*.64));
        c=vec3(.222,.087,.037)*(.32+.38*oak+.18*f2(q.xz*6.2))*(1.21*gl(l,1.95));
        c+=vec3(.22,.067,.019)*gl(q.x,.386)*gl(q.z,1.52);
        vec2 page=R(.34)*(q.xz-vec2(-2.23,-.779));
        if(box(page,vec2(1.25,.86))<.0){
            c=vec3(.45,.342,.216)*gl(l,1.64);
            c*=.46+.54*ss(.0,.079,abs(page.x));
            c*=1.-.47*gl(arc(page.y,13.),.086)*ss(1.21,1.084,abs(page.x))*ss(.053,.12,abs(page.x));
            c+=.096*gl(abs(page.x)-1.21,.021);
            vec2 pageR=page-vec2(.62,.13);
            float radius=length(pageR);
            float diagram=gl(arc(radius,6.5),.051)*ss(.511,.48,radius);
            float pen=ss(.032,.013,length(pageR));
            for(int y=0;y<3;y++){
                float d=float(y)+1.;
                vec2 disk=vec2(cos(d*3.36),sin(d*3.36))*d/6.5;
                pen+=ss(.056,.02,length(pageR-disk));
            }
            c*=1.-.79*sat(diagram+pen);
            float lead=box(R(1.13)*(page-vec2(-.564,.116)),vec2(.626,.03));
            c=mix(c,vec3(.33,.101,.011),ss(.0,-.006,lead));
        }
        c+=gold*gl(l-.543,.041);
    }
    for(int i=0;i<7;i++){
        float j=float(i);
        float y=i==0?.136:1.22+.22*sin(3.121*j+.94)+.027*j;
        float r=i==0?.64:.27+.268*j;
        float k=(y-ro.y)/rd.y;
        if(k>.0&&k<depth){
            vec3 hitP=ro+rd*k;
            float radius=length(hitP.xz);
            if(i==0&&radius<r){
                c=vec3(.274,.114,.06)*(.29+.85*gl(arc(radius,11.),.081));
                c+=warm*gl(radius-.617,.019);
                depth=k;
            }
            if(i!=0&&abs(radius-r)<.013){
                c=gold*(.21+.77*gl(hitP.x,.48));
                depth=k;
            }
        }
    }
    float A=dot(rd.xz,rd.xz);
    float B=dot(ro.xz,rd.xz);
    float dis=B*B-A*(dot(ro.xz,ro.xz)-.066*.066);
    if(dis>.0){
        float t=(-B-sqrt(dis))/A;
        vec3 q=ro+rd*t;
        if(t<depth&&q.y<1.36){c=gold*(.067+.31*gl(q.x-.044,.011));depth=t;}
    }
    for(int i=0;i<7;i++){
        float j=float(i);
        float y=1.22+.22*sin(3.121*j+.94)+.027*j;
        float r=.27+.268*j;
        float a=3.927*j+s*.886/pow(r,1.46);
        vec3 origin=i==0?lamp:vec3(cos(a)*r,y,sin(a)*r);
        float radius=i==0?.274:.047+.146*h(j+.3);
        float k=globeHit(ro-origin,rd,radius);
        if(k<depth&&k>0.){
            depth=k;
            vec3 q=ro+rd*k-origin;
            vec3 N=normalize(q);
            vec3 L=normalize(lamp-origin+vec3(.0,.013,.0));
            vec3 color=mix(ice,warm,h(j-4.09));
            float land=f3(2.44*N+.12*s);
            float light=sat(dot(L,N));
            c=color*(.044+.72*light)*(.48+.72*land);
            c+=ice*.264*pow(sat(1.+dot(N,rd)),2.2);
            c+=.61*gold*pow(sat(dot(reflect(rd,N),L)),16.);
            if(i==0)c=vec3(2.17,.774,.174)*(.63+.55*land);
        }
    }
    float glare=length(cross(lamp-ro,rd));
    c+=.71*gold*gl(glare,.291)+.073*warm*gl(glare,.97);
    c+=skyDots((p+vec2(-.009*s,.036*s)),31.,8.)*.176;
    return c;
}
vec3 scene(vec2 p){
    vec3 city=cam==0?ringCity(p):orrery(p);
    #ifdef DIRECTOR_CUT
    if(cam==0&&s<.62){
        float a=atan(p.y,p.x)+.79-.48*s;
        float r=length(p)*cos((fract(a/TAU*10.+.5)-.5)*TAU/10.);
        float iris=ss(.01,.57,s)*1.061;
        float angle=fract((a-asin(sat(iris/max(.0001,r))))*10./TAU);
        vec3 blade=vec3(.037,.056,.082)*(.38+.62*angle)*ss(.01,.14,angle);
        blade+=gold*.17*gl(r-iris,.004);
        city=mix(blade,city,ss(.003,-.003,r-iris))*ss(-.02,.4,s);
    }
    #endif
    return city;
}
