// ARC LIGHT. Shared by the offline short film and the WebGL game.
uniform bool live;
uniform float distanceM,driveX,bank,modeMix;
const float unit=36.;
float run,night,strike,slide,banking,clockA;
vec3 primary,tail,ambient;
float lane(float gate){
    return 2.12*(mod(floor(gate*1.7)+mod(gate,4.)*2.,3.)-1.);
}
float course(float z){return sin(z*.022)*9.+sin(z*.041+.9)*2.;}
float slope(float z){return .198*cos(z*.022)+.082*cos(z*.041+.9);}
float path(float z){return course(run+z)-course(run)-slope(run)*z;}
vec3 skyArc(vec3 d){
    float y=d.y;
    vec3 top=mix(vec3(.004,.003,.03),vec3(.008,.019,.049),night);
    vec3 haze=mix(vec3(.97,.141,.095),vec3(.029,.36,.45),night);
    vec3 sky=top+haze*exp(-abs(y)*5.32);
    vec2 c=vec2(atan(d.x,d.z)/1.04,asin(clamp(y,-1.,1.)));
    c.x+=.075*sin(run*.028);
    vec2 sunCenter=vec2(.065,.235);
    vec2 sunUV=c-sunCenter;
    float sunR=length(sunUV);
    float slices=ss(.0,.38,sunUV.y+.25)+ss(.068,.22,arc(sunUV.y,46.));
    sky+=mix(vec3(1.91,.47,.114),vec3(.26,.54,.92),night)*.47*gl(sunR,.21);
    sky+=mix(vec3(2.8,.71,.21),vec3(.64,1.6,1.9),night)*ss(.237,.233,sunR)*sat(.11+slices);
    sky+=primary*gl(sunR-.276,.0011)*.57;
    sky+=stars(c*.71)*ss(.07,.35,y)*.51;
    // Distant megaliths. The three horizons have different parallax.
    for(int j=0;j<3;j++){
        float f=float(j);
        float a=atan(d.x,d.z)*(15.+5.*f)+run*.0007*(1.+f);
        float h=h2(vec2(floor(a),f+15.));
        float ht=(.026+.39*pow(h,5.)+.11*h)*ss(.035,.38,abs(d.x))*(1.-f*.21);
        float b=fract(a);
        float cells=floor(b*9.)+19.*floor(y*116.);
        if(y<ht && b>.11 && y>-.172){
            vec3 tint=mix(top*2.,haze,.19-.071*f);
            tint+=primary*(.44*gl(b-.18,.018)+.26*gl(y-ht,.003));
            tint+=vec3(.47,.62,.99)*ss(.71,.92,h2(vec2(floor(a),cells)))*ss(.32,.11,arc(y,116.))*.17;
            sky=tint;
        }
    }
    return sky;
}
// Rounded aerodynamic panels, a dark glass canopy, two ceramic impellers.
vec2 craft(vec3 p){
    vec2 r=vec2(1e3,0.);
    float a=abs(p.x);
    vec3 shell=vec3(a,p.y,p.z);
    vec3 b=shell;
    b.y-=.081-.064*p.z;
    float body=box3(b,vec3(.288-.185*p.z,.099-.053*p.z,1.21))-.055;
    r=vec2(body,1.);
    vec3 v=p-vec3(0.,.265,-.018);
    float glass=(length(v*vec3(1.,1.24,.42))-.216)*.81;
    if(glass<r.x)r=vec2(glass,2.);
    b=shell-vec3(.6,-.028,-.26);
    b.z+=1.04*(b.x);
    b.y-=.136*b.x;
    float wing=box3(b,vec3(.547,.048,.46-.57*b.x))-.022;
    if(wing<r.x)r=vec2(wing,3.);
    b=shell-vec3(.78,.088,-.408);
    b.x+=b.z*.138;
    float jet=box(vec2(length(b.xy),b.z),vec2(.132-.061*b.z,.74))-.026;
    if(jet<r.x)r=vec2(jet,4.);
    b=shell-vec3(.785,.278,-.73);
    b.x-=.34*b.y;
    b.z+=.39*b.y;
    float fin=box3(b,vec3(.019,.23,.24-.32*b.y))-.014;
    if(fin<r.x)r=vec2(fin,5.);
    return r;
}
vec3 paintCraft(vec3 ro,vec3 rd,vec3 col){
    ro.x-=slide;
    ro.y-=.715+.061*sin(clockA*4.71239);
    ro.xy=R(-banking)*ro.xy;rd.xy=R(-banking)*rd.xy;
    float along=-dot(ro,rd);
    float b=2.74-length(cross(ro,rd))*length(cross(ro,rd));
    float depth=1e3;vec3 q;vec2 v=vec2(1.);
    if(b>0.&&along>0.){
        depth=max(.0,along-sqrt(b));
        for(int j=0;j<72;j++){
            q=ro+rd*depth;
            v=craft(q);
            if(v.x<.0014||depth>along+1.72)break;
            depth+=v.x*.74;
        }
        if(v.x<.002){
            vec2 e=vec2(.003,0.);
            vec3 N=normalize(vec3(craft(q+e.xyy).x,craft(q+e.yxy).x,craft(q+e.yyx).x)-v.xxx);
            vec3 ref=reflect(rd,N);
            vec3 light=normalize(vec3(.31,.81,.41));
            float key=sat(dot(N,light));
            float fr=pow(sat(1.+dot(rd,N)),2.);
            float sp=pow(sat(dot(ref,light)),36.);
            vec3 env=ambient*(.4+key)+tail*.38*gl(ref.y,.24)+primary*pow(abs(ref.x),21.);
            float x=abs(q.x);
            float bands=gl(arc(q.z-.09,2.5),.037);
            vec3 base=mix(vec3(.52,.59,.67),vec3(.018,.032,.055),ss(.071,.079,abs(x-.18)));
            if(v.y==3.)base=mix(vec3(.68,.72,.84),tail*.81,ss(.25,.261,abs(q.z+.38)));
            if(v.y==4.)base=vec3(.049,.069,.088)+.28*vec3(.6,.71,1.)*bands;
            if(v.y==5.)base=mix(tail,vec3(.89,.76,.64),ss(.28,.29,q.y));
            if(v.y==2.)base=vec3(.001,.01,.029);
            col=base*(.116+key)+env*(.098+fr+.2*float(v.y==2.))+sp*vec3(1.3);
            col+=.9*primary*gl(x-.215,.009)*ss(.07,.21,q.y);
            col+=.78*tail*gl(q.y-.09,.014)*ss(-.61,-.99,q.z);
            if(v.y==4.&&q.z< -1.07){float vent=length(vec2(x-.88,q.y-.088));col=vec3(.012)+primary*(.92*gl(vent-.148,.009)+.54*gl(vent,.066));}
            if(v.y==1.&&q.z<-.965)col+=tail*2.1*ss(.14,.07,abs(q.y-.126));
        }else depth=1e3;
    }
    for(int i=-1;i<=1;i+=2){
        vec3 jet=vec3(float(i)*.884,.088,-1.165);
        if(rd.z>.08){
            float z=(jet.z-ro.z)/rd.z;
            vec2 p=(ro+rd*z-jet).xy;
            if(z>0.&&z<depth+.27){
                float r=length(p);
                col+=primary*(gl(r,.091)*.62+gl(p.y,.008)*bell(p.x*2.4)*.78);
                col+=vec3(1.5)*gl(r,.048);
            }
        }
        vec3 rel=ro-jet;
        float v=clamp(-dot(rel.xy,rd.xy)/max(.0001,dot(rd.xy,rd.xy)),.0,depth);
        vec3 at=rel+rd*v;
        if(at.z<.0 && v>.02){
            float d=length(at.xy);
            col+=primary*exp(at.z*1.27)*(gl(d,.056)*2.95+.12*gl(d,.123));
        }
    }
    return col;
}
vec3 scene(vec2 p){
    clockA=T-324.;
    float race=max(.0,clockA-8.);
    run=live?distanceM:(clockA<8.?clockA*1.6:race*unit);
    float gate=floor(run/unit);
    float k=fract(run/unit);
    slide=live?driveX:mix(lane(gate),lane(gate+1.),ss(.11,.875,k));
    if(!live&&cam<2)slide=.0;
    banking=live?bank:.11*(lane(gate+1.)-lane(gate))*sin(k*PI);
    night=live?modeMix:ss(22.,24.,clockA);
    primary=mix(vec3(.045,.68,1.43),vec3(.34,1.22,.67),night);
    tail=mix(vec3(1.61,.038,.005),vec3(1.13,.033,.49),night);
    ambient=mix(vec3(.42,.23,.3),vec3(.061,.31,.44),night);
    float speed=live?1.:ss(5.,8.,clockA);
    vec3 ro=vec3(slide*.8,2.22,-4.68);
    vec3 go=vec3(.25*slide,1.1,3.8);
    float angle=.23*sin(.034*run)+banking*.33;
    float focal=.776;
    if(cam==0){
        ro=vec3(2.54*sin(1.17+2.2*u),.97+.49*u,2.54*cos(1.17+2.2*u));
        go=vec3(.0,.65,.0);
        angle=.07*sin(4.*u);
        focal=.91;
    }else if(cam==1){
        ro=vec3(.0,3.7-1.84*u,-3.87);
        go=vec3(.0,.57,1.54);angle=.0;
    }else if(cam==3){
        ro=vec3(slide+.86,1.1,-2.86);go=vec3(slide,.64,1.);angle-=.27;
        focal=.65;
    }else if(cam==4){
        ro=vec3(slide,1.12,.88);
        go=vec3(slide*.21,1.1,8.);
        angle+=.18*sin(s*1.87);
        focal=.585;
    }else if(cam==6){
        angle+=TAU*ss(.15,4.25,s);
        ro.y=2.43+.63*sin(u*PI);
    }else if(cam==7){
        ro=vec3(slide*1.07,2.23+11.*u,-5.4+4.5*u);
        go=vec3(slide*.7,.85,.31+3.*u);
        angle=1.06*u;
    }
    vec3 rd=look(go-ro,angle)*normalize(vec3(p,focal));
    vec3 col=skyArc(rd);
    float floorT=rd.y<-.0001?-ro.y/rd.y:1e4;
    if(floorT<420.){
        vec3 contact=ro+floorT*rd;
        float x=abs(contact.x-path(contact.z));
        float z=contact.z+run;
        float lt=exp(-.021*floorT);
        vec3 floorC=mix(vec3(.019,.011,.04),vec3(.009,.032,.043),night);
        if(x<3.62){
            floorC+=.055*ambient+.019*vec3(1.)*n(vec2(x*42.,z*.17));
            floorC+=.18*primary*gl(arc(x,.6),.016);
            floorC+=.086*ambient*gl(arc(z,.26),.032);
            floorC+=.155*tail*gl(x-3.21,.136);
            float shade=bell((contact.x-slide)*1.71)*bell(contact.z*1.11);
            floorC*=1.-.94*shade;
            floorC+=primary*gl(contact.x-slide,.246)*gl(contact.z+.7,1.33)*.19;
            floorC+=tail*gl(x-3.39,.042)*1.64;
            floorC+=.61*vec3(.75,.84,1.)*gl(x-1.03,.024)*ss(.03,.08,arc(z,.161));
            floorC+=.18*vec3(.34,.38,.48)*gl(arc(x,1.17),.041)*gl(arc(z,1.2),.24);
        }else{
            floorC+=.09*ambient*gl(arc(contact.x,.2),.009);
            floorC+=.12*primary*gl(arc(z,.124),.021);
            floorC+=.55*primary*gl(x-3.63,.05);
        }
        col=mix(col,floorC,ss(70.,19.,floorT)*.72+.28*lt);
    }
    if(rd.z>.016){
        float spacing=6.;
        for(int j=19;j>=0;j--){
            float z=(floor((run+ro.z)/spacing)+1.+float(j))*spacing-run;
            float dt=(z-ro.z)/rd.z;
            if(dt>floorT)continue;
            vec3 x=ro+dt*rd;
            float a=x.x-path(z);
            float r=abs(a);
            float seq=round((run+z)/spacing);
            float power=exp(-dt*.017)*ss(.0,2.,dt);
            if(mod(seq,6.)==.0 && (!live || (seq>=6.&&seq<=192.) || distanceM==.0)){
                float target=lane(round((z+run)/unit));
                float rr=length(vec2(a-target,x.y-1.26));
                float f=atan(x.y-1.26,a-target);
                vec3 c=primary+gold*.47;
                float marked=gl(rr-1.26,.031)+.54*gl(rr-1.067,.018);
                marked+=.33*gl(rr-1.19,.22);
                marked+=ss(.15,.0,abs(rr-1.26))*ss(.17,.11,arc(f/TAU+.07*T,16.));
                col+=power*c*marked*.92;
            }
            if(mod(seq,3.)==.0){
                float top=6.28-.29*r;
                float ok=ss(.0,.17,top-x.y);
                float b=box(vec2(r-4.27,x.y-1.61),vec2(.179,4.13));
                col=mix(col,vec3(.008,.009,.021),ss(.02,-.04,b)*ok*power);
                col+=power*tail*gl(b,.039)*ok;
                float truss=box(vec2(a,x.y-top),vec2(4.46,.117));
                col=mix(col,vec3(.021,.022,.036),ss(.05,.0,truss)*power);
                col+=power*tail*gl(truss,.049)*.85;
            }
            float edge=abs(r-3.64);
            col+=power*primary*gl(edge,.043)*ss(.56,.45,x.y)*ss(.0,.046,x.y);
        }
    }
    if(cam!=4)col=paintCraft(ro,rd,col);
    col*=.68;
    float theta=atan(p.y,p.x),r=length(p);
    float lines=pow(n(vec2(theta*211.,floor(T*17.))),11.);
    col+=primary*lines*ss(.31,.94,r)*.48*speed;
    if(cam>=2)col+=primary*exp(-k*10.5)*.043;
    return col;
}
