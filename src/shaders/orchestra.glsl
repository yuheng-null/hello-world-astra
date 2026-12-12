// Four voices drawn at the exact subdivisions used by suite.py.
vec3 spectrum(float hue){
    return .018+.97*pow(.5+.5*cos(6.28318*(hue+vec3(.0,.304,.701))),vec3(2.24));
}
vec3 scene(vec2 p){
    float time=T-428.;
    float phase=fract(s*2.);
    float pulse=exp(-6.*phase);
    float eighth=fract(s*8.);
    float drum=(.34*pulse+.45*lev);
    vec3 c=vec3(.003,.004,.014);
    if(cam==0){
        vec2 b=p*(1.03-.076*drum);
        float theta=atan(b.y,b.x),r=length(b);
        float cone=r-.356-.032*drum-.008*sin(8.*theta+s*2.);
        float bands=(r-.11*phase)*9.09;
        float grid=arc(theta/TAU-s*.055,192.);
        float contour=gl(arc(bands,1.),.021);
        float ring=abs(cone);
        c+=ice*(.14*gl(ring,.039)+gl(ring,.002)*.82);
        c+=blue*(.45*contour+.13*gl(grid,.087))*ss(.17,.35,r);
        float spokes=ss(.13,.081,grid)*gl(r-.431-.021*sin(theta*28.+3.*s),.019);
        c+=mint*.28*spokes;
        c+=flare(vec2(ring,(theta-2.31)*.23),ice,.76)*drum;
        c+=.48*ice*gl(arc(r-.18*phase,5.55),.021)*ss(.22,.64,r);
        c+=.023*blue*gl(r-.344,.17);
    }
    if(cam==1){
        p=R(.11*sin(s*2.14))*p;
        for(int i=0;i<41;i++){
            float j=float(i);
            float k=(j-20.)*.05;
            float x=p.x+k*.086;
            float wave=sin(x*8.+k*2.+s*3.14)+.36*cos(11.6*x-k*4.-s*6.28);
            wave*=.2+.085*lev;
            float height=wave*(1.-.39*k*k)+.18*k;
            float d=p.y-height;
            float note=exp(-8.*fract(2.*(s-.123)+k*.25-.28*x));
            float ink=gl(d,.00133)+.087*gl(d,.009);
            c+=mix(vec3(.37,.024,1.),vec3(1.2,.025,.083),.5+.5*k)*ink*(.215+.615*note);
        }
        c+=gl(abs(p.y)-.39,.008)*.031*violet;
    }
    if(cam==2){
        float h=mod(floor(s*8.),4.);
        vec2 b=R(s*.34+.18*drum)*p;
        float theta=atan(b.y,b.x)/TAU;
        float r=length(b);
        float count=32.;
        for(int i=0;i<7;i++){
            float j=float(i);
            float a=theta+.03*j+.031*s+.0071*sin(j+4.8*s);
            float id=mod(floor(a*count),count);
            float lit=exp(-.72*(mod(floor(s*8.)-id,count)+eighth));
            float l=ss(.4,.33,arc(a+1./(2.*count),count));
            float d=r-.263-.068*j-.028*sin(id*5.+2.27*j-s*3.14)-.017*lit;
            float b1=box(vec2(d,arc(a-.5/count,count)*.162),vec2(.022,.066));
            float ink=gl(b1,.0018)+ss(.012,-.011,b1)*(.23+lit*2.);
            c+=spectrum(.19*j+.02*id+.12*s)*ink*(.49+lit*.6);
        }
        c+=mint*.18*gl(r-.28,.0064);
    }
    if(cam==3){
        float r=length(p),a=atan(p.y,p.x);
        float z=.205/max(.001,r);
        vec2 q=R(-s*.48)*p;
        for(int i=0;i<19;i++){
            float j=float(i);
            float g=j/19.;
            float arg=3.*a+g*TAU+.86*s;
            float f=.407+.213*sin(4.*a+g*3.+s*3.14)+.082*sin(11.*a-5.1*g+1.65*s);
            float d=r-f+.023*drum;
            float dots=ss(.26,.065,arc(a/TAU-.16*s+g*.23,151.));
            vec3 tint=spectrum(.03*s+g*.51+.21*sin(a*2.));
            c+=tint*(.67*gl(d,.0024)+dots*.38*gl(d,.007)+.031*gl(d,.021));
        }
        c+=gl(arc(a/TAU+.09*s,53.),.1)*ss(.34,.91,r)*ice*.117;
        c+=.23*stars(q*.88+vec2(.0,s*.017));
    }
    c*=.26+.74*ss(.137,.397,length(p));
    return c*(.75+.46*lev+.27*beat);
}
