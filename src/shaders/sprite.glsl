#version 430
in vec3 tint;
out vec4 frag;
void main(){
    vec2 xy=gl_PointCoord*2.-1.;
    float r=dot(xy,xy);
    frag=vec4(tint*(exp(-r*4.6)+.055*exp(-1.8*r)),1.);
}
