// Composite of a curved phosphor screen, its molded case and function keys.
vec3 scene(vec2 p){
    vec2 q=p;
    float time=T-516.;
    vec3 tube=vec3(.047,1.,.395);
    if(cam==0){
        q.x-=.317;
        q.y-=.027;
        q*=1.-.075*u;
    }else{
        q=R(.018-.033*u)*p*(.49-.073*u);
    }
    vec2 b=q*(1.+.336*dot(q,q));
    vec3 c=vec3(.001,.003,.004)+.014*tube*bell(length(p)*1.61);
    float frame=box(q,vec2(.45,.375))-.023;
    float map=box(b,vec2(.339,.256))-.069;
    float scale=ss(.0015,-.0015,map);
    if(frame<.0){
        float dust=n(q*964.)-.5;
        c=vec3(.134,.116,.083)*(.47+.28*sin(9.1*q.x)+.22*dust+.27*ss(-.15,.37,q.y));
        c*=1.-.54*gl(frame+.037,.003);
        c+=vec3(.114,.089,.068)*gl(frame+.007,.004);
        c*=.14+.86*ss(.061,.096,map);
        c+=vec3(.64,.47,.26)*.146*gl(map-.026,.007);
        float band=box(q-vec2(.0,-.354),vec2(.378,.029));
        if(band<.0){
            c*=.48;
            if(q.x<.18)c*=.32+.68*ss(.17,.21,arc(q.x,75.));
            else{
                float button=box(q-vec2(.269,-.354),vec2(.049,.015));
                c+=vec3(.431,.273,.119)*ss(.001,-.001,button);
                c+=tube*.92*gl(length(q-vec2(.351,-.354)),.006);
            }
        }
    }
    vec3 green=vec3(.002,.012,.008)+tube*(.058*bell(length(q)*3.54)+.063*gl(map+.029,.019));
    green+=tube*.035*gl(b.y-.365+.73*fract(time*.46),.041);
    green*=.83+.18*cos(q.y*1608.);
    green*=.46+.54*ss(.0,-.062,map);
    c=mix(c,green,scale);
    c+=vec3(.43,.69,.61)*.11*gl(b.x-.263+.32*q.y,.062)*ss(.032,-.051,map);
    if(cam==1){
        c+=tube*.054*gl(p.y-.057,.11);
        float field=abs(arc(p.y,157.)-.27);
        c*=.71+.29*ss(.0,.23,field);
        c+=tube*.029*gl(arc(p.x,186.),.064);
    }
    return c;
}
