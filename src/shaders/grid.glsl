vec3 scene(vec2 p){
    vec3 col=vec3(.002,.006,.012)+.023*blue*bell(length(p)*1.65);
    col+=stars(p*.8+T*.001)*.12;
    vec2 q=(p+vec2(.68,.295))/vec2(.17,.108);
    float idx=floor(q.x)+8.*(4.-floor(q.y));
    if(q.x>=0.&&q.x<8.&&q.y>=0.&&q.y<5.){
        float k=fract(q.y);
        float d=box(fract(q)-.5,vec2(.47,.455));
        float time=s-2.-idx*.125;
        vec3 shade=mix(ice,gold,ss(37.,40.,idx));
        col+=.034*shade*gl(d,.009);
        if(time>=0.){
            col+=shade*(.018+.32*exp(-time*7.))*ss(.0,-.02,d);
            col+=shade*.48*gl(d,.011)*exp(-time*3.);
        }
    }
    return col;
}
