'use client';

import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react';
import * as THREE from 'three';
import { CARPET, TARGETS, START, makeWalks } from './trajectories';

export const PROFILE_COLORS = ['#0B1E3B', '#56769A', '#A23B2E'];
const IDLE = new THREE.Color('#A3A7AE');
const GAP = 0.9;
const SPREAD = CARPET.width + GAP;
const SPREAD_Z = CARPET.depth + GAP;

export type CarpetHandle = { setProgress: (p: number) => void };

const clamp = (v: number) => Math.min(1, Math.max(0, v));
const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

function carpet(opacity: number) {
  const g = new THREE.Group();
  const mat = new THREE.LineBasicMaterial({ color: '#CFD1D5', transparent: true, opacity });
  const rect = (cx: number, cz: number, w: number, d: number) => {
    const pts = [
      new THREE.Vector3(cx - w / 2, 0, cz - d / 2),
      new THREE.Vector3(cx + w / 2, 0, cz - d / 2),
      new THREE.Vector3(cx + w / 2, 0, cz + d / 2),
      new THREE.Vector3(cx - w / 2, 0, cz + d / 2),
    ];
    return new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), mat);
  };
  g.add(rect(0, 0, CARPET.width, CARPET.depth));
  const tileMat = new THREE.MeshBasicMaterial({ color: '#EEF2F7', transparent: true, opacity });
  for (const [x, z] of TARGETS) {
    g.add(rect(x, z, 0.3, 0.3));
    const tile = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.3), tileMat);
    tile.rotation.x = -Math.PI / 2;
    tile.position.set(x, -0.001, z);
    g.add(tile);
  }
  const start = rect(START[0], START[1], 0.16, 0.06);
  g.add(start);
  return { group: g, mat, tileMat };
}

const CarpetScene = forwardRef<CarpetHandle, { className?: string }>(function CarpetScene({ className }, ref) {
  const host = useRef<HTMLDivElement>(null);
  const api = useRef<CarpetHandle>({ setProgress: () => {} });

  useImperativeHandle(ref, () => ({ setProgress: (p) => api.current.setProgress(p) }), []);

  useEffect(() => {
    const el = host.current!;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    el.appendChild(renderer.domElement);
    renderer.domElement.style.display = 'block';

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(28, 1, 0.1, 100);

    const center = carpet(1);
    const sides = [carpet(0), carpet(0)];
    scene.add(center.group, ...sides.map((s) => s.group));

    const groups = [new THREE.Group(), new THREE.Group(), new THREE.Group()];
    groups.forEach((g) => scene.add(g));

    const walks = makeWalks();
    const lines = walks.map((w) => {
      const geo = new THREE.BufferGeometry().setFromPoints(w.points.map(([x, z]) => new THREE.Vector3(x, 0.002, z)));
      const mat = new THREE.LineBasicMaterial({ color: IDLE.clone(), transparent: true, opacity: 0.4 });
      const line = new THREE.Line(geo, mat);
      groups[w.profile].add(line);
      return { line, mat, total: w.points.length, profile: w.profile, target: new THREE.Color(PROFILE_COLORS[w.profile]) };
    });

    let progress = 0;
    let width = 1;
    let height = 1;

    function render() {
      const draw = clamp(progress / 0.38);
      const tint = clamp((progress - 0.4) / 0.18);
      const split = ease(clamp((progress - 0.6) / 0.32));

      lines.forEach((l, i) => {
        // Stagger the drawing so walks appear one after another.
        const local = clamp(draw * 1.6 - (i / lines.length) * 0.6);
        l.line.geometry.setDrawRange(0, Math.floor(local * l.total));
        l.mat.color.copy(IDLE).lerp(l.target, tint);
        l.mat.opacity = 0.32 + 0.4 * tint;
      });

      // Wide screens spread the three carpets side by side, narrow ones stack them.
      const aspect = width / height;
      const stacked = aspect < 1.1;
      const axis = stacked ? 'z' : 'x';
      const dist3 = (stacked ? SPREAD_Z : SPREAD) * split;
      for (const o of [groups[0], groups[2], sides[0].group, sides[1].group]) o.position.set(0, 0, 0);
      groups[0].position[axis] = -dist3;
      groups[2].position[axis] = dist3;
      sides[0].group.position[axis] = -dist3;
      sides[1].group.position[axis] = dist3;
      sides.forEach((s) => {
        s.mat.opacity = split;
        s.tileMat.opacity = split;
      });

      // Frame one carpet, then all three.
      const needW = CARPET.width + 0.6 + (stacked ? 0 : SPREAD * 2 * split);
      const needD = CARPET.depth + 0.8 + (stacked ? SPREAD_Z * 2 * split : 0);
      const vfov = (camera.fov * Math.PI) / 180;
      const distW = needW / 2 / (Math.tan(vfov / 2) * aspect);
      const distD = needD / 2 / Math.tan(vfov / 2);
      const dist = Math.max(distW, distD) * 1.05;
      const tilt = THREE.MathUtils.lerp(stacked ? 1.15 : 0.95, stacked ? 1.5 : 1.2, split); // radians from horizontal
      camera.position.set(0, Math.sin(tilt) * dist, Math.cos(tilt) * dist);
      camera.lookAt(0, 0, 0.05);

      renderer.render(scene, camera);
    }

    function resize() {
      width = el.clientWidth;
      height = el.clientHeight;
      renderer.setSize(width, height, false);
      renderer.domElement.style.width = '100%';
      renderer.domElement.style.height = '100%';
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
      render();
    }

    let raf = 0;
    api.current.setProgress = (p) => {
      progress = p;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(render);
    };

    const ro = new ResizeObserver(resize);
    ro.observe(el);
    resize();

    return () => {
      cancelAnimationFrame(raf);
      ro.disconnect();
      lines.forEach((l) => {
        l.line.geometry.dispose();
        l.mat.dispose();
      });
      [center, ...sides].forEach((c) => {
        c.group.traverse((o) => (o as THREE.Line).geometry?.dispose());
        c.mat.dispose();
        c.tileMat.dispose();
      });
      renderer.dispose();
      el.removeChild(renderer.domElement);
    };
  }, []);

  return <div ref={host} className={className} aria-hidden />;
});

export default CarpetScene;
