import {createContext, useContext} from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {FPS} from './timing';

export const W = 1080;
export const H = 1920;
export const GROUND = 1180; // y del suelo; por debajo van los subtítulos
export const C = {
  night0: '#0c0d1d', night1: '#1a1a38', night2: '#322a54',
  plum: '#5b3a66', rose: '#a94f5f', ember: '#e58a5b', glow: '#ffd29a',
  ink: '#0b0914', inkSoft: '#1b1628',
  bone: '#f5ecdc', boneDim: '#b9aeb0',
  thread: '#ff4b45', threadDeep: '#a81f2d',
};
export const SERIF = 'FrauncesV';
export const HAND = 'CaveatV';

export const SceneStart = createContext(0);
/** Tiempo GLOBAL en segundos, usable dentro de cualquier escena. */
export const useT = () => useCurrentFrame() / FPS + useContext(SceneStart);
/** 0→1 entre los segundos a y b, con easing y clamp. */
export const ramp = (t: number, a: number, b: number, ease: (n: number) => number = Easing.inOut(Easing.cubic)) =>
  interpolate(t, [a, b], [0, 1], {easing: ease, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const out = Easing.out(Easing.cubic);
export const inn = Easing.in(Easing.cubic);
export const back = Easing.out(Easing.back(1.6));
/** Pseudoaleatorio determinista por índice (nunca Math.random). */
export const rnd = (i: number, s = 0) => {const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x);};
