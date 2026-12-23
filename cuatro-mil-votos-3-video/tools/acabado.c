/* Acabado de papel: acuarela (luz suave 95 %), grano (superponer 28 %) y viñeta, con las mismas fórmulas que el navegador.
   gcc -O3 -march=native -ffast-math -fopenmp tools/acabado.c -o out/acabado -lm
   ffmpeg … -f rawvideo -pix_fmt rgb24 - | out/acabado acuarela.gray grano.gray FPS FOTOGRAMA_INICIAL | ffmpeg … */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#define W 1080
#define H 1920
static float ac[W * H], gr[540 * 540], vi[W * H]; static unsigned char f[W * H * 3], b[W * H];
int main(int n, char **v) {
  FILE *p = fopen(v[1], "rb"); if (fread(b, 1, W * H, p) != W * H) return 1; for (int i = 0; i < W * H; i++) ac[i] = b[i] / 255.f;
  p = fopen(v[2], "rb"); if (fread(b, 1, 540 * 540, p) != 540 * 540) return 1; for (int i = 0; i < 540 * 540; i++) gr[i] = b[i] / 255.f;
  double fps = atof(v[3]); long k = atol(v[4]);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { float dx = (x + .5f - 540) / (W * .78f), dy = (y + .5f - 960) / (H * .66f), d = sqrtf(dx * dx + dy * dy), a = (d - .45f) / .55f; vi[y * W + x] = .42f * (a < 0 ? 0 : a > 1 ? 1 : a); }
  const float V[3] = {14 / 255.f, 18 / 255.f, 42 / 255.f};
  for (; fread(f, 1, sizeof f, stdin) == sizeof f; k++) {
    long q = (long)floor(k / fps * 10 + 1e-9); int ox = (q * 137) % 540, oy = (q * 211) % 540;
#pragma omp parallel for schedule(static)
    for (int y = 0; y < H; y++) { const float *g = gr + ((y - oy + 540) % 540) * 540; float G[W]; for (int x = 0; x < W; x++) G[x] = g[(x - ox + 540) % 540];
      for (int c = 0; c < 3; c++) { const float *A = ac + y * W, *I = vi + y * W; unsigned char *o = f + y * W * 3 + c;
#pragma omp simd
        for (int x = 0; x < W; x++) { float s = o[x * 3] / 255.f, a = A[x], d = s <= .25f ? ((16 * s - 12) * s + 4) * s : sqrtf(s), r = a <= .5f ? s - (1 - 2 * a) * s * (1 - s) : s + (2 * a - 1) * (d - s); s += .95f * (r - s);
          r = s <= .5f ? 2 * s * G[x] : 1 - 2 * (1 - s) * (1 - G[x]); s += .28f * (r - s); s += I[x] * (V[c] - s); o[x * 3] = (unsigned char)(s * 255 + .5f); } } }
    fwrite(f, 1, sizeof f, stdout);
  }
  return 0;
}
