'use client';

import { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Prism from 'prismjs';
import 'prismjs/components/prism-python';
import 'prismjs/components/prism-c';
import 'prismjs/components/prism-javascript';
import 'prismjs/components/prism-typescript';
import 'prismjs/components/prism-bash';
import 'prismjs/components/prism-sql';
import 'prismjs/components/prism-json';

const aliases: Record<string, string> = { py: 'python', js: 'javascript', ts: 'typescript', sh: 'bash', shell: 'bash', html: 'markup' };

export function CodeBlock({ code, language, title }: { code: string; language?: string; title?: string }) {
  const [copied, setCopied] = useState(false);
  const lang = aliases[language ?? ''] ?? language ?? '';
  const grammar = Prism.languages[lang];
  const html = grammar ? Prism.highlight(code, grammar, lang) : escapeHtml(code);

  return (
    <figure className="not-prose my-8 overflow-hidden rounded-[2px] bg-navy-950">
      <figcaption className="flex items-center justify-between border-b border-navy-800 px-5 py-2.5 text-[13px] text-navy-300">
        <span>{title ?? language ?? 'Code'}</span>
        <button
          type="button"
          onClick={() => {
            navigator.clipboard.writeText(code);
            setCopied(true);
            setTimeout(() => setCopied(false), 1800);
          }}
          className="text-navy-200 transition-colors hover:text-steel-200"
        >
          {copied ? 'Copié' : 'Copier'}
        </button>
      </figcaption>
      <pre className={`language-${lang} overflow-x-auto p-5`}>
        <code className={`language-${lang}`} dangerouslySetInnerHTML={{ __html: html }} />
      </pre>
    </figure>
  );
}

function escapeHtml(s: string) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

export default function Markdown({ children }: { children: string }) {
  return (
    <div className="prose prose-house max-w-none prose-headings:prose-headings:font-normal prose-h3:text-2xl prose-code:rounded-sm prose-code:bg-ink-200 prose-code:px-1.5 prose-code:py-0.5 prose-code:font-normal prose-code:before:content-none prose-code:after:content-none prose-li:my-1 prose-img:mx-auto">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          pre: ({ children }) => <>{children}</>,
          code({ className, children }) {
            const match = /language-(\w+)/.exec(className || '');
            const text = String(children).replace(/\n$/, '');
            if (!match && !text.includes('\n')) return <code>{children}</code>;
            return <CodeBlock code={text} language={match?.[1]} />;
          },
          img({ src, alt }) {
            return (
              <figure className="not-prose my-10 border-y border-ink-300 py-6 text-center">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={typeof src === 'string' ? src : ''} alt={alt ?? ''} className="mx-auto max-h-[420px] w-auto" />
                {alt && <figcaption className="mt-4 text-[14px] text-ink-600">{alt}</figcaption>}
              </figure>
            );
          },
        }}
      >
        {children}
      </ReactMarkdown>
    </div>
  );
}
