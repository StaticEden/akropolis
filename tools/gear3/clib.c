// Ray casting, nearest surface and a small position-based cloth solver for the wardrobe. Built on first use by clib.py.
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double R;
typedef struct { float lo[3], hi[3]; int a, n; } Node;            // n > 0: leaf with n triangles from a; else children a, a+1
typedef struct { int nt, nn; R *v; int *id; Node *nd; } Bvh;       // v: 9 per triangle, in tree order
static R *CEN; static int AX;
static int cmp(const void *a, const void *b) { R x = CEN[3 * *(int *)a + AX], y = CEN[3 * *(int *)b + AX]; return x < y ? -1 : x > y; }
static void box(Bvh *b, const R *p, const int *f, Node *n, int a, int k) {
  for (int d = 0; d < 3; d++) { n->lo[d] = 1e9; n->hi[d] = -1e9; }
  for (int i = a; i < a + k; i++) for (int c = 0; c < 3; c++) for (int d = 0; d < 3; d++) { float x = p[3 * f[3 * b->id[i] + c] + d]; if (x - 1e-6f < n->lo[d]) n->lo[d] = x - 1e-6f; if (x + 1e-6f > n->hi[d]) n->hi[d] = x + 1e-6f; } }
static void split(Bvh *b, const R *p, const int *f, int ni, int a, int k) {
  Node *n = &b->nd[ni]; box(b, p, f, n, a, k); if (k <= 4) { n->a = a; n->n = k; return; }
  R lo[3] = {1e9, 1e9, 1e9}, hi[3] = {-1e9, -1e9, -1e9}; for (int i = a; i < a + k; i++) for (int d = 0; d < 3; d++) { R x = CEN[3 * b->id[i] + d]; if (x < lo[d]) lo[d] = x; if (x > hi[d]) hi[d] = x; }
  AX = 0; for (int d = 1; d < 3; d++) if (hi[d] - lo[d] > hi[AX] - lo[AX]) AX = d;
  qsort(b->id + a, k, sizeof(int), cmp); int c = b->nn; b->nn += 2; n->a = c; n->n = 0; int h = k / 2; split(b, p, f, c, a, h); split(b, p, f, c + 1, a + h, k - h); }
void *bvh_new(const R *p, const int *f, int nt) {
  Bvh *b = calloc(1, sizeof *b); b->nt = nt; b->id = malloc(nt * sizeof(int)); b->nd = malloc((2 * nt + 2) * sizeof(Node)); CEN = malloc(3 * nt * sizeof(R));
  for (int i = 0; i < nt; i++) { b->id[i] = i; for (int d = 0; d < 3; d++) CEN[3 * i + d] = (p[3 * f[3 * i] + d] + p[3 * f[3 * i + 1] + d] + p[3 * f[3 * i + 2] + d]) / 3; }
  b->nn = 1; split(b, p, f, 0, 0, nt); b->v = malloc(9 * nt * sizeof(R)); for (int i = 0; i < nt; i++) for (int c = 0; c < 3; c++) memcpy(b->v + 9 * i + 3 * c, p + 3 * f[3 * b->id[i] + c], 3 * sizeof(R));
  free(CEN); return b; }
void bvh_free(void *q) { Bvh *b = q; free(b->v); free(b->id); free(b->nd); free(b); }
static inline int hitbox(const Node *n, const R *o, const R *iv, R tm) { R a = 0, b = tm; for (int d = 0; d < 3; d++) { R x = (n->lo[d] - o[d]) * iv[d], y = (n->hi[d] - o[d]) * iv[d]; if (x > y) { R t = x; x = y; y = t; } if (x > a) a = x; if (y < b) b = y; } return a <= b; }
static int ray1(const Bvh *b, const R *o, const R *d, R tmin, R tmax, R *T, R *U, R *V, int any) {
  R iv[3]; for (int i = 0; i < 3; i++) iv[i] = 1 / (fabs(d[i]) < 1e-12 ? 1e-12 : d[i]); int st[64], sp = 0, best = -1; st[sp++] = 0; R tb = tmax;
  while (sp) { const Node *n = &b->nd[st[--sp]]; if (!hitbox(n, o, iv, tb)) continue; if (!n->n) { st[sp++] = n->a; st[sp++] = n->a + 1; continue; }
    for (int i = n->a; i < n->a + n->n; i++) { const R *t = b->v + 9 * i; R e1[3], e2[3], s[3], q[3], h[3]; for (int k = 0; k < 3; k++) { e1[k] = t[3 + k] - t[k]; e2[k] = t[6 + k] - t[k]; s[k] = o[k] - t[k]; }
      h[0] = d[1] * e2[2] - d[2] * e2[1]; h[1] = d[2] * e2[0] - d[0] * e2[2]; h[2] = d[0] * e2[1] - d[1] * e2[0]; R a = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (fabs(a) < 1e-14) continue; a = 1 / a;
      R u = a * (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]); if (u < 0 || u > 1) continue; q[0] = s[1] * e1[2] - s[2] * e1[1]; q[1] = s[2] * e1[0] - s[0] * e1[2]; q[2] = s[0] * e1[1] - s[1] * e1[0];
      R v = a * (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]); if (v < 0 || u + v > 1) continue; R x = a * (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]); if (x > tmin && x < tb) { tb = x; best = i; *U = u; *V = v; if (any) { *T = x; return i; } } } }
  *T = tb; return best; }
