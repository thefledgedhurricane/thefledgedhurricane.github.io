"""Next.js · 6 : images, polices, référencement."""
from fk import *

S = Session("nextjs-vercel", "c06-images-et-referencement", "Images, polices et référencement",
            "Charger moins, ne pas sauter, et bien apparaître dans Google et sur WhatsApp", part="Protéger et montrer")

S.section("Le lien partagé sans image",
    lead("Amina envoie sa page sur WhatsApp : une adresse grise, sans photo ni titre. Personne ne clique. Et sur la page, une photo de 6 Mo met neuf secondes. Deux détails, la moitié des visites.")
    + goals(["servir des images légères ;", "charger une police sans saut ;", "écrire titre, description et aperçu de chaque page ;", "aider les moteurs à comprendre un produit."]))

S.chapter("Images et polices", "Le plus gros du poids")
S.section("next/image", nxt("""
import Image from "next/image";

export default function Fiche() {
  return (
    <main>
      <Image src="/tapis.jpg" alt="Tapis berbère à losanges rouges" width={1600} height={1200}
             sizes="(width >= 60rem) 50vw, 100vw" preload />
    </main>
  );
}
""", "app/page.tsx", [{"p": "/", "extrait": r' srcSet="([^"]*)"', "note": "tailles proposées"}], config="images: { formats: ['image/avif', 'image/webp'], deviceSizes: [640, 1080, 1920], imageSizes: [256] }", max=400)
    + tbl(["Propriété", "Effet"], [["<code>width</code>, <code>height</code>", "réservent la place"], ["<code>sizes</code>", "le navigateur choisit la bonne largeur"], ["<code>preload</code>", "pour la grande image du haut ; <code>priority</code> avant Next.js 16"], ["<code>placeholder=\"blur\"</code>", "un flou en attendant"], ["<code>fill</code>", "remplit le parent, quand les dimensions sont inconnues"]]) + co("warn", "Images venues d’ailleurs", "Il faut déclarer les domaines permis dans <code>images.remotePatterns</code>. Sans limite, n’importe qui ferait redimensionner ses images à vos frais."))
S.section("Les polices", fichier("""
import { Noto_Sans, Noto_Sans_Arabic } from "next/font/google";

const latin = Noto_Sans({ subsets: ["latin"], variable: "--latin" });
const arabe = Noto_Sans_Arabic({ subsets: ["arabic"], variable: "--arabe" });

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="fr" className={`${latin.variable} ${arabe.variable}`}><body>{children}</body></html>;
}
/* CSS : body { font-family: var(--latin), var(--arabe), sans-serif; } */
""", "app/layout.tsx", size="xs") + co("key", "Aucune demande à Google par vos visiteurs", "La police est téléchargée pendant le build et servie par votre site. Une police de secours aux mêmes proportions évite le saut du texte. Une police variable remplace quatre fichiers."))

S.chapter("Être trouvé", "Titre, aperçu, plan du site")
S.section("Les métadonnées", nxt("""
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { lireProduit } from "@/lib/produits";
type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const p = await lireProduit((await params).id);
  if (!p) return {};
  return {
    title: p.nom,                                             // le layout ajoute « | Souqly »
    description: p.texte.slice(0, 155),
    alternates: { canonical: `/produits/${p.id}` },
    openGraph: { title: p.nom, images: [`/produits/${p.id}/apercu.png`] },
  };
}

export default async function Fiche({ params }: Props) {
  const p = await lireProduit((await params).id);
  if (!p) notFound();
  return <h1>{p.nom}</h1>;
}
""", "app/produits/[id]/page.tsx", [{"p": "/produits/2", "extrait": r'<title>.*?</title>|<meta (?:name="description"|property="og:(?:title|image)")[^>]*>|<link rel="canonical"[^>]*>'}], max=600, files={
    "lib/produits.ts": 'import { cache } from "react";\nexport const lireProduit = cache(async (id: string) => id === "2" ? { id: 2, nom: "Vase bleu de Safi", texte: "Tourné et peint à la main à Safi. Hauteur 30 cm." } : null);\n',
    "app/layout.tsx": 'import type { Metadata } from "next";\nexport const metadata: Metadata = { metadataBase: new URL("https://souqly.example"), title: { default: "Souqly", template: "%s | Souqly" } };\nexport default function L({ children }: { children: React.ReactNode }) { return <html lang="fr"><body>{children}</body></html>; }'})
    + tbl(["Élément", "Conseil"], [["titre", "unique, 60 caractères environ, le plus important d’abord"], ["description", "une vraie phrase qui donne envie ; le moteur peut en choisir une autre"], ["<code>canonical</code>", "l’adresse officielle, sans filtre ni suivi"], ["image d’aperçu", "1200 × 630, lisible en petit"]]))
