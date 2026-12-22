import {staticFile} from 'remotion';
const f = [
  new FontFace('JostV', `url(${staticFile('fonts/jost-latin-wght-normal.woff2')})`, {weight: '100 900'}),
  new FontFace('Tiza', `url(${staticFile('fonts/cabin-sketch-latin-700-normal.woff2')})`, {weight: '700'}),
  new FontFace('CaveatV', `url(${staticFile('fonts/caveat-latin-wght-normal.woff2')})`, {weight: '400 700'}),
];
export const fontsReady = Promise.all(f.map((x) => x.load())).then((l) => {l.forEach((x) => (document.fonts as unknown as Set<FontFace>).add(x));});