void rays(void *q, int n, const R *o, const R *d, R tmax, R *t, int *tri, R *uv) { Bvh *b = q; for (int i = 0; i < n; i++) { R T = 0, U = 0, V = 0; int k = ray1(b, o + 3 * i, d + 3 * i, 0, tmax, &T, &U, &V, 0); tri[i] = k < 0 ? -1 : b->id[k]; t[i] = k < 0 ? tmax : T; uv[2 * i] = U; uv[2 * i + 1] = V; } }
// closest point on a triangle (Ericson), returns squared distance, barycentric b1 b2
static R near1(const R *t, const R *p, R *B1, R *B2) {
  R ab[3], ac[3], ap[3]; for (int k = 0; k < 3; k++) { ab[k] = t[3 + k] - t[k]; ac[k] = t[6 + k] - t[k]; ap[k] = p[k] - t[k]; }
#define D(a, b) (a[0] * b[0] + a[1] * b[1] + a[2] * b[2])
  R v = 0, w = 0, d1 = D(ab, ap), d2 = D(ac, ap); if (d1 <= 0 && d2 <= 0) goto e;
  { R bp[3], cp[3]; for (int k = 0; k < 3; k++) { bp[k] = p[k] - t[3 + k]; cp[k] = p[k] - t[6 + k]; } R d3 = D(ab, bp), d4 = D(ac, bp); if (d3 >= 0 && d4 <= d3) { v = 1; goto e; } R vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3); goto e; }
    R d5 = D(ab, cp), d6 = D(ac, cp); if (d6 >= 0 && d5 <= d6) { w = 1; goto e; } R vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) { w = d2 / (d2 - d6); goto e; } R va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); v = 1 - w; goto e; }
    R dn = 1 / (va + vb + vc); v = vb * dn; w = vc * dn; }
e: *B1 = v; *B2 = w; { R s = 0; for (int k = 0; k < 3; k++) { R x = ap[k] - ab[k] * v - ac[k] * w; s += x * x; } return s; } }
static inline R boxd(const Node *n, const R *p) { R s = 0; for (int d = 0; d < 3; d++) { R x = n->lo[d] - p[d], y = p[d] - n->hi[d]; if (x > 0) s += x * x; else if (y > 0) s += y * y; } return s; }
static int nearest(const Bvh *b, const R *p, R *U, R *V) {
  int st[64], sp = 0, best = -1; R bd = 1e18; st[sp++] = 0;
  while (sp) { const Node *n = &b->nd[st[--sp]]; if (boxd(n, p) >= bd) continue; if (!n->n) { R x = boxd(&b->nd[n->a], p), y = boxd(&b->nd[n->a + 1], p); if (x < y) { st[sp++] = n->a + 1; st[sp++] = n->a; } else { st[sp++] = n->a; st[sp++] = n->a + 1; } continue; }
    for (int i = n->a; i < n->a + n->n; i++) { R u, v, d = near1(b->v + 9 * i, p, &u, &v); if (d < bd) { bd = d; best = i; *U = u; *V = v; } } }
  return best; }
