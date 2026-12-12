// Orbit inside a helically threaded cylinder of moving pictures.
// All intersections happen in world space. Adjacent film perforations hold
// together as the virtual camera crosses the cylinder axis at high speed.
uniform sampler2DArray memories;
uniform int count;
const float lights=11.;
#ifdef TRACE_LAYERS
float marked;
#endif
vec3 archive(vec3 ro,vec3 dir,float track,float turn,float radius,float seed,
             out float gap,out vec2 gauge){
    float p2=max(.000001,dot(dir.xy,dir.xy));
    float proj=dot(dir.xy,ro.xy);
    float root=radius*radius-dot(ro.xy,ro.xy);
    float depth=(-proj+sqrt(proj*proj+p2*root))/p2;
    vec3 x=ro+dir*depth;
    float stepSize=TAU*radius/lights*9./16.*1.083;
    float z=x.z+track;
    float theta=atan(x.y,x.x)/TAU;
    float wrap=theta+turn+.0068*z+.009*sin(.54*z+.57*s);
    vec2 st=vec2(wrap*lights,z/stepSize);
    gauge=st;
    vec2 local=fract(st)-.5;
    ivec2 id=ivec2(floor(st));
    int i=(id.x%11+11)%11;
    float key=mod(float(i+id.y*11)+seed,float(count));
    vec2 coord=local*vec2(1.044,1.162)+.5;
    float fade=ss(56.,9.2,depth)*ss(.09,.88,depth);
    vec2 dx=vec2(length(dFdx(x))*.87);
    vec2 dy=vec2(length(dFdy(x))*.87);
    vec3 image=textureGrad(memories,vec3(coord,key),vec2(dx.x,.0),vec2(.0,dy.y)).rgb;
    vec2 edge=abs(local);
    float frame=box(local,vec2(.477,.426));
    float width=clamp((dx.x+dy.x)*.43,.0012,.098);
    float metal=ss(-width,width,frame);
    gap=metal;
    float glint=h(key+42.)*.68+.21;
    float strip=gl(abs(local.y)-.452,.0034+width*.12);
    float sprocket=box(vec2(arc(st.x+.03,18.)/18.,edge.y-.477),vec2(.0106,.012));
    float pin=ss(width,-width,sprocket);
    float rail=gl(frame,.0031+.14*width);
    float corner=ss(.44,.486,edge.x)*ss(.37,.464,edge.y);
    float film=gl(edge.x-.498,.003)*ss(.458,.415,edge.y);
    float illumination=.76+.33*glint+.23*lev;
    vec3 screen=pow(max(vec3(0.),image),vec3(2.1))*.86;
    screen+=vec3(.012,.018,.038)*.37;
    vec3 lining=mix(ice,gold,.51+.45*sin(z*.73+.41*wrap));
    vec3 hot=lining*(.031*strip+.046*pin+.015*film+.019*corner+.137*rail)*illumination;
    float glitter=pow(.5+.5*cos(z*1.92-s*10.+theta*TAU),18.);
    hot+=lining*glitter*(pin*.67+.14*rail+.17*strip);
    float flash=ss(.23,.0,abs(fract(.069*z-.58*s+.23)-.5));
    float gloss=.012*glitter+.007*flash;
    vec3 emulsion=mix(screen*illumination,vec3(.002,.005,.014),metal);
    vec3 c=emulsion+hot+lining*gloss;
    float lightLeak=pow(.5+.5*cos((theta+turn*.31)*TAU*3.+z*.027),21.);
    c+=vec3(.133,.091,.039)*lightLeak*(.24+.71*metal);
    c+=ice*.013*gl(depth-12.,6.);
    #ifdef TRACE_LAYERS
    marked=fade>.25&&gap<.35?key+1.:0.;
    #endif
    return c*fade;
}
vec3 scene(vec2 p){
    float drift=ss(.0,2.63,s);
    float sprint=ss(2.62,4.28,s);
    float clock=1.73*s+1.9*drift+8.2*sprint*sprint;
    float roll=.52*s+.83*sprint+1.47*drift;
    float turns=.193+.061*s;
    float radius=3.79;
    vec3 ro=vec3(1.64*cos(s*.93-.83),1.66*sin(s*1.46),.0)*(1.-.81*drift);
    vec3 fwd=vec3(1.53*ss(1.81,-.13,s)-.13*sin(s*2.)*(1.-sprint),
        .16*cos(s*2.1)*(1.-sprint),1.);
    vec3 rd=look(fwd,roll)*normalize(vec3(p,.746-.21*drift-.104*sprint));
    float gap;
    vec2 gauge;
    vec3 c=archive(ro,rd,clock,turns,radius,.0,gap,gauge);
    vec2 va=R(.66*s)*rd.xy;
    float rad=length(va);
    float angle=atan(va.y,va.x);
    float vanishing=ss(.46,.082,rad);
    vec3 centre=mix(vec3(.16,.54,1.),vec3(1.11,.51,.17),ss(1.91,3.62,s));
    float rays=pow(n(vec2(angle*119.,.62*s)),8.);
    c+=vanishing*(stars(rd.xy*1.2)*.16+.071*centre*gl(rad,.22));
    c+=.061*centre*gl(rad-.175,.009)*ss(.12,.18,rad)*ss(.4,.6,arc(angle/TAU+.15*s,14.));
    c+=sprint*centre*ss(.28,.77,rad)*.64*rays;
    c+=centre*.031*(.117+rays)*gl(rad,.44);
    c+=flare(va,centre,1.1+.61*sprint)*(.63+1.13*sprint+.15*beat);
    c+=centre*.012*gl(rd.y,.0027)*ss(1.31,.16,abs(rd.x));
    c*=.81+.21*beat+.21*lev;
    #ifdef TRACE_LAYERS
    return vec3(marked/255.);
    #else
    return c;
    #endif
}
