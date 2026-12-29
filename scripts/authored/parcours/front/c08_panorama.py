"""Front-end avancé · 8 : panorama."""
from fk import *

S = Session("front-end-avance", "c08-panorama-des-interfaces", "Panorama : Vue, Angular, Svelte, mobile et bureau",
            "Le même compteur partout, puis React Native, Astro, htmx et les bons critères", part="Voir plus large")

S.section("Le même problème, plusieurs réponses",
    lead("Tous ces outils répondent à une question : <b>quand une donnée change, que faut-il redessiner ?</b> Qui a compris React lit les autres en un jour, et les écrit bien en quelques semaines.")
    + tbl(["Outil", "Idée centrale", "Application complète"], [["React", "le composant est refait, puis comparé", "Next.js, React Router, TanStack Start"], ["Vue", "les données observées préviennent", "Nuxt"], ["Angular", "tout est fourni : routes, formulaires, injection", "Angular lui-même"], ["Svelte", "le travail se fait à la compilation", "SvelteKit"], ["Solid", "seule la valeur lue se met à jour", "SolidStart"], ["Astro", "du HTML, avec des îlots interactifs", "Astro"], ["htmx", "le serveur rend des morceaux de HTML", "Django, Laravel, Spring…"]])
    + goals(["lire un composant Vue, Svelte et Angular ;", "choisir pour un site, une application, un mobile ;", "connaître React Native et Expo ;", "changer d’outil sans tout perdre."]))

S.chapter("Un composant, quatre écritures", "Quantité et total")
S.section("Vue", js("""
import { createSSRApp, ref, computed } from "vue";
import { renderToString } from "vue/server-renderer";

// dans un vrai projet : fichier Quantite.vue, avec <script setup> et <template>
const Quantite = {
  props: { prix: Number },
  setup(props) {
    const n = ref(1);                                         // une valeur observée
    const total = computed(() => n.value * props.prix);        // suit n tout seul
    n.value = 3;
    return { n, total };
  },
  template: `<button @click="n++">{{ n }} pièces</button><p v-if="n > 1">Total : {{ total }} MAD</p>`,
};
console.log(await renderToString(createSSRApp(Quantite, { prix: 90 })));
""", "quantite-vue.js", size="xs"))
S.section("Svelte", js("""
import { compile } from "svelte/compiler";
import { readFileSync, writeFileSync } from "node:fs";

const source = readFileSync("Quantite.svelte", "utf8");
writeFileSync("Quantite.svelte.mjs", compile(source, { generate: "server" }).js.code);
const { render } = await import("svelte/server");
const { default: Quantite } = await import("./Quantite.svelte.mjs");
console.log(render(Quantite, { props: { prix: 90 } }).body.replace(/<!--.*?-->/g, ""));
""", "rendre.js", size="xs", files={"Quantite.svelte": '<script>\n  let { prix } = $props();\n  let n = $state(3);\n  let total = $derived(n * prix);\n</script>\n\n<button onclick={() => n++}>{n} pièces</button>\n{#if n > 1}<p>Total : {total} MAD</p>{/if}\n\n<style>p { font-weight: 600; }</style>\n'}) + fichier("""
<script>
  let { prix } = $props();
  let n = $state(3);
  let total = $derived(n * prix);
</script>

<button onclick={() => n++}>{n} pièces</button>
{#if n > 1}<p>Total : {total} MAD</p>{/if}

<style>p { font-weight: 600; }</style>      <!-- valable seulement ici -->
""", "Quantite.svelte", size="xs", lang="html"))
S.section("Angular", fichier("""
import { Component, computed, input, signal } from "@angular/core";

@Component({
  selector: "app-quantite",
  template: `
    <button (click)="n.set(n() + 1)">{{ n() }} pièces</button>
    @if (n() > 1) { <p>Total : {{ total() }} MAD</p> }
  `,
})
export class Quantite {
  prix = input.required<number>();
  n = signal(1);
  total = computed(() => this.n() * this.prix());
}
""", "quantite.ts", size="xs") + co("info", "Pourquoi les grandes entreprises l’aiment", "Une seule façon de faire, des mises à jour accompagnées, une structure proche de Spring. Beaucoup d’équipes marocaines de la banque et du conseil travaillent avec Angular et Spring Boot.") + caption("Les exemples Vue et Svelte ont été exécutés, celui d’Angular non."))
S.section("Un dictionnaire", tbl(["React", "Vue", "Svelte", "Angular"], [["<code>useState</code>", "<code>ref</code>", "<code>$state</code>", "<code>signal</code>"], ["calcul pendant le rendu", "<code>computed</code>", "<code>$derived</code>", "<code>computed</code>"], ["<code>useEffect</code>", "<code>watchEffect</code>", "<code>$effect</code>", "<code>effect</code>"], ["<code>children</code>", "<code>&lt;slot&gt;</code>", "<code>{@render children()}</code>", "<code>&lt;ng-content&gt;</code>"], ["contexte", "<code>provide</code>, <code>inject</code>", "<code>setContext</code>", "injection de dépendances"], ["<code>{ok && …}</code>", "<code>v-if</code>", "<code>{#if}</code>", "<code>@if</code>"]]))