void nearpt(void *q, int n, const R *p, int *tri, R *uv) { Bvh *b = q; for (int i = 0; i < n; i++) { R u = 0, v = 0; int k = nearest(b, p + 3 * i, &u, &v); tri[i] = b->id[k]; uv[2 * i] = u; uv[2 * i + 1] = v; } }
// ambient occlusion: dirs are nd cosine-weighted unit vectors in tangent space, falloff to dist
void ao(void *q, int n, const R *p, const R *nr, int nd, const R *dirs, R eps, R dist, R *out) {
  Bvh *b = q; for (int i = 0; i < n; i++) { const R *N = nr + 3 * i; R a[3] = {0, 0, 0}, t[3], s[3], o[3]; a[fabs(N[0]) > .7 ? 1 : 0] = 1; t[0] = N[1] * a[2] - N[2] * a[1]; t[1] = N[2] * a[0] - N[0] * a[2]; t[2] = N[0] * a[1] - N[1] * a[0]; R l = 1 / sqrt(D(t, t) + 1e-20); for (int k = 0; k < 3; k++) t[k] *= l;
    s[0] = N[1] * t[2] - N[2] * t[1]; s[1] = N[2] * t[0] - N[0] * t[2]; s[2] = N[0] * t[1] - N[1] * t[0]; R occ = 0; for (int k = 0; k < 3; k++) o[k] = p[3 * i + k] + N[k] * eps; R ph = (i * 2654435761u % 6283) * .001, c = cos(ph), z = sin(ph);
    for (int j = 0; j < nd; j++) { R x = dirs[3 * j] * c - dirs[3 * j + 1] * z, y = dirs[3 * j] * z + dirs[3 * j + 1] * c, w = dirs[3 * j + 2], d[3], T = 0, U, V; for (int k = 0; k < 3; k++) d[k] = t[k] * x + s[k] * y + N[k] * w; if (ray1(b, o, d, 1e-5, dist, &T, &U, &V, 0) >= 0) { R f = 1 - T / dist; occ += f * (2 - f); } }
    out[i] = 1 - occ / nd; } }
/* cloth: p positions (in/out), im inverse masses, edges with rest lengths, bend pairs, collider mesh with vertex normals, off = minimum distance per vertex,
   pin targets with stiffness per vertex and step (0 = free). Quasi static: heavy damping, small steps. */
void cloth(int n, R *p, const R *im, int ne, const int *e, const R *rest, R ks, int nb, const int *be, const R *br, R kb, void *q, const R *cp, const int *cf, const R *cn, const R *off, const R *tg, const R *pk, const R *g, int steps, int iters, int refresh, R damp, R fric) {
  Bvh *b = q; R *v = calloc(3 * n, sizeof(R)), *o = malloc(3 * n * sizeof(R)), *pl = malloc(4 * n * sizeof(R)); 
  for (int s = 0; s < steps; s++) {
    if (b && s % refresh == 0) for (int i = 0; i < n; i++) { R u, w; int k = b->id[nearest(b, p + 3 * i, &u, &w)]; const int *f = cf + 3 * k; R N[3], P[3]; for (int d = 0; d < 3; d++) { N[d] = cn[3 * f[0] + d] * (1 - u - w) + cn[3 * f[1] + d] * u + cn[3 * f[2] + d] * w; P[d] = cp[3 * f[0] + d] * (1 - u - w) + cp[3 * f[1] + d] * u + cp[3 * f[2] + d] * w; }
        R l = 1 / sqrt(D(N, N) + 1e-20); for (int d = 0; d < 3; d++) pl[4 * i + d] = N[d] * l; pl[4 * i + 3] = (P[0] * N[0] + P[1] * N[1] + P[2] * N[2]) * l + off[i]; }
    memcpy(o, p, 3 * n * sizeof(R)); for (int i = 0; i < n; i++) if (im[i] > 0) for (int d = 0; d < 3; d++) p[3 * i + d] += v[3 * i + d] * damp + g[d];
    for (int it = 0; it < iters; it++) {
      for (int j = 0; j < nb; j++) { int a = be[2 * j], c = be[2 * j + 1]; R x[3], w = im[a] + im[c]; if (w <= 0) continue; for (int d = 0; d < 3; d++) x[d] = p[3 * a + d] - p[3 * c + d]; R l = sqrt(D(x, x)) + 1e-12, k = kb * (l - br[j]) / l / w; for (int d = 0; d < 3; d++) { p[3 * a + d] -= x[d] * k * im[a]; p[3 * c + d] += x[d] * k * im[c]; } }
      for (int j = 0; j < ne; j++) { int a = e[2 * j], c = e[2 * j + 1]; R x[3], w = im[a] + im[c]; if (w <= 0) continue; for (int d = 0; d < 3; d++) x[d] = p[3 * a + d] - p[3 * c + d]; R l = sqrt(D(x, x)) + 1e-12, k = ks * (l - rest[j]) / l / w; for (int d = 0; d < 3; d++) { p[3 * a + d] -= x[d] * k * im[a]; p[3 * c + d] += x[d] * k * im[c]; } }
      for (int i = 0; i < n; i++) { if (pk[i] > 0) for (int d = 0; d < 3; d++) p[3 * i + d] += (tg[3 * i + d] - p[3 * i + d]) * pk[i];
        if (b) { const R *m = pl + 4 * i; R h = D(m, (p + 3 * i)) - m[3]; if (h < 0) { for (int d = 0; d < 3; d++) p[3 * i + d] -= m[d] * h; R x[3]; for (int d = 0; d < 3; d++) x[d] = p[3 * i + d] - o[3 * i + d]; R nn = D(x, m); for (int d = 0; d < 3; d++) p[3 * i + d] -= (x[d] - m[d] * nn) * fric; } } } }
    for (int i = 0; i < 3 * n; i++) v[i] = p[i] - o[i]; }
  free(v); free(o); free(pl); }
