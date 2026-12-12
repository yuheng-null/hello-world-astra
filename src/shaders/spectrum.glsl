// A cut through a travelling surface. The centre section and the oscillator
// share a wavetable, including the damping of the upper partials over time.
uniform sampler2D waveform;
float waveAt(float phase,float page){
    return textureLod(waveform,vec2(phase+.5/4096.,(page*256.+.5)/257.),.0).r;
}
vec3 scene(vec2 p){
    float cut=ss(1.83,5.6,s),lift=ss(5.2,9.,s);
    float tide=1.-ss(8.3,11.,s);
    float exposure=ss(.81,4.4,s);
    float page=sat((s-7.15)/3.16);
    float period=4.86+1.21*sin(.66*s)*tide-.84*page;
    float roll=ss(.85,3.89,s)*(.246*cos((s-4.)*.96))*ss(9.48,6.,s);
    vec2 q=R(roll)*p;
    vec3 background=vec3(.001,.002,.009);
    background+=.014*ice*gl(q.y,.254)*gl(q.x,.71);
    background+=stars(R(.031*s)*p+vec2(.016*s,.0))*.41;
    vec2 cell=abs(fract(q*vec2(period*4.,12.)+.5)-.5);
    background+=.019*mix(ice,blue,sat(4.*length(q)))*gl(min(cell.x,cell.y),.027);
    float midweight=ss(.63,.24,abs(p.y));
    background+=.23*gl(q.y,.00087)*ice*midweight;
    float object=length(q-vec2(.246,.178));
    background+=mix(warm,ice,.24)*gl(object-.205,.001)*.27*ss(5.96,3.15,s);
    background+=.15*ice*gl(length(R(.39)*(p-vec2(.25,.18))*vec2(1.,4.18))-.35,.0017)*ss(5.82,3.88,s);
    vec3 col=background;
    if(s<5.65)col=mix(seaScene(p),background,cut);
    if(s<.802)return col;
    float travel=-.41*s+.39*sin(s*.8);

    float scan=mix(1.44,.0,ss(3.25,5.68,s));
    float y0=mix(-.246,.0,ss(2.12,5.43,s));
    vec3 glowY=mix(ice,vec3(.61,.46,1.34),ss(.0,5.3,s));
    // Front to back projective displacement of 73 independent cross sections.
    // The grid disappears in two directions from the middle, leaving one edge.
    int steps=int(36.*(1.-ss(7.06,9.54,s)));
    for(int j=-steps;j<=steps;j++){
        float a=float(j);
        float f=a/36.;
        float height=mix(.155,.228+sin(.84*s)*.061,cut);
        float thickness=.15+.774*cut;
        float z=1.-f*.4*thickness;
        float x=q.x*z+.093*f*tide;
        float move=travel+f*(1.14+.55*cos(.71*s));
        float theta=x*period+move+.29*f*sin(3.*x+s*.83);
        float side=ss(1.18,.35,abs(q.x));
        float amp=(.037+.057*cut+.068*lift)*(.69+.31*side);
        float h=waveAt(theta,page);
        float start=y0+f*height;
        float y=start+h*amp/z;
        float d=q.y-y;
        float deriv=(waveAt(theta+.003,page)-h)*amp*period/.003;
        d/=sqrt(1.+deriv*deriv);
        vec3 dye=mix(glowY,mint,ss(-.74,.81,f+sin(x*2.+.71*s)*.461));
        float weight=gl(f-scan,.024)*.64;
        float edge=ss(1.03,.733,abs(f))*ss(float(steps)+1.36,float(steps)-2.,abs(a));
        if(j==0)edge=1.;
        float tick=gl(arc(1.5*x+.25*f-1.46*s,8.),.029);
        float smoothL=.047+(.06+.124*tick)*(h*.5+.5);
        float wire=gl(d,.00092)*smoothL+gl(d,.0048)*.008;
        float disappear=ss(1.1,.08,lift)*(1.-ss(6.89,8.74,s));
        float wavelet=(.75+.24*sin(.34*a+6.28*s))*disappear;
        vec3 rope=wire*dye*wavelet;
        float weight0=weight;
        if(j==0)weight0=max(weight0,ss(5.52,6.,s));
        vec3 pick=mix(vec3(1.31,.45,.174),mix(ice,vec3(1.33,.69,.24),ss(-.37,.49,p.x)),page);
        float bright=gl(d,.0014)*1.76+.138*gl(d,.0074)+.031*gl(d,.022);
        rope+=bright*pick*weight0;
        float visibility=ss(.91,.117,abs(p.x))*edge;
        col+=rope*exposure*visibility;
        col+=gl(d,.003)*.031*ice*tick*visibility*exposure*disappear;
    }
    float cx=-.82+1.64*fract(s*.246+.08);
    float amp=.161*(.69+.31*ss(1.18,.35,abs(cx)));
    float cy=waveAt(cx*period+travel,page)*amp;
    col+=flare(q-vec2(cx,cy),gold,.87)*ss(8.72,10.52,s)*ss(.91,.7,abs(cx));
    float hq=q.y-y0;
    col+=.048*ice*ss(4.,6.3,s)*ss(10.,8.14,s)*ss(.03,.0,arc(q.x,24.))*gl(hq,.0026);
    return col;
}
