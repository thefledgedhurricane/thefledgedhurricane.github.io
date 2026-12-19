import type { Metadata } from 'next';
import Header from '@/components/Header';
import Footer from '@/components/Footer';
import { CONTACT_EMAIL } from '@/lib/contact';

export const metadata: Metadata = {
  title: 'Confidentialité et mentions légales',
  description: 'Les données personnelles traitées par ce site, vos droits au titre de la loi 09-08 et les mentions légales.',
};

/** Receipt number given by the CNDP after notification; shown only once it exists. */
const CNDP_RECEIPT = '';

const LAW_URL = 'https://www.cndp.ma/wp-content/uploads/2023/11/Loi-09-08-Fr.pdf';

/** Summaries of articles of law 09-08, checked against the official text. */
const ARTICLES: [string, string, string][] = [
  ['1', 'Définitions', 'Est une donnée à caractère personnel toute information concernant une personne physique identifiée ou identifiable. Le traitement couvre notamment la collecte, l’enregistrement, la conservation, la consultation et l’effacement.'],
  ['2', 'Champ d’application', 'La loi s’applique aux traitements dont le responsable est établi au Maroc. Elle ne s’applique pas, entre autres, aux traitements qu’une personne physique effectue pour des activités exclusivement personnelles ou domestiques.'],
  ['3', 'Qualité des données', 'Les données sont traitées loyalement et licitement, pour des finalités déterminées et légitimes. Elles sont pertinentes, non excessives, exactes, et conservées pas plus longtemps que nécessaire.'],
  ['4', 'Consentement', 'Un traitement suppose le consentement indubitable de la personne, sauf exceptions prévues par l’article, dont l’intérêt légitime du responsable dans le respect des droits de la personne.'],
  ['5', 'Droit à l’information', 'La personne est informée de l’identité du responsable, des finalités, des destinataires, du caractère obligatoire ou facultatif des réponses et de ses droits. Sur un réseau ouvert, elle est aussi informée que ses données peuvent circuler sans garanties de sécurité et être lues par des tiers non autorisés.'],
  ['7', 'Droit d’accès', 'La personne qui justifie de son identité obtient, sans délai et gratuitement, la confirmation que ses données sont traitées ou non, et leur communication sous une forme intelligible.'],
  ['8', 'Droit de rectification', 'Actualisation, rectification, effacement ou verrouillage des données non conformes, sans frais, dans un délai franc de dix jours. En cas de refus ou de silence, la personne peut saisir la CNDP.'],
  ['9', 'Droit d’opposition', 'Opposition possible pour des motifs légitimes, et sans frais à toute utilisation à des fins de prospection.'],
  ['10', 'Prospection directe', 'La prospection par courrier électronique est interdite sans consentement préalable, sauf le cas encadré des produits ou services analogues à ceux déjà fournis au destinataire.'],
  ['12', 'Formalités préalables', 'Autorisation préalable pour certains traitements (données sensibles, numéro de carte d’identité nationale, entre autres), déclaration préalable dans les autres cas, sauf dispositions particulières.'],
  ['23', 'Sécurité', 'Le responsable met en œuvre des mesures techniques et d’organisation adaptées contre la perte, l’altération, la diffusion ou l’accès non autorisé.'],
  ['43 et 44', 'Transferts à l’étranger', 'Le transfert suppose que l’État destinataire assure une protection suffisante (la CNDP en établit la liste), sauf dérogations, dont le consentement exprès de la personne ou l’autorisation de la CNDP.'],
  ['52 à 62', 'Sanctions', 'Amendes et, pour plusieurs infractions, peines d’emprisonnement. Par exemple : traitement sans la déclaration ou l’autorisation exigée, 10 000 à 100 000 DH (art. 52) ; refus des droits d’accès, de rectification ou d’opposition, 20 000 à 200 000 DH par infraction (art. 53).'],
];

const h2 = 'mt-12 text-3xl';
const p = 'mt-4 text-ink-700';
const ul = 'mt-4 list-disc space-y-2 pl-5 text-ink-700';
const a = 'underline underline-offset-4';

