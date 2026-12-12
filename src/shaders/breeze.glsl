// Landscape in carbon black and cinnabar. Silhouettes share a coordinate system
// with their reflections, but the cloud banks and the foliage move separately.
const vec3 dye=vec3(.006,.009,.012);
const vec3 seal=vec3(.62,.021,.006);
float stroke(vec2 p,vec2 a,vec2 b,float w){
    vec2 v=b-a,d=p-a;
    return ss(w+.00073,w-.00057,length(d-v*sat(dot(d,v)/dot(v,v))));
}
float pine(vec2 p,float id,float aa,float gust){
    if(p.y<-.08||p.y>1.03||abs(p.x)>.595)return .0;
    p.x+=p.y*p.y*(gust+.064*sin(id))+.014*sin(p.y*8.+id);
    float trunk=ss(.015*(1.-.84*p.y)+aa,.0,abs(p.x));
    float ax=abs(p.x);
    float fuzz=n(p*vec2(44.,65.)+id);
    float branch=p.y+ax*(.48+.14*sin(id+8.*p.y))-.075*fuzz+.034*sin(id)*ax;
    float j=floor(branch*9.);
    float a=h2(vec2(j*(p.x<.0?-1.:1.),id));
    float b=fract(branch*9.)-.43;
    float wav=.47+.29*sin(id+ax*73.)+.22*n(p*154.);
    float width=max(.0,(1.03-p.y)*(.118+.128*a)+.073*(wav-.32)+.051*(fuzz-.46));
    float crown=ss(width+aa,width-aa,ax)*ss(.116,.28,p.y);
    float needles=ss(.534+aa,.29,abs(b-.12*a)+ax*.87-.34*fuzz+.16*n(p*154.));
    return max(trunk,crown*needles);
}
float ridge(float x,float j){
    float q=x+.133*j;
    float main=.4*bell((q-.08-.13*j)*4.6)+.23*bell((q+.25-.186*j)*7.3)+.13*bell((q-.56-.14*j)*8.3);
    float f=0.,w=.28,z=4.83;
    for(int i=0;i<6;i++){
        f+=w*abs(n(vec2(z*q,5.5*j+78.))-.56);
        z*=2.22;w*=.577;
    }
    float value=-.146+.72*main-.047*j+f;
    if(cam==0)value+=.09*bell((x-.22)*3.4)-.15*bell((x+.57)*4.);
    if(cam==1)value+=.11*sin(x*4.7+.7)+.11;
    if(cam==2)value=.73*value+.16*abs(x)-.092*bell(x*4.);
    return value;
}
vec3 landscape(vec2 p,float t,vec3 paper){
    vec2 uv=p;
    float magn=cam==0?1.04-.094*u:cam==1?.74-u*.049:1.27+u*.15;
    p*=magn;
    float sx=cam==0?-.095:cam==1?-.55:.37;
    float sy=cam==2?.182:.263;
    float r=cam==0?.084:cam==1?.139:.113;
    vec2 sun=p-vec2(sx,sy+.027*u);
    vec3 col=mix(paper,seal*(.88+.26*f2(sun*51.)),ss(r+.001,r-.001,length(sun)));
    float cloud=.53*f2(p*vec2(1.74,21.)+vec2(t*.09,2.))+.47*f2(p*vec2(4.,12.)+vec2(t*.083,1.));
    col=mix(col,paper,ss(.6,.8,cloud)*.85);
    vec2 imperfection=(vec2(n(469.*p),n(371.*p+12.))-.5)*.004;
    vec2 pb=p+imperfection;
    for(int i=0;i<5;i++){
        float j=float(i);
        float motion=cam==1?.49:cam==0?.091:.065;
        float x=pb.x+(u-.4)*motion*(.22+.11*j*j)+.093*cos(4.*j);
        float a=ridge(x,j),d=pb.y-a;
        if(d>.03)continue;
        vec2 v=vec2(x-.26*pb.y,pb.y);
        float detail=f2(v*vec2(12.,1.7)+4.52*j+.54*f2(v*9.3));
        float tooth=f2(v*vec2(39.,15.)+detail*3.6);
        float chalk=ss(.42,.89,detail*.66+tooth*.28+.27*cloud);
        float ink=ss(.001+.004*tooth,-.001,d+.002*chalk);
        float dry=.125+.112*j+.31*chalk+.098*tooth+.051*detail;
        float fade=ss(-.316,-.011,d+.19*(cloud-.53));
        float dark=clamp(dry*(.56+.44*fade),0.,.978);
        vec3 wash=paper*pow(1.-dark,2.34)+dye;
        float hedge=ss(.006+.022*pow(n(vec2(x*260.,j)),3.),.0,d)*float(i>=2);
        col=mix(col,wash,max(ink,hedge*.86));
        float fog=ss(-.02,-.18,d-.01)*ss(.17,.58,cloud)*.44;
        float mist=bell((p.y-.066+.069*j+.079*(cloud-.54))*(12.+2.2*j));
        col=mix(col,paper,.75*sat(fog+mist*.82));
    }
    return col;
}
float trees(vec2 p,float j){
    float x=p.x+(u-.5)*(.069+.08*j)*(cam==1?2.85:.67);
    float base=-.327-.074*j+.093*sin(4.*x+j*2.)+.062*sin(6.3*x+j);
    base+=.065*f2(vec2(x*9.,j*11.))+.007*n(vec2(x*221.,j));
    if(cam==1)base+=.17;
    if(cam==2)base-=.187;
    float y=p.y-base;
    if(y<=0.)return 1.;
    float scale=(.013+.016*j)*(cam==1?1.7:.87);
    if(y>scale*8.)return .0;
    float mask=0.;
    float id=floor(x/scale);
    for(int i=-2;i<=2;i++){
        float k=id+float(i);
        float num=k+111.14*j;
        vec3 rn=hash3(vec3(k,j,8.));
        float ix=(k+.5+.57*(rn.y-.5))*scale;
        float size=scale*(2.8+4.82*rn.x);
        float gust=.15*ss(8.,10.,T-376.)*(.66+.34*sin((T-376.)*1.94+ix*8.+rn.z));
        vec2 q=vec2(x-ix,y+.36*scale+(x-ix)*(.372*cos(4.*x+j*2.)+.367*cos(6.3*x+j)))/size;
        mask=max(mask,pine(q,num,.00074/size,gust));
    }
    return mask;
}
float birds(vec2 p,float t){
    float c=.0;
    for(int i=0;i<11;i++){
        float j=float(i);
        float k=h(j+56.);
        vec2 q=p-vec2(-.94+.193*t-.071*j,.246+.061*sin(t*.61+j*.16)+.037*cos(j*2.1)-.008*j);
        float size=.012+.022*k;
        q/=size;
        if(abs(q.x)>1.14||abs(q.y)>.89)continue;
        float wing=.59*sin(t*(4.6+k*1.7)+j*11.);
        q.x=abs(q.x);
        float lineY=q.x*wing+.113*sin(4.4*q.x);
        float width=.024+.07*ss(1.,.0,q.x);
        c=max(c,ss(width+.034,width-.031,abs(q.y-lineY))*ss(1.08,.96,q.x));
    }
    return c;
}
vec3 scene(vec2 p){
    float t=T-376.;
    float pulp=f2(p*49.)*.124+n(p*765.)*.19+n(p*vec2(540.,144.))*.124;
    vec3 paper=vec3(1.,.857,.696)*(.745+pulp);
    vec2 q=p;
    float ripple=.42*n(p*vec2(17.,219.)+vec2(s*.51,s*.83))+.58*n(p*vec2(28.,436.)+vec2(s*.14,-.96*s));
    float lineY=-.109;
    bool wet=cam==2&&p.y<lineY;
    if(wet){
        q.y=lineY+(lineY-p.y)*.9;
        q+=vec2(.18,.072)*(ripple-.5)*ss(.0,.28,lineY-p.y);
    }
    vec3 col=landscape(q,t,paper);
    for(int i=0;i<3;i++){
        float f=float(i);
        float a=trees(q,f);
        vec3 treeColour=dye*(.64+.55*n(q*87.))+paper*(.075-.035*f);
        col=mix(col,treeColour,a);
        if(i<2)col=mix(col,paper,.25*ss(.0,-.41,q.y+.086*sin(q.x*6.5+f)+.04*sin(t*.56+q.x*11.)));
    }
    if(!wet)col=mix(col,dye,birds(q,t)*.959);
    if(cam==1){
        for(int i=0;i<4;i++){
            float j=float(i);
            vec2 d=vec2(q.x+.26*s*(1.+.22*j),q.y-.057*sin(q.x*8.4+1.76*s+j)+.093*s);
            vec2 cell=d*(6.23+j*2.13);
            vec3 rn=hash3(vec3(floor(cell),j+86.));
            vec2 k=R(rn.x*5.+s*(1.+rn.y*3.2))*(fract(cell)-.5-(rn.xy-.5)*.75);
            float leaf=ss(.036,.016,length(k*vec2(1.,2.4)))*ss(.79,.875,rn.z);
            col=mix(col,seal*(1.+rn.y),leaf);
        }
    }
    if(wet){
        col=mix(col,paper,.213+.33*ripple);
        col=mix(col,paper,ss(.71,.89,ripple));
    }
    if(cam==2){
        vec2 k=p-vec2(-.251+.11*u,-.219+.004*sin(s*3.));
        float hull=ss(.009,.006,abs(k.y-1.84*k.x*k.x))*ss(.089,.083,abs(k.x));
        float figure=stroke(k,vec2(.023,.008),vec2(.018,.041),.006);
        figure=max(figure,ss(.006,.0045,length(k-vec2(.016,.046))));
        figure=max(figure,stroke(k,vec2(.008,.049),vec2(.025,.049),.002));
        figure=max(figure,stroke(k,vec2(-.018,-.036),vec2(.028,.077),.00089));
        float cabin=ss(.002,.0,box(k-vec2(-.029,.013),vec2(.022,.010)));
        cabin=max(cabin,ss(.003,.0,abs(k.y-.036+.351*abs(k.x+.029)))*ss(.032,.029,abs(k.x+.029)));
        col=mix(col,dye,max(hull,max(figure,cabin)));
        col=mix(col,seal,ss(.004,.003,length(k-vec2(-.004,.019))));
        col=mix(col,dye,.4*gl(k.y+.014,.0013)*bell(k.x*8.));
    }
    if(cam==0)col=mix(paper,col,ss(-.62,.32,s*.555-p.y-.43*f2(p*3.)));
    return col;
}
