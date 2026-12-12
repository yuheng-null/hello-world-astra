// Polished stone on a chequered floor. The two kings are a visual motif,
// not an attempt to reproduce the last position of the match.
vec3 mapPiece(vec3 p){
    // two central kings, a rank of pawns farther back
    float side=sign(p.z+.01);
    float kind=p.z>1.83?1.:.0;
    float x=clamp(floor(p.x+.5),-3.,3.);
    float z=kind>.0?3.5*side:.5*side;
    if(kind<.5)x=side;
    vec3 q=p-vec3(x,0.,z);
    float scl=kind>.0?.727:1.;
    q/=scl;
    float r=length(q.xz);
    float y=q.y;
    float d=box(vec2(r,y-.105),vec2(.413,.062))-.037;
    d=min(d,length(vec2(r-.317,y-.212))-.085);
    d=min(d,length(vec2(r-.294,y-.309))-.045);
    float body=r-(.151+.17*sq(sat(1.-(y-.265)/.67)));
    d=min(d,max(body*.84,abs(y-.639)-.369));
    d=min(d,length(vec2(r-.186,y-.903))-.058);
    d=min(d,box(vec2(r,y-1.019),vec2(.294,.046))-.021);
    if(kind<.5){
        d=min(d,max(r-(.18+.46*(y-1.06)),abs(y-1.211)-.149));
        d=min(d,length(vec2(r-.305,y-1.371))-.046);
        d=min(d,length(vec2(r,y-1.326))-.224);
        vec3 k=q-vec3(.0,1.675,0.);
        k.xz=R(.63*side)*k.xz;
        d=min(d,box3(k,vec3(.053,.218,.053))-.01);
        d=min(d,box3(k-vec3(0.,.054,.0),vec3(.172,.043,.051))-.01);
    }else d=min(d,length(vec2(r,y-1.296))-.302);
    return vec3(d*scl,side,y);
}
vec3 cabinet(vec3 dir){
    float a=atan(dir.z,dir.x);
    vec3 c=vec3(.018,.021,.033);
    c+=ice*1.71*gl(dir.x+.67,.131)*ss(.16,.54,dir.z);
    c+=warm*.92*gl(dir.x-.58,.098)*ss(-.27,.54,dir.z);
    c+=vec3(1.14)*gl(dir.y-.81,.096);
    c+=vec3(.12,.194,.39)*gl(arc(a/TAU,13.),.062)*ss(.1,.39,dir.y);
    return c;
}
vec3 tracePiece(vec3 ro,vec3 rd,bool mirror,float end,out bool found){
    found=false;
    vec3 c=cabinet(rd)*.21;
    if(!mirror){
        c+=vec3(.043,.026,.022)*gl(rd.y-.071,.16);
        c+=.22*skyDots(rd.xy+vec2(.0,-T*.013),21.,4.);
    }
    float t=0.;
    vec3 q=ro,a=vec3(1.);
    for(int k=0;k<86;k++){
        q=ro+t*rd;
        a=mapPiece(q);
        if(a.x<.0012||t>end||(q.y>2.38&&rd.y>.0))break;
        t+=max(.001,min(.35,a.x*.84));
    }
    if(a.x<.0018&&t<end){
        found=true;
        vec2 e=vec2(.003,.0);
        vec3 N=normalize(vec3(mapPiece(q+e.xyy).x,mapPiece(q+e.yxy).x,mapPiece(q+e.yyx).x)-a.xxx);
        vec3 bounce=reflect(rd,N);
        float rim=pow(sat(1.+dot(rd,N)),3.);
        vec3 albedo=a.y>.0?vec3(.009,.009,.021):vec3(.68,.61,.511);
        vec3 key=normalize(vec3(-.45,.83,-.31));
        vec3 l=vec3(.056,.063,.098)+vec3(.51,.61,.74)*sat(dot(key,N));
        l+=warm*.44*sat(dot(N,normalize(vec3(.78,.33,.5))));
        vec3 sky=cabinet(bounce);
        float band=gl(a.z-.215,.011)+gl(a.z-1.027,.008);
        c=albedo*l*(.55+.4*ss(.0,.52,q.y))+.19*sky+rim*sky*.99;
        c+=band*(.71*gold+.47*sky);
        c+=ice*.19*pow(sat(-N.x),4.)+warm*.146*pow(sat(N.x),5.);
    }
    return c;
}
vec3 scene(vec2 p){
    float t=T-532.;
    float a=cam==0?-.84+1.116*u:.31+1.32*u;
    vec3 ro=vec3(4.13*sin(a),.45+u*.54,-4.13*cos(a));
    vec3 target=vec3(-1.66,.83,.09);
    float roll=.05;
    if(cam==1){
        ro=vec3(3.71*sin(a),3.46-2.86*u,-3.71*cos(a));
        target=vec3(.27,.79,.48);
        roll=.12-.27*u;
    }
    vec3 rd=look(target-ro,roll)*normalize(vec3(p,cam==0?1.32:1.48));
    float floorT=rd.y<-.0001?-ro.y/rd.y:1e3;
    bool found;
    vec3 c=tracePiece(ro,rd,false,min(floorT,11.),found);
    if(!found&&floorT<13.){
        vec3 q=ro+floorT*rd;
        // The reflection shares the on-screen rays at the board surface.
        vec3 m=tracePiece(q+vec3(.0,.002,.0),rd*vec3(1.,-1.,1.),true,7.,found);
        vec2 k=q.xz+vec2(.5,.0);
        float dark=mod(floor(k.x)+floor(k.y),2.);
        vec3 b=mix(vec3(.13,.14,.165),vec3(.013,.016,.023),dark);
        float line=gl(min(arc(k.x,1.),arc(k.y,1.)),.007);
        b+=line*gold*.096;
        float d=mapPiece(q+vec3(.0,.045,.0)).x;
        b*=.44+.56*ss(.01,.46,d);
        c=mix(b,m,.257+.46*pow(1.+rd.y,3.));
    }
    return c;
}
