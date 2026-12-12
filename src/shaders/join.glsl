// After the scene's HDR grade the only things still to expose are the
// optical bridges and the titles. The clock is never displaced by a lens.
uniform sampler2D srcA,srcB;
uniform float blend,tau,period,edit;
uniform int style,axis;
in vec2 uv;
out vec4 frag;
const vec2 frameSize=vec2(1.777777778,1.);
vec3 from(vec2 p){return texture(srcB,.5+p/frameSize).rgb;}
vec3 to(vec2 p){return texture(srcA,.5+p/frameSize).rgb;}
vec3 spectral(vec2 p,vec2 v){
    return vec3(to(p-v).r,to(p).g,to(p+v).b);
}
float luminance(vec3 x){return dot(vec3(.2126,.7152,.0722),x);}
vec3 sprint(vec2 p){
    float q=edit-496.;
    float head=exp(-tau*16.);
    float tail=exp(-(period-tau)*15.);
    float power=(head+.71*tail);
    float accent=exp(-mod(q+.0001,.5)*11.);
    float side=(axis%2==0?-1.:1.);
    vec2 centre=vec2(0.);
    float r=length(p);
    float movement=ss(.08,.75,r);
    float angle=side*(.031*head-.012*tail);
    float steady=1.;
    if(q>=16.&&q<32.)steady=.64;
    if(q>=36.&&q<40.)steady=.36;
    if(q>=44.)steady=.17;
    angle*=steady;
    float stride=.056*head+.044*tail+.006*accent;
    stride*=steady;
    vec2 d=(p-centre);
    vec2 v=R(angle)*d*(1.-stride*(.63+.51*movement));
    vec2 slide=movement*power*(.032*d+.027*side*vec2(-p.y,p.x))*steady;
    vec2 o=centre+v;
    vec3 c=spectral(o,slide*.173)*.38;
    c+=to(o-slide*.14)*.23+to(o-slide*.37)*.18+to(o-slide*.59)*.12+to(o-slide*.91)*.09;
    // A more sustained exposure for the paper / ocean and the star at the end.
    c*=.993+steady*(.039*accent+.051*head+.041*(lev-.51));
    c+=vec3(.071,.116,.155)*head*movement*steady;
    c*=1.-.072*movement*movement;
    float breath=1.-.89*ss(15.71,15.94,q)*ss(16.09,15.99,q);
    breath*=1.-.86*ss(31.7,31.97,q)*ss(32.1,31.99,q);
    breath*=1.-.87*ss(39.78,39.97,q)*ss(40.071,39.99,q);
    breath*=1.-.96*ss(47.72,47.94,q);
    return c*breath;
}
void main(){
    vec2 p=(uv-.5)*frameSize;
    float k=ss(.0,1.,blend);
    float m=sin(PI*k);
    float r=length(p);
    vec3 c=vec3(.0);
    if(style==20){
        c=sprint(p);
    }else if(style==1){
        vec2 q=R(-.62*k)*p;
        vec2 b=R(.23*(1.-k))*p;
        float x=r+.078*sin(atan(p.y,p.x)*6.-6.*k);
        float seam=.86-k*1.29-x;
        float mask=ss(.21,-.19,seam);
        c=mix(from(q*(1.-.26*k)),to(b*(.74+.26*k)),mask);
        c+=gold*(.114*gl(seam,.038)+.21*gl(seam,.0043))*m;
    }else if(style==2){
        vec2 focus=vec2(.317,.027);
        float zoom=ss(.0,.73,k);
        vec2 q=focus*zoom+p*(1.-.58*zoom);
        c=from(q);
        c=mix(c,to(p*(1.-.08*m)),ss(.34,.78,k));
        float l=p.y+.42-.84*k;
        c+=vec3(.042,.75,.35)*m*(.119*gl(l,.03)+.216*gl(l,.0035));
    }else if(style==3){
        vec2 focus=vec2(.297,.022);
        vec2 center=mix(focus,vec2(.327,.024),k);
        vec2 q=p-center;
        vec3 a=from(focus+q*(1.-.73*k));
        float dist=length(q*vec2(1.,1.62));
        float edge=1.82*k-.31-dist;
        vec3 b=to(vec2(.327,.024)+q*mix(.3,1.,k));
        c=mix(a,b,ss(-.12,.12,edge));
        c+=vec3(1.,.67,.29)*gl(edge,.015)*m*.29;
        c+=flare(q,gold,.85)*m*.45;
    }else if(style==4){
        vec2 q=p;
        q.y+=.074;
        float fold=ss(.0,.73,k);
        float line=gl(q.y,.086*(1.-fold)+.0021);
        vec2 b=vec2(q.x,q.y/(1.003-.96*fold));
        float mask=ss(.36,.84,k);
        c=from(b-vec2(.0,.074))*ss(.57,.24,abs(b.y))*(1.-mask);
        c+=to(p)*mask+vec3(.316,.703,1.)*m*.43*line;
    }else if(style==5){
        float y=p.y-.01+.065*sin(6.*p.x+k*3.)+.044*sin(16.*p.x+7.*k);
        float edge=1.47*k-.744-y;
        c=mix(from(p),to(p),ss(-.124,.15,edge));
        c+=gl(edge,.022)*vec3(1.,.77,.45)*m*.177;
    }else if(style==6){
        // The line of the horizon is progressively sampled by the vertical city.
        float x=floor(171.*p.x);
        float seed=h(x+231.);
        float y=p.y+1.05+.7*seed-3.36*k;
        float offset=ss(.039,-.47,y);
        vec3 b=to(vec2(p.x,p.y+.18*gl(y,.48)));
        c=mix(from(p),b,offset);
        c+=ice*.19*m*gl(y+.03,.034);
    }else if(style==7){
        float dist=r+.026*h(floor(p.y*221.));
        float rad=ss(.15,.91,k);
        vec3 a=from(p*(1.-.57*k));
        a+=from(p*(1.-.76*k))*.031;
        c=mix(a,to(p),ss(-.17,.183,rad*1.63-dist-.31));
        c+=mint*.16*m*gl(dist+.31-rad*1.63,.022);
    }else if(style==8){
        vec2 d=p-vec2(.218,.074);
        float rim=length(d);
        float seam=rim-.56-1.8*(k-.5);
        c=mix(from(p),to(p),ss(.19,-.26,seam));
        c+=vec3(1.,.49,.22)*m*gl(seam,.048)*.21;
    }else if(style==9){
        vec2 a=R(.36*k)*p*(1.-.28*k);
        vec2 b=R(-.27*(1.-k))*p*(.79+.21*k);
        float beam=.37*p.y+p.x+.12+2.3*(k-.5);
        c=mix(from(a),to(b),ss(-.17,.21,beam));
        c+=(.088*gl(beam,.173)+.2*gl(beam,.013))*mix(ice,gold,k)*m;
    }else if(style==10){
        vec2 center=mix(vec2(.021,-.02),vec2(.356,.01),k);
        vec2 d=p-center;
        float radius=.308+1.86*(k-.38);
        float ring=length(d)-radius;
        vec3 a=from(R(.37*k)*(1.-.48*k)*p);
        vec3 b=to(p);
        c=mix(a,b,ss(.108,-.16,ring));
        c+=mix(vec3(.47,1.,.75),vec3(.86,.76,1.),k)*m*
            (.27*gl(ring,.06)+.75*gl(ring,.005)+.19*gl(ring-.055,.003));
    }else if(style==11){
        vec2 sun=vec2(.37,.209);
        vec2 optic=vec2(.332,.0);
        vec2 focus=mix(sun,optic,k);
        float shrink=ss(.0,.69,k);
        vec2 d=p-focus;
        vec2 coord=p+(sun-focus);
        vec3 a=from(coord);
        vec3 b=to(p+(optic-focus));
        float r=length(d);
        float dist=r-(1.35*(1.-shrink)+.113)*(1.-ss(.67,.96,k));
        float grid=gl(min(arc(d.x,27.),arc(d.y,27.)),.034);
        float weight=ss(-.059,.059,dist+.029*k);
        c=mix(a,b,weight);
        c+=m*ice*(gl(dist,.007)*.56+.057*grid);
    }
    if(style!=20){c=mix(from(p),c,ss(.0,.105,blend));c=mix(c,to(p),ss(.881,1.,blend));}
    frag=vec4(c,1.);
}
