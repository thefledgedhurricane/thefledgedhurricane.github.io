import Link from 'next/link';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { CONTACT_EMAIL } from '@/lib/contact';
import { share } from '@/lib/share';

export const metadata = share(
  'ia-entreprises-fr',
  'L’IA pour les petites entreprises',
  'Par où commencer, quels usages essayer, quelles données protéger : des orientations pratiques, sans jargon.',
);

const uses = [
  ['Répondre aux clients', 'Préparer des réponses aux questions qui reviennent. Une personne relit avant l’envoi.', 'Rédige une réponse polie à un client qui demande nos délais de livraison. Nos délais sont de [à compléter]. Cinq phrases au plus.'],
  ['Écrire des textes commerciaux', 'Fiches produits, publications, annonces. Vous gardez les faits, l’outil propose la forme.', 'Propose trois versions courtes d’une annonce pour [produit]. Atouts réels : [liste]. N’invente aucune caractéristique.'],
  ['Traduire et reformuler', 'Passer du français à l’arabe ou à l’anglais, simplifier un message. Faites relire ce qui engage l’entreprise.', 'Traduis ce message en anglais professionnel et signale les passages ambigus : [texte].'],
  ['Résumer et classer', 'Comptes rendus, longs courriels, avis clients.', 'Classe ces avis en trois groupes, avec un exemple par groupe. Retire d’abord les noms : [avis].'],
  ['Aider sur le tableur', 'Formules, tri, contrôle d’erreurs.', 'Dans mon tableur, la colonne B contient les prix et la colonne C les quantités. Donne la formule du total et explique-la.'],
];

const steps = [
  ['Semaine 1 : choisir une seule tâche', 'Une tâche fréquente, ennuyeuse et peu risquée. Mesurez le temps qu’elle prend aujourd’hui.'],
  ['Semaine 2 : essayer sans données sensibles', 'Utilisez des exemples inventés ou anonymisés. Notez les consignes qui donnent de bons résultats.'],
  ['Semaine 3 : fixer les règles', 'Qui utilise l’outil, pour quoi, qui relit, ce qu’on ne colle jamais. Une page suffit.'],
  ['Semaine 4 : comparer et décider', 'Temps gagné, erreurs constatées, coût. Gardez, corrigez ou arrêtez.'],
];

const rules = [
  'Ne collez pas de données de clients ou d’employés (noms, numéros, carte nationale, santé, salaires) dans un outil grand public.',
  'Ne collez ni mot de passe, ni coordonnées bancaires, ni contrat confidentiel.',
  'Lisez les conditions de l’outil : vos textes sont-ils conservés ou réutilisés ? Peut-on le refuser ?',
  'Au Maroc, les données personnelles relèvent de la loi 09-08. Avant de les traiter avec un service en ligne, souvent hébergé à l’étranger, renseignez-vous auprès de la CNDP.',
  'Vérifiez chaque chiffre, date, prix et référence : l’outil peut inventer avec assurance.',
  'Une décision qui touche une personne (embauche, crédit, sanction) reste prise par un humain.',
];

export default function SmallBusinessAiPage() {
  return (
    <>
      <Header />
      <main className="page py-16 lg:py-24">
        <div className="mx-auto max-w-2xl">
          <a href="/ia-entreprises/exercices/" className="mr-6 text-[15px] text-navy-700 underline">
            Problèmes et solutions, en darija
          </a>
          <Link href="/ia-entreprises/" lang="ar" className="text-[15px] text-navy-700 underline">
            الدليل المفصل بالعربية
          </Link>
          <h1 className="text-4xl lg:text-6xl">L’IA pour les petites entreprises</h1>
          <p className="mt-6 text-[19px] leading-relaxed text-ink-800">
            Commencer petit, sur une tâche précise, sans exposer les données de vos clients. Voici comment.
          </p>

          <h2 className="mt-14 text-2xl">Cinq usages pour démarrer</h2>
          <ul className="mt-4 border-t border-ink-900">
            {uses.map(([title, text, prompt]) => (
              <li key={title} className="border-b border-ink-200 py-5">
                <h3 className="text-[19px] text-ink-900">{title}</h3>
                <p className="mt-1 text-ink-700">{text}</p>
                <p className="mt-3 rounded-lg bg-ink-50 p-3 text-[15px] text-ink-800">
                  <strong>Exemple de consigne :</strong> {prompt}
                </p>
              </li>
            ))}
          </ul>

          <h2 className="mt-14 text-2xl">Un mois pour se faire une opinion</h2>
          <ol className="mt-4 list-decimal space-y-3 pl-6 text-ink-800">
            {steps.map(([title, text]) => (
              <li key={title}>
                <strong className="text-ink-900">{title}.</strong> {text}
              </li>
            ))}
          </ol>

          <h2 className="mt-14 text-2xl">Les règles à ne pas négocier</h2>
          <ul className="mt-4 list-disc space-y-3 pl-6 text-ink-800">
            {rules.map((rule) => (
              <li key={rule}>{rule}</li>
            ))}
          </ul>

          <h2 className="mt-14 text-2xl">Quand l’IA n’est pas la réponse</h2>
          <p className="mt-4 text-ink-800">
            Si la tâche demande un résultat exact à chaque fois, comme une facture ou un stock, un logiciel classique ou un tableur bien
            construit convient mieux. Si vos informations sont dispersées ou fausses, mettez-les d’abord en ordre.
          </p>

          <p className="mt-12 text-ink-800">Vous hésitez sur la première tâche ? Décrivez-la en quelques lignes, sans données sensibles.</p>
          <a href={`mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent('IA pour mon entreprise')}`} className="btn-primary mt-4">
            Écrire à propos de mon entreprise
          </a>
          <p className="mt-10 text-[13px] text-ink-500">Orientations générales, qui ne remplacent pas un conseil juridique.</p>
        </div>
      </main>
      <Footer />
    </>
  );
}
