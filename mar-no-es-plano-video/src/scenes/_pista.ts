/** Pista de valores: pasa por todos los puntos con curva monótona (sin tirones ni rebotes). Es lo que hace que todo el vídeo sea una sola toma. */
export const pista = (P: [number, number][]) => {
  const p = [...P].sort((a, b) => a[0] - b[0]).filter((q, i, l) => !i || q[0] > l[i - 1][0] + 1e-4), n = p.length, d = p.slice(1).map((q, i) => (q[1] - p[i][1]) / (q[0] - p[i][0])), m = p.map((_, i) => {if (!i || i === n - 1) return 0; const a = d[i - 1], b = d[i]; if (a * b <= 0) return 0; const h0 = p[i][0] - p[i - 1][0], h1 = p[i + 1][0] - p[i][0], w1 = 2 * h1 + h0, w2 = h1 + 2 * h0; return (w1 + w2) / (w1 / a + w2 / b);});
  return (t: number) => {if (t <= p[0][0]) return p[0][1]; if (t >= p[n - 1][0]) return p[n - 1][1]; let i = 0; while (t > p[i + 1][0]) i++; const h = p[i + 1][0] - p[i][0], x = (t - p[i][0]) / h, y = x * x, z = y * x; return (2 * z - 3 * y + 1) * p[i][1] + (z - 2 * y + x) * h * m[i] + (3 * y - 2 * z) * p[i + 1][1] + (z - y) * h * m[i + 1];};
};
