vec3 scene(vec2 p){
    float life=cam==0?s:cam==1?s+1.:s*1.34;
    float t=life*4.;
    vec2 bend=vec2(.18*sin(s*1.9),.11*cos(s*2.9));
    vec3 c=vec3(.001,.004,.012);
    for(int i=30;i>0;i--){
        float z=float(i)-fract(t);
        float j=float(i)+floor(t);
        vec2 ctr=bend*ss(.0,11.,z);
        vec2 q=R(.139*j+.51*s)*(p-ctr)*(.53*z);
        float a=atan(q.y,q.x);
        float sides=cam==0?6.:cam==1?4.:12.;
        float b=TAU/sides;
        float d=length(q)*cos(mod(a+.5*b,b)-.5*b);
        float dist=abs(d-1.);
        float factor=ss(.1,1.,z)*exp(-.084*z);
        vec3 k=cam==0?mix(ice,blue,h(j)):cam==1?mix(red,warm,h(j)):mix(violet,ice,h(j));
        if(i%6==0 && cam==2)k=mix(k,ice,.3);
        if(mod(j,6.)==1.)k=vec3(1.,.81,.52);
        float x=arc(a/TAU,sides);
        float bars=ss(.5,.15,x);
        float shell=gl(dist,.013)*(.29+.64*bars);
        shell+=gl(dist-.065,.004)*.47+gl(dist-.116,.006)*.42*step(.35,x);
        shell+=ss(.063,.0,dist)*ss(.47,.49,x)*2.;
        shell+=.49*gl(dist,.097)*ss(.4,.24,arc(a/TAU,sides*18.));
        c+=k*shell*factor;
        c+=factor*k*gl(dist,.024)*ss(.09,.015,arc(a/TAU,sides))*.81;
    }
    c+=flare(p-bend,ice,1.42)*.73;
    return c*(.61+.14*lev);
}
