// Simulated walks on a VR Magic Carpet layout, used only to illustrate the method.
// Units: metres on the floor plane (x to the right, z towards the viewer).

export const CARPET = { width: 3.0, depth: 2.4 };

// Nine targets in the irregular Corsi arrangement, centred on the carpet.
export const TARGETS: [number, number][] = [
  [-1.05, -0.85],
  [0.15, -0.95],
  [1.1, -0.7],
  [-0.55, -0.25],
  [0.6, -0.15],
  [-1.15, 0.3],
  [0.05, 0.4],
  [1.05, 0.45],
  [-0.4, 0.9],
];

export const START: [number, number] = [0, 1.15];

export type Profile = 0 | 1 | 2;

export const PROFILES = [
  { label: 'Trajectoires directes', note: 'Déplacements fluides, cibles atteintes sans détour.' },
  { label: 'Trajectoires hésitantes', note: 'Ralentissements et corrections de direction.' },
  { label: 'Trajectoires désorientées', note: 'Boucles, dépassements et cibles erronées.' },
] as const;

export type Walk = { profile: Profile; points: [number, number][] };

function rng(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/** Centripetal-ish Catmull-Rom through control points, sampled evenly per segment. */
function spline(ctrl: [number, number][], perSeg: number): [number, number][] {
  const out: [number, number][] = [];
  const p = [ctrl[0], ...ctrl, ctrl[ctrl.length - 1]];
  for (let i = 1; i < p.length - 2; i++) {
    const [p0, p1, p2, p3] = [p[i - 1], p[i], p[i + 1], p[i + 2]];
    for (let j = 0; j < perSeg; j++) {
      const t = j / perSeg;
      const t2 = t * t;
      const t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) =>
        0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  out.push(ctrl[ctrl.length - 1]);
  return out;
}

export function makeWalks(count = 36, seed = 7): Walk[] {
  const r = rng(seed);
  const walks: Walk[] = [];
  for (let n = 0; n < count; n++) {
    const profile: Profile = n % 9 < 4 ? 0 : n % 9 < 7 ? 1 : 2;
    const order = [...TARGETS.keys()].sort(() => r() - 0.5).slice(0, 4);
    const ctrl: [number, number][] = [[START[0] + (r() - 0.5) * 0.2, START[1]]];

    for (const idx of order) {
      const [tx, tz] = TARGETS[idx];
      const [px, pz] = ctrl[ctrl.length - 1];
      const mx = (px + tx) / 2;
      const mz = (pz + tz) / 2;
      const nx = -(tz - pz);
      const nz = tx - px;

      if (profile === 0) {
        const bend = (r() - 0.5) * 0.15;
        ctrl.push([mx + nx * bend, mz + nz * bend]);
      } else if (profile === 1) {
        const bend = (r() - 0.5) * 0.5;
        ctrl.push([mx + nx * bend, mz + nz * bend]);
        ctrl.push([tx + (r() - 0.5) * 0.25, tz + (r() - 0.5) * 0.25]);
      } else {
        // Wrong target first, then a loop back.
        const wrong = TARGETS[Math.floor(r() * TARGETS.length)];
        ctrl.push([(mx + wrong[0]) / 2 + (r() - 0.5) * 0.5, (mz + wrong[1]) / 2 + (r() - 0.5) * 0.5]);
        ctrl.push([wrong[0] + (r() - 0.5) * 0.3, wrong[1] + (r() - 0.5) * 0.3]);
        ctrl.push([tx + (r() - 0.5) * 0.6, tz + (r() - 0.5) * 0.6]);
      }
      const jitter = profile === 0 ? 0.04 : profile === 1 ? 0.08 : 0.12;
      ctrl.push([tx + (r() - 0.5) * jitter, tz + (r() - 0.5) * jitter]);
    }
    walks.push({ profile, points: spline(ctrl, 14) });
  }
  return walks;
}
