// Engraved, precessing brass rings, intersected with the camera rays.
vec3 scene(vec2 p){
    float t=cam==0?s:cam==1?4.+s:T*.93;
    float z=cam==0?mix(1.56,.81,u):cam==1?.34+u*.16:cam==2?.57:.82;
    if(cam==1)p+=vec2(.36,-.04+.12*u);
    if(cam==2)p.x-=.37;
    if(cam==3)p=R(2.*u)*p;
    vec3 ro=vec3(.0,.0,-1./z),rd=normalize(vec3(p,.93));
    vec3 col=stars((R(.019*t)*p)*.74)*.51;
    col+=vec3(.015,.018,.021)*bell(length(p)*1.8);
    float sweep=TAU*(floor(t*2.)+ss(0.,.15,fract(t*2.)))/60.;
    float r=length(p);
    for(int j=12;j>=0;j--){
        float i=float(j),k=i/12.;
        float rad=.135+.07*i;
        float ax=(.2+.45*k)*sin(.71*t+i*.21)+.42,ay=cos(t*.53+k)*.43;
        if(cam==1){ax=.87-.2*u;ay=-.37;}
        if(cam==2){ax=.5-u*.29;ay=.27-.3*u;}
        mat3 m=mat3(1.);
        m[1].yz=R(ax)*m[1].yz;
        m[2].yz=R(ax)*m[2].yz;
        m[0].xz=R(ay)*m[0].xz;
        m[1].xz=R(ay)*m[1].xz;
        m[2].xz=R(ay)*m[2].xz;
        vec3 o=m*ro,d=m*rd;float dist=(.03*i-.14-o.z)/d.z;
        vec2 q=o.xy+d.xy*dist;
        float l=length(q)-rad;
        if(abs(l)>.12 || dist<.0)continue;
        float a=atan(q.y,q.x);
        float b=(a+sin(i*20.)*(.2*t+.04*beat)+.11*sweep)/TAU;
        float angle=arc(b,mod(i,2.)==0.?60.:144.);
        float tone=.1+.9*sq(cos(a*1.5+.41*i+t*.3));
        float hlight=pow(.5+.5*sin(a*2.-t*1.6+i*.1),14.);
        float tiny=.0007*dist;
        float L=0.;
        if(j%3==0){
            float teeth=ss(.23,.16,arc(b,100.));
            float center=abs(l)-.021-teeth*.008;
            float g=ss(.002,0.,center);
            col*=1.-.95*g;
            L=g*(.075+.21*bell((l-.016)*300.)+.16*bell((l+.016)*300.)+.042*n(q*410.));
            L+=gl(center,.0012)*.5;
            L+=g*.65*ss(.08,.025,angle)*ss(.015,.011,abs(l));
            L*=.34+.75*ss(.035,.05,abs(arc(b,6.)));
        }else if(j%3==1){
            L=.45*gl(l+.022,.0012)+.44*gl(l-.022,.0012);
            L+=ss(.105,.04,angle)*ss(.0,-tiny,abs(l)-mix(.009,.026,ss(.05,.01,arc(b,12.))));
        }else{
            L=.18*gl(l,.001)*(.2+ss(.0,.12,arc(b,4.)))+.45*gl(l-.006,.00065);
            L+=gl(l,.009)*1.6*ss(.016,.003,arc(b,8.));
            L+=gl(l-.012,.001)*ss(.25,.27,arc(b,8.));
        }
        vec3 metal=j%4==1?ice:mix(gold,vec3(1.1),.26);
        col+=metal*L*(tone*.41+hlight*1.7);
        if(j==5 || j==11 || j==2){
            float peg=length(q-rad*vec2(cos(-sweep+i),sin(-sweep+i)));
            col+=gl(peg,.009)*warm*1.8;
        }
        if(j==6){
            vec2 f=R(sweep)*q;
            col+=vec3(1.,.59,.17)*gl(f.x,.0016)*ss(.0,.02,f.y)*ss(.84,.81,f.y)*1.4;
        }
    }
    col+=flare(p,gold,1.34)*.66;
    col+=gl(r-.032,.002)*gold*.43;
    return col;
}
