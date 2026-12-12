vec3 scene(vec2 p){
    float z=cam==0?.392+.21*exp(-s*.82)+.3*pow(u,6.):.41+.25*u;
    vec2 q=p/z;
    if(cam==0)q.x+=.50*ss(.0,2.2,s)-.50*ss(4.5,6.,s);
    else q=R(u*2.)*q;
    float t=T*.28;
    float r=length(q),a=atan(q.y,q.x);
    vec2 v=q/(.0001+r);
    float pupil=.355+.032*sin(2.*s)-.051*lev+.2*pow(u,12.);
    float l=(r-pupil)/(1.-pupil);
    vec3 base=vec3(v*6.,t);
    float k=n3(base+vec3(.1*l,0.,0.));
    float l2=l+.18*k;
    float w=f3(vec3(v*29.+l2*2.,l*3.+t));
    vec2 dir=R(.065*w+.062*k+.027*sin(l*9.+w*4.))*v;
    float lines=f3(vec3(dir*89.,l*2.3+t));
    float f=n3(vec3(dir*235.+lines*5.,l*4.2+t));
    float thread=pow(.45*lines+.46*w+.28*f,3.);
    vec3 hue=mix(blue,mint,k*.8)*.85;
    hue=mix(hue,gold,ss(.6,.05,l2+.37*w-.23));
    if(cam==1)hue=mix(violet,warm,k);
    float luma=(.8*ss(.02,.19,l)*ss(1.01,.55,l)+.07);
    vec3 col=thread*luma*hue*(.23+1.7*sq(abs(sin(2.1*a+t))));
    col+=hue*gl(l2-.19-w*.14,.027)*(.18+lines*.3);
    col*=ss(1.03,.94,r)*ss(-.02,.04,l);
    col+=ice*.12*gl(r-1.,.015)*w;
    col+=vec3(.01,.032,.077)*gl(r-1.,.21);
    col+=mix(ice,gold,k)*pow(lines*1.4,5.)*ss(.98,.88,r)*ss(0.,.1,l)*.072;
    col+=.64*gold*gl(r-pupil,.004);
    col+=stars(q*.43)*ss(.33,.18,r)*.35;
    col+=vec3(.003,.008,.015)*ss(pupil,pupil-.2,r);
    for(int i=0;i<5;i++){
        float j=float(i);
        float b=a/TAU+t*.033*(mod(j,2.)-.4)+j;
        float d=r-pupil-.036*j+.087;
        float cuts=ss(.115,.135,arc(b,4.+j*2.));
        col+=mix(ice,vec3(1.),.41)*(.22*gl(d,.0017)*cuts+.24*ss(.055,.015,arc(b,64.+16.*j))*ss(.011,.006,abs(d)));
    }
    vec2 refl=R(-.4)*(q-vec2(-.29+.13*u,.37));
    col+=vec3(.79,.89,1.)*.42*ss(.02,-.02,box(refl,vec2(.083,.023)))*(.5+.5*ss(0.,.08,arc(refl.x,28.)));
    col+=vec3(.3,.55,.8)*.16*bell(length(refl)*6.);
    col+=flare(refl-vec2(.12,.002),ice,.45)*.68;
    col+=.35*ice*gl(r-.87,.003)*ss(.4,.1,arc(a/TAU+t*.015,3.));
    col+=vec3(.009,.017,.04)*bell((r-.92)*3.)*ss(.1,.65,q.y);
    return col;
}
