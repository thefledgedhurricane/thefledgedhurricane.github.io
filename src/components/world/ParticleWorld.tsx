'use client';

import { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { getGsap, introDone, prefersReducedMotion } from '../motion/gsap';
import { clusters, field, makeRandoms, network, series, uniformShapes, type ShapeName } from './shapes';

/**
 * One field of points that travels down the home page and tells the research story:
 * raw time series, the same series sorted into groups, clusters in an embedding space,
 * a network, then a calm field. Each section marks where the points should gather with an
 * empty element carrying data-world="<shape>"; the points follow that element as it scrolls.
 *
 * Desktop only (≥ 1024 px), and off when animations are reduced.
 */

const NAVY = new THREE.Color('#0B1E3B');
const PAPER = new THREE.Color('#FFFFFF');
const DURATION = 1.7;

const vertex = /* glsl */ `
  attribute float aSeed;
  attribute float aGroup;
  uniform vec2 uMouse;
  uniform float uMouseOn;
  uniform float uTime;
  uniform float uJitter;
  uniform float uPixelRatio;
  uniform float uSize;
  varying float vAlpha;
  varying float vGroup;
  void main() {
    vec3 p = position;
    float depth = p.z * 0.5 + 0.5;
    vec2 d = p.xy - uMouse;
    float dist = length(d);
    float push = smoothstep(150.0, 0.0, dist) * uMouseOn;
    p.xy += (d / max(dist, 1.0)) * push * 46.0;
    p.xy += vec2(sin(aSeed * 91.0 + uTime * 3.1), cos(aSeed * 47.0 + uTime * 2.7)) * uJitter;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(p.xy, 0.0, 1.0);
    gl_PointSize = uSize * uPixelRatio * (0.65 + 0.7 * depth) * (1.0 + push * 0.8);
    vAlpha = 0.28 + 0.72 * depth;
    vGroup = aGroup;
  }
`;

const fragment = /* glsl */ `
  uniform vec3 uColor;
  uniform vec3 uG0;
  uniform vec3 uG1;
  uniform vec3 uG2;
  uniform float uTint;
  uniform float uOpacity;
  varying float vAlpha;
  varying float vGroup;
  void main() {
    vec2 c = gl_PointCoord - 0.5;
    float r = length(c);
    if (r > 0.5) discard;
    vec3 g = vGroup < 0.5 ? uG0 : (vGroup < 1.5 ? uG1 : uG2);
    vec3 col = mix(uColor, g, uTint);
    gl_FragColor = vec4(col, vAlpha * uOpacity * smoothstep(0.5, 0.32, r));
  }
`;

type Anchor = {
  el: HTMLElement;
  shape: ShapeName;
  light: boolean;
  opacity: number;
  tint: number;
};

export default function ParticleWorld() {
  const host = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (prefersReducedMotion() || !window.matchMedia('(min-width: 1024px)').matches) return;
    const canvas = document.createElement('canvas');
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: false, powerPreference: 'high-performance' });
    } catch {
      return;
    }
    host.current!.appendChild(canvas);
    const { gsap, ScrollTrigger } = getGsap();

    const N = 7200;
    const rnd = makeRandoms(N);
    const seeds = Float32Array.from({ length: N }, (_, i) => rnd.r5[i]);
    const groups = Float32Array.from({ length: N }, (_, i) => i % 3);
    const stagger = Float32Array.from({ length: N }, (_, i) => (i % 24) / 24 * 0.6 + rnd.r4[i] * 0.4);

    const cur = new Float32Array(N * 3); // what is drawn, in page pixels relative to the viewport
    const from = new Float32Array(N * 3); // snapshot taken when a transition starts
    const norm = new Float32Array(N * 3); // target shape, normalized
    let fromScroll = 0;

    const geo = new THREE.BufferGeometry();
    const posAttr = new THREE.BufferAttribute(cur, 3);
    posAttr.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('position', posAttr);
    geo.setAttribute('aSeed', new THREE.BufferAttribute(seeds, 1));
    geo.setAttribute('aGroup', new THREE.BufferAttribute(groups, 1));

    const uniforms = {
      uMouse: { value: new THREE.Vector2(-9999, -9999) },
      uMouseOn: { value: 0 },
      uTime: { value: 0 },
      uJitter: { value: 0 },
      uPixelRatio: { value: Math.min(window.devicePixelRatio, 2) },
      uSize: { value: 2.6 },
      uColor: { value: NAVY.clone() },
      uG0: { value: new THREE.Color('#0B1E3B') },
      uG1: { value: new THREE.Color('#56769A') },
      uG2: { value: new THREE.Color('#A23B2E') },
      uTint: { value: 0 },
      uOpacity: { value: 0 },
    };
    const mat = new THREE.ShaderMaterial({ vertexShader: vertex, fragmentShader: fragment, uniforms, transparent: true, depthTest: false });
    const points = new THREE.Points(geo, mat);
    points.frustumCulled = false;
    const scene = new THREE.Scene();
    scene.add(points);
    const camera = new THREE.OrthographicCamera(0, 1, 0, 1, -10, 10);

    const resize = () => {
      const w = window.innerWidth;
      const h = window.innerHeight;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.setSize(w, h, false);
      canvas.style.width = '100%';
      canvas.style.height = '100%';
      camera.right = w;
      camera.bottom = h;
      camera.updateProjectionMatrix();
    };
    resize();
    window.addEventListener('resize', resize);

    const anchors: Anchor[] = [...document.querySelectorAll<HTMLElement>('[data-world]')].map((el) => ({
      el,
      shape: el.dataset.world as ShapeName,
      light: el.dataset.worldTone === 'light',
      opacity: el.dataset.world === 'none' ? 0 : Number(el.dataset.worldOpacity ?? 1),
      tint: Number(el.dataset.worldTint ?? 0),
    }));
    if (!anchors.length) return;

    let active = 0;
    let start = -1; // time the current transition started; -1 when settled
    let clock = 0;

    const shapeAt = (a: Anchor, t: number) => {
      switch (a.shape) {
        case 'series':
          return series(norm, N, t, rnd, false);
        case 'sorted':
          return series(norm, N, t, rnd, true);
        case 'clusters':
          return clusters(norm, N, t, rnd);
        case 'network':
          return network(norm, N, t, rnd);
        case 'field':
          return field(norm, N, t, rnd);
      }
    };

    const go = (i: number) => {
      if (i === active) return;
      from.set(cur);
      fromScroll = window.scrollY;
      start = clock;
      active = i;
      const a = anchors[i];
      gsap.to(uniforms.uOpacity, { value: a.opacity, duration: a.opacity ? 1.2 : 0.6, ease: 'power2.out', overwrite: true });
      gsap.to(uniforms.uTint, { value: a.tint, duration: 1.4, ease: 'power2.inOut', overwrite: true });
      const c = a.light ? PAPER : NAVY;
      gsap.to(uniforms.uColor.value, { r: c.r, g: c.g, b: c.b, duration: 0.9, ease: 'power2.inOut', overwrite: true });
    };

    const triggers = anchors.map((a, i) =>
      ScrollTrigger.create({
        trigger: a.el.closest('section') ?? a.el.parentElement!,
        start: 'top 55%',
        end: 'bottom 55%',
        onToggle: (self) => self.isActive && go(i),
      }),
    );

    // Pointer: the points step aside around the cursor.
    const onMove = (e: PointerEvent) => {
      uniforms.uMouse.value.set(e.clientX, e.clientY);
      gsap.to(uniforms.uMouseOn, { value: 1, duration: 0.4, overwrite: true });
    };
    const onLeave = () => gsap.to(uniforms.uMouseOn, { value: 0, duration: 0.6, overwrite: true });
    window.addEventListener('pointermove', onMove);
    document.documentElement.addEventListener('pointerleave', onLeave);

    const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

    const tick = (_time: number, deltaMs: number) => {
      clock += Math.min(deltaMs, 50) / 1000;
      uniforms.uTime.value = clock;
      const lenis = (window as Window & { __lenis?: { velocity: number } }).__lenis;
      const v = Math.min(Math.abs(lenis?.velocity ?? 0) * 0.5, 12);
      uniforms.uJitter.value += (v - uniforms.uJitter.value) * 0.08;

      const a = anchors[active];
      const k = start < 0 ? 1 : (clock - start) / DURATION;
      if (a.shape !== 'none') {
        shapeAt(a, clock);
        const r = a.el.getBoundingClientRect();
        const cx = r.left + r.width / 2;
        const cy = r.top + r.height / 2;
        const uni = uniformShapes[a.shape];
        const sx = uni ? Math.min(r.width, r.height) / 2 : r.width / 2;
        const sy = uni ? Math.min(r.width, r.height) / 2 : r.height / 2;
        const dy = window.scrollY - fromScroll;
        for (let i = 0; i < N; i++) {
          const j = i * 3;
          const tx = cx + norm[j] * sx;
          const ty = cy + norm[j + 1] * sy;
          const tz = norm[j + 2];
          if (k >= 1.6) {
            cur[j] = tx;
            cur[j + 1] = ty;
            cur[j + 2] = tz;
          } else {
            const e = ease(Math.min(1, Math.max(0, (k - stagger[i] * 0.6) / 0.6)));
            const fy = from[j + 1] - dy;
            const swirl = Math.sin(e * Math.PI) * (seeds[i] - 0.5) * 220;
            cur[j] = from[j] + (tx - from[j]) * e + swirl;
            cur[j + 1] = fy + (ty - fy) * e;
            cur[j + 2] = from[j + 2] + (tz - from[j + 2]) * e;
          }
        }
        if (k >= 1.6) start = -1;
        posAttr.needsUpdate = true;
      }
      renderer.render(scene, camera);
    };

    let started = false;
    introDone().then(() => {
      // Start from the first anchor, its shape already in place, and fade it in.
      const first = anchors[0];
      shapeAt(first, 0);
      const r = first.el.getBoundingClientRect();
      for (let i = 0; i < N * 3; i += 3) {
        cur[i] = r.left + r.width / 2 + norm[i] * r.width / 2;
        cur[i + 1] = r.top + r.height / 2 + norm[i + 1] * r.height / 2;
        cur[i + 2] = norm[i + 2];
      }
      // Draw-in: the series sweep in from the left.
      from.set(cur);
      for (let i = 0; i < N * 3; i += 3) from[i] = r.left - 40;
      fromScroll = window.scrollY;
      start = clock;
      gsap.to(uniforms.uOpacity, { value: first.opacity, duration: 1.2, ease: 'power2.out' });
      gsap.ticker.add(tick);
      started = true;
      ScrollTrigger.refresh();
    });

    return () => {
      if (started) gsap.ticker.remove(tick);
      triggers.forEach((t) => t.kill());
      window.removeEventListener('resize', resize);
      window.removeEventListener('pointermove', onMove);
      document.documentElement.removeEventListener('pointerleave', onLeave);
      geo.dispose();
      mat.dispose();
      renderer.dispose();
      canvas.remove();
    };
  }, []);

  return <div ref={host} aria-hidden className="pointer-events-none fixed inset-0 z-[60]" />;
}
