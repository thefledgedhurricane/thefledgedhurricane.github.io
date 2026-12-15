'use client';

import { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { getGsap, introDone, prefersReducedMotion } from './gsap';

const vertex = /* glsl */ `
  varying vec2 vUv;
  void main() {
    vUv = uv;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

// A soft lens follows the cursor: the photo ripples and splits its channels slightly under it.
const fragment = /* glsl */ `
  uniform sampler2D uTex;
  uniform vec2 uMouse;
  uniform float uHover;
  uniform float uTime;
  uniform vec2 uCover;
  uniform float uScan;
  varying vec2 vUv;

  void main() {
    vec2 uv = (vUv - 0.5) * uCover + 0.5;
    vec2 d = vUv - uMouse;
    float dist = length(d * vec2(1.0, 1.25));
    float lens = smoothstep(0.32, 0.0, dist) * uHover;
    float wave = sin(dist * 38.0 - uTime * 3.0) * 0.006 * lens;
    vec2 offset = normalize(d + 1e-5) * (wave - 0.02 * lens);
    float r = texture2D(uTex, uv + offset * 1.25).r;
    float g = texture2D(uTex, uv + offset).g;
    float b = texture2D(uTex, uv + offset * 0.75).b;
    vec3 photo = vec3(r, g, b);

    // Depth-scan: above the sweep line the face is read as a dot field, below it resolves into the photo.
    float lum = dot(photo, vec3(0.299, 0.587, 0.114));
    vec2 cell = fract(vUv * vec2(64.0, 80.0)) - 0.5;
    float radius = (1.0 - lum) * 0.5 + 0.06;
    float dots = smoothstep(radius, radius - 0.1, length(cell));
    vec3 field = mix(vec3(0.97, 0.98, 1.0), vec3(0.043, 0.118, 0.231), dots);
    float y = 1.0 - vUv.y;
    float behind = uScan - y;
    float notYet = 1.0 - smoothstep(-0.004, 0.0, behind);
    float trail = smoothstep(0.0, 0.015, behind) * (1.0 - smoothstep(0.05, 0.28, behind));
    float line = smoothstep(0.01, 0.0, abs(behind));
    vec3 col = mix(photo, field, max(notYet, trail * 0.85));
    col = mix(col, vec3(0.62, 0.77, 1.0), line * 0.9);
    gl_FragColor = vec4(col, 1.0);
  }
`;

export default function PortraitGL({ src, alt }: { src: string; alt: string }) {
  const host = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = host.current!;
    if (prefersReducedMotion() || window.matchMedia('(hover: none)').matches) return;
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: false, alpha: true });
    } catch {
      return;
    }
    const { gsap } = getGsap();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    const canvas = renderer.domElement;
    canvas.className = 'absolute inset-0 h-full w-full';
    const scene = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(-0.5, 0.5, 0.5, -0.5, 0, 1);
    const uniforms = {
      uTex: { value: null as THREE.Texture | null },
      uMouse: { value: new THREE.Vector2(0.5, 0.5) },
      uHover: { value: 0 },
      uTime: { value: 0 },
      uCover: { value: new THREE.Vector2(1, 1) },
      uScan: { value: 0 },
    };
    const mesh = new THREE.Mesh(
      new THREE.PlaneGeometry(1, 1),
      new THREE.ShaderMaterial({ vertexShader: vertex, fragmentShader: fragment, uniforms }),
    );
    scene.add(mesh);

    let imgAspect = 1;
    const resize = () => {
      const w = el.clientWidth;
      const h = el.clientHeight;
      renderer.setSize(w, h, false);
      const boxAspect = w / h;
      // object-fit: cover
      uniforms.uCover.value.set(boxAspect < imgAspect ? boxAspect / imgAspect : 1, boxAspect < imgAspect ? 1 : imgAspect / boxAspect);
    };

    let running = false;
    let scanning = false;
    const scan = () => {
      if (scanning) return;
      scanning = true;
      requestAnimationFrame(loop);
      gsap.fromTo(uniforms.uScan, { value: -0.05 }, { value: 1.35, duration: 2.4, ease: 'power2.inOut', onComplete: () => void (scanning = false) });
    };
    const loop = () => {
      uniforms.uTime.value += 0.016;
      renderer.render(scene, camera);
      if (running || scanning || uniforms.uHover.value > 0.001) requestAnimationFrame(loop);
    };

    new THREE.TextureLoader().load(src, (tex) => {
      tex.colorSpace = THREE.SRGBColorSpace;
      uniforms.uTex.value = tex;
      imgAspect = tex.image.width / tex.image.height;
      el.appendChild(canvas);
      resize();
      renderer.render(scene, camera);
      introDone().then(() => setTimeout(scan, 900));
    });

    const target = { x: 0.5, y: 0.5 };
    const onMove = (e: PointerEvent) => {
      const r = el.getBoundingClientRect();
      target.x = (e.clientX - r.left) / r.width;
      target.y = 1 - (e.clientY - r.top) / r.height;
      gsap.to(uniforms.uMouse.value, { x: target.x, y: target.y, duration: 0.6, ease: 'power3.out' });
    };
    const onEnter = () => {
      running = true;
      if (uniforms.uScan.value > 1.3) scan();
      gsap.to(uniforms.uHover, { value: 1, duration: 0.8, ease: 'power2.out' });
      requestAnimationFrame(loop);
    };
    const onLeave = () => {
      running = false;
      gsap.to(uniforms.uHover, { value: 0, duration: 0.9, ease: 'power2.out' });
    };
    el.addEventListener('pointermove', onMove);
    el.addEventListener('pointerenter', onEnter);
    el.addEventListener('pointerleave', onLeave);
    const ro = new ResizeObserver(() => {
      resize();
      renderer.render(scene, camera);
    });
    ro.observe(el);

    return () => {
      running = false;
      ro.disconnect();
      el.removeEventListener('pointermove', onMove);
      el.removeEventListener('pointerenter', onEnter);
      el.removeEventListener('pointerleave', onLeave);
      uniforms.uTex.value?.dispose();
      mesh.geometry.dispose();
      (mesh.material as THREE.Material).dispose();
      renderer.dispose();
      canvas.remove();
    };
  }, [src]);

  return (
    <div ref={host} className="relative h-full w-full">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={src} alt={alt} className="h-full w-full object-cover" />
    </div>
  );
}