S.chapter("Moins de JavaScript", "Quand une application est de trop")
S.section("Îlots et morceaux de HTML", cols(fichier("""
---
const produits = await lire();
---
<h1>Nos ateliers</h1>
{produits.map((p) => <Carte {...p} />)}
<!-- seul îlot interactif -->
<Recherche client:visible />
""", "ateliers.astro", size="sm", lang="html"), fichier("""
<input name="q" type="search"
  hx-get="/produits"
  hx-trigger="input changed delay:300ms"
  hx-target="#liste"
  hx-push-url="true">
<ul id="liste">…</ul>
""", "recherche.html", size="sm")) + tbl(["Projet", "Bon départ"], [["blog, documentation, vitrine", "Astro, ou un générateur de site"], ["outil interne sur Django ou Spring", "htmx, et un peu d’Alpine.js"], ["boutique, réseau, tableau de bord", "Next.js, Nuxt, SvelteKit, Angular"], ["éditeur, carte, jeu", "application complète dans le navigateur"]]) + caption("Exemples non exécutés."))

S.chapter("Sur le téléphone et le bureau", "Réutiliser ce que l’on sait")
S.section("React Native et Expo", fichier("""
import { FlatList, Pressable, StyleSheet, Text, View } from "react-native";
import { useQuery } from "@tanstack/react-query";
import { Link } from "expo-router";
import { lireProduits } from "@souqly/contrats";                // le même paquet que le site

export default function Catalogue() {
  const { data = [], refetch, isRefetching } = useQuery({ queryKey: ["produits"], queryFn: lireProduits });
  return (
    <FlatList
      data={data} keyExtractor={(p) => String(p.id)} onRefresh={refetch} refreshing={isRefetching}
      renderItem={({ item }) => (
        <Link href={`/produits/${item.id}`} asChild>
          <Pressable style={s.carte} accessibilityRole="button"><Text style={s.nom}>{item.nom}</Text></Pressable>
        </Link>
      )}
    />
  );
}
const s = StyleSheet.create({ carte: { padding: 16, borderBottomWidth: 1, borderColor: "#cdd6e2" }, nom: { fontSize: 16 } });
""", "app/(onglets)/index.tsx", size="xs") + tbl(["Se partage avec le site", "Se réécrit"], [["types, validation, appels d’API, règles", "l’affichage : pas de <code>div</code>, pas de CSS complet"], ["hooks et état", "navigation, gestes, permissions"]]) + caption("Exemple non exécuté : il demande un téléphone ou un simulateur."))
S.section("Quelle voie mobile ?", tbl(["Voie", "Atouts", "Limites"], [["PWA", "un seul code, aucune boutique d’applications", "accès limité au téléphone, surtout sur iPhone"], ["Capacitor", "votre site dans une application", "sensation parfois web"], ["React Native, Expo", "vrais composants, mises à jour rapides", "deux systèmes à essayer"], ["Flutter", "même dessin partout, très fluide", "langage Dart, rien à reprendre du web"], ["Kotlin, Swift", "tout ce que permet l’appareil", "deux applications à écrire"]]) + tbl(["Bureau", "Principe"], [["Electron", "Chromium embarqué : simple, lourd ; VS Code, Slack"], ["Tauri", "navigateur du système et Rust : léger"]]))
S.section("Choisir sans mode", js("""
const poids = { equipe: 5, embauche: 3, ecosysteme: 3, besoin: 4, duree: 2 };
const notes = { "React + Next.js": [3, 5, 5, 4, 4], "Angular": [5, 4, 4, 4, 5], "Vue + Nuxt": [2, 3, 4, 4, 4], "Svelte": [1, 2, 3, 4, 3] };
const total = (n) => Object.values(poids).reduce((s, p, i) => s + p * n[i], 0);
for (const [nom, n] of Object.entries(notes).sort((a, b) => total(b[1]) - total(a[1]))) console.log(nom.padEnd(16), total(n));
""", "choix.js") + caption("Notes inventées pour une équipe Java qui connaît Angular. Changez l’équipe, et l’ordre change."))

