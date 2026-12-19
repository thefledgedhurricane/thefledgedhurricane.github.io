// Prompt checker shared by the slide deck and the exercise page. Runs in the browser; nothing is sent anywhere.
const CRITERIA = [
  ['Qui vous êtes', /\b(je suis|je tiens|je g[eè]re|nous sommes|notre|mon (magasin|entreprise|atelier|caf[eé]|salon))|أنا|نحن/i],
  ['Une tâche précise', /\b([eé]cri[st]|r[eé]dige|propose|pr[eé]pare|traduis|r[eé]sume|corrige|explique|classe|calcule|donne|pr[eé]sente)|اكتب|ترجم|لخص|رتب|اشرح/i],
  ['Pour qui', /\b(client|fournisseur|famille|destin[eé]|pour (les|mes|des|un|une|notre))|زبون|للزبائن/i],
  ['Des faits', /\d|:\s*\S/],
  ['Des interdits', /\b(ne |n['’]|sans |aucun|jamais|[eé]vite|interdit)|لا |بدون|دون /i],
  ['La forme', /\b(lignes?|phrases?|mots|tableau|liste|message|ton|court|poli|simple)|أسطر|قصير/i],
  ['Une question en retour', /(pose|demande)[- ]moi|manque|pose[- ]la|اسألني|سولني/i],
];
const DANGERS = [
  ['un numéro de téléphone', /(\+212|\b0)[ .-]?[5-7]([ .-]?\d){8}\b/],
  ['une adresse e-mail', /[^\s@]+@[^\s@]+\.[a-z]{2,}/i],
  ['un numéro de carte nationale', /\b[A-Z]{1,2}\d{5,7}\b/],
  ['un numéro de compte bancaire', /\b(\d[ ]?){20,24}\b/],
  ['un mot de passe', /mot de passe\s*(est|:|=)/i],
];
function checkPrompt(text) {
  return {
    found: CRITERIA.map(([name, re]) => [name, re.test(text)]),
    dangers: DANGERS.filter(([, re]) => re.test(text)).map(([name]) => name),
  };
}
if (typeof module !== 'undefined') module.exports = { checkPrompt };
