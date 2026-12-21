const LAYERS = [3, 5, 5, 2];
const W = 640;
const H = 420;

const nodes = LAYERS.map((n, l) =>
  Array.from({ length: n }, (_, i) => ({ x: 60 + (l * (W - 120)) / (LAYERS.length - 1), y: (H * (i + 1)) / (n + 1) })),
);
const edges = nodes.slice(0, -1).flatMap((layer, l) => layer.flatMap((a, i) => nodes[l + 1].map((b, j) => ({ a, b, l, k: i * 3 + j }))));

const steps = [
  { title: 'Comprendre', body: 'Partir d’un problème concret et dire ce qui entre, ce qui sort et ce que l’on cherche.' },
  { title: 'Construire', body: 'Écrire, essayer, se tromper et corriger, un petit pas après l’autre.' },
  { title: 'Vérifier', body: 'Tester son résultat et savoir l’expliquer avec ses propres mots.' },
];

/** A small network with signals running through it, next to the three steps of a lesson. */
export default function LearningMotion() {
  return (
    <section aria-labelledby="apprendre-titre" className="bg-paper py-24 lg:py-36">
      <div className="page grid gap-14 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <h2 id="apprendre-titre" className="text-[clamp(2.2rem,4.4vw,4rem)]">
            Apprendre en faisant
          </h2>
          <ol className="ledger mt-10 border-t border-ink-900">
            {steps.map((s, i) => (
              <li key={s.title} className="grid grid-cols-[2.5rem_1fr] gap-x-3 py-6">
                <span className="num text-navy-400">{i + 1}</span>
                <p className="text-[22px] font-medium tracking-[-0.02em] text-ink-900">{s.title}</p>
                <p className="col-start-2 mt-2 max-w-measure text-ink-700">{s.body}</p>
              </li>
            ))}
          </ol>
        </div>
        <svg viewBox={`0 0 ${W} ${H}`} aria-hidden className="h-auto w-full self-center lg:col-span-6 lg:col-start-7">
          {edges.map((e, n) => (
            <g key={n}>
              <line x1={e.a.x} y1={e.a.y} x2={e.b.x} y2={e.b.y} className="stroke-ink-200" />
              {e.k % 3 === 0 && (
                <line
                  x1={e.a.x}
                  y1={e.a.y}
                  x2={e.b.x}
                  y2={e.b.y}
                  pathLength={100}
                  className="net-signal stroke-navy-600"
                  style={{ animationDelay: `${e.l * 0.9 + (e.k % 5) * 0.12}s` }}
                />
              )}
            </g>
          ))}
          {nodes.flatMap((layer, l) =>
            layer.map((p, i) => (
              <circle key={`${l}-${i}`} cx={p.x} cy={p.y} r={11} className="net-node fill-navy-900" style={{ animationDelay: `${l * 0.9 + i * 0.08}s` }} />
            )),
          )}
        </svg>
      </div>
    </section>
  );
}