S.vote("Que choisir ?", "Le site d’un musée : quarante pages, une galerie filtrable, deux éditeurs non techniciens.", ["Une application Angular", "Astro avec un outil de contenu", "React Native", "Electron"], "B", "Presque tout est du contenu fixe, avec un seul îlot interactif.")
S.exercise(1, "Traduire", "<p>Réécrivez en Vue : un champ de recherche et la liste des noms qui le contiennent.</p>", js("""
import { createSSRApp, ref, computed } from "vue";
import { renderToString } from "vue/server-renderer";
const Recherche = {
  setup() {
    const noms = ["Vase", "Bol", "Vannerie"], q = ref("va");
    return { q, trouves: computed(() => noms.filter((n) => n.toLowerCase().includes(q.value.toLowerCase()))) };
  },
  template: `<input v-model="q"><ul><li v-for="n in trouves" :key="n">{{ n }}</li></ul>`,
};
console.log((await renderToString(createSSRApp(Recherche))).replace(/<!--.*?-->/g, ""));
""", "recherche-vue.js", size="xs"), 10)
S.exercise(2, "La réécriture", "<p>« Notre application Vue a cinq ans, réécrivons tout en React. » Quelles questions poser ?</p>", corr(["Quel problème du client ou de l’équipe cela règle-t-il ?", "Combien de mois sans nouveauté ?", "Le vrai défaut est-il l’outil, ou le code ?", "Peut-on avancer écran par écran ?", "Souvent, passer à la version actuelle de Vue coûte dix fois moins."]), 6)
S.exercise(3, "Un mobile pour les livreurs", "<p>Scanner un code, travailler sans réseau, suivre la position, Android seulement, équipe React. Quelle voie ?</p>", corr(["Expo : caméra, position et stockage local sont fournis.", "La PWA sait scanner et garder des données, mais suit mal la position en arrière-plan.", "Capacitor reste possible si le site existe déjà.", "Partager types et appels d’API avec le site."]), 6)
S.section("Projet Souqly · étape 8", project("Sortez de React, un instant.", ["Refaites la fiche produit en Vue, Svelte ou Angular.", "Écrivez un écran Expo qui lit votre API.", "Partagez au moins un paquet entre site et mobile.", "Notez ce que chaque outil rend plus facile."],
    "vous expliquez en cinq minutes, sans parti pris, quand vous choisiriez l’autre outil."), tag="Projet")
S.section("L’essentiel", ul(["État, valeur calculée, effet : partout les mêmes idées.", "Moins de JavaScript est souvent un bon choix.", "Le mobile partage la logique, pas l’affichage.", "On choisit pour une équipe et un besoin."]), tag="Résumé")

QUIZ = [
    ("Quel est l’équivalent de useState en Vue ?", ["watchEffect", "ref", "slot", "provide"], 1, "La valeur est observée et prévient ce qui la lit."),
    ("Quelle est l’idée d’Astro ?", ["Une application complète rendue dans le navigateur", "Du HTML, avec quelques îlots interactifs", "Une base de données", "Des applications mobiles"], 1, "Le reste de la page n’envoie aucun script."),
    ("Que partage-t-on entre un site React et React Native ?", ["Composants visuels, animations et feuilles de style", "Types, validation, appels d’API et règles", "Toute la feuille CSS", "Les pages entières"], 1, "L’affichage se réécrit."),
    ("Où Svelte fait-il l’essentiel de son travail ?", ["Dans la base", "À la compilation", "Dans le navigateur, avec un DOM virtuel", "Sur le CDN"], 1, "Il produit un code qui modifie directement la page."),
    ("Pourquoi Angular plaît-il aux grandes équipes ?", ["Il laisse chaque équipe choisir sa propre structure", "Il fournit tout, avec une seule façon de faire", "Il n’utilise pas TypeScript", "Il n’a pas de mises à jour"], 1, "Les projets se ressemblent d’une équipe à l’autre."),
    ("Première question avant une réécriture ?", ["Quel outil est à la mode ?", "Quel problème cela règle-t-il ?", "Quelle couleur choisir ?", "Combien d’étoiles sur GitHub ?"], 1, "Sans réponse claire, on améliore l’existant."),
]