S.section("Dessiner l’aperçu", nxt("""
import { ImageResponse } from "next/og";

export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return new ImageResponse(
    <div style={{ width: "100%", height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: 80, background: "#1a4f8b", color: "white" }}>
      <div style={{ fontSize: 72 }}>Vase bleu de Safi</div>
      <div style={{ fontSize: 40, opacity: 0.8 }}>{`Souqly, produit ${id}`}</div>
    </div>,
    { width: 1200, height: 630 },
  );
}
""", "app/produits/[id]/apercu.png/route.tsx", [{"p": "/produits/2/apercu.png", "muet": True}], files={"app/page.tsx": "export default function P() { return <p>x</p>; }"}, entetes=["content-type", "cache-control"])
    + caption("Seule une partie du CSS est comprise : Flexbox oui, Grid non. Le fichier spécial <code>opengraph-image.tsx</code> fait la même chose et ajoute les balises tout seul."))
S.section("Plan du site et données structurées", nxt("""
import type { MetadataRoute } from "next";
import { lireProduits } from "@/lib/produits";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const base = "https://souqly.example";
  return [{ url: base }, ...(await lireProduits()).map((p) => ({ url: `${base}/produits/${p.id}`, lastModified: p.modifie }))];
}
""", "app/sitemap.ts", [{"p": "/sitemap.xml", "extrait": r"<loc>.*?</loc>|<lastmod>.*?</lastmod>"}, "/robots.txt"], files={
    "lib/produits.ts": 'export const lireProduits = async () => [{ id: 2, modifie: "2026-12-20" }, { id: 3, modifie: "2026-12-27" }];\n',
    "app/robots.ts": 'import type { MetadataRoute } from "next";\nexport default function robots(): MetadataRoute.Robots { return { rules: { userAgent: "*", disallow: ["/compte/"] }, sitemap: "https://souqly.example/sitemap.xml" }; }\n',
    "app/page.tsx": "export default function P() { return <p>x</p>; }"}) + fichier("""
const donnees = { "@context": "https://schema.org", "@type": "Product", name: p.nom, image: p.photo,
  offers: { "@type": "Offer", price: p.prix, priceCurrency: "MAD", availability: "https://schema.org/InStock" } };

<script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(donnees).replace(/</g, "\\\\u003c") }} />
""", "Fiche.tsx", size="xs") + co("warn", "Remplacer « < » n’est pas un détail", "Un artisan nomme son produit <code>&lt;/script&gt;&lt;script&gt;…</code>. Sans ce remplacement, son code s’exécute chez vos visiteurs.") + co("info", "robots.txt ne cache rien", "C’est une demande polie, lisible par tous. Une page privée se protège par une connexion."))

S.chapter("Mesurer", "Trois nombres vus par Google")
S.section("Les Core Web Vitals", tbl(["Mesure", "Question", "Bon"], [["LCP", "quand voit-on l’essentiel ?", "2,5 s au plus"], ["INP", "la page répond-elle à mes gestes ?", "200 ms au plus"], ["CLS", "la page saute-t-elle ?", "0,1 au plus"]]) + js("""
const visites = [1.2, 1.4, 1.5, 1.7, 1.9, 2.1, 2.3, 2.4, 3.8, 6.1];                  // LCP réels, en secondes
const p75 = visites.toSorted((a, b) => a - b)[Math.ceil(visites.length * 0.75) - 1];
console.log("75e centile :", p75, "s →", p75 <= 2.5 ? "bon" : p75 <= 4 ? "à améliorer" : "mauvais");
""", "lcp.js") + caption("Google juge au 75<sup>e</sup> centile des visites réelles, téléphone et ordinateur séparés. Un bon score sur votre machine ne le remplace pas."))

