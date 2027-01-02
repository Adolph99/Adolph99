// Desenfoque por profundidad: cada punto recoge la luz de los vecinos cuyo disco le alcanza.
uniform sampler2D a,z;uniform float zf,ap,mx,k;
float coc(float d){return min(max(abs(d-zf)/max(d,1e-3)-.10,0.)*ap,mx);}
void main(){vec2 px=1./res;float zc=texelFetch(z,ivec2(gl_FragCoord.xy),0).r,cc=coc(zc);vec3 s=texture(a,uv).rgb;float w=1.;
 for(int i=1;i<56;i++){float f=float(i)/55.,R=sqrt(f)*mx,an=float(i)*2.39996;vec2 q=uv+vec2(cos(an),sin(an))*R*px;float zs=textureLod(z,q,0.).r,cs=coc(zs);if(zs>zc)cs=min(cs,cc*1.6);float m=smoothstep(R-.9,R+.6,cs);s+=min(textureLod(a,q,0.).rgb,vec3(40.))*m;w+=m;}
 sal=vec4(s/w*k,1.);}
