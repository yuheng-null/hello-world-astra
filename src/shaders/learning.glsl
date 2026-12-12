// Projection of a stack of neuron planes, with a forward signal and an
// opposing error signal. Direction is encoded by color and by moving heads.
vec2 node(int k,int j){
    float l=float(k),idx=float(j);
    float t=T-524.;
    vec3 p=vec3((l-2.5)*.79,(mod(idx,4.)-1.5)*.445,(floor(idx/4.)-.5)*.76);
    p.y+=.036*sin(t+idx*4.+l);
    p.yz=R(.51*sin(.89*t+l*.31)+.43)*p.yz;
    p.xz=R(cam==0?.54-.31*u:-.69+.53*u)*p.xz;
    p.xy=R(.161*sin(.71*t))*p.xy;
    return p.xy*(.32/(1.+p.z*.12))+vec2(cam==0?.312:.0,cam==0?.0:.058);
}
vec3 scene(vec2 p){
    vec3 fg=cam==0?mint:warm;
    vec3 c=vec3(.003,.006,.024)+.17*stars(p+vec2(.0,T*.009));
    float signal=fract(s*.5)*7.-.37;
    if(cam==1)signal=5.5-signal;
    for(int k=0;k<6;k++){
        float i=float(k);
        for(int j=0;j<8;j++){
            vec2 a=node(k,j);
            if(length(p-a)<.14){
                float r=length(p-a);
                float light=.22+bell((signal-i)*2.62);
                c+=fg*light*(gl(r-.014,.00186)+.58*gl(r,.018));
                c+=vec3(2.)*light*gl(r,.0046);
            }
            if(k==5||abs(p.x-a.x)>.54)continue;
            for(int n=0;n<4;n++){
                vec2 b=node(k+1,(n*2+3*j)%8);
                vec2 v=b-a;
                float l=sat(dot(v,p-a)/dot(v,v));
                float d=length(p-a-l*v);
                if(d>.039)continue;
                float w=.074+.29*h2(vec2(17*k+j,n));
                float wave=signal-(i+l);
                float hot=bell(wave*7.);
                c+=ice*w*gl(d,.00089)*.63;
                c+=fg*gl(d,.0017)*hot*(.86+w);
                c+=vec3(.87,.91,.99)*bell(wave*37.)*gl(d,.0029);
            }
        }
    }
    return c*(.83+.36*lev);
}