S.vote("Que faire d’abord ?", "LCP de 5,2 s. L’élément principal est une photo JPEG de 3 Mo, chargée en différé.", ["Changer de base de données", "La servir en AVIF à la bonne taille, avec preload", "Réécrire en Rust", "Supprimer le CSS"], "B", "Deux défauts se cumulent : le poids, et <code>lazy</code> qui retarde l’image la plus importante.")
S.exercise(1, "Le bon titre", "<p>Corrigez : <code>Accueil</code>, <code>Souqly - Souqly - Produit - tapis tapis pas cher tapis maroc</code>, <code>undefined | Souqly</code>.</p>", corr(["« Artisanat marocain fait main | Souqly »", "« Tapis berbère en laine d’Azilal | Souqly » : la répétition éloigne les lecteurs.", "Le produit n’existe pas : appeler <code>notFound()</code>, et répondre 404."]), 5)
S.exercise(2, "Mille pages en double", "<p><code>/produits?tri=prix&amp;couleur=bleu&amp;page=3</code> : des milliers de combinaisons indexées. Que faire ?</p>", corr(["<code>canonical</code> vers <code>/produits</code> pour les tris et filtres.", "De vraies pages pour ce que les gens cherchent : <code>/tapis/bleu</code>, avec un texte utile.", "<code>robots: { index: false }</code> pour les recherches internes.", "Ne lister que les vraies pages dans le plan du site."]), 6)
S.exercise(3, "La page saute", "<p>CLS de 0,3 : une bannière arrive après une seconde et pousse tout. Donnez trois corrections possibles.</p>", corr(["Réserver sa hauteur dès le départ.", "La décider sur le serveur, pour qu’elle arrive avec la page.", "La poser par-dessus, en bas de l’écran, sans pousser le contenu.", "Et vérifier : images sans dimensions, police qui change la taille du texte."]), 5)
S.section("Projet Souqly · étape 6", project("Rendez Souqly visible.", ["Passez toutes les images à <code>next/image</code>.", "Écrivez titre, description et aperçu de chaque page.", "Ajoutez plan du site, <code>robots</code> et données de produit.", "Partagez une fiche sur WhatsApp et corrigez l’aperçu."],
    "chaque produit partagé montre photo, nom et prix, et le LCP reste sous 2,5 s sur un téléphone en 4G."), tag="Projet")
S.section("L’essentiel", ul(["Une image : bonne taille, bon format, place réservée.", "Chaque page a son titre, sa description et son aperçu.", "Le JSON-LD se protège contre l’injection.", "On mesure chez les visiteurs, au 75<sup>e</sup> centile."]), tag="Résumé")

QUIZ = [
    ("Que mesure le LCP ?", ["Le moment où la page répond au premier clic", "Le moment où l’élément principal est affiché", "Le poids du JavaScript", "Le nombre de liens"], 1, "Moins de 2,5 secondes est un bon résultat."),
    ("À quoi sert l’adresse canonique ?", ["À raccourcir un lien", "À désigner la page officielle parmi des doubles", "À rediriger les visiteurs vers la page d’accueil", "À changer de langue"], 1, "Les moteurs regroupent les variantes."),
    ("robots.txt protège-t-il une page privée ?", ["Oui, les robots ne peuvent plus la lire", "Non, il est public et seulement indicatif", "Oui, avec HTTPS", "Seulement chez Google"], 1, "Il montre même où chercher."),
    ("Pourquoi limiter les domaines d’images ?", ["Pour que les images soient toutes enregistrées au même format", "Pour qu’un inconnu n’utilise pas votre serveur à vos frais", "Pour le référencement", "Pour les polices"], 1, "Le redimensionnement coûte du calcul."),
    ("Que fait next/font ?", ["Il dessine des lettres", "Il sert la police depuis votre site et évite le saut du texte", "Il télécharge la police chez Google à chaque visite de la page", "Il compresse les images"], 1, "Vos visiteurs ne contactent pas Google."),
    ("Pourquoi remplacer « < » dans le JSON-LD ?", ["Pour gagner de la place", "Pour empêcher de fermer la balise script", "Le JSON l’interdit", "Pour que les moteurs lisent les accents"], 1, "Le nom d’un produit vient d’un utilisateur."),
]
