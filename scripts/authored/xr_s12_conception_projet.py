"""XR · Séance 12 : Conception système, proxémie, plans expérimentaux, psychométrie, profilage GPU et projets XR."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session,
                 caption, cards, co, code, cols, corr, eq, esc, legend, lead, num, qbox, stack, steps_row, tbl,
                 traced_code, ul)

S = Session(
    "realite-etendue",
    "s12-conception-evaluation-projet-xr",
    "Conception, évaluation et projet XR complet",
    "Ingénierie système XR, zonage proxémique 360°, prototypage greybox, plans expérimentaux (carré latin), psychométrie (SUS, IPQ, NASA-TLX, SSQ), profilage GPU/ASTC et projets de synthèse",
    part="Facteurs humains, données et projet",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "De l’idée au système XR validé en conditions réelles",
    steps_row([
        ("Ingénierie", "Critère DICE, espace, hygiène, thermique, pile cible"),
        ("UX spatiale", "Proxémie 360°, lisibilité angulaire, greybox J1"),
        ("Expérimentation", "Variables VI/VD, intra/inter-sujets, carré latin"),
        ("Psychométrie", "Calcul exact du SUS, profil IPQ, NASA-TLX, ΔSSQ"),
        ("QA & Projets", "Centile P99, VRAM ASTC, checklist OpenXR et 3 sujets"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "spécifier un <b>cahier des charges système XR</b> intégrant contraintes physiques, hygiène, thermique et modes de repli ;",
        "concevoir une interface 3D selon les <b>zones proxémiques 360°</b> et prototyper en <b>boîte grise (greybox)</b> dès le jour 1 ;",
        "bâtir un <b>protocole d’étude utilisateur contrebalancé en carré latin</b> neutralisant apprentissage et fatigue ;",
        "calculer le score <b>SUS</b> exact et trianguler <b>IPQ</b>, <b>NASA-TLX</b>, <b>ΔSSQ</b> et indicateurs objectifs ;",
        "auditer le <b>99<sup>e</sup> centile de temps de trame (1 %-low)</b>, dimensionner la <b>VRAM en ASTC</b> et mener un projet complet.",
    ])),
    notes="Dernière séance du cours : elle transforme toutes les connaissances théoriques et algorithmiques des séances "
    "1 à 11 en une méthodologie d’ingénierie rigoureuse, directement applicable au projet de fin de semestre et en R&D.",
)

# ==============================================================================================
S.chapter("Ingénierie système XR et spécification des exigences", "Validation DICE, contraintes de déploiement terrain, autonomie thermique et modes de repli")

S.section(
    "Cadrer la valeur ajoutée : le filtre DICE de Bailenson",
    cols(
        cards([
            ("D · Dangerous (Dangereux)", "S’entraîner sans risque vital : consignation haute tension, incendie, "
             "chirurgie d’urgence, manipulation chimique.", RED, "Erreur virtuelle à coût humain nul"),
            ("I · Impossible", "Changer d’échelle (molécule, urbanisme 1:1), incarner un autre corps, manipuler "
             "instantanément les repères d’un labyrinthe clinique.", VIOLET, "Lois physiques paramétrables"),
            ("C · Counterproductive", "Éviter ce qui nuit en réel : couper des arbres pour apprendre l’élagage ou "
             "mobiliser un bloc opératoire stérile pour débuter.", AMBER, "Zéro blocage de l’outil réel"),
            ("E · Expensive / Rare", "Visiter un tombeau fermé au public, répéter 50 fois un geste sur un réacteur "
             "d’avion coûtant 12 M€.", NAVY, "Amortissement immédiat"),
        ], n=2, small=True),
        stack(
            co("warn", "L’anti-patron « Bureau 2D en VR »", "Remplir un tableur ou lire un PDF de 15 pages dans un "
               "casque échoue totalement au filtre DICE : résolution angulaire inférieure à un moniteur 4K (22 PPD contre "
               "60+ PPD), poids cervical de 500 g et coût de mise en place."),
            co("key", "Question de cadrage n°1", "Quelle action <b>motrice 6 DoF</b> ou quelle perception d’<b>échelle "
               "stéréoscopique 1:1</b> justifie de chausser un casque plutôt que d’ouvrir un onglet Web 2D ?", tight=True),
        ),
        c="1.25fr 0.95fr",
    ),
    tag="Cours",
    notes="Exiger systématiquement un paragraphe de justification DICE en tête de chaque rapport de projet étudiant.",
)

S.section(
    "Contraintes opérationnelles de déploiement sur le terrain",
    tbl(
        ["Contrainte système", "Réalité du terrain (salle de TP, usine, clinique)", "Exigence d’architecture à spécifier"],
        [
            ["Enveloppe d’espace", "Postes serrés (1,4 m × 1,4 m), fauteuils, obstacles bas",
             "Fonctionner en <b>mode stationnaire assis</b> par défaut ; marche libre optionnelle"],
            ["Rotation &amp; hygiène", "25 étudiants ou patients sur 2 heures (3 min de transition)",
             "Masques silicone désinfectables (ou UV-C), mode kiosque direct, tutoriel intégré ≤ 60 s"],
            ["Autonomie &amp; thermique", "Batterie casque 90–120 min ; <em>throttling</em> SoC après 35 min à 100 %",
             "Garder <b>20 % de marge GPU/CPU</b> à froid ; sessions de 15–20 min + batteries externes"],
            ["Réseau &amp; hors-ligne", "Wi-Fi saturé en amphithéâtre ou bloqué en hôpital/site industriel",
             "Assets embarqués localement, file d’attente locale des logs CSV, zéro dépendance cloud critique"],
            ["Mode de repli (Fallback)", "10 à 15 % d’utilisateurs sensibles à la cinétose ou sans casque",
             "Prévoir un mode consultation <b>écran 2D / Web</b> ou un spectateur sur tablette formateur"],
        ],
        cls="dense",
    ),
    tag="Cours",
    notes="Le throttling thermique sur casque autonome est un piège classique : une scène qui tient tout juste 90 Hz "
    "pendant les 3 premières minutes à froid tombe à 72 ou 45 Hz au bout de 25 minutes quand le SoC chauffe !",
)

S.section(
    "Matrice d’architecture matérielle et logicielle",
    tbl(
        ["Cas d’usage métier", "Cible matérielle", "Pile logicielle recommandée", "Contrainte dominante"],
        [
            ["Formation gestuelle 6 DoF autonome", "Quest 3 / Pico 4 Ultra", "Unity URP + OpenXR + XRI 3 (APK Android)",
             "Budget mobile (VRAM &lt; 2 Go, ASTC, ~300–600k tris)"],
            ["Simulation haute fidélité / labo", "PC-VR (DisplayPort / Wi-Fi 6E)", "Unreal 5 / Unity + OpenXR PC",
             "Câble ou gigue d’encodage réseau sans fil"],
            ["Guidage mains libres sur équipement réel", "Lunettes OST / MR VST", "OpenXR + AR Foundation / MRTK3",
             "Recalage spatial précis, contraste lumineux, sécurité"],
            ["Diffusion universelle sans installation", "Navigateur casque + PC + mobile", "WebXR + Three.js / Babylon.js (HTTPS)",
             "Poids réseau (&lt; 25 Mo KTX2/Draco), thread JS unique"],
        ],
        cls="dense",
        steps=[1, 2, 3, 4],
    ),
    tag="Animé",
)

# ==============================================================================================
S.chapter("UX spatiale, proxémie 360° et prototypage Greybox", "Zonage d’Edward Hall adapté à la 3D, cônes angulaires de confort et boîte grise dès le jour 1")

# Top-down 360° Proxemic Zones & Angular Comfort Cones SVG diagram
p_prox = Plot(-4.2, 4.2, -3.5, 4.3, w=465, h=275, pad=(10, 10, 10, 10), label="Zonage proxémique 360° et cônes angulaires en XR")


def arc_pts(r, a0_deg=0, a1_deg=360, n=72):
    return [(r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * k / n)),
             r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * k / n))) for k in range(n + 1)]


# Comfort wedge +-30 deg (primary UI) and +-60 deg (comfortable head rotation)
wedge60 = [(0, 0)] + arc_pts(3.8, -60, 60, 36) + [(0, 0)]
wedge30 = [(0, 0)] + arc_pts(3.8, -30, 30, 24) + [(0, 0)]
p_prox.line(wedge60, AMBER, 1.3, dash="4 3", step=2)
p_prox.line(wedge30, GREEN, 1.8, step=2)
p_prox.text(0, 4.02, "Avant 0° · Cône primaire ±30° (vert) / tête ±60° (ambre)", size=10.5, anchor="middle", fill=GREEN, weight=700, step=2)

# Concentric proxemic circles: 0.5 m (intimate), 1.2 m (personal/reach), 3.3 m (social/UI reading)
for rad, col, st, lbl, ly in [
    (3.2, NAVY, 1, "Sociale & UI : 1,2 – 3,5 m", -2.85),
    (1.35, GREEN, 1, "Manipulation : 0,5 – 1,2 m", -1.08),
    (0.55, RED, 1, "Intime <0,5 m", 0.72),
]:
    p_prox.line(arc_pts(rad), col, 2.0, step=st)
    p_prox.text(0, ly, lbl, size=10, anchor="middle", fill=col, weight=700, step=st)

# Diegetic curved UI panel at r = 2.0 m spanning -26..+26 deg
p_prox.line(arc_pts(2.15, -26, 26, 20), NAVY, 5.0, step=3)
p_prox.text(0, 2.48, "Panneau UI idéal (1,5 – 2,2 m)", size=10.5, anchor="middle", fill=NAVY, weight=700, step=3)
p_prox.dots([(0, 0)], INK, r=6, step=1)
p_prox.text(0.0, -3.32, "Arrière > ±90° : zone de curiosité (appel audio spatial)", size=10, anchor="middle", fill=INK3, step=2)

S.section(
    "Zonage proxémique 360° et cônes angulaires en XR",
    cols(
        stack(
            p_prox.svg(clip=False),
            caption("Vue de dessus centrée sur l’utilisateur (adaptation XR de la proxémie d’Edward T. Hall)."),
        ),
        stack(
            tbl(["Zone radiale", "Portée", "Usage ergonomique en XR"], [
                ["Intime", "0 – 0,5 m", "Corps propre uniquement ; <b>zéro UI fixe</b> (conflit VAC extrême + gêne)"],
                ["Personnelle", "0,5 – 1,2 m", "Saisie directe des mains, établi d’outils, objets manipulables"],
                ["Sociale &amp; UI", "1,2 – 3,5 m", "<b>Zone d’or de lecture</b> (plan focal optique ~1,5–2 m) et avatars PNJ"],
                ["Publique", "&gt; 3,5 m", "Architecture, horizon stable et amers d’orientation allocentriques"],
            ], cls="dense"),
            co("tip", "Éviter le « Gorilla Arm »", "Placer les outils fréquents légèrement sous l’épaule (−15° à −25° "
               "vertical) pour garder les coudes relâchés le long du buste.", tight=True),
        ),
        c="1.08fr 1.05fr",
    ),
    tag="Animé",
    notes="Rappeler l’optique de la séance 2 : les lentilles d’un casque VR focalisent la lumière autour de 1,3 à 2,0 m. "
    "Placer ses menus dans la couronne 1,5–2,2 m annule presque entièrement le conflit vergence-accommodation !",
)

S.section(
    "Ergonomie typographique angulaire et storyboard spatial",
    cols(
        stack(
            lead("En XR, une taille en pixels (« 16 px ») n’a aucun sens : seule compte la <b>hauteur angulaire α</b> "
                 "sous-tendue par les caractères sur la rétine compte tenu du PPD du casque."),
            eq("h<sub>mètres</sub> = 2 · d · tan(<sup>α</sup>⁄<sub>2</sub>) ≈ d · α<sub>rad</sub> &nbsp;&nbsp;(environ 1,75 cm par degré à d = 1 m)"),
            tbl(["Rôle du texte", "Angle minimal α", "Hauteur d’x/corps à d = 2,0 m"], [
                ["Texte courant confortable", "<b>1,8° à 2,2°</b>", "6,3 à 7,7 cm de haut"],
                ["Titre / consigne critique", "<b>2,8° à 3,5°</b>", "9,8 à 12,2 cm de haut"],
                ["Seuil limite (déconseillé)", "&lt; 1,2°", "&lt; 4,2 cm → scintillement (aliasing)"],
            ], cls="dense c", hl_rows=(0,)),
        ),
        stack(
            co("key", "Rendu de texte net en stéréo", ul([
                "Utiliser systématiquement des polices <b>Signed Distance Field (TextMeshPro SDF)</b> + filtrage anisotrope.",
                "Préférer un texte clair sur panneau sombre mat (évite l’éblouissement <em>glare</em> des optiques pancake/Fresnel).",
                "Incliner légèrement les panneaux bas vers le regard (normale pointant vers les yeux).",
            ])),
            co("def", "Storyboard spatial 360°", "Avant d’ouvrir le moteur 3D, dessiner chaque étape sur une grille "
               "concentrique (avant ±30°, côtés ±90°, hauteur en coupe) en indiquant quel indice audio/lumineux guide l’attention.",
               tight=True),
        ),
        c="1.12fr 1fr",
    ),
    tag="Cours",
)

S.section(
    "Le workflow Greyboxing : tester en casque dès le jour 1",
    cols(
        steps_row([
            ("J1 · Boîte grise", "Primitives (cubes, cylindres) à l’échelle stricte 1 unité = 1 mètre, zéro texture"),
            ("J2 · Boucle grise", "Saisie, locomotion, textes SDF à 2 m et test debout + assis dans le casque"),
            ("J3 · Profilage base", "Vérifier 90 Hz constants et SSQ nul sur l’architecture grise avant l’art"),
            ("J4 · Habillage PBR", "Remplacer un à un les volumes validés par les maillages optimisés et l’audio"),
        ]),
        stack(
            co("warn", "L’illusion de l’éditeur sur écran 27 pouces", "Sur un moniteur plat en perspective large, un "
               "couloir de 1,1 m semble normal et une table de 1,05 m semble basse ; une fois dans le casque en stéréoscopie "
               "1:1, le couloir oppresse et la table arrive à la poitrine d’un utilisateur assis !"),
            co("tip", "Gabarits anthropométriques témoins", "Placer dans chaque scène grise deux capsules témoins "
               "(yeux debout à <b>1,65 m</b>, yeux assis à <b>1,20 m</b>, sphère de portée bras <b>0,65 m</b>) supprimées au build.",
               tight=True),
        ),
        c="1.25fr 1fr",
    ),
    tag="Cours",
)

S.vote(
    "Dimensionnement d’un panneau de consignes en VR",
    "Vous concevez un panneau d’instructions pour un simulateur industriel sur casque autonome (~22 PPD). Quel placement et quelle hauteur de caractères offrent le meilleur confort visuel ?",
    [
        "Attaché à la caméra à d = 0,35 m des yeux avec des lettres de 8 mm de haut",
        "Ancré dans le monde à d = 1,8 m dans le cône ±25° avec des lettres SDF d’environ 6,5 cm de haut (~2,1°)",
        "Placé sur un mur latéral à 90° à d = 8 m avec des lettres de 4 cm de haut",
        "Collé au plafond à +65° d’élévation pour libérer le champ horizontal",
    ],
    "B",
    "À d = 1,8 m, l’utilisateur converge près du plan focal optique des lentilles (~1,5–2 m, zéro fatigue VAC), reste "
    "dans le cône cervical primaire (±25°), et 6,5 cm sous-tend ~2,07° (soit ~45 pixels de haut à 22 PPD : lecture nette).",
)

# ==============================================================================================
S.chapter("Plans expérimentaux pour les études utilisateurs XR", "Hypothèses falsifiables, variables VI/VD, intra-sujets contre inter-sujets et carré latin")

S.section(
    "Hypothèses, variables indépendantes (VI) et dépendantes (VD)",
    cols(
        stack(
            lead("Une évaluation scientifique ne demande pas « Aimez-vous mon application ? » : elle teste l’effet "
                 "d’un <b>choix de conception contrôlé (VI)</b> sur des <b>mesures quantitatives (VD)</b>."),
            qbox("<b>Exemple d’hypothèse H₁</b> : « En assemblage industriel VR, la saisie directe avec retour haptique "
                 "(VI = modalité B) réduit le temps de cycle de ≥ 20 % par rapport au pointeur rayon (VI = modalité A) "
                 "sans hausser le score ΔSSQ. »"),
        ),
        stack(
            tbl(["Type de variable", "Définition", "Exemples concrets en étude XR"], [
                ["Indépendante (VI)", "Facteur manipulé par le chercheur", "Locomotion (Téléport vs Stick) ; Saisie (Mains vs Manettes)"],
                ["Dépendante (VD)", "Mesure observée en sortie", "Temps de tâche, erreurs, tortuosité T, SUS, IPQ, TLX, ΔSSQ"],
                ["Contrôlée / parasite", "Maintenue fixe ou mesurée en covariable", "FPS verrouillé à 90 Hz, réglage IPD, habitude préalable de la VR"],
            ], cls="dense"),
        ),
        c="1fr 1.15fr",
    ),
    tag="Cours",
    notes="Souligner la dernière ligne : si la modalité B tourne à 60 Hz et la modalité A à 90 Hz, le FPS devient une "
    "variable confondante (confounder) qui ruine toute conclusion sur la modalité d’interaction !",
)

S.section(
    "Plan intra-sujets (Within) contre inter-sujets (Between)",
    cols(
        tbl(["Critère", "Plan intra-sujets (Within-Subject)", "Plan inter-sujets (Between-Subject)"], [
            ["Principe", "Chaque participant teste <b>toutes</b> les conditions (A et B)",
             "Chaque participant ne teste qu’<b>une seule</b> condition (A ou B)"],
            ["Puissance statistique", "<b>Très élevée</b> (chacun est son propre témoin ; N = 16–24 suffit)",
             "Plus faible (variance inter-individuelle forte ; N = 20–30 <em>par groupe</em>)"],
            ["Biais d’apprentissage", "Fort : le sujet connaît déjà la tâche lors de la 2<sup>e</sup> condition",
             "<b>Nul</b> : découverte unique de la tâche pour chaque groupe"],
            ["Report de cybermaladie", "<b>Critique</b> : une nausée induite par A contamine la mesure de B !",
             "<b>Nul</b> : pas de contamination physiologique inter-conditions"],
        ], cls="dense"),
        stack(
            co("key", "Quand choisir lequel en XR ?", ul([
                "<b>Intra-sujets</b> : idéal pour comparer des techniques d’interaction confortables (pointage, menus, audio spatial) à condition de <b>contrebalancer l’ordre</b>.",
                "<b>Inter-sujets</b> : obligatoire si la tâche révèle une solution unique (énigme, essai surprise) ou si l’une des conditions provoque un <b>ΔSSQ durable</b> (&gt; 25).",
            ])),
        ),
        c="1.25fr 0.95fr",
    ),
    tag="Cours",
)

S.section(
    "Contrebalancement par carré latin équilibré de Williams",
    cols(
        stack(
            lead("Si tous vos sujets passent <b>A puis B puis C puis D</b>, D subira à la fois l’entraînement maximal "
                 "et la fatigue accumulée ! Le <b>carré latin équilibré de Williams</b> neutralise rang et transition."),
            tbl(["Sous-groupe", "Essai 1", "Essai 2", "Essai 3", "Essai 4"], [
                ["Groupe G₁ (sujets 1, 5, 9…)", "<b>A</b>", "<b>B</b>", "<b>D</b>", "<b>C</b>"],
                ["Groupe G₂ (sujets 2, 6, 10…)", "<b>B</b>", "<b>C</b>", "<b>A</b>", "<b>D</b>"],
                ["Groupe G₃ (sujets 3, 7, 11…)", "<b>C</b>", "<b>D</b>", "<b>B</b>", "<b>A</b>"],
                ["Groupe G₄ (sujets 4, 8, 12…)", "<b>D</b>", "<b>A</b>", "<b>C</b>", "<b>B</b>"],
            ], cls="dense c", steps=[1, 2, 3, 4]),
        ),
        stack(
            co("def", "Double propriété mathématique", ul([
                "<b>Équilibre de rang</b> : chaque condition (A, B, C, D) apparaît exactement 1 fois en 1<sup>re</sup>, 2<sup>e</sup>, 3<sup>e</sup> et 4<sup>e</sup> position.",
                "<b>Équilibre de report (carry-over)</b> : chaque transition ordonnée (ex. A → B, B → A, C → A…) apparaît exactement 1 fois ! (Un carré latin cyclique simple A-B-C-D / B-C-D-A ne vérifie <em>pas</em> cette propriété.)",
            ])),
            co("warn", "Pause de dissipation (Wash-out)", "Imposer ≥ 5–10 min de pause hors casque entre deux blocs et "
               "vérifier que <b>FMS ≤ 1</b> avant de lancer la condition suivante.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Faire vérifier au tableau sur le carré de Williams : A précède B (en G1), C (en G4) et D (en G2) — chaque "
    "condition suit immédiatement chacune des trois autres exactement une fois !",
)

S.exercise(
    1, "Construire un plan expérimental contrebalancé en XR",
    qbox("Vous souhaitez comparer <b>3 modes de locomotion</b> (<b>T</b> : Téléportation, <b>V</b> : Stick + Vignettage, "
         "<b>S</b> : Stick brut sans vignettage) sur la mémorisation d’un musée virtuel avec un budget de <b>18 participants</b>.")
    + ul([
        "Si vous choisissez un plan intra-sujets sur 3 conditions (T, V, S), combien d’ordres de permutation complets existent et combien de sujets affectez-vous à chacun ?",
        "Identifiez le risque majeur posé par la condition <b>S</b> dans un plan intra-sujets et proposez deux précautions méthodologiques concrètes.",
    ]),
    corr([
        "Pour k = 3 conditions, il existe <b>3! = 6 permutations complètes</b> : (T,V,S), (T,S,V), (V,T,S), (V,S,T), (S,T,V), (S,V,T). Avec N = 18 participants, on affecte exactement <b>18 / 6 = 3 participants par ordre</b> (contrebalancement parfait de rang et de transition).",
        "<b>Risque majeur</b> : les 6 sujets commençant par <b>S</b> (stick brut) risquent une nausée persistante (demi-vie τ<sub>d</sub> ≈ 20 min) qui dégradera artificiellement leurs scores cognitifs et SSQ sous T et V !",
        "<b>Précautions</b> : (1) utiliser <b>3 ailes de musée équivalentes mais distinctes</b> (contrebalancées avec les modes) pour éviter de mémoriser les mêmes œuvres ; (2) limiter chaque bloc à 5 min avec <b>10 min de wash-out hors casque</b> + contrôle FMS = 0 avant reprise (ou exclure S au profit d’un plan inter-sujets si SSQ attendu &gt; 35).",
    ], "3! = 6 ordres × 3 sujets = 18 ; associer 3 musées équivalents + pause wash-out hors casque avec FMS retour à zéro."),
    minutes=8,
)

# ==============================================================================================
S.chapter("Psychométrie standardisée et calcul exact des scores", "SUS de Brooke, profil IPQ à 4 axes, charge cognitive NASA-TLX et croisement KPI objectifs")

S.section(
    "System Usability Scale (SUS) : formule alternée exacte",
    cols(
        stack(
            lead("Créé par <b>John Brooke (1996)</b>, le <b>SUS</b> comporte <b>10 affirmations</b> cotées de <b>1</b> "
                 "(pas du tout d’accord) à <b>5</b> (tout à fait d’accord), alternant tonalité positive et négative."),
            eq("SUS = 2,5 × ( Σ<sub>i ∈ {1,3,5,7,9}</sub> (x<sub>i</sub> − 1) &nbsp;+&nbsp; Σ<sub>i ∈ {2,4,6,8,10}</sub> (5 − x<sub>i</sub>) )"),
            co("def", "Pourquoi cette alternance impair / pair ?", ul([
                "<b>Items impairs (positifs)</b> : ex. <em>« 3. J’ai trouvé le système facile à utiliser »</em> → contribution <b>x<sub>i</sub> − 1 ∈ [0, 4]</b>.",
                "<b>Items pairs (négatifs)</b> : ex. <em>« 2. J’ai trouvé le système inutilement complexe »</em> → contribution inversée <b>5 − x<sub>i</sub> ∈ [0, 4]</b> (brise le biais d’acquiescement automatique).",
                "La somme de 10 termes dans [0, 4] vaut au plus 40 ; multipliée par <b>2,5</b>, elle donne un score sur <b>[0, 100]</b> (attention : ce n’est <em>pas</em> un pourcentage !).",
            ])),
        ),
        stack(
            tbl(["Plage SUS", "Grade Sauro-Lewis", "Interprétation industrielle"], [
                ["≥ 80,3", "Grade A", "Excellent (les utilisateurs recommandent l’app)"],
                ["68,0 – 80,2", "Grade B / C+", "Bon, au-dessus de la moyenne historique (68)"],
                ["51,0 – 67,9", "Grade D", "Passable : frictions UX notables à corriger"],
                ["&lt; 51,0", "Grade F", "Inacceptable : refonte ergonomique requise"],
            ], cls="dense c", hl_rows=(0, 1)),
            co("warn", "Erreur fréquente de codage", "Vérifier si votre formulaire en ligne code les réponses de "
               "<b>1 à 5</b> (formule ci-dessus) ou de <b>0 à 4</b> (auquel cas impair = y<sub>i</sub> et pair = 4 − y<sub>i</sub>) !",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
)

# Worked SUS numerical calculation step-by-step
sus_ans = [4, 2, 5, 1, 4, 2, 4, 1, 5, 2]
sus_contrib = [(x - 1) if (idx % 2 == 0) else (5 - x) for idx, x in enumerate(sus_ans)]
sus_sum_odd = sum(sus_contrib[0::2])
sus_sum_even = sum(sus_contrib[1::2])
sus_total = 2.5 * (sus_sum_odd + sus_sum_even)

S.section(
    "Calcul complet d’un score SUS sur 10 réponses",
    cols(
        stack(
            qbox("<b>Réponses d’un technicien (échelle 1 à 5)</b> sur les items 1 à 10 :<br>"
                 "<b>x = [4, 2, 5, 1, 4, 2, 4, 1, 5, 2]</b>."),
            tbl(["Items impairs (+)", "x<sub>i</sub>", "x<sub>i</sub> − 1", "Items pairs (−)", "x<sub>i</sub>", "5 − x<sub>i</sub>"], [
                ["Item 1 (usage fréquent)", "4", "<b>3</b>", "Item 2 (complexe)", "2", "<b>3</b>"],
                ["Item 3 (facile)", "5", "<b>4</b>", "Item 4 (besoin support)", "1", "<b>4</b>"],
                ["Item 5 (bien intégré)", "4", "<b>3</b>", "Item 6 (incohérent)", "2", "<b>3</b>"],
                ["Item 7 (apprentissage vite)", "4", "<b>3</b>", "Item 8 (lourd à utiliser)", "1", "<b>4</b>"],
                ["Item 9 (confiant)", "5", "<b>4</b>", "Item 10 (long prérequis)", "2", "<b>3</b>"],
            ], cls="dense c", steps=[1, 1, 2, 2, 3]),
        ),
        stack(
            corr([
                f"<b>Somme des impairs</b> : 3 + 4 + 3 + 3 + 4 = <b>{sus_sum_odd}</b> / 20.",
                f"<b>Somme des pairs inversés</b> : 3 + 4 + 3 + 4 + 3 = <b>{sus_sum_even}</b> / 20.",
                f"<b>Score SUS</b> : 2,5 × ({sus_sum_odd} + {sus_sum_even}) = 2,5 × {sus_sum_odd + sus_sum_even} = <b>{num(sus_total, 1)} / 100</b> (Grade A−, très bonne utilisabilité).",
            ]),
            code("""def compute_sus(x):   # x = liste de 10 entiers dans {1..5}
    assert len(x) == 10 and all(1 <= v <= 5 for v in x)
    impairs = sum(x[i] - 1 for i in range(0, 10, 2))
    pairs   = sum(5 - x[i] for i in range(1, 10, 2))
    return 2.5 * (impairs + pairs)""", "sus_score.py", out="85.0", size="xs", lang="python"),
        ),
        c="1.15fr 1fr",
    ),
    tag="Exécution pas à pas",
)

# IPQ 4-subscale comparison chart (0 to 6 scale): Stylized Low-Poly 90Hz vs Photorealistic Stuttering 55Hz
ipq_axes = ["Présence gén. (G)", "Présence spat. (SP)", "Implication (INV)", "Réalisme (REAL)"]
ipq_stylized = [4.9, 5.1, 4.7, 3.2]
ipq_photolag = [3.1, 2.8, 2.9, 4.8]

p_ipq = Plot(0, 4.4, 0, 6.4, w=465, h=255, pad=(46, 16, 16, 42), label="Profil IPQ sur 4 dimensions (échelle 0 à 6)")
p_ipq.axes(xticks=[], yticks=[0, 2, 4, 6], ylabel="score IPQ (0 – 6)", grid=True, fmt=lambda v: num(v, 0))
p_ipq.line([(0, 4.0), (4.4, 4.0)], GREEN, 1.5, dash="5 4", step=1)
p_ipq.text(4.32, 4.25, "repère présence forte (4,0)", size=10.5, anchor="end", fill=GREEN, weight=600, step=1)
for i, ax_name in enumerate(ipq_axes):
    cx = 0.62 + i * 1.04
    p_ipq.text(cx, -0.52, ax_name, size=10.5, anchor="middle", fill=INK, weight=600)
    p_ipq.rect(cx - 0.30, 0, 0.26, ipq_stylized[i], NAVY, opacity=0.88, step=1)
    p_ipq.text(cx - 0.17, ipq_stylized[i] + 0.24, num(ipq_stylized[i], 1), size=10.5, anchor="middle", fill=NAVY, weight=700, step=1)
    p_ipq.rect(cx + 0.04, 0, 0.26, ipq_photolag[i], AMBER, opacity=0.84, step=2)
    p_ipq.text(cx + 0.17, ipq_photolag[i] + 0.24, num(ipq_photolag[i], 1), size=10.5, anchor="middle", fill=AMBER, weight=700, step=2)

S.section(
    "Igroup Presence Questionnaire (IPQ) : le profil à 4 axes",
    cols(
        stack(
            p_ipq.svg(clip=False),
            legend([
                (NAVY, "Stylisé cohérent à 90 Hz + audio spatial", "s"),
                (AMBER, "Photoréaliste saccadé à 55 Hz", "s"),
            ]),
        ),
        stack(
            co("def", "Les 4 sous-échelles de Schubert et al. (2001)", ul([
                "<b>G (General Presence, 1 item)</b> : sentiment global « d’être là-bas ».",
                "<b>SP (Spatial Presence, 5 items)</b> : conviction sensorimotrice d’habiter physiquement l’espace 3D.",
                "<b>INV (Involvement, 4 items)</b> : concentration sur le monde virtuel et oubli de la salle réelle.",
                "<b>REAL (Experienced Realism, 4 items)</b> : ressemblance perçue avec le monde matériel.",
            ])),
            co("key", "Leçon fondamentale du graphique", "La <b>présence spatiale (SP = 5,1)</b> dépend de la réactivité "
               "6 DoF à 90 Hz, des interactions mains et de l’audio spatial — bien plus que du photoréalisme des textures (REAL) !",
               tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
    notes="Rappeler que 3 items de l’IPQ sont formulés en sens inverse (ex. SP2, INV3) et doivent être inversés avant "
    "de calculer la moyenne de chaque sous-échelle (jamais de moyenne globale unique écrasant SP et REAL).",
)

S.section(
    "NASA-TLX et triangulation avec les KPI objectifs",
    cols(
        stack(
            lead("Le <b>NASA-TLX</b> (Hart &amp; Staveland, 1988) décompose la charge de travail subjective en "
                 "<b>6 dimensions</b> cotées de 0 à 100 (Raw-TLX ou pondéré par paires) :"),
            cards([
                ("Mentale & Temporelle", "Complexité décisionnelle et pression du rythme imposé.", NAVY, None),
                ("Physique & Effort", "Fatigue musculaire (crucial en XR : bras tendus, nuque !).", AMBER, None),
                ("Performance & Frustration", "Succès auto-perçu (inversé) et agacement face aux bugs de saisie.", RED, None),
            ], n=1, small=True),
        ),
        stack(
            tbl(["Famille de mesure", "Indicateurs à relever", "Ce qu’elle révèle"], [
                ["Performance tâche", "Temps de cycle, taux de complétion", "Efficacité opérationnelle brute"],
                ["Taxonomie d’erreurs", "<em>Slips</em> (raté de grab) vs <em>Mistakes</em> (faute métier)",
                 "Distingue un bug d’UI XR d’une incompréhension pédagogique"],
                ["Cinématique 6 DoF", "Tortuosité T, pauses, balayage ω", "Hésitations implicites (cf. séance 11)"],
                ["Quatuor subjectif", "SUS + IPQ + NASA-TLX + ΔSSQ", "Coût humain caché derrière la réussite"],
            ], cls="dense"),
        ),
        c="0.98fr 1.15fr",
    ),
    tag="Cours",
    notes="La distinction de Norman entre Slip (je voulais tourner la vanne mais le collider a lâché) et Mistake "
    "(je me suis trompé de vanne dans la procédure) est essentielle pour déboguer un simulateur de formation.",
)

S.vote(
    "Diagnostiquer une divergence entre questionnaires",
    "Un prototype d’atelier d’architecte en réalité mixte obtient : taux de réussite = 96 %, IPQ Présence spatiale = 5,0/6, ΔSSQ = 6 (très confortable), mais SUS = 58/100 et NASA-TLX « Exigence physique » = 82/100. Quel problème ergonomique explique exactement ce bilan ?",
    [
        "Une latence mouvement-à-photon supérieure à 60 ms",
        "Une interface exigeant de manipuler des menus flottants bras tendus à hauteur d’yeux pendant 15 minutes (syndrome du Gorilla Arm)",
        "Un mauvais réglage de l’écart interpupillaire",
        "Une absence complète de suivi 6 DoF",
    ],
    "B",
    "La présence spatiale élevée (5,0) et le ΔSSQ très bas (6) prouvent que le suivi 6 DoF et la cadence 90 Hz sont "
    "excellents ; en revanche, l’explosion de l’exigence physique TLX (82) qui pénalise l’utilisabilité SUS (58) est la "
    "signature typique de commandes maintenues bras en l’air (Gorilla Arm).",
)

S.exercise(
    2, "Calculer un score SUS et trancher un Go / No-Go",
    qbox("Après optimisation d’un simulateur chirurgical VR, un interne remplit le questionnaire SUS (1 à 5) : "
         "<b>x = [5, 2, 4, 2, 5, 1, 4, 2, 4, 1]</b>. Sur l’échantillon complet de N = 16 internes, on relève : "
         "<b>SUS moyen = 79,4</b>, <b>IPQ SP = 4,8/6</b>, <b>NASA-TLX = 46/100</b>, <b>ΔSSQ moyen = 14,2</b> (max = 22), "
         "<b>FPS moyen = 90,0 Hz (1 %-low = 88,5 Hz)</b>.")
    + ul([
        "Calculez à la main le score SUS exact de cet interne.",
        "Justifiez la décision de mise en production (Go / No-Go) au regard de l’ensemble des seuils qualité.",
    ]),
    corr([
        "<b>Impairs (x<sub>i</sub> − 1)</b> : (5−1) + (4−1) + (5−1) + (4−1) + (4−1) = 4 + 3 + 4 + 3 + 3 = <b>17</b>.",
        "<b>Pairs (5 − x<sub>i</sub>)</b> : (5−2) + (5−2) + (5−1) + (5−2) + (5−1) = 3 + 3 + 4 + 3 + 4 = <b>17</b>.",
        "<b>Score SUS individuel</b> : 2,5 × (17 + 17) = 2,5 × 34 = <b>85,0 / 100</b>.",
        "<b>Décision : GO pour déploiement pilote</b>. Tous les critères convergent : utilisabilité proche du grade A (79,4 &gt; 68), présence spatiale forte (4,8/6), charge modérée pour une tâche chirurgicale (46/100), confort maîtrisé (ΔSSQ 14,2 &lt; 20) soutenu par un 1 %-low verrouillé à 88,5 Hz (aucun décrochage ASW à 45 Hz).",
    ], "SUS individuel = 85,0 / 100 ; GO validé sur tous les indicateurs psychométriques et techniques."),
    minutes=8,
)

# ==============================================================================================
S.chapter("Qualité performance, budget VRAM/ASTC et projets de synthèse", "Centiles de temps de trame (P99 / 1 %-low), compression ASTC, checklist OpenXR et les 3 sujets")

# Computed Frame-time Histogram SVG showing why 88 FPS average with 24 ms P99 spikes fails VR QA!
# Simulate 1000 frames: 960 nominal around 9.4 ms + 40 GC/PSO spikes around 23.5 ms
rng_ft = Rng(77)
ft_samples = [9.4 + rng_ft.gauss(0, 0.55) for _ in range(960)] + [23.5 + rng_ft.gauss(0, 1.4) for _ in range(40)]
ft_sorted = sorted(ft_samples)
mean_ft = sum(ft_samples) / len(ft_samples)
mean_fps = 1000.0 / mean_ft
p50_ft = ft_sorted[500]
p99_ft = ft_sorted[990]
low1_fps = 1000.0 / p99_ft

# Build histogram bins from 7 to 27 ms (width 1.0 ms)
bins_ft = [0] * 20
for v in ft_samples:
    b = max(0, min(19, int(v - 7.0)))
    bins_ft[b] += 1

p_ft = Plot(7, 27, 0, 720, w=465, h=255, pad=(48, 16, 16, 40), label="Distribution des temps de trame : moyenne contre P99")
p_ft.axes(xticks=[8, 11.1, 15, 20, 25], yticks=[0, 200, 400, 600],
          xlabel="temps de trame (ms)", ylabel="nombre de trames", fmt=lambda v: num(v, 1 if v == 11.1 else 0))
for b, cnt in enumerate(bins_ft):
    x_lo = 7.0 + b
    col_b = RED if x_lo >= 11.0 else NAVY
    if cnt > 0:
        p_ft.rect(x_lo + 0.08, 0, 0.84, max(cnt, 14), col_b, opacity=0.85, step=1)
p_ft.line([(11.11, 0), (11.11, 720)], GREEN, 1.8, dash="5 4", step=1)
p_ft.text(11.35, 650, "budget 90 Hz (11,1 ms)", size=10.5, fill=GREEN, weight=700, step=1)
p_ft.line([(p99_ft, 0), (p99_ft, 360)], RED, 1.8, dash="3 3", step=2)
p_ft.text(26.6, 395, f"P99 = {num(p99_ft, 1)} ms ({num(low1_fps, 0)} Hz !)", size=10.5, anchor="end", fill=RED, weight=700, step=2)

S.section(
    "Pourquoi 88 FPS de moyenne peut échouer l’assurance qualité",
    cols(
        stack(
            p_ft.svg(),
            caption(f"Sur 1 000 trames : moyenne trompeuse de {num(mean_fps, 1)} FPS ({num(mean_ft, 1)} ms), mais 4 % "
                    f"de pics GC/shaders poussent le 99e centile à {num(p99_ft, 1)} ms (1 %-low = {num(low1_fps, 0)} Hz) !"),
        ),
        stack(
            eq("FPS<sub>moyen</sub> = <sup>1 000</sup>⁄<sub>t̄<sub>ms</sub></sub> &nbsp;&nbsp;≠&nbsp;&nbsp; FPS<sub>1 %-low</sub> = <sup>1 000</sup>⁄<sub>P<sub>99</sub>(t<sub>ms</sub>)</sub>"),
            co("warn", "L’effet falaise du VSync stéréo", "En VR verrouillée sur le rafraîchissement des dalles, rater "
               "l’échéance de <b>11,11 ms</b> ne produit pas « 83 Hz » : la trame rate le VSync et l’affichage tombe "
               "instantanément à <b>45 Hz (22,22 ms)</b> pendant une ou deux trames → saccade vestibulaire nette !"),
            co("key", "Critère d’acceptation QA professionnel", "Exiger <b>P<sub>99</sub>(t<sub>trame</sub>) &lt; 11,0 ms</b> "
               "(à 90 Hz) ou <b>&lt; 13,7 ms</b> (à 72 Hz) sur un parcours continu de 5 minutes.", tight=True),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Cette distinction entre FPS moyen et P99 frame time est la compétence n°1 qui sépare un amateur d’un "
    "ingénieur XR de production.",
)

cs_perf = """public class FramePercentileProbe : MonoBehaviour {
    readonly float[] _ring = new float[1800];   // 20 s a 90 Hz, zero allocation GC !
    readonly float[] _copy = new float[1800];
    int _idx;

    void Update() {
        _ring[_idx = (_idx + 1) % _ring.Length] = Time.unscaledDeltaTime * 1000f;
    }
    public (float p50, float p99, int drops) ComputeReport() {
        System.Array.Copy(_ring, _copy, _ring.Length);
        System.Array.Sort(_copy);
        int drops = 0;
        for (int i = 0; i < _copy.Length; i++) if (_copy[i] > 12.5f) drops++;
        return (_copy[900], _copy[1782], drops); // P50, P99 (indice 99 %) et trames ratees
    }
}"""

S.section(
    "Instrumenter les centiles P50 / P99 de temps de trame en C#",
    traced_code(
        cs_perf,
        "FramePercentileProbe.cs",
        [
            (1, "Pré-allouer les deux tableaux fixes au démarrage évite que la sonde de performance ne déclenche elle-même le Garbage Collector !"),
            (6, "<code>Time.unscaledDeltaTime * 1000f</code> mesure l’intervalle réel en millisecondes indépendamment de <code>Time.timeScale</code>."),
            (12, "Toute trame &gt; 12,5 ms (seuil au-dessus de 11,11 ms avec tolérance de gigue) signale une trame perdue (<em>dropped frame</em>)."),
            (13, "À afficher dans le rapport technique de votre projet de synthèse (P50, P99 et nombre de décrochages sur 20 s d’interaction)."),
        ],
        size="xs",
        lang="csharp",
    ),
    tag="Animé",
)

S.section(
    "Budget VRAM et compression matérielle de textures ASTC",
    cols(
        stack(
            lead("Sur un casque autonome à mémoire unifiée (8–12 Go partagés OS + SLAM + CPU + GPU), les textures non "
                 "compressées saturent la VRAM et la bande passante mémoire."),
            eq("Taille<sub>VRAM</sub> = N<sub>pixels</sub> × Octets<sub>par_pixel</sub> × <sup>4</sup>⁄<sub>3</sub> &nbsp;&nbsp;(facteur mipmaps ≈ 1,333)"),
            tbl(["Format GPU", "Bloc", "Coût / pixel", "Texture 2048² + Mipmaps", "Usage recommandé"], [
                ["RGBA8 brut", "1 × 1", "4,00 o/px", "<b>21,33 Mo</b>", "À proscrire sur casque autonome !"],
                ["ASTC 4×4", "16 o / 16 px", "1,00 o/px", "<b>5,33 Mo</b> (÷4)", "Normal maps fines, atlas UI SDF"],
                ["ASTC 6×6", "16 o / 36 px", "0,44 o/px", "<b>2,37 Mo</b> (÷9)", "Standard par défaut (Albédo, ORM)"],
                ["ASTC 8×8", "16 o / 64 px", "0,25 o/px", "<b>1,33 Mo</b> (÷16)", "Lightmaps, ciel, décors distants"],
            ], cls="dense c", hl_rows=(2,)),
        ),
        stack(
            co("key", "Pourquoi ASTC est décodé gratuitement", "Contrairement au PNG/JPEG (qui est décompressé en RGBA8 "
               "plein pot dès son chargement en VRAM !), un bloc <b>ASTC</b> (ou KTX2/BasisU en WebXR, BC7 sur PC) "
               "<b>reste compressé en VRAM</b> et est décodé à la volée en 1 cycle par l’unité de texture du GPU."),
            co("warn", "Mipmaps obligatoires en VR", "Économiser le facteur ×1,33 en désactivant les mipmaps est une "
               "erreur grave : sans mipmaps, toute texture à &gt; 2 m scintille violemment en stéréo (fatigue Oculomotrice SSQ) "
               "et ruine le cache de texture !", tight=True),
        ),
        c="1.22fr 0.95fr",
    ),
    tag="Cours",
    notes="Question piège classique : un fichier JPEG de 400 Ko en 2048×2048 occupe combien en VRAM ? Réponse : 21,33 Mo "
    "s’il n’est pas transcodé en format bloc GPU (ASTC / ETC2 / BC7 / KTX2) !",
)

S.section(
    "Élagage de shaders et checklist de livraison OpenXR",
    cols(
        co("key", "Zéro micro-gel en session (PSO &amp; GC)", ul([
            "<b>Shader Variant Stripping</b> : purger les variantes inutilisées (brouillard, ombres directionnelles multiples) et préchauffer le cache PSO (<code>ShaderVariantCollection.WarmUp</code>) pendant l’écran d’accueil.",
            "<b>Object Pooling</b> : recycler projectiles, particules audio et bulles UI ; 0 allocation <code>new</code> ni LINQ dans <code>Update()</code>.",
            "<b>Single-Pass Instanced + MSAA 4×</b> : un seul parcours CPU de scène pour les deux yeux et anticrénelage matériel sur le tile-buffer mobile.",
        ])),
        co("def", "Cas limites du cycle de vie OpenXR à valider", ul([
            "<b>Retrait du casque (capteur de proximité)</b> : bascule propre vers <code>XR_SESSION_STATE_VISIBLE</code> → mettre l’audio et les chronomètres de tâche en pause.",
            "<b>Perte de suivi / sortie du Guardian</b> : figer les interactions physiques dangereuses sans faire crasher le logger.",
            "<b>Déconnexion d’une manette / passage aux mains</b> : afficher une consigne diégétique douce et supporter la reconnexion à chaud.",
            "<b>Manifeste minimal</b> : ne déclarer aucune permission inutilisée (micro, œil, scène) dans <code>AndroidManifest.xml</code>.",
        ])),
        c="1fr 1fr",
    ),
    tag="Cours",
)

S.vote(
    "Gain mémoire réel de la compression ASTC 6×6",
    "Une scène d’atelier VR utilise 30 textures PBR en 2048 × 2048 avec leurs chaînes de mipmaps complètes (× 4/3). Combien de VRAM économise-t-on en passant d’un import non compressé RGBA8 (21,33 Mo/texture) au format ASTC 6×6 (2,37 Mo/texture) ?",
    [
        "Environ 15 Mo au total",
        "Aucune économie en VRAM, seule la taille de l’APK sur disque diminue",
        "Environ 569 Mo de VRAM économisés (passant de 640 Mo à 71 Mo), tout en accélérant la bande passante GPU",
        "Cela double la consommation mémoire à cause des blocs 6×6",
    ],
    "C",
    "30 × 21,33 Mo = 640 Mo en RGBA8 contre 30 × 2,37 Mo = 71,1 Mo en ASTC 6×6, soit 569 Mo de VRAM et de bande passante "
    "économisés directement sur la puce mobile !",
)

S.exercise(
    3, "Auditer le budget VRAM et le P99 d’un build avant soutenance",
    qbox("Une équipe soumet un prototype Quest 3 tournant à 90 Hz nominaux. L’audit relève : <b>45 textures 2048×2048</b> "
         "importées par erreur en <b>RGBA8 avec mipmaps</b>, plus 180 Mo de géométrie/buffers ; et sur 20 secondes "
         "(1 800 trames), 1 755 trames prennent <b>8,8 ms</b> mais 45 trames (lors de l’apparition d’un outil avec "
         "<code>Instantiate</code> + nouveau matériau) montent à <b>28,0 ms</b>.")
    + ul([
        "Calculez l’empreinte VRAM actuelle des textures + buffers, puis sa nouvelle valeur en convertissant 15 normal maps en <b>ASTC 4×4</b> et 30 albédo/ORM en <b>ASTC 6×6</b>.",
        "Calculez le temps de trame moyen, le FPS moyen apparent et le P99 (1 %-low). Quelles 2 actions suppriment les 45 pics à 28 ms ?",
    ]),
    corr([
        f"<b>VRAM avant</b> : 45 × 21,333 Mo + 180 Mo = 960 + 180 = <b>1 140 Mo</b> (plus d’un giga pour une seule pièce !).",
        f"<b>VRAM après ASTC</b> : (15 × 5,333) + (30 × 2,370) + 180 = 80,0 + 71,1 + 180 = <b>331,1 Mo</b> (réduction de <b>71 %</b> !).",
        f"<b>Temps de trame</b> : moyenne = (1 755 × 8,8 + 45 × 28,0) / 1 800 = (15 444 + 1 260) / 1 800 = <b>{num((1755*8.8 + 45*28.0)/1800, 2)} ms</b> (soit un FPS moyen flatteur de <b>{num(1000 / ((1755*8.8 + 45*28.0)/1800), 1)} FPS</b> !). Mais 45 trames représentent 2,5 % de l’échantillon, donc <b>P<sub>99</sub> = 28,0 ms (1 %-low = 35,7 Hz)</b> → échec QA.",
        "<b>Correctifs des pics</b> : (1) pré-instancier les outils au chargement dans un <b>Object Pool</b> (activer/désactiver au lieu d’<code>Instantiate</code>) ; (2) préchauffer la variante de shader du matériau au démarrage.",
    ], "VRAM : 1 140 Mo → 331 Mo ; FPS moyen 107,8 trompeur mais P99 = 28 ms (35,7 Hz) corrigé par Object Pool + Shader WarmUp."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
# Three detailed Capstone Projects & Grading Rubric
S.section(
    "Projet de synthèse · Sujet A : Musée patrimonial en WebXR",
    cols(
        stack(
            lead("<b>Objectif</b> : concevoir une galerie muséale immersive accessible en un clic par URL HTTPS sur "
                 "navigateur de casque VR et disposant d’un mode visiteur clavier/souris sur ordinateur."),
            co("def", "Spécifications techniques attendues", ul([
                "<b>Pile</b> : Three.js ou Babylon.js + API standard <code>navigator.xr</code> (session <code>immersive-vr</code>).",
                "<b>Contenu</b> : salle architecturée avec ≥ 4 œuvres 3D compressées (<b>glTF + Draco + textures KTX2</b>, poids réseau total &lt; 25 Mo) et éclairage cuit (<em>lightmaps</em>).",
                "<b>Interactions &amp; audio</b> : téléportation parabolique + snap turn 30°, cartels SDF placés à 1,8 m (angle ≥ 2°) déclenchant un commentaire en <b>Web Audio HRTF spatialisé</b> + sous-titres 3D.",
            ])),
        ),
        stack(
            tbl(["Livrable &amp; critère d’acceptation", "Seuil quantitatif visé"], [
                ["Déploiement HTTPS public + code source", "Fonctionnel casque + fallback PC 2D"],
                ["Cadence WebXR sur casque autonome", "<b>≥ 72 Hz</b> constants (draw calls &lt; 80)"],
                ["Temps de chargement initial", "<b>&lt; 5 s</b> en Wi-Fi (&lt; 25 Mo transférés)"],
                ["Évaluation utilisateur (N ≥ 6 testeurs)", "<b>SUS ≥ 72</b> et <b>ΔSSQ &lt; 15</b>"],
            ], cls="dense"),
            co("tip", "Bonus valorisé", "Mode réalité mixte <code>immersive-ar</code> permettant de poser une œuvre à "
               "l’échelle 1:1 sur la table réelle de la salle de soutenance.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Projet",
)

S.section(
    "Projet de synthèse · Sujet B : Simulateur métier Unity / OpenXR",
    cols(
        stack(
            lead("<b>Objectif</b> : développer un poste d’entraînement procédural en 5 étapes (consignation électrique, "
                 "assemblage mécanique ou geste de laboratoire) avec guidage diégétique et retour multimodal."),
            co("def", "Spécifications techniques attendues", ul([
                "<b>Pile</b> : Unity URP + <b>OpenXR</b> + XR Interaction Toolkit 3 (build Android APK autonome ou PC-VR).",
                "<b>Interactions 6 DoF</b> : machine à états à 5 étapes vérifiées, saisie directe + <em>distance grab</em>, emboîtements aimantés (<em>XRSocketInteractor</em>), son spatial + impulsion haptique calibrée.",
                "<b>Accessibilité W3C XAUR</b> : parité complète <b>assis / debout</b>, option <em>toggle-grip</em> à une main, vignettage dynamique et tableau diégétique de score/erreurs (<em>slips</em> vs <em>mistakes</em>).",
            ])),
        ),
        stack(
            tbl(["Livrable &amp; critère d’acceptation", "Seuil quantitatif visé"], [
                ["Exécutable autonome / PC + dépôt Git propre", "Single-Pass Instanced + MSAA 4× + ASTC"],
                ["Rapport de sonde <code>FramePercentileProbe</code>", "<b>P99 &lt; 11,1 ms (90 Hz)</b> ou 13,7 ms (72 Hz)"],
                ["Empreinte VRAM totale des textures", "<b>&lt; 350 Mo</b> (0 texture RGBA8 2K+)"],
                ["Étude utilisateur (N ≥ 6, avant/après aide)", "<b>SUS ≥ 75</b>, <b>NASA-TLX &lt; 55</b>, <b>ΔSSQ &lt; 18</b>"],
            ], cls="dense"),
            co("tip", "Bonus valorisé", "Mode « évaluation sans aide » chronométré comparé au mode « guidé » sur deux "
               "essais successifs pour démontrer un gain d’apprentissage mesurable.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Projet",
)

S.section(
    "Projet de synthèse · Sujet C : Laboratoire VR & pipeline IA 6 DoF",
    cols(
        stack(
            lead("<b>Objectif</b> : implémenter une tâche d’orientation spatiale en VR (type <em>Tapis Virtuel</em> ou "
                 "arène à repères) couplée à un pipeline Python d’analyse cinématique et de clustering comportemental."),
            co("def", "Spécifications techniques attendues", ul([
                "<b>Scène VR</b> : générateur paramétrable d’essais (empan k = 3 à 6 ou essai sonde allocentrique) + <b>logger C# asynchrone sans GC</b> (tête + mains à 72/90 Hz dans le repère tâche).",
                "<b>Privacy-by-Design</b> : normalisation anthropométrique par la hauteur des yeux, notice de consentement et pseudonymisation dès l’export.",
                "<b>Pipeline Python</b> : ré-échantillonnage uniforme 30 Hz (linéaire + <b>SLERP</b>), filtre <b>Savitzky-Golay</b>, calcul de <code>(L, T, v̄, ω̄, pauses, H)</code>, matrice <b>DTW</b> et clustering validé par silhouette.",
            ])),
        ),
        stack(
            tbl(["Livrable &amp; critère d’acceptation", "Seuil quantitatif visé"], [
                ["Application VR d’acquisition + jeu d’essais", "≥ 40 essais recueillis (≥ 5 sujets × 8 essais)"],
                ["Intégrité temps réel de l’acquisition", "0 pic E/S disque (&lt; 1 % gigue avant grille)"],
                ["Notebook Python reproductible commenté", "Figures avant/après filtrage + carte DTW/clusters"],
                ["Qualité méthodologique &amp; confort", "<b>ΔSSQ &lt; 15</b> + séparation des clusters discutée"],
            ], cls="dense"),
            co("tip", "Bonus valorisé", "Comparaison entre un clustering sur descripteurs tabulaires et un clustering "
               "sur matrice DTW ou auto-encodeur temporel 1D.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Projet",
)

S.section(
    "Jalons en 4 semaines et grille d’évaluation des projets",
    cols(
        steps_row([
            ("S1 · Cadrage & Greybox", "Fiche DICE, storyboard 360°, scène grise échelle 1:1 testée en casque"),
            ("S2 · Boucle complète", "Interactions 6 DoF, audio spatial, options XAUR et logger opérationnels"),
            ("S3 · Verrouillage QA", "Compression ASTC, P99 frame-time validé, zéro erreur cycle de vie OpenXR"),
            ("S4 · Étude & Défense", "Passation N ≥ 6 sujets (SUS + SSQ + KPI), analyse et démo live"),
        ]),
        tbl(["Critère du barème (/ 100 pts)", "Poids", "Attendus clés lors de la soutenance"], [
            ["Architecture &amp; propreté d’ingénierie", "<b>25 pts</b>", "OpenXR/WebXR propre, code modulaire, zéro GC en boucle"],
            ["Performance QA (P99 &amp; budget ASTC)", "<b>20 pts</b>", "Preuve chiffrée P50/P99 + audit mémoire VRAM joints"],
            ["UX spatiale, confort &amp; W3C XAUR", "<b>20 pts</b>", "Proxémie 1,8 m, parité assis/1 main, snap/vignettage"],
            ["Protocole &amp; analyse psychométrique / IA", "<b>25 pts</b>", "Rigueur du plan, calcul exact SUS/SSQ/KPI ou DTW"],
            ["Démonstration live &amp; recul critique", "<b>10 pts</b>", "Fluidité en direct, limites identifiées, éthique RGPD"],
        ], cls="dense"),
        c="1.05fr 1.2fr",
    ),
    tag="Projet",
    notes="Rappeler aux équipes que la sonde P99 et les fiches brutes anonymisées SUS/SSQ doivent figurer en annexe du "
    "dépôt Git : une affirmation « notre application est fluide et intuitive » sans mesure chiffrée vaut 0 sur la partie QA.",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Panorama général du cours : les 12 séances reliées",
    cards([
        ("Partie 1 · Fondements perceptifs & matériels (S1 – S3)",
         "Continuum de Milgram, immersion contre présence, stéréoscopie, conflit vergence-accommodation (VAC), PPD, "
         "lentilles pancake/guides d’ondes, OST vs VST, audio HRTF et haptique.", NAVY,
         "Pourquoi l’humain perçoit un espace 3D crédible"),
        ("Partie 2 · Cœur algorithmique 3D & temps réel (S4 – S6)",
         "Transformations homogènes SE(3), quaternions et SLERP, fusion IMU + SLAM visuel-inertiel (VIO), pipeline "
         "stéréo Single-Pass, fovéation, reprojection ATW et budget 11,1 ms à 90 Hz.", GREEN,
         "Comment calculer et afficher la pose en < 15 ms"),
        ("Partie 3 · Interaction, OpenXR, AR & WebXR (S7 – S9)",
         "Loi de Fitts 3D, saisie directe/rayon, téléportation, standard OpenXR et Action Sets, Unity XRI, AR mobile "
         "(ancres, occlusion profondeur) et diffusion WebXR universelle.", AMBER,
         "Comment bâtir des expériences interactives portables"),
        ("Partie 4 · Facteurs humains, IA & ingénierie (S10 – S12)",
         "Copie d’efférence, vignettage GLSL, score SSQ, accessibilité W3C XAUR, vie privée 6 DoF, filtrage cinématique, "
         "DTW, clustering latent, proxémie, carré latin, SUS/IPQ/TLX et QA P99/ASTC.", VIOLET,
         "Comment mesurer, protéger et valider scientifiquement"),
    ], n=2),
    tag="Synthèse",
    notes="Conclure le semestre en montrant que la réalité étendue est l’une des rares disciplines informatiques où "
    "algèbre linéaire, optique, GPU temps réel, neurophysiologie, IA et éthique forment un seul et même système couplé.",
)

S.write()
