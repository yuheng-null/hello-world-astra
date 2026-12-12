// A moving perforated paper tape curls through an endless archive.
vec3 scene(vec2 p){
    float t=s;
    float sw=cam==0?-1.:1.;
    vec3 c=vec3(.002,.004,.013);
    vec3 fg=cam==0?vec3(1.,.53,.22):vec3(.11,.68,1.);
    vec2 v=R(sw*(.15+.52*u+.31*sin(3.*u)))*p;
    float r=length(p);
    for(int i=0;i<11;i++){
        float f=float(i);
        float depth=fract((f-.93*sw*t)/11.);
        float z=1.01+6.*depth;
        vec2 q=R(.15*z*sw+sin(.8*t+.53*z)*.49)*v*z;
        float y=abs(q.y);
        float edge=abs(y-.677);
        float x=q.x+sw*t*1.76-.131*z;
        float k=ss(.271,.262,edge);
        float hole=ss(.029,.025,length(vec2((arc(x,12.)/12.),abs(edge-.187))));
        float val=n(vec2(floor(x*21.),floor(y*20.)+f*21.));
        float pin=ss(.016,.013,length(vec2(arc(x,21.)/21.,arc(y,20.)/20.)))*ss(.68,.72,val);
        float bit=ss(.14,.136,edge)*pin;
        float line=gl(edge-.268,.006)+gl(edge-.224,.0021);
        float fade=ss(1.01,1.63,z)*ss(7.,3.51,z);
        vec3 paper=vec3(.026,.019,.019)+fg*(.041+.35*bit+.34*hole+.46*line);
        if(cam==1)paper*=vec3(.27,.91,1.);
        c=mix(c,paper,k*fade);
    }
    c+=.011*fg*gl(r-.323,.21)+.094*fg*gl(v.y-.375,.0017);
    c+=stars(p+.013*t)*.46;
    c+=.09*fg*bell((p.y-.49+.97*fract(t*.397))*23.);
    return c;
}
