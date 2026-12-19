import data from '../../content/articles.json';

export type Block = { h?: string; p?: string; code?: string };
export type Article = { slug: string; title: string; date: string; description: string; visual: string[]; blocks: Block[] };

export const articles = data as Article[];
export const getArticle = (slug: string) => articles.find((a) => a.slug === slug);
export const frDate = (d: string) =>
  new Date(d).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
