/**
 * The shapes the particle world moves through. Each one writes, for every particle i,
 * a normalized position (x, y in roughly [-1, 1], y pointing down) and a depth z in [-1, 1]
 * that the shader turns into size and opacity.
 */

export type ShapeName = 'series' | 'sorted' | 'clusters' | 'network' | 'field' | 'none';

/** Whether a shape keeps its proportions (scaled by the anchor's height) or stretches to fill it. */
export const uniformShapes: Record<ShapeName, boolean> = {
  series: false,
  sorted: false,
  clusters: false,
  network: false,
  field: false,
  none: false,
};

export type Randoms = { r1: Float32Array; r2: Float32Array; r3: Float32Array; r4: Float32Array; r5: Float32Array };

export function makeRandoms(n: number, seed = 7): Randoms {
  let s = seed;
  const rnd = () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
  const arr = () => Float32Array.from({ length: n }, rnd);
  return { r1: arr(), r2: arr(), r3: arr(), r4: arr(), r5: arr() };
}

/* ——— Time series: raw and tangled, then sorted into the groups they belong to ———
 * Particle i draws a point of series k = i % SERIES. Series k follows prototype k % 3,
 * which is also the particle's colour group, so the groups keep their colour from shape to shape. */
export const SERIES = 24;

function proto(c: number, x: number, t: number, k: number) {
  const ph = k * 1.7;
  const u = x + t * 0.06;
  if (c === 0) return 0.62 * Math.sin(u * Math.PI * 3 + ph) + 0.08 * Math.sin(u * 23 + ph * 2);
  if (c === 1) {
    const x0 = Math.sin(ph) * 0.35;
    return 0.5 * Math.tanh(((u % 2) - 1 - x0) * 7) + 0.1 * Math.sin(u * 15 + ph);
  }
  const b = (((u * 0.7 + ph * 0.13) % 1) + 1) % 1;
  return 0.85 * Math.exp(-((b - 0.5) ** 2) / 0.004) - 0.25 + 0.06 * Math.sin(u * 31 + ph);
}

export function series(out: Float32Array, n: number, t: number, r: Randoms, sorted: boolean) {
  const per = Math.ceil(n / SERIES);
  for (let i = 0; i < n; i++) {
    const k = i % SERIES;
    const c = k % 3;
    const m = Math.floor(i / SERIES);
    const x = -1 + (2 * m) / (per - 1);
    const v = proto(c, x, t, k);
    let y: number;
    if (sorted) {
      const rank = Math.floor(k / 3) - 3.5; // 8 series per group
      y = -0.66 + c * 0.66 + v * 0.16 + rank * 0.018;
    } else {
      const off = Math.sin(k * 12.9898) * 0.45;
      y = off * 0.5 + v * 0.38;
    }
    out[i * 3] = x;
    out[i * 3 + 1] = y + (r.r2[i] - 0.5) * 0.008;
    out[i * 3 + 2] = sorted ? 0.4 + 0.6 * r.r3[i] : r.r3[i] * 1.6 - 0.8;
  }
}

/* ——— A latent space: a 3D embedding, turning slowly, where three groups appear without labels ——— */
export function clusters(out: Float32Array, n: number, t: number, r: Randoms) {
  const yaw = t * 0.18;
  const cy = Math.cos(yaw);
  const sy = Math.sin(yaw);
  const tilt = 0.35;
  const ct = Math.cos(tilt);
  const st = Math.sin(tilt);
  for (let i = 0; i < n; i++) {
    const g = i % 3;
    const a = g * 2.094 + 0.4;
    // Cluster centres on a ring, each a slightly elongated gaussian (a manifold, not a ball).
    const c = [0.7 * Math.cos(a), (g - 1) * 0.22, 0.7 * Math.sin(a)];
    const rad = Math.sqrt(-2 * Math.log(r.r2[i] + 1e-6)) * 0.095 * (1 + 0.06 * Math.sin(t * 0.8 + g));
    const th = r.r3[i] * Math.PI * 2;
    const ph = Math.acos(2 * r.r4[i] - 1);
    let x = c[0] + rad * Math.sin(ph) * Math.cos(th) * 1.5;
    let y = c[1] + rad * Math.sin(ph) * Math.sin(th) * 0.8;
    let z = c[2] + rad * Math.cos(ph);
    // Rotate around the vertical axis, then tilt toward the viewer.
    const xr = x * cy + z * sy;
    const zr = -x * sy + z * cy;
    x = xr;
    const yt = y * ct - zr * st;
    z = y * st + zr * ct;
    y = yt;
    out[i * 3] = x * 1.05;
    out[i * 3 + 1] = y * 1.7;
    out[i * 3 + 2] = Math.max(-1, Math.min(1, z * 1.4));
  }
}

/* ——— A small neural network with signals travelling forward through it ——— */
const LAYERS = [4, 6, 6, 3];
const node = (l: number, j: number): [number, number] => {
  const nL = LAYERS[l];
  return [-0.85 + (1.7 * l) / (LAYERS.length - 1), (j - (nL - 1) / 2) * 0.3];
};
export function network(out: Float32Array, n: number, t: number, r: Randoms) {
  for (let i = 0; i < n; i++) {
    let x: number, y: number, z: number;
    if (r.r1[i] < 0.5) {
      const l = Math.floor(r.r2[i] * LAYERS.length);
      const j = Math.floor(r.r3[i] * LAYERS[l]);
      const [nx, ny] = node(l, j);
      const rad = Math.sqrt(-2 * Math.log(r.r4[i] + 1e-6)) * 0.022;
      const th = r.r5[i] * Math.PI * 2;
      const pulse = 1 + 0.25 * Math.sin(t * 2.2 - l * 1.1);
      x = nx + Math.cos(th) * rad * pulse;
      y = ny + Math.sin(th) * rad * pulse * 1.6;
      z = 1;
    } else {
      const l = Math.floor(r.r2[i] * (LAYERS.length - 1));
      const a = node(l, Math.floor(r.r3[i] * LAYERS[l]));
      const b = node(l + 1, Math.floor(r.r4[i] * LAYERS[l + 1]));
      const p = (r.r5[i] + t * 0.3) % 1;
      x = a[0] + (b[0] - a[0]) * p;
      y = a[1] + (b[1] - a[1]) * p;
      z = -0.2 + 0.6 * Math.sin(p * Math.PI);
    }
    out[i * 3] = x;
    out[i * 3 + 1] = y / 0.85;
    out[i * 3 + 2] = z;
  }
}

/* ——— A calm field that breathes ——— */
export function field(out: Float32Array, n: number, t: number, r: Randoms) {
  for (let i = 0; i < n; i++) {
    // Scattered rather than on a grid: a regular grid of this density shimmers (moiré).
    const x = r.r1[i] * 2 - 1;
    const y = r.r2[i] * 2 - 1;
    const w = Math.sin(Math.hypot(x * 1.6, y) * 6 - t * 1.4);
    out[i * 3] = x;
    out[i * 3 + 1] = y + w * 0.05;
    out[i * 3 + 2] = w * 0.85;
  }
}
