import {staticFile} from 'remotion';
// Una sola letra en todo el vídeo: Barlow Condensed SemiBold (OFL).
const f = [new FontFace('Rotulo', `url(${staticFile('fonts/bc600.ttf')})`, {weight: '600'})];
export const fontsReady = Promise.all(f.map((x) => x.load())).then((l) => {l.forEach((x) => (document.fonts as unknown as Set<FontFace>).add(x));});
