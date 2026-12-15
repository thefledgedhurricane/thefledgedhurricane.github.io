'use client';

import { useEffect, useState } from 'react';

/** Press G to see the twelve-column grid the layout is built on. */
export default function GridOverlay() {
  const [on, setOn] = useState(false);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      if (t.closest('input, textarea, select, [contenteditable]')) return;
      if (e.key === 'g' || e.key === 'G') setOn((v) => !v);
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);
  if (!on) return null;
  return (
    <div aria-hidden className="pointer-events-none fixed inset-0 z-[80]">
      <div className="page grid h-full grid-cols-12 gap-6">
        {Array.from({ length: 12 }, (_, i) => (
          <div key={i} className="h-full bg-alert/[0.06] outline outline-1 outline-alert/20" />
        ))}
      </div>
    </div>
  );
}
