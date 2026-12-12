vec3 scene(vec2 p){
    vec2 q=p;
    q.x-=cam==0?-.14:cam==1?.255:cam==3?.275:0.;
    vec3 tint=cam==0?blue:cam==1?warm:cam==2?gold:cam==3?ice:cam==4?blue:violet;
    vec3 c=vec3(.001,.002,.005)+tint*bell(length(q)*2.)*.018;
    c+=stars(R(T*.025)*p*.72)*.52;
    c+=tint*.011*f2(p*3.+vec2(T*.09,T*.01))*ss(.7,.0,length(q));
    if(cam==3||cam==4){
        if(cam==4)q.x-=.275;
        float b=ss(.0,1.9,s);
        c+=.43*gold*gl(q.x,.00095)*(cam==3?b:1.)*ss(.51,.31,abs(q.y));
        for(int j=0;j<4;j++)c+=.025*ice*gl(abs(q.x)-.11*float(j),.0007);
        c+=flare(q,ice,.74)*.24;
    }
    if(cam==0||cam==1||cam>4)c+=flare(q,cam==0||cam==6?ice:gold,1.)*.29;
    return c;
}
