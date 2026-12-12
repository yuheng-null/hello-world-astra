vec3 scene(vec2 p){
    vec3 c=vec3(.0015,.003,.007)+.007*ice*bell(p.y*4.);
    if(cam==3)return c*.4+stars(p*.72)*.3;
    if(cam==0){
        float w=ss(.0,.66,s);
        float a=.14*w*(.89+.11*lev);
        float amp=a*ss(.95,.36,abs(p.x));
        float phase=p.x*21.-T*5.;
        float d=p.y+.074-amp*sin(phase);
        float v=d/sqrt(1.+sq(amp*21.*cos(phase)));
        float grid=ss(.035,0.,arc(p.x,11.))+ss(.035,.0,arc(p.y+.074,11.));
        c+=.16*gl(p.y+.074,.0009)*ice+grid*ice*.013*ss(.48,.05,abs(p.y+.074));
        c+=mix(ice,gold,ss(-.24,.47,p.x))*(gl(v,.00175)*1.8+.21*gl(v,.0075))*(.3+w);
        for(int j=1;j<15;j++){
            float i=float(j);float x=p.y+.074-amp*sin(phase+.113*i)*cos(.11*i+s*.83);
            c+=gl(x,.0016)*ice*(.015+.045*lev)*ss(2.,7.,s);
        }
        float ix=fract(.5+tanh(.17*(s-4.))*.79)*1.7-.85;
        c+=flare(vec2(p.x-ix,d),gold,.54)*.7;
    }else{
        c+=stars(p+T*.004)*.2;
        c+=.024*blue*bell((p.y+.066)*6.);
        if(cam==2)c+=gl(p.y-.064,.053)*gold*.055*ss(3.,8.,s);
    }
    return c;
}
