vec3 scene(vec2 p){
    float r=length(p);
    float ti=s;
    float a=atan(p.y,p.x);
    vec3 col=vec3(.00065,.0018,.004)*(.2+1.1*bell(r*3.));
    float t1=cam==0?s-2.:s;
    float t2=t1-1.;
    float v=0.;
    if(cam==0 || cam==2){
        for(int i=0;i<2;i++){
            float d=i==0?t1:t2;
            if(d>=0.){
                float l=r-.235*pow(d,.73);
                float g=exp(-d*.99);
                col+=mix(ice,gold,float(i))*(g*(.6*gl(l,.00125)+.074*gl(l,.008))+.028*gl(l,.035)*g);
                col+=(i==0?ice:warm)*g*gl(l,.002)*step(.46,fract(a*31.831));
                v+=3.5*exp(-d*5.5);
            }
        }
        if(cam==2)v+=2.*ss(2.,4.,s);
        float life=cam==0?ss(.0,.65,s):1.;
        float size=.024+.013*v;
        col+=life*vec3(.68,.87,1.)*(.28+.7*sq(cos(T*PI))+v)*ss(.001,0.,box(p,vec2(.0023,size)));
        col+=life*flare(p,ice,.29)*(.55+v);
        if(cam==0){
            col+=stars(p*.61)*ss(3.,8.,s)*.4;
            col+=.12*ice*gl(r-.29,.001)*ss(5.,8.,s)*step(.37,fract(a*60./TAU+.15));
        }
        if(cam==2)col+=flare(p,vec3(1.),.8)*sq(ss(3.35,4.,s))*7.;
    }else if(cam==1){
        p.x-=.28;
        float k=exp(-s*1.4);
        for(int i=-12;i<=12;i++){
            float f=float(i),d=p.y-f*.041;
            col+=gl(p.x,.0012)*gl(d,.0015)*ice*2.*ss(1.+abs(f)*.28,.3,s);
        }
        col+=ice*gl(p.x,.0009)*exp(-abs(p.y)*5.)*(.12+2.*k);
        col+=flare(p,warm,.4)*(.5+.12*beat);
        col+=stars(p*.8+T*.001)*.09;
    }else{
        col+=stars(p)*ss(0.,4.,s)*.22;
        col+=.12*blue*bell(r*3.);
    }
    return col;
}
