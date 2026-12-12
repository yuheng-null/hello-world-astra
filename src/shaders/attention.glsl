// Schematic arcs between positions in a sequence.
vec3 scene(vec2 p){
    float t=T-558.;
    vec3 c=vec3(.003,.006,.023)+.416*stars(R(-t*.053)*p);
    if(cam==0){
        p.y-=.024;
        for(int i=0;i<13;i++){
            float j=float(i);
            float a=(j-6.)*.109;
            float b=.327;
            if(i==9)continue;
            float x=(p.x-a)/(b-a);
            if(x<.0||x>1.)continue;
            float y=pow(max(.001,4.*x*(1.-x)),.72)*(.063+.27*abs(a-b))+.027;
            float o=abs(p.y)-y;
            float selectA=float(i==1||i==0);
            float intensity=.069+.73*ss(.24,2.21,s)*selectA;
            float light=.37+2.9*bell((x-fract(.71*t+.127*j))*17.);
            vec3 tone=mix(ice,gold,selectA);
            c+=tone*intensity*light*gl(o,.0018)*ss(.0,.107,x)*ss(1.,.94,x);
        }
        c+=flare(p-vec2(.327,.0),gold,.864)*.29;
        c+=gl(p.y,.026)*ice*.009;
    }else{
        for(int i=0;i<9;i++){
            float j=float(i);
            float y=(abs(p.y)-.25)*42.+1.7*sin(p.x*4.+.7*t+j)-j;
            float x=(p.x-.12*sin(t+j*43.))*44.;
            float raw=n(vec2(floor(x)+j,floor(y)*21.+j*9.));
            float edge=gl(arc(x,1.)-.27,.041)*ss(.34,.02,arc(y,1.));
            c+=(mix(mint,ice,raw)*edge*.146*ss(.44,.97,raw)+.022*ice*gl(y,.16)*raw)*ss(.09,.36,abs(p.y));
        }
        c+=.023*mint*gl(p.y-.02,.067)*gl(p.x-.46,.34);
    }
    return c;
}