// z-buffer: screen-space triangles (x, y, 1/z per corner) -> triangle id and barycentrics (perspective correct); cull = 1 drops back faces
void raster(int nt, const R *s, const unsigned char *cull, int W, int H, int *id, float *bc, float *zb) {
  for (int t = 0; t < nt; t++) { const R *a = s + 9 * t, *b = a + 3, *c = a + 6; R ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); if (a[2] <= 0 || b[2] <= 0 || c[2] <= 0 || fabs(ar) < 1e-9 || (cull[t] && ar > 0)) continue;
    int x0 = floor(fmin(a[0], fmin(b[0], c[0]))), x1 = ceil(fmax(a[0], fmax(b[0], c[0]))), y0 = floor(fmin(a[1], fmin(b[1], c[1]))), y1 = ceil(fmax(a[1], fmax(b[1], c[1]))); if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 >= W) x1 = W - 1; if (y1 >= H) y1 = H - 1;
    for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) { R px = x + .5, py = y + .5, w0 = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / ar, w1 = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / ar, w2 = 1 - w0 - w1; if (w0 < 0 || w1 < 0 || w2 < 0) continue;
      R iz = w0 * a[2] + w1 * b[2] + w2 * c[2]; int k = y * W + x; if (iz > zb[k]) { zb[k] = iz; id[k] = t; bc[2 * k] = w1 * b[2] / iz; bc[2 * k + 1] = w2 * c[2] / iz; } } } }
