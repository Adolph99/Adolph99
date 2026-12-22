import {continueRender, delayRender, staticFile} from 'remotion';
const h = delayRender('fuentes');
const f = [
  new FontFace('FrauncesV', `url(${staticFile('fonts/fraunces-latin-wght-normal.woff2')})`, {weight: '100 900'}),
  new FontFace('FrauncesV', `url(${staticFile('fonts/fraunces-latin-wght-italic.woff2')})`, {weight: '100 900', style: 'italic'}),
  new FontFace('CaveatV', `url(${staticFile('fonts/caveat-latin-wght-normal.woff2')})`, {weight: '400 700'}),
];
Promise.all(f.map((x) => x.load())).then((l) => {l.forEach((x) => (document.fonts as unknown as Set<FontFace>).add(x)); continueRender(h);});
