// Closed convex diamond. Trace transmission and internal reflections.
vec3 planeN[26];
float planeD[26];
void cut(int i,vec3 n,float size){planeN[i]=normalize(n);planeD[i]=size;}
vec3 chamber(vec3 v){
    float h=sin(7.*atan(v.x,v.z)+T*1.4);
    vec3 k=cam==0?ice:red;
    vec3 g=cam==0?violet:gold;
    return k*(.055+.14*h+.78*pow(abs(h),11.)+.78*gl(v.y-.36,.07))+
       g*(.16+.52*gl(v.y+.17,.072))+vec3(2.1)*ss(.87,.98,abs(v.y))+
       vec3(.78,.94,1.)*3.*gl(v.y-.45,.025)*ss(.2,.85,h);
}
vec3 scene(vec2 p){
    vec3 k=cam==0?ice:red;
    if(cam==0)p.x-=.329;
    else p.x+=.31*ss(.0,2.,s);
    vec3 bg=stars(p*.85+T*.003)*.49+vec3(.002,.003,.01);
    bg+=k*.064*bell(length(p)*3.2);
    float theta=.37*s;
    for(int j=0;j<8;j++){
        float a=float(j)*TAU/8.+theta;
        vec2 d=vec2(cos(a),sin(a));
        cut(j,vec3(d.x,.82,d.y),.77);
        cut(j+8,vec3(d.x,-.81,d.y),.66);
        d=R(.392699)*d;
        cut(j+16,vec3(d.x,.01,d.y),.85);
    }
    cut(24,vec3(0,1,0),.527);cut(25,vec3(0,-1,0),.76);
    vec3 ro=vec3(0,0,-(cam==0?2.85:cam==1?2.88:1.65)), rd=normalize(vec3(p,.89));
    mat2 spin=R(.66*sin(s*.8)+.46);
    rd.xy=R(theta)*rd.xy;
    ro.yz=spin*ro.yz;rd.yz=spin*rd.yz;
    vec3 col=vec3(.0);
    float weight=1.;
    for(int i=0;i<7;i++){
        float dt=400.,near=-400.,sec=-400.;
        vec3 norm=vec3(0.),farN=vec3(0.);
        for(int j=0;j<26;j++){
            vec3 n=planeN[j];
            float g=dot(n,rd);
            float t=(planeD[j]-dot(n,ro))/g;
            if(g<.0){
                if(t>near){norm=n;sec=near;near=t;}else sec=max(sec,t);
            }else if(t<dt){dt=t;farN=-n;}
        }
        if(near>dt || dt<.0)return bg;
        if(i!=0)norm=farN;
        float v=i==0?near:dt;
        vec3 point=ro+rd*v;
        vec3 reflected=reflect(rd,norm);
        vec3 transmitted=refract(rd,norm,i==0?.62:1.61);
        float f=.058+.942*pow(1.-abs(dot(rd,norm)),5.);
        if(i==0){
            col+=max(vec3(.0),chamber(reflected))*f+vec3(.74)*gl(near-sec,.008);
            weight*=1.-f;
            rd=transmitted;
        }else{
            float pass=dot(transmitted,transmitted)>.1?1.-f:.0;
            col+=weight*(pass*chamber(transmitted)+.017*k+.02*chamber(reflected));
            weight*=.89*(1.-pass);
            rd=reflected;
        }
        if(weight<.009)break;
        ro=point+rd*.0003;
    }
    return max(vec3(.0),col*.72)+bg*.12;
}
