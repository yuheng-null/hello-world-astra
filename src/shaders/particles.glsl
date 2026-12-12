uniform int field;
uniform sampler2D targets, primes;
uniform sampler2D zeros;
out vec3 tint;
void main(){
    int id=gl_VertexID;
    float i=float(id);
    vec3 r=hash3(vec3(float(id%853),float(id/853),18.14));
    vec3 o=hash3(r*144.);
    vec3 p=vec3(0.);
    float m=1.1,sc=1.,zoom=1.;
    vec2 off=vec2(0.);
    vec3 col=ice;
    if(field==1 || field==2){
        float x=(r.x-.5)*4.8;
        float z=(r.y-.5)*2.35;
        if(field==1){
            float k=ss(1.,6.,s);
            z=(float(id%85)/84.-.5)*2.18;
            float y=sin(x*11.-T*3.+z*5.)*.15+sin(z*5.1+x*3.2-T*.7)*.08*k;
            p=vec3(x,y,z*(.2+.8*k));
            p.yz=R(.12+.32*k)*p.yz;
            p.xz=R(.41*k)*p.xz;
            p.y-=.28;
            p.z+=2.18;
            m=.19+.33*ss(.3,.0,abs(z));
            col=mix(ice,mint,.5+.5*sin(z*4.))*1.1;
            col=mix(col,gold,ss(.09,.0,abs(z)));
            sc=.89;
        }else{
            float d=length(vec2(x,z));
            float y=sin(18.*d-5.*T)*.08+sin(9.*z+T+x*3.)*.067;
            y+=.11*sin(6.*x+4.*z+T*1.4)*ss(1.,5.,s);
            p=vec3(x,y,z);
            p.xz=R(T*.23)*p.xz;
            p.yz=R(.78-.68*u)*p.yz;
            p.y-=.23;p.z+=1.92;
            col=mix(ice,gold,ss(.01,.155,y+u*.07));
            m=.22+.31*(.5+sin(d*8.-T*2.)*.5);
            sc=.95+.3*o.y;
        }
    }else if(field==3){
        float b=pow(r.y,.55)*1.22+.32;
        float a=TAU*r.x+u*1.16;
        float k=1.-exp(-s*.96);
        if(cam==2)k=.2+u*1.12;
        p=vec3(cos(a)*1.35,sin(a),r.z*2.-1.)*(.24+b*k);
        p.z+=1.83-u*.39;
        p.y-=r.y*sq(u)*.49;
        if(cam==1){
            float d=ss(.0,.83,s);
            vec2 tile=vec2(float(id%8)-3.5,float((id/8)%5)-2.);
            vec2 uv=tile*vec2(.17,.108)+vec2((r.x-.5)*.16,(r.y-.5)*.095-.025);
            p=mix(vec3(uv,1.),p,d);
            p.xy+=vec2(o.z-.5,o.y-.5)*sin(PI*d)*.42;
        }
        col=mix(red,gold,o.z);
        m=.09+.7*pow(o.x,9.);
        sc=.6+2.3*pow(o.z,14.);
    }else if(field==4 || field==5){
        float lane=float(id%43)/43.;
        float v=r.x,rad=.094+pow(v,1.2)*1.45;
        float winding=4.15*log(rad)-s*.57/(.31+rad);
        float a=lane*TAU+winding*.67+(.22+o.x*.14)*(r.y-.5);
        a+=.14*sin(4.*winding+12.*lane+sin(T));
        float thick=.013+.095*sq(r.z);
        if(field==4){
            float z=(r.z-.5)*(.04+.22*v)+.22*sin(a*2.+T-v*7.)*v;
            z+=.27*cos(a*4.+v*5.+T*.43)*v-.14/rad;
            rad+=thick*sin(T+lane*TAU*4.)*.42;
            p=vec3(cos(a)*rad,sin(a)*rad,z);
            p.yz=R(-.92+.87*u)*p.yz;
            p.xy=R(.12*T)*p.xy;
            p.z+=2.3-1.1*u;
            off.x=-.14;
            col=mix(ice*.8+blue*.55,warm,ss(.67,.09,rad)+.1*o.y);
            m=.082+.26*pow(o.x,3.)+.42*pow(o.z,23.);
        }else{
            float y=(v-.5)*3.4;
            rad=.083+.41*y*y+.073*sin(T+y*4.)+.1*ss(.97,.16,u);
            rad*=.69+.42*r.y+.32*pow(r.z,8.);
            a=lane*TAU+y*7.+(s+2.)*(1.48/(rad+.34))+r.z*.23;
            p=vec3(cos(a)*rad,y,sin(a)*rad);
            p.x+=.13*sin(3.*y+1.19*T);
            p.xy=R(.53-.69*u)*p.xy;
            p.yz=R(.32-.51*u)*p.yz;
            p.z+=2.17+.26*u;
            off.x=.255;
            col=mix(warm,ice,ss(.15,.88,abs(y)))*mix(.55,1.35,o.z);
            m=.068+.26*pow(o.x,5.);
        }
        sc=.99+.84*pow(r.z,3.);
    }else if(field==6){
        // An Ulam spiral. Index 1 is at the centre.
        float k=ceil((sqrt(i+1.)-1.)*.5);
        float j=sq(2.*k+1.)-1.-i;
        vec2 b=j<2.*k?vec2(k-j,-k):j<4.*k?vec2(-k,j-3.*k):j<6.*k?vec2(j-5.*k,k):vec2(k,7.*k-j);
        p=vec3(b*(.0016+u*u*.008),.08*r.y);
        p.xy=R(u*1.5-.32)*p.xy;
        p.yz=R(.66-u*.41)*p.yz;
        p.z+=1.4;
        col=mix(ice,gold,r.z);
        m=.007+.94*texelFetch(primes,ivec2(id%512,id/512),0).r;
        sc=.64+r.y*.57;
        if(id<12000){
            p.z-=o.x*1.25;
            m*=.75;
        }
    }else if(field==7||field==8){
        int a=id%80;
        float h0=texelFetch(zeros,ivec2(a,0),0).r;
        float k=field==7?ss(.0,2.2,s):1.;
        float y=(h0-(field==7?29.+1.89*s:44.12+9.*s))*.018;
        float amp=(1.-k)*1.1+.003+pow(r.z,10.)*.019;
        float b=r.y*TAU+T*1.8;
        p=vec3(amp*(r.x-.5),y+amp*(r.z-.5)*.3,1.);
        if(id>4000){
            float br=pow(r.x,.74);
            float angle=b+br*7.+y*.91;
            float tick=cos(br*5.+T*1.1);
            p.x+=br*(.14+.093*tick)*sin(angle);
            p.z+=br*.3*cos(angle);
            p.y+=sin(8.*br+y*12.+s)*br*.036;
            if(field==8){
                p.xy+=vec2(.32*sin(2.*angle+T),.29*cos(angle))*br*ss(.0,4.,s);
                p.xy=R(.3*u)*p.xy;
            }
        }
        off.x=.275;
        m=id<=4000?.6:.13;
        col=id<=4000?gold:mix(blue,ice,r.z);
        sc=id<=4000?2.3:.86;
    }else if(field==9){
        float a=TAU*r.x;
        float k=(.04+r.y*.37)*(1.+(.16+.28*lev)*sin(a*9.+T*4.)+.09*sin(a*47.+T*3.));
        p=vec3(cos(a)*k,sin(a)*k,(r.z-.5)*.45);
        p.xz=R(.7*sin(1.5*s))*p.xz;
        p.z+=1.;off.x=.31;
        col=mix(violet,ice,.5+.5*cos(a*6.+2.*s));m=.24;
    }else if(field==14){
        // Three layers: a stellar disc, its streamers, and the typography
        // made from the same 262144 glyph points as the opening eclipse.
        float spin=ss(.0,1.77,s);
        float contract=ss(2.42,3.16,s);
        float eject=ss(3.16,4.04,s);
        float time=s*1.481+spin+contract*1.74;
        float zOffset=1.31;
        float phase=floor(r.z*7.)*TAU/7.;
        float a=phase+.24*o.x+4.81*r.x+time/(.63+r.x);
        float radius=.17+1.62*r.x;
        float height=.09*sin(3.*a+4.7*r.x+o.z)+.071*(o.x-.5);
        radius+=.051*(r.y-.5)+.124*sin(6.48*r.x+a+time);
        vec3 disc=vec3(radius*cos(a),radius*sin(a),height);
        disc.yz=R(.91+.29*sin(.69*time))*disc.yz;
        disc.xy=R(-.26+.32*s)*disc.xy;
        float depth=r.x*.91;
        disc.z+=zOffset+depth;
        m=.105+.034*pow(r.y,6.);
        sc=.91+.4*pow(o.x,4.);
        col=mix(vec3(.085,.61,1.14),vec3(1.14,.37,.078),ss(-.36,.36,disc.x+.21*sin(a)));
        if(id<524288){
            vec2 letters=texelFetch(targets,ivec2(id%512,(id/512)%512),0).zw;
            float tension=ss(.09,.93+o.y*.39,s);
            float stir=(1.-tension);
            vec2 arrival=letters*(1.37+.082*ss(.72,2.51,s))+vec2(.0,.037);
            vec3 target=vec3(arrival,1.);
            target.xy*=1.+.0014*sin(8.*s+9.*o.z);
            target.z+=(o.y-.5)*.022;
            target.xy=R(.26*stir*(r.z-.5))*target.xy;
            disc=mix(disc,target,tension);
            col=mix(col,mix(vec3(.125,.59,1.14),vec3(1.27,.64,.21),ss(-.48,.46,letters.x)),tension);
            m=mix(m,.111+.019*beat,tension);
            m*=.84+1.09*pow(.5+.5*cos(37.*arrival.x-16.*s),7.);
            sc=1.14+.42*pow(r.y,9.);
        }else{
            m*=.79-.48*ss(.59,1.23,s);
            if(id>741000){
                disc=vec3((r.x-.5)*3.6,(r.y-.5)*1.68,.43+r.z*2.41);
                disc.xy=R(time*.17)*disc.xy;
                m=.069+.98*pow(o.y,31.);
                sc=1.19;
            }
        }
        float wake=ss(2.43+o.z*.19,3.24,s);
        disc.xy=R(wake*(1.32+2.03*o.y))*disc.xy;
        disc.xy*=1.-.982*wake;
        disc.z=mix(disc.z,.973+(r.x-.5)*.041,wake);
        float outT=eject*(.13+1.86*o.z);
        float phi=TAU*o.y;
        disc.xy+=outT*vec2(cos(phi),sin(phi))*(.53+o.x);
        disc.z+=outT*(r.y-1.03);
        col=mix(col,vec3(1.3,.72,.273),.69*wake);
        col=mix(col,ice,ss(.04,.44,outT)*r.y);
        m*=(1.-.79*wake+.6*eject)*(.41+.59*ss(.0,.3,s));
        p=disc;
    }else if(field==13){
        vec2 textpos=texelFetch(targets,ivec2(id%512,id/512),0).xy;
        float gain=ss(0.,.90,s);
        float fall=ss(7.09,8.,s);
        float dist=(1.-gain)+fall;
        p=vec3(textpos*(1660./1080.)+vec2(0.,17./1080.),1.);
        float phase=(1.-gain)*1.9-fall*1.8;
        p.z+=(r.z-.5)*dist*1.8;
        p.xy+=vec2(r.x-.5,r.y-.5)*dist*vec2(.69,.83);
        p.xy=R(phase*(.99+r.y*.3))*p.xy;
        m=.22*(1.-ss(1.,1.62,s)+.78*ss(6.66,7.09,s))*(1.-ss(7.48,8.,s));
        col=mix(ice,gold,ss(-.5,.5,p.x));
        sc=1.42;
    }else if(field==10){
        float a=r.x*TAU;
        float l=.13+pow(r.y,.48)*1.23;
        float z=fract(r.z-.89*T);
        p=vec3(l*cos(a),l*sin(a),.07+z*3.);
        m=.39*sq(1.-z);
        col=mix(ice,warm,o.x);sc=1.34;
    }else if(field==11){
        float a=TAU*r.x;
        float b=TAU*r.y;
        float petal=sin(6.*a+T*.82+cos(3.*b+s));
        float w=(.55+.18*petal)*(.85+.19*cos(b));
        p=vec3(w*cos(a),w*sin(a),.29*sin(b)+.12*petal);
        p+=normalize(p)*(.12*r.z+.043*sin(19.*b+3.*a));
        p.yz=R(.27*T)*p.yz;p.xy=R(T*.64)*p.xy;
        p.z+=2.01-.79*u;
        col=mix(warm,violet,ss(-1.,1.,petal))+.15*ice;
        m=.21+.19*r.z;
        sc=1.2;
    }else{
        float a=r.x*TAU;
        float b=acos(2.*r.y-1.);
        vec3 v=vec3(sin(b)*cos(a),cos(b),sin(b)*sin(a));
        float cloud=f3(v*4.8+s*.7);
        p=v*(.66+.44*cloud+.19*r.z+.18*cos(a*11.+b*3.+T*3.));
        p.xy=R(s*.63)*p.xy;
        p.z+=2.67-.54*u;
        col=mix(ice,warm,ss(.33,.57,cloud));m=.15+.4*pow(o.x,12.);
        vec2 letters=texelFetch(targets,ivec2(id%512,(id/512)%512),0).zw;
        float k=ss(.03,.61,s)*ss(2.03,1.57,s);
        vec3 target=vec3(letters*1.44,1.);
        target.z+=(o.y-.5)*.055;
        target.xy+=vec2(.0,.029);
        p=mix(p,target,k);
        m=mix(m,.15+.06*o.z,k);
        col=mix(col,mix(ice,gold,ss(-.26,.26,letters.x)),k);
        if(id>349000)p=vec3((r.x-.5)*1.77,(r.y-.5),.43+r.z*2.6);
        sc=1.34;
    }
    float w=p.z;
    vec2 screen=p.xy*zoom/max(.015,w)+off;
    float pt=res.y/1080.*sc*2.26*clamp(1.28/w,.71,3.9);
    gl_Position=vec4(screen*2.*vec2(res.y/res.x,1.),0.,1.);
    if(w<.045)gl_Position.x=10.;
    gl_PointSize=clamp(pt,1.,23.);
    tint=col*m*min(1.,pt*pt)*(1.+lev*.37);
}
