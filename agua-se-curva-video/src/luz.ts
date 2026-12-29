// Una sola luz para todo el vídeo: sol bajo y cálido desde el noroeste.
import * as THREE from 'three';
export type Vec = [number, number, number];
export const SOL = new THREE.Vector3(-0.60, 0.50, -0.46).normalize();
/** sal(): recibe el color que se quiere VER en pantalla (lineal) y deshace el revelado de engine.tsx, para que las fotos de la NASA salgan con su color. sr(): color 0–255 → lineal. */
export const RUIDO = `vec3 sal(vec3 d){vec3 y=clamp(d,0.,.86),a=2.43*y-2.51,b=.59*y-.03,c=.14*y; return (-b-sqrt(max(b*b-4.*a*c,0.)))/(2.*a)*.911;} vec3 sr(float r,float g,float b){return pow(vec3(r,g,b)/255.,vec3(2.2));} float hh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);} float fb(vec2 p){return ns(p)*.5+ns(p*2.03+7.)*.27+ns(p*4.1+3.)*.15+ns(p*8.3)*.08;}`;
