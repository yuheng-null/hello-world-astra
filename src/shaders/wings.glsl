// A blue morpho constructed with two articulated pairs of notched wings.
float edgeWing(vec2 p,out float r,out float a){
    vec2 f=R(-.604)*(p-vec2(.242,.105));
    f.y+=.13*sq(f.x*3.)-.023;
    f.y/=max(.67,1.1+.7*f.x);
    vec2 b=R(.637)*(p-vec2(.161,-.156));
    b.y+=.018*cos(b.x*16.8);
    float front=length(f*vec2(2.824,5.04));
    float back=length(b*vec2(4.025,5.03));
    bool top=p.y>-.136*p.x||back>1.04;
    r=top?front:back;
    a=atan(p.y+.021,p.x);
    if(front>1.&&back<front)r=back;
    if(back>1.&&front<back)r=front;
    float waved=(top?.013:.027)*sin(37.*a)+.012*sin(61.*a+2.);
    r+=waved*ss(.53,.98,r);
    return r;
}
vec3 wing(vec2 p,float angle,float layer){
    float r,a;
    edgeWing(p,r,a);
    float l=length(p);
    float vein=(a+.16*sin(l*6.8+a)+.058*cos(7.*a+l*6.1))*5.6;
    float primary=arc(vein,1.);
    float fine=n(vec2(vein*72.,l*862.));
    float fibers=ss(.024,.073,primary)*(.66+.58*fine);
    float specks=ss(.094,.034,abs(r-.927))*ss(.241,.465,primary)*ss(.09,.5,n(p*81.));
    vec3 shell=vec3(.004,.008,.019);
    float stripeA=.5+.5*cos(13.*l+2.6*a+angle*3.);
    vec3 color=mix(vec3(.026,.071,.71),vec3(.021,.581,.96),stripeA);
    color=mix(color,vec3(.112,.046,.41),ss(.4,.1,l));
    float veins=ss(.014,.002,abs(p.y+.136*p.x));
    float bars=ss(.056,.0,abs(r-.72+.046*cos(12.6*vein)));
    color*=.57+.63*sat(.6+angle*.5);
    color*=ss(.913,.747,r)*ss(.03,.227,l)*fibers*(1.-.96*veins)*(.99-.441*bars);
    color+=shell+specks*vec3(.85,.67,.41);
    color+=.44*ice*gl(r-.995,.006);
    color+=.56*ice*gl(primary,.012)*ss(.94,.68,r)*ss(.31,.57,l);
    if(layer==1.)color=ice*(gl(r-.96,.023)+.45*gl(primary,.071)+.03);
    if(layer==2.)color=mix(warm,ice,ss(.031,.66,color.g))*(.075+.471*ss(.0,.342,color.g));
    if(layer==3.)color=mix(mint,violet,ss(.0,.53,l))*(.072+.5*ss(.62,.82,h2(floor(p*29.))));
    return color;
}
vec3 scene(vec2 p){
    float t=T-540.;
    vec2 q=p;
    vec3 c=.45*stars(R(.036*t)*p*.75)+vec3(.002,.001,.014);
    if(cam==0){
        q-=vec2(.313,.017);
        q=R(-.19+.39*u)*q;
        c+=.071*blue*gl(length(q),.34);
        c+=.44*flare(q-vec2(.44,.16),ice,.771);
    }else q=R(.15*sin(s*.73))*(p-vec2(.0,.015));
    int count=cam==0?1:4;
    for(int i=3;i>=0;i--){
        if(i>=count)continue;
        float j=float(i);
        float mode=cam==1?ss(.0,2.2,s):0.;
        float perspective=1.-.15*mode*j;
        vec2 x=q-vec2(.412*mode*(j-1.5),mode*(j-1.5)*.069);
        x.x/=1.-.6*mode;
        x.y+=x.x*.21*mode;
        x*=1.24/perspective;
        float frame=box(x,vec2(.606,.476));
        if(cam==1){
            c=mix(c,vec3(.001,.006,.023),ss(.0,-.025,frame)*.79);
            c+=ice*.32*gl(frame,.004);
            c+=.025*mint*ss(.0,-.03,frame)*ss(.073,.0,min(arc(x.x,24.),arc(x.y,24.)));
        }
        if(frame>.027)continue;
        x.x=abs(x.x);
        float angle=(.55+.487*sin((t+.166*j)*5.16+.36*sin(t*2.4)))*(1.-.83*mode);
        x.x/=max(.33,cos(angle));
        x.y+=x.x*.13*sin(angle);
        float r,a;
        edgeWing(x,r,a);
        if(r<1.021)c=mix(c,wing(x,angle,j),ss(1.01,.994,r));
        float body=length(vec2(x.x*.94,x.y*.161))-.025;
        float antenna=abs(x.x-.078*pow(sat((x.y-.121)*6.1),2.));
        float line=ss(.297,.279,x.y)*ss(.0036,.0,antenna)*ss(.071,.157,x.y);
        c=mix(c,vec3(.003,.004,.009)+.06*ice*gl(x.x,.004),max(ss(.002,-.0007,body),line));
        c+=.22*ice*gl(body,.00124)+.317*ice*gl(length(x-vec2(.078,.286)),.003);
    }
    return c;
}
