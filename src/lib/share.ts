import type { Metadata } from 'next';

/** Title, description and thumbnail shown when a page is shared. Images: scripts/make_og.mjs. */
export function share(image: string, title: string, description: string, type: 'website' | 'article' = 'website'): Metadata {
  const images = [{ url: `/og/${image}.png`, width: 1200, height: 627, alt: title }];
  return {
    title,
    description,
    openGraph: { type, locale: 'fr_FR', title, description, images },
    twitter: { card: 'summary_large_image', title, description, images },
  };
}