/* quadric decimation by half-edge collapse on welded keys: f = keys, fv = real vertices per corner (kept consistent), lock = keys that stay, at = attribute per key (AO, wear). Returns the new face count */
typedef struct { R c; int u, v; } Col; static int ccmp(const void *a, const void *b) { R x = ((Col *)a)->c, y = ((Col *)b)->c; return x < y ? -1 : x > y; }
static void fnor(const R *p, int a, int b, int c, R *n) { R e[3], g[3]; for (int d = 0; d < 3; d++) { e[d] = p[3 * b + d] - p[3 * a + d]; g[d] = p[3 * c + d] - p[3 * a + d]; } n[0] = e[1] * g[2] - e[2] * g[1]; n[1] = e[2] * g[0] - e[0] * g[2]; n[2] = e[0] * g[1] - e[1] * g[0]; }
int decimate(int nk, const R *p, int nf, int *f, int *fv, const unsigned char *lock, const R *at, int target, R maxe) {
  R *Q = calloc(10 * nk, sizeof(R)); for (int i = 0; i < nf; i++) { R n[3]; fnor(p, f[3 * i], f[3 * i + 1], f[3 * i + 2], n); R l = sqrt(D(n, n)) + 1e-20, w = l * .5; for (int d = 0; d < 3; d++) n[d] /= l; const R *a = p + 3 * f[3 * i]; R D4 = -D(n, a), v[4] = {n[0], n[1], n[2], D4}; for (int c = 0; c < 3; c++) { R *q = Q + 10 * f[3 * i + c]; int k = 0; for (int x = 0; x < 4; x++) for (int y = x; y < 4; y++) q[k++] += w * v[x] * v[y]; } }
  int *st = malloc((nk + 1) * sizeof(int)), *ls = malloc(3 * nf * sizeof(int)), *mk = calloc(nk, sizeof(int)); Col *C = malloc(nk * sizeof(Col)); unsigned char *tc = malloc(nk);
  for (int pass = 0; pass < 60 && nf > target; pass++) {
    memset(st, 0, (nk + 1) * sizeof(int)); for (int i = 0; i < 3 * nf; i++) st[f[i] + 1]++; for (int i = 0; i < nk; i++) st[i + 1] += st[i]; int *cu = malloc(nk * sizeof(int)); memcpy(cu, st, nk * sizeof(int)); for (int i = 0; i < 3 * nf; i++) ls[cu[f[i]]++] = i / 3; free(cu); int nc = 0;
    for (int u = 0; u < nk; u++) { if (lock[u] || st[u] == st[u + 1]) continue; R bc = 1e18; int bv = -1; for (int j = st[u]; j < st[u + 1]; j++) for (int c = 0; c < 3; c++) { int v = f[3 * ls[j] + c]; if (v == u) continue; R q[10]; for (int k = 0; k < 10; k++) q[k] = Q[10 * u + k] + Q[10 * v + k]; const R *x = p + 3 * v; R e = q[0] * x[0] * x[0] + 2 * q[1] * x[0] * x[1] + 2 * q[2] * x[0] * x[2] + 2 * q[3] * x[0] + q[4] * x[1] * x[1] + 2 * q[5] * x[1] * x[2] + 2 * q[6] * x[1] + q[7] * x[2] * x[2] + 2 * q[8] * x[2] + q[9]; R l = 0; for (int d = 0; d < 3; d++) { R y = x[d] - p[3 * u + d]; l += y * y; } R da = at[u] - at[v]; e = fabs(e) + l * l * 2e-3 + da * da * l * 4e-3; if (e < bc) { bc = e; bv = v; } }
      if (bv >= 0 && bc < maxe) { C[nc].c = bc; C[nc].u = u; C[nc].v = bv; nc++; } }
    if (!nc) break; qsort(C, nc, sizeof(Col), ccmp); memset(tc, 0, nk); int done = 0, lim = nc / 3 + 1, rem = 0;
    for (int i = 0; i < nc && done < lim && nf - rem > target; i++) { int u = C[i].u, v = C[i].v; if (tc[u] || tc[v]) continue; int ok = 1, sh = 0, vv = -1; static int stamp = 0; stamp++;
      for (int j = st[v]; j < st[v + 1]; j++) for (int c = 0; c < 3; c++) mk[f[3 * ls[j] + c]] = stamp; 
      int nb[64], nn = 0; for (int j = st[u]; j < st[u + 1]; j++) { const int *t = f + 3 * ls[j]; int has = 0; for (int c = 0; c < 3; c++) { if (t[c] == v) { has = 1; vv = fv[3 * ls[j] + c]; } if (t[c] != u && t[c] != v && mk[t[c]] == stamp) { int s = 0; for (int k = 0; k < nn; k++) s |= nb[k] == t[c]; if (!s && nn < 64) nb[nn++] = t[c]; } } if (has) { sh++; continue; }
        R a[3], b[3]; fnor(p, t[0], t[1], t[2], a); fnor(p, t[0] == u ? v : t[0], t[1] == u ? v : t[1], t[2] == u ? v : t[2], b); R la = sqrt(D(a, a)), lb = sqrt(D(b, b)); if (lb < 1e-9 || D(a, b) < .55 * la * lb) ok = 0; }
      if (!ok || nn != sh || sh < 1 || vv < 0) continue; for (int j = st[u]; j < st[u + 1]; j++) for (int c = 0; c < 3; c++) tc[f[3 * ls[j] + c]] = 1;
      for (int j = st[u]; j < st[u + 1]; j++) for (int c = 0; c < 3; c++) if (f[3 * ls[j] + c] == u) { f[3 * ls[j] + c] = v; fv[3 * ls[j] + c] = vv; } for (int k = 0; k < 10; k++) Q[10 * v + k] += Q[10 * u + k]; done++; rem += sh; }
    int m = 0; for (int i = 0; i < nf; i++) { int *t = f + 3 * i; if (t[0] == t[1] || t[1] == t[2] || t[0] == t[2]) continue; if (m != i) { memcpy(f + 3 * m, t, 12); memcpy(fv + 3 * m, fv + 3 * i, 12); } m++; } nf = m; if (!done) break; }
  free(Q); free(st); free(ls); free(mk); free(C); free(tc); return nf; }
