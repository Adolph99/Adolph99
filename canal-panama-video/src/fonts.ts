import {staticFile} from 'remotion';
export const FAM = 'Montserrat';
export const fontsReady = Promise.all([500, 700, 800].map(async (w) => {const f = new FontFace(FAM, `url(${staticFile(`fonts/m${w}.woff2`)}) format('woff2')`, {weight: String(w)}); await f.load(); document.fonts.add(f);}));
