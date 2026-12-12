// Final convergence. The hand of the clock reaches the zenith just as all
// three layers of particles collapse. Ripples travel in opposite directions.
vec3 scene(vec2 p){
    float time=s;
    float r=length(p);
    float a=atan(p.y,p.x);
    float fall=ss(2.49,3.25,s);
    float kick=ss(3.17,4.04,s);
    float expand=ss(.0,1.74,s);
    float mark=ss(.4,1.87,s)*ss(3.13,2.63,s);
    float t=time*.67+fall*.74;
    float scale=.426+.35*(1.-expand)-fall*.402;
    vec3 c=stars(R(t*.074)*p)*.83;
    vec3 nebula=mix(vec3(.031,.24,1.),vec3(1.,.246,.051),ss(-.71,.62,p.x));
    vec3 tint=mix(ice,gold,ss(-.61,.61,p.x));
    float farstar=f3(vec3(p*3.,.24*s));
    float cloud=f3(vec3(R(.93*r-.31*t)*p*(10.+farstar*3.),.34*t));
    float edge=gl(r-scale,.091);
    c+=nebula*.087*pow(farstar*.67+.51*cloud,4.)*(.13+.87*edge);
    c+=tint*.041*edge*gl(r-scale,.058);
    for(int i=0;i<4;i++){
        float f=float(i);
        float phase=a/TAU+.044*s*mod(f,2.)-.143*f;
        float v=r-scale+.011*f;
        float teeth=gl(arc(phase,15.*(f+1.)),.046);
        float wider=ss(.14,.094,arc(phase,3.+f));
        c+=mix(ice,gold,mod(f,2.))*(.16+.21*teeth)*gl(v,.00079)*(.31+.69*wider)*mark;
    }
    float teeth=ss(.095,.019,arc(a/TAU,60.));
    float bars=ss(.096,.031,arc(a/TAU,12.));
    float rim=abs(r-scale-.012);
    c+=tint*(.091+.53*teeth)*ss(.019,.011,rim)*mark*(.46+bars);
    c+=tint*.19*gl(r-scale,.0012)*mark;
    vec2 weight=R((s-3.237)*TAU*.25-PI*.5)*p;
    c+=mix(ice,gold,expand)*.57*gl(weight.y,.0013)*ss(.26,.37,weight.x)*ss(.53,.47,weight.x)*mark;
    c+=flare(weight-vec2(scale,.0),gold,.71)*mark;
    float impulse=bell((s-3.237)*11.);
    float streams=n(vec2(a*334.,s*.82));
    c+=.21*gold*gl(r-.019,.168)*(1.-expand+fall)*ss(4.,3.32,s);
    c+=flare(p,gold,1.38)*(1.1+impulse*38.)*(1.-mark);
    c+=vec3(1.,.39,.106)*gl(p.y,.0012+.008*impulse)*gl(p.x,.59)*impulse*3.;
    c+=ice*.29*gl(r-1.41*kick,.029)*ss(.0,.073,kick);
    c+=gold*.56*gl(r-1.09*kick,.0031)*ss(.0,.061,kick);
    c+=pow(streams,8.)*mix(gold,ice,kick)*ss(.0,.37,kick)*ss(.1,.57,r)*.88;
    c*=1.-.52*mark*ss(.24,.08,abs(p.y));
    return c;
}
