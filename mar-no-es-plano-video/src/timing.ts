// Todo sale de src/tiempos.json (lo escribe tools/sincronizar.py). Aquí NO hay segundos escritos a mano.
import {getInputProps} from 'remotion';
import T from './tiempos.json';
/** Cuadros por segundo del vídeo: 30 en el borrador, 60 en la versión final (`fps` en inputProps). */
export const FPS = Number(getInputProps().fps ?? 30);
export const FADE = 0.25;
type W = [string, number, number];
const E = T.escenas as unknown as Record<string, W[]>;
const ids = Object.keys(E);
export const HAY_VOZ = T.voz;
const last = E[ids[ids.length - 1]];
export const DURATION = Math.ceil((last[last.length - 1][2] + (E.S13 ? 0.45 : 1.7)) * 30) / 30;
const start = (i: number) => (i === 0 ? 0 : Math.max(E[ids[i - 1]][E[ids[i - 1]].length - 1][2] + 0.04, E[ids[i]][0][1] - 0.16));
export const SCENES = ids.map((id, i) => ({id, from: start(i), to: i + 1 < ids.length ? start(i + 1) : DURATION}));
export const span = (id: string) => {const s = SCENES.find((x) => x.id === id)!; return [s.from, s.to] as const;};
const norm = (w: string) => w.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
/** Segundo GLOBAL en que se dice una palabra. n = aparición (0 = primera); fin = cuando termina de decirse. */
export const cue = (id: string, word: string, n = 0, fin = false) => {
  const m = E[id].filter((w) => norm(w[0]) === norm(word))[n]; if (!m) throw new Error(`«${word}» no está en ${id}`); return m[fin ? 2 : 1];
};
/** Segundo GLOBAL en que empieza la palabra siguiente: hasta ahí llega la pausa que deja la voz para que la escena termine. */
export const tras = (id: string, word: string, n = 0) => {const f = cue(id, word, n, true), s = ids.flatMap((i) => E[i]).find((w) => w[1] >= f - 0.03); return s ? s[1] : DURATION;};
// ---------- subtítulos: trozos cortos ----------
export type Cap = {a: number; b: number; w: {w: string; a: number; hl: boolean}[]};
export const CAPTIONS: Cap[] = (() => {
  const out: Cap[] = [];
  for (const id of ids) {
    let hl = false, cur: Cap['w'] = [], len = 0, end = 0; const ws = E[id];
    const push = () => {if (cur.length) out.push({a: cur[0].a, b: end, w: cur}); cur = []; len = 0;};
    ws.forEach(([raw, a, b], i) => {
      if (/^[¿¡«]?\*/.test(raw)) hl = true;
      const w = raw.replace(/\*/g, ''); if (len && len + w.length > 21) push();
      cur.push({w, a, hl}); len += w.length + 1; end = b; if (/\*[».,:?…]*$/.test(raw)) hl = false;
      const rest = ws.slice(i + 1).findIndex((x) => /[.,:?!…]\*?$/.test(x[0]));
      if (/[.:?!…]\*?$/.test(raw) || (/,\*?$/.test(raw) && len > 8) || (len > 13 && rest === 1 && ws[i + 1][0].length + ws[i + 2][0].length + len > 21)) push();
    }); push();
  }
  return out;
})();