export default function PrivacyPage() {
  const mail = <a className={a} href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>;
  return (
    <>
      <Header />
      <main className="page py-16 lg:py-24">
        <div className="max-w-3xl">
          <h1 className="text-4xl lg:text-6xl">Confidentialité et mentions légales</h1>

          <section aria-labelledby="essentiel" className="mt-10 rounded-2xl bg-navy-900 p-7 text-paper">
            <h2 id="essentiel" className="text-2xl text-paper">
              Ce site n’enregistre aucune donnée personnelle
            </h2>
            <p className="mt-3 text-navy-100">
              Il n’a ni serveur applicatif, ni base de données, ni compte utilisateur, ni cookie, ni outil de mesure d’audience.
              Votre progression, votre code et le nom écrit sur un certificat restent sur votre appareil.
            </p>
            <p className="mt-3 text-navy-100">
              Deux cas ne dépendent pas du site lui-même : si vous envoyez un e-mail, votre message arrive dans la messagerie de
              l’auteur ; et les services qui livrent les pages (GitHub, jsDelivr) voient votre adresse IP, comme sur tout site web.
            </p>
          </section>

          <h2 id="mentions" className={h2}>Responsable du site</h2>
          <p className={p}>
            Ce site personnel est édité par Ihababdelbasset Annaki, qui est aussi responsable des traitements décrits ici.
            Contact : {mail}.
          </p>
          <p className={p}>
            Hébergement : GitHub Pages, service de GitHub, Inc., 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.
          </p>

          <h2 className={h2}>Données traitées</h2>
          <p className={p}>
            Le site n’a pas de compte utilisateur, pas de publicité et pas d’outil de mesure d’audience. Il ne dépose pas de cookie.
          </p>
          <ul className={ul}>
            <li>
              <strong>Dans votre navigateur seulement</strong> (stockage local) : progression dans les cours, code de vos TP, nom saisi
              pour le certificat, annotations sur les diapositives. Le site ne reçoit pas ces données. Vous pouvez les supprimer en
              effaçant les données du site dans votre navigateur.
            </li>
            <li>
              <strong>Quand vous écrivez</strong> : votre adresse e-mail, votre nom s’il figure dans le message, et son contenu.
              L’envoi se fait depuis votre propre messagerie.
            </li>
            <li>
              <strong>Données techniques</strong> : comme tout serveur web, l’hébergeur reçoit votre adresse IP et des informations sur
              votre navigateur. Pour exécuter les TP, les moteurs Python et C sont téléchargés depuis le réseau jsDelivr, qui reçoit
              les mêmes informations. Votre code s’exécute sur votre appareil et n’est pas envoyé.
            </li>
          </ul>

          <h2 className={h2}>Finalités, destinataires et durée</h2>
          <ul className={ul}>
            <li>Faire fonctionner les cours et les TP, et répondre à vos messages.</li>
            <li>Les messages sont lus par le responsable du site. Ils ne sont ni vendus ni cédés.</li>
            <li>Ils sont conservés le temps de traiter la demande, et douze mois au plus après le dernier échange.</li>
            <li>Écrire est facultatif. Les cours sont consultables sans donner aucune information.</li>
          </ul>

          <h2 className={h2}>Services situés hors du Maroc</h2>
          <p className={p}>
            L’hébergeur (GitHub), le réseau de diffusion jsDelivr et la messagerie électronique (Google) peuvent traiter des données
            sur des serveurs situés à l’étranger. Les liens vers LinkedIn, GitHub et Google Colab mènent à des services qui ont leurs
            propres règles.
          </p>

          <h2 id="droits" className={h2}>Vos droits (loi n° 09-08)</h2>
          <p className={p}>
            La loi n° 09-08 relative à la protection des personnes physiques à l’égard du traitement des données à caractère
            personnel vous donne un droit d’accès (art. 7), de rectification (art. 8) et, pour des motifs légitimes,
            d’opposition (art. 9). Pour l’exercer, écrivez à {mail}, en justifiant de votre identité. Une rectification est faite
            sans frais dans un délai de dix jours ; en cas de refus ou de silence, vous pouvez saisir la CNDP.
          </p>
          <p className={p}>
            Internet est un réseau ouvert : un e-mail peut circuler sans garanties de sécurité et être lu par des tiers non
            autorisés (art. 5). N’y mettez pas d’information sensible.
          </p>
          <p className={p}>
            L’autorité de contrôle est la CNDP (Commission Nationale de contrôle de la protection des Données à caractère
            Personnel), Avenue Al Arz, Secteur 4, M1, Hay Riad, Rabat,{' '}
            <a className={a} href="https://www.cndp.ma/" target="_blank" rel="noopener">cndp.ma</a>.
          </p>
          {CNDP_RECEIPT && <p className={p}>Traitement déclaré à la CNDP sous le n° {CNDP_RECEIPT}.</p>}

          <h2 className={h2}>Les textes, article par article</h2>
          <p className={p}>
            Loi n° 09-08, promulguée par le dahir n° 1-09-15 du 18 février 2009 (Bulletin officiel n° 5714 du 5 mars 2009). Les
            résumés ci-dessous ne remplacent pas le{' '}
            <a className={a} href={LAW_URL} target="_blank" rel="noopener">texte officiel (PDF, CNDP)</a>.
          </p>
          <div className="mt-6 border-t border-ink-900">
            {ARTICLES.map(([n, title, text]) => (
              <details key={n} className="border-b border-ink-200 py-4">
                <summary className="cursor-pointer text-[17px] text-ink-900">
                  Article {n} : {title}
                </summary>
                <p className="mt-3 text-ink-700">{text}</p>
              </details>
            ))}
          </div>

          <h2 id="propriete" className={h2}>Propriété intellectuelle</h2>
          <p className={p}>
            © {new Date().getFullYear()} Ihababdelbasset ANNAKI. Tous droits réservés.
          </p>
          <p className={p}>
            Les cours, exercices et diapositives sont mis à disposition pour l’apprentissage personnel. Toute reprise ou diffusion
            demande l’accord de l’auteur. Les logiciels et bibliothèques utilisés restent soumis à leurs propres licences.
          </p>

          <h2 className={h2}>Certificats</h2>
          <p className={p}>
            Les certificats de TP sont des attestations d’auto-formation, corrigées automatiquement dans le navigateur de
            l’apprenant. Ils ne sont pas un diplôme et ne peuvent pas être vérifiés en ligne.
          </p>
        </div>
      </main>
      <Footer />
    </>
  );
}
