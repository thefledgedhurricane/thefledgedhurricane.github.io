"""XR · Séance 1 : Introduction à la réalité étendue, taxonomie 3D, présence et boucle temps réel."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Session, caption, cards,
                 co, code, cols, corr, eq, esc, lead, legend, num, qbox, rv, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s01-introduction-continuum-xr",
    "Introduction à la réalité étendue",
    "Continuum de Milgram-Kishino, taxonomie 3D, immersion, présence (PI/Psi), incarnation, latence motion-to-photon et cadre DICE",
    part="Fondements et perception",
)

# ==============================================================================================
# OUVERTURE
# ==============================================================================================
S.section(
    "Plan de la séance et objectifs pédagogiques",
    steps_row([
        ("Taxonomie 3D", "Continuum 1D et espace (EWK, RF, EPM) de Milgram-Kishino"),
        ("Présence & corps", "Immersion objective, illusions PI/Psi, incarnation et agence"),
        ("Motion-to-Photon", "Boucle fermée, budget sous 20 ms, prédiction et V-Sync"),
        ("Histoire & DICE", "De Sutherland aux SoC autonomes, ingénierie de la valeur"),
    ])
    + co("key", "À la fin de cette séance, vous serez capables de…", ul([
        "positionner rigoureusement un système dans la <b>taxonomie tridimensionnelle de Milgram</b> (EWK, RF, EPM) ;",
        "distinguer l’<b>immersion</b> (vecteur matériel objectif) de la <b>présence</b> (Place Illusion &amp; Plausibility Illusion) ;",
        "décomposer les trois piliers de l’<b>incarnation virtuelle</b> (localisation, agence &lt; 100 ms, propriété corporelle) ;",
        "calculer une latence <b>motion-to-photon</b> complète, dimensionner un horizon de prédiction et diagnostiquer un décrochage V-Sync ;",
        "évaluer le retour sur investissement d’un projet industriel à l’aide du cadre <b>DICE</b> et d’une matrice multicritère.",
    ])),
    notes="Cette séance inaugurale pose le cadre formel de tout le cours. Insister d’emblée : la réalité étendue (XR) "
    "n’est pas une couche cosmétique ajoutée à la 3D temps réel, mais un système cyber-physique bouclé sur l’humain où "
    "une erreur de 10 ms ou une incohérence géométrique de 2° provoque un rejet perceptif et physiologique mesurable.",
)

# ==============================================================================================
# CHAPITRE 1 : CONTINUUM ET TAXONOMIE 3D
# ==============================================================================================
S.chapter("Le continuum réalité-virtualité et la taxonomie 3D", "Dépasser les étiquettes commerciales par l’analyse de Milgram et Kishino")

# Figure 1 : Continuum 1D animé
p_cont = Plot(0, 100, 0, 42, w=760, h=235, pad=(22, 22, 18, 22), label="Continuum réalité-virtualité de Milgram et Kishino (1994)")
p_cont.rect(3, 16, 94, 10, STEEL, opacity=0.14)
p_cont.line([(5, 21), (95, 21)], NAVY, 3.0, arrow=True)
p_cont.line([(95, 21), (5, 21)], NAVY, 3.0, arrow=True)

stops_1d = [
    (7, "Environnement réel", "Physique non médié", INK, 1),
    (30, "Réalité augmentée (AR)", "Virtuel injecté dans le réel", GREEN, 2),
    (52, "Réalité mixte (MR)", "Fusion géométrique & occlusion", AMBER, 3),
    (73, "Virtualité augmentée (AV)", "Objets réels capturés en VR", VIOLET, 4),
    (93, "Environnement virtuel (VR)", "Synthèse 100 % numérique", NAVY, 5),
]
for x_s, t_s, sub_s, col_s, st_s in stops_1d:
    p_cont.dots([(x_s, 21)], col_s, r=7.5, step=st_s)
    y_t = 33.5 if st_s % 2 else 8.8
    y_sub = 29.2 if st_s % 2 else 4.2
    p_cont.text(x_s, y_t, t_s, size=12, anchor="middle", fill=col_s, weight=600, step=st_s)
    p_cont.text(x_s, y_sub, sub_s, size=10.5, anchor="middle", fill=INK2, weight=400, step=st_s)

p_cont.rect(20, 13.5, 63, 15, AMBER, opacity=0.07, stroke=AMBER, step=3)
p_cont.text(51.5, 39.5, "Zone historique de la Mixed Reality (MR) — aujourd’hui englobée avec la VR dans la XR",
            size=12, anchor="middle", fill=NAVY, weight=600, step=5)

S.section(
    "Le continuum de Milgram et Kishino (1994)",
    stack(
        p_cont.svg(clip=False),
        cols(
            co("def", "Continuum Réalité–Virtualité (RV)", "Paul Milgram et Fumio Kishino (1994) modélisent la "
               "transition entre monde physique pur et monde intégralement simulé comme un <b>spectre continu</b>, "
               "indexé par la part de photons et de lois physiques d’origine réelle versus synthétique.", tight=True),
            co("key", "Extended Reality (XR)", "Terme parapluie contemporain (standardisé notamment autour d’<b>OpenXR</b>) "
               "qui fédère l’ensemble du spectre médié par ordinateur : <b>AR</b>, <b>MR</b>, <b>AV</b> et <b>VR</b>.", tight=True),
        ),
    ),
    tag="Animé",
    notes="Point historique crucial : dans l’article fondateur de 1994 (« A Taxonomy of Mixed Reality Visual Displays »), "
    "Milgram appelait « Mixed Reality » tout l’intérieur strict du segment (AR + AV), en excluant l’extrême droite (VR). "
    "Dans l’usage d’ingénierie actuel, MR désigne plus spécifiquement une AR dotée de compréhension spatiale 3D, tandis "
    "que XR couvre tout l’axe.",
)

S.section(
    "Au-delà d’un axe 1D : la taxonomie à 3 dimensions",
    cols(
        stack(
            lead("Un seul axe ne suffit pas à distinguer un affichage tête haute (HUD) d’un casque HoloLens ou d’une "
                 "vidéo 360°. Milgram introduit un <b>espace d’affichage à trois axes orthogonaux</b>."),
            cards([
                ("EWK · Extent of World Knowledge", "Que sait l’ordinateur de la géométrie, de l’éclairage et de la "
                 "sémantique du monde réel ? (De « rien » à un maillage SLAM 3D complet.)", NAVY,
                 "0 : overlay 2D · 1 : SLAM + sémantique"),
                ("RF · Reproduction Fidelity", "Qualité physique du signal restitué : résolution, photoréalisme, "
                 "dynamique lumineuse, stéréoscopie, rendu physique.", AMBER,
                 "Fil de fer monoscopique → vidéo / PBR HDR"),
                ("EPM · Extent of Presence Metaphor", "Degré d’engagement égocentrique du point de vue : regarde-t-on "
                 "un écran externe (« fenêtre ») ou habite-t-on la scène en 6 DoF ?", GREEN,
                 "Moniteur fixe → smartphone → HMD 6 DoF"),
            ], n=1, small=True),
        ),
        stack(
            eq("Système XR  ↔  <b>x</b> = ( EWK , RF , EPM ) ∈ [0, 1]³"),
            co("warn", "L’erreur classique sur la vidéo 360°", "Une vidéo 360° filmée au réel possède une "
               "<b>fidélité RF très élevée</b>, mais un <b>EWK quasi nul</b> (aucune géométrie 3D connue) et un "
               "<b>EPM partiel (3 DoF)</b> : si l’utilisateur avance le buste, le monde ne présente aucune parallaxe !"),
            co("tip", "La vraie frontière AR vs MR", "Sur cet espace 3D, la réalité mixte (MR) se caractérise par "
               "<b>EWK élevé</b> + <b>EPM élevé</b> : le système connaît les surfaces réelles pour calculer collisions, "
               "ombres portées et occlusions.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Cours",
    notes="Demander aux étudiants où se situe un filtre Snapchat de visage : EWK est localement élevé sur le visage "
    "(maillage dense 468 points en temps réel), mais nul sur le reste de la pièce, et EPM est faible (écran tenu à "
    "bout de bras, métaphore « miroir/fenêtre »).",
)

# Figure 2 : Carte 2D (EWK, EPM) avec rayon = RF
p_tax = Plot(-0.05, 1.08, -0.05, 1.08, w=500, h=305, pad=(48, 22, 20, 42), label="Projection de systèmes immersifs dans l’espace (EWK, EPM, RF)")
p_tax.axes(xticks=[0, 0.25, 0.5, 0.75, 1.0], yticks=[0, 0.25, 0.5, 0.75, 1.0],
           xlabel="EWK (connaissance géométrique du réel)", ylabel="EPM (métaphore égocentrique)", fmt=lambda v: num(v, 2))

tax_pts = [
    (0.08, 0.22, 6, "HUD auto 2D", STEEL, 1),
    (0.10, 0.58, 12, "Vidéo 360° (3 DoF)", VIOLET, 1),
    (0.55, 0.36, 9, "AR mobile (ARKit)", GREEN, 2),
    (0.32, 0.88, 11, "VR 6 DoF (bornes Guardian)", NAVY, 3),
    (0.86, 0.84, 8, "MR optique (HoloLens 2)", AMBER, 4),
    (0.92, 0.93, 13, "MR VST (Quest 3 / Vision Pro)", RED, 4),
]
for ex, ep, rad, lbl, col, st in tax_pts:
    p_tax.dots([(ex, ep)], col, r=rad, step=st, opacity=0.82)
    dx = -0.03 if ex > 0.72 else 0.035
    anc = "end" if ex > 0.72 else "start"
    dy = -0.065 if lbl.startswith("MR optique") else 0.045
    p_tax.text(ex + dx, ep + dy, lbl, size=11.5, anchor=anc, fill=col, weight=600, step=st)

S.section(
    "Cartographier les dispositifs dans l’espace (EWK, EPM, RF)",
    cols(
        stack(
            p_tax.svg(),
            caption("Position selon (EWK, EPM) ; le rayon du disque encode la fidélité de reproduction visuelle (RF)."),
        ),
        stack(
            co("ex", "Lecture géométrique de la carte", ul([
                "<b>En bas à gauche</b> : le HUD pare-brise projette des pixels à focale fixe sans connaître la route (EWK ≈ 0,1) ni suivre librement le corps.",
                "<b>À gauche en haut</b> : la VR pure maximise l’engagement 6 DoF (EPM ≈ 0,9) avec une connaissance du réel limitée au périmètre de sécurité (<i>Guardian</i>).",
                "<b>En haut à droite</b> : l’informatique spatiale (MR VST haute densité) conjugue maillage 3D temps réel (EWK → 1), vue égocentrique 6 DoF (EPM → 1) et haute fidélité (RF).",
            ])),
            co("key", "Coût algorithmique de l’axe EWK", "Progresser vers la droite sur l’axe EWK exige un pipeline "
               "complet de vision par ordinateur embarquée : SLAM visuo-inertiel, stéréo dense ou ToF, segmentation "
               "de plans et estimation d’éclairage.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Faire observer pourquoi la bulle « MR optique (HoloLens 2) » a un rayon RF plus petit que « MR VST » : "
    "les guides d’ondes diffractifs limitent le champ de vision (~52°), la résolution perçue et empêchent d’afficher du noir opaque.",
)

S.section(
    "Comparatif technique des paradigmes immersifs",
    tbl(
        ["Paradigme", "Vue du monde réel", "Degrés de liberté", "Ancrage &amp; occlusion (EWK)", "Usage ou dispositif type"],
        [
            ["Vidéo 360°", "Aucune (sphère pré-capturée)", "3 DoF (rotation seule)", "Nul (pas de parallaxe ni maillage)", "Visite immobilière passive, documentaire"],
            ["AR 2D / HUD", "Directe ou flux caméra", "0 à 3 DoF relatifs", "Faible (superposition écran)", "HUD aéronautique, lunettes connectées audio/texte"],
            ["AR mobile SLAM", "Écran smartphone (« fenêtre »)", "6 DoF (tenu en main)", "Moyen (plans horizontaux/verticaux)", "ARKit / ARCore, placement catalogue 3D"],
            ["MR / Spatial Comp.", "Optique (OST) ou Passthrough (VST)", "6 DoF tête + mains", "Élevé (maillage 3D, occlusion mains/murs)", "HoloLens 2, Apple Vision Pro, Meta Quest 3"],
            ["AV (Virt. augmentée)", "Virtuel dominant + découpe du réel", "6 DoF complet", "Ciblé (clavier, mains, collaborateur filmé)", "Bureau virtuel avec découpe du vrai clavier"],
            ["VR immersive", "Occultée à 100 %", "6 DoF complet", "Bornes de sécurité uniquement", "Simulateur chirurgical ou industriel, jeu VR"],
        ],
        cls="dense",
        steps=[1, 1, 2, 3, 3, 4],
    )
    + co("tip", "Informatique spatiale (Spatial Computing)", "Introduite par Simon Greenwold (2003) puis popularisée "
         "dans l’industrie, l’expression désigne toute interaction homme-machine dans laquelle l’ordinateur retient et "
         "manipule des référentiels liés aux objets et espaces physiques — soit essentiellement le quadrant <b>EWK élevé</b>.",
         tight=True),
    tag="Animé",
    notes="Bien ancrer la différence 3 DoF vs 6 DoF : 3 rotations (roulis/roll, tangage/pitch, lacet/yaw) contre "
    "3 rotations + 3 translations métriques (x, y, z). Sans les 3 translations, le cerveau perd la parallaxe de mouvement "
    "et subit un conflit visuo-vestibulaire dès que le tronc bouge.",
)

S.vote(
    "Taxonomie 3D de Milgram : identifier le goulot d’étranglement",
    "Un casque affiche une vidéo 360° stéréoscopique 8K ultra-réaliste d’une salle d’opération. L’utilisateur tourne "
    "la tête librement, mais lorsqu’il se penche de 20 cm sur le côté pour voir derrière un moniteur chirurgical, "
    "le point de vue ne se décale pas. Quelle analyse taxonomique est exacte ?",
    [
        "RF est faible, EWK est élevé et EPM est maximal (6 DoF)",
        "RF est élevé, mais EWK ≈ 0 et EPM est bridé à 3 DoF (absence de parallaxe de translation)",
        "Il s’agit de réalité mixte (MR) car l’image provient d’une vraie salle filmée",
        "Il suffit d’augmenter la fréquence d’écran à 120 Hz pour restaurer le 6 DoF",
    ],
    "B",
    "La vidéo 360° stéréo capture les rayons lumineux depuis un centre optique figé : la fidélité photographique (RF) "
    "est haute, mais sans géométrie 3D reconstruite (EWK ≈ 0 — à moins de champs de radiance 3D / Gaussian Splatting), "
    "toute translation physique de la tête est ignorée (3 DoF).",
    notes="Excellente question pour casser le mythe « vidéo 360° = VR complète ». Mentionner brièvement que les "
    "techniques récentes de 3D Gaussian Splatting visent justement à remonter EWK et EPM sur des scènes capturées.",
)

# ==============================================================================================
# CHAPITRE 2 : IMMERSION, PRÉSENCE ET INCARNATION
# ==============================================================================================
S.chapter("Immersion, présence et incarnation", "Ce que délivre l’ingénierie face à ce que construit le système nerveux")

S.section(
    "Immersion objective versus présence subjective",
    cols(
        cards([
            ("Immersion (propriété du système)", "Description physique, objective et quantifiable de ce que la "
             "technologie fournit aux sens. Un système A est plus immersif qu’un système B s’il peut simuler B.", NAVY,
             "Vecteur : FoV, PPD, Hz, DoF, latence, HRTF, haptique"),
            ("Présence (réponse psychologique)", "État neuro-cognitif subjectif « d’être là » (<i>sense of being there</i>) "
             "qui pousse l’utilisateur à réagir automatiquement au virtuel comme s’il était réel.", AMBER,
             "Indices : rythme cardiaque, conductance cutanée, réflexe d’évitement"),
        ], n=1),
        stack(
            co("def", "Formalisme de Mel Slater (2003, 2009)", "L’immersion fixe les <b>conditions aux limites "
               "sensori-motrices</b> ; la présence est la réponse perceptive émergente, non linéaire et propre à "
               "chaque individu à un instant donné."),
            tbl(
                ["Famille de mesure", "Outils", "Forces &amp; biais"],
                [
                    ["Subjective post-hoc", "Questionnaires SUS, IPQ, PQ (Witmer-Singer)", "Simple, mais biais de rationalisation a posteriori"],
                    ["Comportementale", "Sursaut, évitement d’obstacle, transfert postural", "Directe, écologique, non intrusive"],
                    ["Physiologique", "ECG (variabilité cardiaque), électrodermale (GSR), EEG", "Continue et objective devant un stresseur (ex. précipice)"],
                ],
                cls="dense",
            ),
        ),
        c="1fr 1.15fr",
    ),
    tag="Cours",
    notes="Expérience canonique du « Pit Room » (Usoh, Slater ; reprise à UNC Chapel Hill) : même des ingénieurs VR "
    "qui ont codé la pièce refusent de faire un pas dans le vide au-dessus d’une fosse virtuelle de 6 mètres et "
    "présentent une tachycardie franche (+15 à +25 bpm).",
)

S.section(
    "Les deux illusions orthogonales de Mel Slater : PI et Psi",
    cols(
        stack(
            cards([
                ("Place Illusion (PI) · « Être là »", "Illusion perceptive contrainte d’occuper le lieu virtuel. "
                 "Gouvernée par les <b>contingences sensori-motrices (SMC)</b> : tourner la tête, se pencher ou "
                 "approcher la main modifie le flux sensoriel selon les lois naturelles.", NAVY,
                 "Brisée par : latence > 20 ms, gel de tracking, FoV étriqué"),
                ("Plausibility Illusion (Psi) · « C’est réel »", "Illusion que les événements en cours se produisent "
                 "véritablement. Gouvernée par la <b>cohérence causale et sociale</b> : ombres, physique, contact "
                 "visuel d’un avatar qui vous répond.", GREEN,
                 "Brisée par : PNJ figé qui ignore votre regard, objet sans poids"),
            ], n=1),
        ),
        stack(
            tbl(
                ["Scénario", "PI", "Psi", "Résultat ressenti"],
                [
                    ["Scène low-poly fluide 90 Hz, avatars réactifs au regard", "Forte", "Forte", "Présence intense malgré le style cartoon"],
                    ["Scan photogrammétrique 8K statique, aucun son ni réaction", "Forte", "Faible", "Impression de « musée figé » inhabité"],
                    ["Jeu photoréaliste joué au clavier/souris sur écran 27″", "Faible", "Moyenne", "Engagement narratif, mais pas d’illusion de lieu"],
                    ["Casque VR qui saccade à 25 Hz avec collisions buggées", "Nulle", "Nulle", "Rejet immédiat et cybermaladie"],
                ],
                cls="dense",
            ),
            co("key", "Conséquence pour un budget de production", "À budget limité, investir dans la <b>fluidité 90 Hz</b> "
               "(PI) et la <b>réactivité physique/sociale</b> (Psi) rapporte beaucoup plus de présence que de doubler "
               "le nombre de polygones ou de textures 8K.", tight=True),
        ),
        c="1.05fr 1.15fr",
    ),
    tag="Cours",
    notes="Cette orthogonalité PI / Psi est l’un des concepts les plus opérationnels du cours : PI dépend du couple "
    "matériel + moteur bas niveau (tracking, frame rate, optique), tandis que Psi dépend du design d’interaction, "
    "de l’audio réactif, de la physique et de l’IA comportementale.",
)

# Figure 3 : Fidélité vs Cohérence & Vallée de l'étrange
def psi_coherent(x):
    return 0.92 * (1.0 - math.exp(-3.2 * x))

def psi_uncanny(x):
    base = 0.88 * (1.0 - math.exp(-3.0 * x))
    dip = 0.56 * math.exp(-((x - 0.74) / 0.11) ** 2)
    return base - dip

p_uv = Plot(0, 1.0, 0, 1.05, w=480, h=285, pad=(48, 20, 18, 40), label="Plausibilité et vallée de l’étrange selon le réalisme visuel")
p_uv.axes(xticks=[0, 0.25, 0.5, 0.75, 1.0], yticks=[0, 0.25, 0.5, 0.75, 1.0],
          xlabel="réalisme d’apparence (stylisé → photoréaliste)", ylabel="adhésion / plausibilité (Psi)",
          fmt=lambda v: num(v, 2))
p_uv.rect(0.60, 0, 0.26, 1.05, RED, opacity=0.09, step=2)
p_uv.text(0.73, 0.97, "vallée de l’étrange", size=11.5, anchor="middle", fill=RED, weight=600, step=2)
p_uv.fn(psi_coherent, GREEN, 2.6, step=1)
p_uv.fn(psi_uncanny, RED, 2.6, dash="6 4", step=2)
p_uv.dots([(0.35, psi_coherent(0.35))], GREEN, r=5.5, step=1)
p_uv.text(0.35, psi_coherent(0.35) + 0.08, "stylisé cohérent", size=11.5, anchor="middle", fill=GREEN, weight=600, step=1)
p_uv.dots([(0.74, psi_uncanny(0.74))], RED, r=5.5, step=2)
p_uv.text(0.74, psi_uncanny(0.74) - 0.09, "humain quasi-réel figé", size=11.5, anchor="middle", fill=RED, weight=600, step=2)

S.section(
    "Cohérence multi-sensorielle et vallée de l’étrange",
    cols(
        stack(
            p_uv.svg(),
            legend([(GREEN, "comportement aligné sur l’apparence", "line"),
                    (RED, "apparence réaliste mais micro-mouvements dissonants", "line")]),
        ),
        stack(
            co("def", "Loi de congruence (Mori, 1970 ; Slater &amp; Steed)", "Plus le rendu visuel d’un avatar ou d’un "
               "objet promet le photoréalisme, plus le cerveau active ses détecteurs d’anomalies biologiques (micro-saccades "
               "oculaires, respiration, contact mécanique)."),
            co("warn", "Le piège de la dissonance en VR", "Sur un écran plat, un visage imparfait paraît simplement "
               "artificiel ; en stéréoscopie à l’échelle 1:1 à 60 cm de soi (espace intime), un avatar hyperréaliste "
               "au regard mort déclenche un malaise viscéral immédiat."),
            co("tip", "Règle d’or de direction artistique", "Aligner le niveau de détail visuel sur la fidélité "
               "physique et comportementale réellement simulable à 90 Hz.", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
    notes="Citer l’exemple d’applications collaboratives VR réussies (Walkabout Mini Golf, Job Simulator, avatars "
    "expressifs stylisés) face aux avatars photoréalistes (« Codec Avatars ») qui n’échappent à la vallée de l’étrange "
    "qu’au prix d’un suivi facial et oculaire infrarouge temps réel très précis.",
)

S.section(
    "Ruptures de présence (Breaks in Presence — BIP)",
    cols(
        stack(
            lead("La présence se construit en quelques secondes mais s’effondre en <b>une fraction de seconde</b> lors "
                 "d’un événement contradictoire : c’est une <b>rupture de présence (BIP)</b>."),
            tbl(
                ["Origine", "Exemple typique", "Illusion touchée"],
                [
                    ["Externe physique", "Choc contre un meuble, câble tendu, voix dans la pièce, fuite de lumière nasale", "Bascule brutale vers le réel"],
                    ["Sensori-motrice", "Chute à 35 Hz, perte SLAM de 200 ms, mauvais IPD, dérive d’horizon", "Effondrement de PI"],
                    ["Physique / logique", "Main traversant une table, objet saisi sans collision ni son d’impact", "Effondrement de Psi"],
                    ["Interface (UI)", "Menu 2D collé à l’écran (« HUD soudé au visage ») ou texte illisible", "Rappel de la médiation"],
                ],
                cls="dense",
            ),
        ),
        stack(
            eq("τ<sub>rupture</sub> &lt; 0,2 s   ≪   τ<sub>reconstruction</sub> ≈ 10 – 45 s"),
            co("key", "Asymétrie temporelle", "Une application qui subit un micro-gel toutes les 20 secondes ne permet "
               "<b>jamais</b> à l’utilisateur de remonter sur le plateau de présence : la stabilité du centile 99 % "
               "(<i>1% low FPS</i>) compte plus que la moyenne."),
            co("tip", "Atténuer les frontières physiques", "Les systèmes de périmètre (<i>Guardian / Chaperone</i>) "
               "n’apparaissent progressivement en transparence diégétique qu’à l’approche des murs pour éviter tout BIP inutile.",
               tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Cours",
    notes="Souligner l’importance d’instrumenter les « frame drops » (99e centile du temps de trame) plutôt que la "
    "moyenne des FPS lors des tests qualité en XR.",
)

S.section(
    "L’incarnation virtuelle (Embodiment) : trois composantes",
    cols(
        stack(
            lead("Au-delà d’« être dans le lieu », la XR permet d’<b>habiter un corps virtuel</b> (<i>Sense of "
                 "Embodiment</i>, Kilteni, Groten &amp; Slater, 2012), décomposé en trois sous-sensations :"),
            cards([
                ("1. Auto-localisation (Self-location)", "Sensation d’être spatialement logé à l’intérieur du volume "
                 "corporel de l’avatar. Exige une perspective 1re personne (1PP) alignée sur la hauteur d’yeux.", NAVY, None),
                ("2. Agence (Sense of Agency)", "Certitude pré-réflexive d’être l’auteur des mouvements observés. "
                 "Exige une synchronisation visuo-motrice dans une fenêtre temporelle <b>&lt; 80–100 ms</b>.", GREEN, None),
                ("3. Propriété corporelle (Body Ownership)", "Illusion que ces mains ou ce corps m’appartiennent "
                 "biologiquement — analogue en VR à l’illusion de la main en caoutchouc (Botvinick &amp; Cohen, 1998).", VIOLET, None),
            ], n=1, small=True),
        ),
        stack(
            co("ex", "L’illusion de la main virtuelle", "Lorsque l’utilisateur voit sa main virtuelle effleurée par un "
               "objet au moment exact où le contrôleur émet une micro-vibration haptique (stimulation visuo-tactile "
               "synchrone), une menace soudaine sur la main virtuelle (scie, couteau) déclenche une réponse "
               "électrodermale identique à une menace physique !"),
            co("warn", "Cinématique inverse (IK) hasardeuse", "Un coude ou un poignet virtuel plié dans une posture "
               "anatomiquement fausse détruit souvent plus la propriété corporelle que l’affichage sobre de mains seules.",
               tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Cours",
    notes="Expliquer pourquoi de nombreuses applications VR professionnelles n’affichent que la tête et les mains "
    "(sans coudes ni jambes devinés par IK) tant que le casque ne dispose pas de caméras de suivi du haut du corps.",
)

S.section(
    "Flexibilité homonculaire et effet Protée",
    cols(
        cards([
            ("Flexibilité homonculaire (Jaron Lanier)", "Le cortex somato-moteur humain est étonnamment plastique : en "
             "quelques minutes d’entraînement sensori-moteur bouclé, un utilisateur apprend à piloter un avatar doté "
             "de bras trois fois plus longs, d’une troisième main articulée ou d’une queue préhensile.", VIOLET,
             "Remapping moteur de degrés de liberté non biologiques"),
            ("Effet Protée (Yee &amp; Bailenson, 2007)", "L’apparence et les attributs sémantiques de l’avatar incarné "
             "modifient implicitement les attitudes, la confiance et les décisions de l’utilisateur pendant et après "
             "l’immersion.", AMBER,
             "Avatar plus grand → négociation plus assertive ; avatar d’Albert Einstein → hausse de score cognitif"),
        ], n=2),
        stack(
            co("ex", "Applications cliniques validées", ul([
                "<b>Douleur du membre fantôme &amp; rééducation</b> : miroir virtuel amplifiant l’amplitude d’un bras parétique post-AVC pour réactiver le cortex moteur.",
                "<b>Analgésie distractionnelle (SnowWorld, Hoffman)</b> : réduction de 35 à 50 % de la douleur perçue lors des soins aux grands brûlés.",
                "<b>Psychologie sociale &amp; empathie</b> : changement d’âge, de stature ou de perspective dans la médiation de conflits.",
            ])),
            co("warn", "Responsabilité éthique", "Puisque l’incarnation modifie le schéma corporel et le comportement "
               "réel, la conception d’avatars soulève des enjeux éthiques directs (identité, manipulation, enfants).",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Mentionner que le nom « homonculaire » fait référence à l’homoncule cortical de Penfield, dont la carte "
    "motrice se réadapte dynamiquement aux nouvelles lois de couplage action → perception.",
)

S.vote(
    "Diagnostiquer PI, Psi et l’agence",
    "Dans un simulateur d’entretien d’embauche en VR, le casque tourne parfaitement à 90 Hz avec un suivi 6 DoF "
    "irréprochable, mais le recruteur virtuel fixe un point vide à 30° à gauche de l’utilisateur et met 2 secondes à "
    "cligner des yeux de façon mécanique sans jamais réagir aux gestes. Quel diagnostic est le plus précis ?",
    [
        "La Place Illusion (PI) est détruite, mais la Plausibility Illusion (Psi) est intacte",
        "La Place Illusion (PI) est préservée par les contingences sensori-motrices, mais la Plausibility Illusion (Psi) s’effondre",
        "L’immersion matérielle du casque est tombée à zéro",
        "L’utilisateur perd le sens d’agence sur ses propres mains",
    ],
    "B",
    "Les contingences sensori-motrices du casque (90 Hz, 6 DoF précis) maintiennent la sensation physique d’être dans "
    "le bureau (PI), mais la rupture des attentes sociales élémentaires (regard, contingence interactionnelle) brise "
    "la crédibilité de la situation (Psi).",
)

# ==============================================================================================
# CHAPITRE 3 : BOUCLE PERCEPTION-ACTION ET MOTION-TO-PHOTON
# ==============================================================================================
S.chapter("Boucle perception-action et ingénierie Motion-to-Photon", "Pourquoi chaque milliseconde entre l’oreille interne et la rétine est comptée")


def closed_loop_svg():
    boxes = [
        (18, 36, 108, 52, "1. Mouvement\ntête / mains", INK, CANVAS, 1),
        (144, 36, 112, 52, "2. IMU 1 kHz\n+ Caméras SLAM", NAVY, "#EBF0F7", 1),
        (274, 36, 116, 52, "3. Fusion VIO &\nPrédiction pose", STEEL, "#EEF3F8", 2),
        (408, 36, 108, 52, "4. Moteur CPU\nLogique & Phys.", GREEN, "#EAF4EE", 2),
        (534, 36, 112, 52, "5. GPU Stéréo\n+ Compositeur", AMBER, "#FBF3E4", 3),
        (664, 36, 82, 52, "6. Écran\nPhotons", VIOLET, "#EFEQF8", 3),
    ]
    out = [
        f'<defs><marker id="arr-cl" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker>'
        f'<marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker></defs>'
    ]
    for i, (x, y, w, h, lbl, stroke, fill, st) in enumerate(boxes):
        l1, l2 = lbl.split("\n")
        g = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
             f'<text x="{x + w/2}" y="{y + 19}" font-size="11.5" text-anchor="middle" style="fill:{stroke}" font-weight="700">{esc(l1)}</text>'
             f'<text x="{x + w/2}" y="{y + 36}" font-size="11" text-anchor="middle" style="fill:{INK2}" font-weight="500">{esc(l2)}</text>')
        if i < len(boxes) - 1:
            nx = boxes[i + 1][0]
            g += f'<line x1="{x + w}" y1="{y + h/2}" x2="{nx - 3}" y2="{y + h/2}" stroke="{NAVY}" stroke-width="2" marker-end="url(#arr-cl)"/>'
        out.append(rv(g, st, tag="g"))

    # Feedback biological comparison loop (step 4)
    fb = (
        f'<path d="M705,88 L705,152 L435,152" fill="none" stroke="{VIOLET}" stroke-width="2" marker-end="url(#arr-cl)"/>'
        f'<path d="M72,88 L72,152 L295,152" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#arr-red)"/>'
        f'<rect x="298" y="126" width="134" height="50" rx="6" fill="#FDF0EE" stroke="{RED}" stroke-width="1.8"/>'
        f'<text x="365" y="146" font-size="11.5" text-anchor="middle" style="fill:{RED}" font-weight="700">Comparateur cérébral</text>'
        f'<text x="365" y="163" font-size="10.5" text-anchor="middle" style="fill:{INK2}">Vestibule (~2 ms) vs Vision</text>'
        f'<text x="175" y="143" font-size="10.5" text-anchor="middle" style="fill:{RED}" font-weight="600">Réflexe vestibulo-oculaire (VOR)</text>'
        f'<text x="580" y="143" font-size="10.5" text-anchor="middle" style="fill:{VIOLET}" font-weight="600">Flux rétinien ( retard L_MTP )</text>'
    )
    out.append(rv(fb, 4, tag="g"))
    return f'<svg class="fig" viewBox="0 0 760 190" role="img" aria-label="Boucle fermée perception-action et comparateur visuo-vestibulaire">{"".join(out)}</svg>'


S.section(
    "La boucle fermée perception-action en temps réel",
    stack(
        closed_loop_svg(),
        cols(
            co("def", "Le réflexe vestibulo-oculaire (VOR)", "Lorsque votre tête pivote de +Δθ, l’oreille interne "
               "commande en moins de <b>10 ms</b> une contre-rotation oculaire de −Δθ pour stabiliser le monde. Dans un "
               "casque, l’image affichée doit glisser d’autant à l’instant exact où l’œil tourne !", tight=True),
            co("warn", "Erreur angulaire induite par la latence", "À une vitesse de rotation courante de la tête "
               "<b>ω = 150 °/s</b>, une latence non compensée de <b>20 ms</b> décale le monde virtuel de "
               "<b>150 × 0,020 = 3,0°</b> — soit près de 60 pixels d’instabilité (« nage » de la scène) !", tight=True),
        ),
    ),
    tag="Animé",
    notes="Ce calcul élémentaire (150 °/s × 20 ms = 3°) est révélateur pour les étudiants : sur un écran fixe, 50 ms "
    "de latence souris est à peine gênant ; sur la tête, 3° d’erreur fait littéralement « flotter » les murs.",
)

S.section(
    "Équation complète de la latence Motion-to-Photon",
    cols(
        stack(
            eq("L<sub>MTP</sub> = T<sub>sensor</sub> + T<sub>fusion</sub> + T<sub>CPU</sub> + T<sub>GPU</sub> + T<sub>queue</sub> + T<sub>scanout</sub> + ½ T<sub>persist</sub>"),
            tbl(
                ["Terme", "Signification physique", "Ordre de grandeur"],
                [
                    ["T<sub>sensor</sub> + T<sub>fusion</sub>", "Échantillonnage IMU (1 kHz) + filtre visuo-inertiel (EKF)", "1,0 – 2,5 ms"],
                    ["T<sub>CPU</sub>", "Simulation, entrées, culling, soumission des draw calls", "3,0 – 8,0 ms"],
                    ["T<sub>GPU</sub> + T<sub>queue</sub>", "Rendu stéréo, compositeur, attente de l’impulsion V-Sync", "5,0 – 11,0 ms"],
                    ["T<sub>scanout</sub>", "Transfert MIPI/DisplayPort vers les lignes de pixels", "2,0 – 8,0 ms"],
                    ["½ T<sub>persist</sub>", "Centre temporel du flash d’illumination des pixels", "0,5 – 1,0 ms"],
                ],
                cls="dense",
            ),
        ),
        stack(
            co("def", "Illumination globale vs balayage (Rolling Scan)", ul([
                "<b>Global illumination (Fast-LCD strobé)</b> : toute la dalle est flashée d’un coup en fin de scanout (<i>T<sub>persist</sub> ≈ 1,5 ms</i>).",
                "<b>Rolling illumination (OLED ligne par ligne)</b> : le haut de l’écran s’allume plusieurs millisecondes avant le bas — si la pose n’est pas ajustée par ligne, une porte verticale apparaît penchée lors d’un mouvement rapide (<i>jelly effect</i>) !",
            ])),
            co("key", "Pourquoi le facteur ½ devant T_persist ?", "L’œil intègre l’énergie lumineuse sur toute la "
               "fenêtre d’allumage [t₀, t₀ + T<sub>persist</sub>] : le barycentre perceptif du flash se situe donc en "
               "<b>t₀ + ½ T<sub>persist</sub></b>.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Point technique très apprécié en examen : expliquer pourquoi le pipeline CPU(trame N+1) et GPU(trame N) "
    "en parallèle double le débit (90 trames/s), mais ADDITIONNE leurs durées dans la latence bout-en-bout L_MTP si "
    "la pose est lue tout au début du travail CPU !",
)

# Calcul comparé 72 Hz / 90 Hz / 120 Hz (pipeline naïf sans Late Latching vs pipeline optimisé)
freqs = [72, 90, 120]
t_frame = {f: 1000.0 / f for f in freqs}
# En pipeline classique synchronisé : capteur/fusion (1.8 ms) + 1 trame CPU + 1 trame GPU/VSync + scanout (0.7*T) + 0.5*persist (0.8 ms)
mtp_raw = {f: 1.8 + 2.0 * t_frame[f] + 0.5 * t_frame[f] + 0.8 for f in freqs}
mtp_ll = {f: 1.8 + 0.45 * t_frame[f] + 0.5 * t_frame[f] + 0.8 for f in freqs}  # avec Late Latching + ATW

p_hz = Plot(0, 42, 0, 7.5, w=450, h=250, pad=(68, 20, 18, 38), label="Latence brute vs pipeline Late-Latching selon la fréquence")
p_hz.axes(xticks=[0, 10, 20, 30, 40], yticks=[], xlabel="latence motion-to-photon (ms)", grid=True, fmt=lambda v: num(v, 0))
for idx, f in enumerate(freqs):
    y_b = 5.6 - idx * 2.1
    p_hz.text(-1.2, y_b + 0.35, f"{f} Hz", size=12.5, anchor="end", fill=INK, weight=700)
    p_hz.rect(0, y_b + 0.38, mtp_raw[f], 0.62, STEEL, opacity=0.45, step=1)
    p_hz.text(mtp_raw[f] + 0.7, y_b + 0.69, f"{num(mtp_raw[f], 1)} ms (naïf)", size=11, fill=STEEL, weight=600, step=1)
    p_hz.rect(0, y_b - 0.34, mtp_ll[f], 0.62, GREEN if mtp_ll[f] < 20 else AMBER, opacity=0.85, step=2)
    p_hz.text(mtp_ll[f] + 0.7, y_b - 0.03, f"{num(mtp_ll[f], 1)} ms (optimisé)", size=11, fill=GREEN, weight=700, step=2)
p_hz.line([(20, 0.2), (20, 7.1)], RED, 2.0, dash="5 4", step=1)
p_hz.text(20.4, 7.0, "cible 20 ms", size=11, fill=RED, weight=600, step=1)

S.section(
    "Budget numérique : 72 Hz, 90 Hz et 120 Hz",
    cols(
        stack(
            tbl(
                ["Fréquence", "Période T", "Pipeline naïf (2,5·T + fixe)", "Avec Late Latching", "Horizon Δt<sub>pred</sub>"],
                [
                    ["72 Hz", f"{num(t_frame[72], 2)} ms", f"{num(mtp_raw[72], 1)} ms", f"{num(mtp_ll[72], 1)} ms", f"~{num(mtp_ll[72], 0)} ms"],
                    ["90 Hz", f"{num(t_frame[90], 2)} ms", f"{num(mtp_raw[90], 1)} ms", f"{num(mtp_ll[90], 1)} ms", f"~{num(mtp_ll[90], 0)} ms"],
                    ["120 Hz", f"{num(t_frame[120], 2)} ms", f"{num(mtp_raw[120], 1)} ms", f"{num(mtp_ll[120], 1)} ms", f"~{num(mtp_ll[120], 0)} ms"],
                ],
                cls="c",
                steps=[1, 1, 2],
            ),
            co("ex", "Lecture du calcul à 90 Hz (T = 11,11 ms)", "Sans optimisation, lire l’IMU au début de la trame "
               "CPU, attendre la V-Sync GPU suivante (+2·T = 22,2 ms) puis le scanout (+0,5·T = 5,6 ms) et les "
               "capteurs/flash (+2,6 ms) mène à <b>30,4 ms &gt; 20 ms</b> !", tight=True),
        ),
        stack(
            p_hz.svg(clip=False),
            co("key", "Double levier de réduction", "1) <b>Late Latching</b> : injecter la toute dernière matrice "
               "de vue dans le tampon GPU juste avant l’exécution des shaders.<br>2) <b>Prédiction inertielle</b> : "
               "rendre directement pour l’instant exact d’illumination des photons.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Cet exemple chiffré montre une vérité fondamentale : même à 120 Hz (T = 8,33 ms), un moteur 3D classique "
    "double-bufférisé dépasse 20 ms (23,4 ms) s’il n’utilise ni Late Latching, ni reprojection, ni prédiction de pose !",
)

S.section(
    "Prédiction de pose à horizon Δt_pred et reprojection",
    cols(
        stack(
            lead("Dans OpenXR (<code class=\"i\">xrWaitFrame</code>), le runtime retourne <code class=\"i\">predictedDisplayTime</code> : "
                 "l’instant futur exact du milieu du flash lumineux."),
            eq("θ̂(t + Δt<sub>pred</sub>)  ≈  θ(t) + ω(t)·Δt<sub>pred</sub> + ½ α(t)·Δt<sub>pred</sub>²"),
            co("warn", "Croissance quadratique de l’erreur de prédiction", "Lorsqu’un utilisateur amorce ou freine "
               "brutalement un mouvement (secousse angulaire <i>jerk</i>), l’erreur résiduelle grandit en "
               "<b>∝ Δt<sub>pred</sub>²</b> ( voire Δt³). Au-delà de <b>25–30 ms</b> d’horizon, l’extrapolation produit "
               "des dépassements (<i>overshoot</i>) visibles et nauséeux."),
        ),
        stack(
            cards([
                ("Late Latching", "Le CPU enregistre la liste de commandes graphiques sans figer la caméra ; le pilote "
                 "écrit la pose IMU prédite en mémoire partagée GPU à la dernière milliseconde.", NAVY, None),
                ("ATW · Asynchronous Timewarp", "Thread GPU haute priorité qui intercepte la dernière image rendue "
                 "1,5 ms avant V-Sync et la <b>reprojette par homographie sphérique 3 DoF</b> selon la toute dernière IMU.", GREEN, None),
                ("ASW / Motion Smoothing", "Si la trame 3D manque la V-Sync, synthèse d’une image 6 DoF intermédiaire "
                 "à partir des vecteurs de mouvement et du tampon de profondeur (<i>depth buffer</i>).", VIOLET, None),
            ], n=1, small=True),
        ),
        c="1.05fr 1.15fr",
    ),
    tag="Cours",
    notes="Bien préciser aux étudiants : ATW et ASW sont des filets de sécurité remarquables, pas une licence pour "
    "tourner à 45 Hz en permanence (ASW génère des artefacts de « ghosting » sur les mains et les grilles fines). "
    "Nous programmerons ces algorithmes en détail en séance 10.",
)

vsync_code = """T_vsync = 1000.0 / 90.0          # 11.11 ms par trame à 90 Hz
gpu_ms = [9.4, 10.6, 12.3, 11.8, 9.9]
for i, dt in enumerate(gpu_ms):
    slots = int(dt // T_vsync) + 1   # nombre de périodes V-Sync consommées
    cadence = 90.0 / slots           # quantification brutale : 90 -> 45 Hz !
    wait_ms = slots * T_vsync - dt
    print(f"Trame {i}: GPU={dt:4.1f}ms -> {slots} VSync ({cadence:.0f} Hz, attente {wait_ms:.1f}ms)")"""

vsync_out = """Trame 0: GPU= 9.4ms -> 1 VSync (90 Hz, attente 1.7ms)
Trame 1: GPU=10.6ms -> 1 VSync (90 Hz, attente 0.5ms)
Trame 2: GPU=12.3ms -> 2 VSync (45 Hz, attente 9.9ms)
Trame 3: GPU=11.8ms -> 2 VSync (45 Hz, attente 10.4ms)
Trame 4: GPU= 9.9ms -> 1 VSync (90 Hz, attente 1.2ms)"""

S.section(
    "Échéances V-Sync et quantification de cadence (90 → 45 Hz)",
    cols(
        traced_code(
            vsync_code,
            "vsync_deadline.py",
            [
                (0, "À 90 Hz sans déchirement (<i>V-Sync obligatoire en VR</i>), les portes d’affichage s’ouvrent toutes les <b>11,11 ms</b> exactement."),
                (1, "Cinq trames consécutives : les trames 2 et 3 dépassent le budget de seulement <b>1,2 ms</b> et <b>0,7 ms</b>."),
                (3, "Un dépassement même infime (11,2 ms &gt; 11,11 ms) fait rater le créneau courant : <code class=\"i\">slots</code> passe immédiatement de 1 à <b>2</b>."),
                (4, "Il n’existe pas de « 82 FPS » en VR synchronisée : la cadence effective est <b>quantifiée à 90 / 2 = 45 Hz</b> !"),
                (5, "Paradoxe : sur la trame 2 (12,3 ms), le pipeline attend ensuite <b>9,9 ms</b> la V-Sync suivante, doublant la latence perçue sans ATW."),
            ],
            out=vsync_out,
            size="xs",
        ),
        stack(
            co("warn", "Effet falaise (Performance Cliff)", "Sur un moniteur PC FreeSync/G-Sync, passer de 90 à 82 FPS "
               "est imperceptible. Sur un HMD à persistance strobée fixe, l’écran ne peut pas flasher à cadence "
               "irrégulière sans provoquer un scintillement et une fluctuation violente de luminance !"),
            co("tip", "Marge d’ingénierie (Headroom)", "On vise toujours un temps GPU moyen ≤ <b>80 % de T<sub>vsync</sub></b> "
               "(soit ≤ 8,8 ms à 90 Hz) et l’activation du <b>Dynamic Resolution Scaling</b> pour absorber les pics.",
               tight=True),
        ),
        c="1.3fr 0.9fr",
    ),
    tag="Animé",
    notes="Cette démonstration sur la quantification V-Sync (90 → 45 → 30 Hz) explique pourquoi un jeu PC très lourd "
    "qui tourne « à peu près à 85 FPS » est catastrophique une fois porté tel quel en VR.",
)

S.exercise(
    1, "Dimensionner un pipeline Motion-to-Photon et son horizon de prédiction",
    qbox("Un casque MR fonctionne à <b>90 Hz</b> (dalle Fast-LCD à illumination globale de durée <b>T<sub>persist</sub> = 1,6 ms</b>). "
         "Les mesures profilées donnent : <b>T<sub>sensor</sub> + T<sub>fusion</sub> = 2,0 ms</b>, <b>T<sub>CPU</sub> = 4,2 ms</b> "
         "(avec Late Latching réduisant l’âge de la pose CPU à <b>0,6 ms</b> avant le GPU), <b>T<sub>GPU</sub> = 7,8 ms</b>, "
         "attente V-Sync <b>T<sub>queue</sub> = 3,3 ms</b> et <b>T<sub>scanout</sub> = 4,8 ms</b>.")
    + ul([
        "1. Vérifiez si le rendu GPU tient dans l’échéance d’une trame à 90 Hz.",
        "2. Calculez la latence <b>L<sub>MTP</sub></b> sans Late Latching, puis avec Late Latching.",
        "3. Lors d’une rotation de tête à <b>ω = 180 °/s</b> et accélération soudaine <b>α = 1 200 °/s²</b>, quelle est l’erreur angulaire sans aucune prédiction (cas Late Latching), puis l’erreur résiduelle d’un prédicteur d’ordre 1 (vitesse constante) ?",
    ]),
    corr([
        f"<b>1. Budget de trame</b> : T<sub>vsync</sub> = 1000 / 90 = <b>{num(1000/90, 2)} ms</b>. Comme T<sub>CPU</sub> = 4,2 ms et T<sub>GPU</sub> = 7,8 ms sont tous deux &lt; 11,11 ms (exécutés en pipeline parallèle), la cadence 90 Hz est tenue.",
        f"<b>2. Latence L<sub>MTP</sub></b> : ½ T<sub>persist</sub> = 0,8 ms. Sans Late Latching : L = 2,0 + 4,2 + 7,8 + 3,3 + 4,8 + 0,8 = <b>{num(2.0+4.2+7.8+3.3+4.8+0.8, 1)} ms</b> (&gt; 20 ms). "
        f"Avec Late Latching (T<sub>CPU</sub> remplacé par 0,6 ms) : L<sub>LL</sub> = 2,0 + 0,6 + 7,8 + 3,3 + 4,8 + 0,8 = <b>{num(2.0+0.6+7.8+3.3+4.8+0.8, 1)} ms</b> (&lt; 20 ms).",
        f"<b>3. Erreurs angulaires (Δt = 19,3 ms = 0,0193 s)</b> : sans prédiction, Δθ ≈ ω·Δt = 180 × 0,0193 = <b>{num(180*0.0193, 2)}°</b> ! "
        f"Avec prédicteur à vitesse constante, le terme ω·Δt est annulé et il ne reste que le terme d’accélération : ε = ½ α·Δt² = 0,5 × 1200 × (0,0193)² ≈ <b>{num(0.5*1200*0.0193**2, 2)}°</b> (~4 pixels, quasi imperceptible).",
    ], "90 Hz tenu ; L_MTP passe de 22,9 ms à 19,3 ms avec Late Latching ; la prédiction réduit l’erreur de 3,47° à 0,22°."),
    minutes=12,
    notes="Faire remarquer l’ordre de grandeur : diviser l’erreur dynamique par 15 (de 3,47° à 0,22°) grâce à la "
    "prédiction inertielle explique pourquoi l’IMU à 1 kHz est l’organe le plus critique d’un casque XR.",
)

# ==============================================================================================
# CHAPITRE 4 : ÉVOLUTION HISTORIQUE ET ARCHITECTURES SYSTÈME
# ==============================================================================================
S.chapter("Évolution historique et architectures matérielles", "De l’épée de Damoclès (1968) aux architectures autonomes et split-rendering")

S.section(
    "L’âge des pionniers : de Sensorama au CAVE (1962–1992)",
    cols(
        tbl(
            ["Date", "Système fondateur", "percée d’ingénierie"],
            [
                ["1962", "Sensorama (Morton Heilig)", "Cabine stéréo grand-angle, son stéréo, vent, arômes et siège vibrant — mais film linéaire non interactif"],
                ["1965", "The Ultimate Display (I. Sutherland)", "Manifeste théorique : l’écran comme fenêtre sur un monde mathématique obéissant à ses propres lois physiques"],
                ["1968", "Sword of Damocles (I. Sutherland)", "1er HMD optique see-through (mini-CRT), suivi de tête mécanique/ultrasonique + clipping matriciel 3D matériel"],
                ["1992", "AR industrielle Boeing (Caudell &amp; Mizell)", "Invention du terme « Augmented Reality » pour guider le câblage de faisceaux aéronautiques"],
                ["1992", "CAVE (Carolina Cruz-Neira et al.)", "Pièce cubique rétro-projetée stéréo active suivie en 6 DoF : grand FoV, corps propre visible, collaboration locale"],
            ],
            cls="dense",
            steps=[1, 1, 2, 3, 3],
        ),
        stack(
            co("ex", "Le génie architectural de Sutherland (1968)", "Pesant trop lourd pour le cou, le casque était "
               "suspendu au plafond par un bras mécanique à potentiomètres (« épée de Damoclès »). Pour afficher un "
               "cube filaire en temps réel sans GPU, Sutherland fit construire un pipeline câblé dédiant un multiplicateur "
               "matériel à la transformation projective homogène 4×4 et au découpage du frustum !"),
            co("tip", "Pourquoi le CAVE existe toujours", "Dans l’automobile et la recherche vestibulaire, les CAVE "
               "modernes (murs LED haute densité) permettent de porter de simples lunettes légères de 40 g sans "
               "occulter ses propres mains ni ses collègues.", tight=True),
        ),
        c="1.25fr 1fr",
    ),
    tag="Animé",
    notes="Anecdote : l’élève de Sutherland sur le projet de 1968 s’appelait Bob Sproull, et dans le même laboratoire "
    "de l’Université d’Utah travaillaient alors Ed Catmull (Pixar), Henri Gouraud, Bui Tuong Phong et Jim Clark (Silicon Graphics).",
)

S.section(
    "Convergence mobile, SLAM visuo-inertiel et standard OpenXR",
    cols(
        steps_row([
            ("2012–2016", "Dividendes du smartphone : écrans OLED denses + IMU MEMS à 2 $ (Rift DK1, Vive Lighthouse)"),
            ("2016–2020", "Suivi inside-out SLAM embarqué sans balises externes (HoloLens, Quest 1/2)"),
            ("2019–2026", "Standard Khronos OpenXR, optique pancake, passthrough couleur MR et micro-OLED"),
        ]),
        stack(
            co("def", "Le tournant Inside-Out (VIO / SLAM)", "Remplacer les tours laser externes (<i>Outside-In</i>) "
               "par 4 à 6 caméras grand-angle embarquées fusionnées à l’IMU a transformé la XR d’une installation de "
               "laboratoire fixe en un ordinateur mobile autonome."),
            co("key", "Pourquoi OpenXR est décisif", "Avant 2019, chaque constructeur imposait son SDK propriétaire "
               "(OVR, SteamVR, WMR, Magic Leap). <b>OpenXR</b> unifie le cycle de trame, les espaces de référence et "
               "les profils d’actions : une seule base de code cible l’ensemble des casques.", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Cours",
    notes="Nous consacrerons une séance entière à l’architecture logicielle OpenXR (Instance, Session, Spaces, ActionSets, "
    "Frame loop xrWaitFrame / xrBeginFrame / xrEndFrame).",
)

S.section(
    "Trois architectures d’exécution : Autonome, PC-VR et Split-Rendering",
    stack(
        tbl(
            ["Critère", "Autonome (Standalone SoC)", "PC-VR filaire (DisplayPort)", "Split-Rendering (Wi-Fi 6E/7 ou Edge)"],
            [
                ["Puissance de calcul", "SoC mobile ~8–12 W (Snapdragon XR2, M2+R1)", "GPU station 250–450 W", "GPU distant 300 W + SoC local de reprojection"],
                ["Bande passante vidéo", "Interne MIPI (non compressée)", "25–40 Gb/s non compressée", "100–400 Mb/s compressée (HEVC / AV1 faible latence)"],
                ["Latence &amp; artefacts", "MTP ~14–18 ms, géométrie mobile simplifiée", "MTP ~12–16 ms, fidélité maximale", "Ajout réseau/codec +12–25 ms masqué par ATW local"],
                ["Mobilité &amp; déploiement", "Totale, mise en route en 5 s, flotte facile", "Entravée par câble de 5 m, 1 PC par casque", "Sans fil dans la pièce, dépendance critique au RF"],
            ],
            cls="dense",
        ),
        cols(
            co("key", "Le principe du Split-Rendering", "Le serveur déporté rend la scène lourde (CAO 50 M de triangles) "
               "avec la pose prédite et envoie le flux vidéo + profondeur ; le casque autonome applique localement "
               "<b>ATW à la dernière milliseconde</b> pour absorber la gigue Wi-Fi !", tight=True),
            co("warn", "Contrainte thermique sur le visage", "Au-delà de <b>10 à 12 W</b> dissipés dans un boîtier "
               "frontal de 500 g, la température cutanée et le bruit du micro-ventilateur deviennent intolérables.", tight=True),
        ),
    ),
    tag="Cours",
    notes="En ingénierie industrielle (automobile, aéronautique), le Split-Rendering (ex. NVIDIA CloudXR) est souvent "
    "incontournable car les maquettes CAO confidentielles de 40 Go ne peuvent ni tenir sur un SoC mobile, ni quitter le serveur sécurisé.",
)

S.exercise(
    2, "Arbitrer entre autonome, PC-VR et Split-Rendering",
    qbox("Un constructeur ferroviaire doit déployer deux outils XR : "
         "<b>(A)</b> une revue de conception CAO photoréaliste d’une rame complète (80 millions de polygones, données "
         "confidentielles interdites de copie locale) dans une salle dédiée de 8 m × 8 m ; "
         "<b>(B)</b> un module de formation aux gestes de consignation électrique destiné à 300 techniciens répartis "
         "sur 25 dépôts régionaux sans équipe informatique dédiée.")
    + ul([
        "1. Choisissez et justifiez l’architecture matérielle optimale pour le cas (A).",
        "2. Choisissez et justifiez l’architecture optimale pour le cas (B).",
        "3. Quel protocole réseau et quel mécanisme sur le casque sont requis dans le cas (A) pour éviter les nausées malgré la compression vidéo ?",
    ]),
    corr([
        "<b>1. Cas (A) — Revue CAO 80 M triangles</b> : <b>Split-Rendering local (station GPU + point d’accès Wi-Fi 6E/7 dédié 6 GHz)</b>. "
        "Le GPU serveur affiche les 80 M de polygones sans décimation, aucune géométrie CAO n’est stockée sur le casque (sécurité IP), "
        "et l’absence de câble permet de tourner librement autour du bogie à l’échelle 1:1 sur 8 m × 8 m.",
        "<b>2. Cas (B) — Formation sur 25 sites</b> : <b>Casques autonomes (Standalone) gérés par MDM</b>. Zéro PC à maintenir, "
        "coût matériel réduit d’un facteur 3 à 4, démarrage instantané et scène de formation facilement optimisable pour un SoC mobile.",
        "<b>3. Maîtrise de la latence en (A)</b> : canal 6 GHz dédié en visibilité directe, encodage matériel par tranches (<i>slice encoding</i> HEVC/AV1 &lt; 4 ms) "
        "et <b>reprojection asynchrone locale (ATW / Pose-warping)</b> sur le SoC du casque juste avant le scanout.",
    ], "(A) Split-Rendering Wi-Fi 6E/7 + ATW local ; (B) Flotte autonome Standalone sous MDM."),
    minutes=10,
    notes="Insister sur l’argument sécurité de la propriété intellectuelle (IP) : dans la défense, l’énergie ou "
    "l’automobile, ne jamais copier le fichier CAO sur un appareil Android/ARM mobile est souvent une exigence bloquante du RSSI.",
)

# ==============================================================================================
# CHAPITRE 5 : INGÉNIERIE DE LA VALEUR ET CADRE DICE
# ==============================================================================================
S.chapter("Ingénierie de la valeur et cadre DICE", "Quand faut-il réellement utiliser la XR — et quand faut-il y renoncer ?")

S.section(
    "Le filtre DICE de Jeremy Bailenson (Stanford VHIL)",
    cols(
        cards([
            ("D · Dangerous (Dangereux)", "S’entraîner à l’erreur fatale sans risquer d’intégrité physique : incendie, "
             "arc électrique, bloc opératoire, radioprotection.", RED,
             "Apprentissage actif par l’erreur impossible au réel"),
            ("I · Impossible", "Franchir les limites d’échelle, de temps ou d’optique : voir les lignes de champ "
             "magnétique, superposer une tumeur sur l’organe, changer de corps.", VIOLET,
             "Visualisation 3D colocalisée ou plasticité cognitive"),
            ("C · Counterproductive", "Éviter qu’un entraînement réel ne nuise à autrui ou à l’environnement : "
             "premiers gestes invasifs sur patient, gestion de crise traumatique.", GREEN,
             "Répétabilité infinie, contrôle expérimental strict"),
            ("E · Expensive (Coûteux)", "Économiser du kérosène, des prototypes physiques usinés ou l’immobilisation "
             "d’une ligne de production facturée 30 k€/heure.", AMBER,
             "Revue d’ergonomie 1:1 avant fabrication du moule"),
        ], n=2),
        stack(
            co("warn", "Les anti-patterns classiques (« Gadget XR »)", ul([
                "Lire des tableaux Excel, des PDF ou des diapositives linéaires dans un amphithéâtre virtuel 3D ;",
                "Remplacer un site e-commerce 2D fluide par un « supermarché virtuel » où il faut marcher 3 minutes entre deux rayons ;",
                "Imposer un casque de 500 g pour une tâche quotidienne de 4 heures réalisable sur tablette.",
            ])),
            co("key", "Le critère de transfert sensori-moteur", "La VR/MR triomphe lorsque la compétence visée repose "
               "sur la <b>mémoire spatiale 3D</b>, la <b>coordination bimanuelle</b>, l’<b>estimation d’échelle 1:1</b> "
               "ou le <b>stress situationnel</b>.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Cours",
    notes="Citer la formule lapidaire de Bailenson : « La VR est un média rare et exigeant : réservez-la à ce qui est "
    "Dangereux, Impossible, Contre-productif ou Coûteux dans le monde physique. »",
)

S.section(
    "Matrice multicritère de décision et ROI industriel",
    cols(
        stack(
            lead("Pour arbitrer objectivement un portefeuille de projets, on évalue un <b>score de valeur nette</b> "
                 "pondérant gain DICE, adéquation spatiale et friction opérationnelle :"),
            eq("Score  =  0,35·G<sub>DICE</sub> + 0,25·G<sub>spatial</sub> + 0,20·F<sub>usage</sub> − 0,20·C<sub>friction</sub>"),
            tbl(
                ["Critère (note / 10)", "Questions d’audit associées"],
                [
                    ["G<sub>DICE</sub> (35 %)", "Coût d’un accident évité, coût d’immobilisation machine ou de maquette physique économisée"],
                    ["G<sub>spatial</sub> (25 %)", "La stéréoscopie 1:1, la parallaxe 6 DoF ou l’ancrage mains libres sont-ils indispensables ?"],
                    ["F<sub>usage</sub> (20 %)", "Volume d’apprenants/opérateurs par an et réutilisabilité des actifs 3D CAO existants"],
                    ["C<sub>friction</sub> (−20 %)", "Hygiène, fatigue optique/poids, maintenance IT, résistance au changement, sécurité atelier"],
                ],
                cls="dense",
            ),
        ),
        stack(
            co("tip", "Seuil de décision pratique", ul([
                "<b>Score ≥ 6,0 / 10</b> : candidat prioritaire au prototypage pilote mesuré (KPI temps / taux d’erreur).",
                "<b>Score entre 3,5 et 6,0</b> : challenger face à une solution 3D sur tablette ou grand écran tactile.",
                "<b>Score &lt; 3,5</b> : refuser la XR et orienter vers une interface 2D/web classique.",
            ])),
            co("key", "Réutilisation du pipeline CAO", "Le ROI bascule souvent du simple au triple selon que "
               "l’entreprise dispose déjà de jumeaux numériques CAO propres ou doit tout remodéliser à la main.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Méthode",
)

# Calcul pas à pas sur 3 projets candidats
projets = [
    ("A · Consignation HT (VR)", 9.2, 8.5, 8.0, 3.0, GREEN),
    ("B · Assistance câblage (MR)", 7.5, 9.0, 7.0, 5.5, AMBER),
    ("C · Intranet RH 3D (VR)", 1.5, 1.0, 4.0, 7.0, RED),
]
scores_proj = [0.35 * d + 0.25 * sp + 0.20 * u - 0.20 * fr for _, d, sp, u, fr, _ in projets]

p_roi = Plot(0, 10, 0, 7.2, w=430, h=240, pad=(135, 24, 18, 36), label="Score multicritère comparé de trois projets XR candidats")
p_roi.axes(xticks=[0, 2, 4, 6, 8, 10], yticks=[], xlabel="score net pondéré (/ 10)", grid=True, fmt=lambda v: num(v, 0))
for idx, ((nm, _, _, _, _, col), sc) in enumerate(zip(projets, scores_proj), 1):
    yb = 5.2 - (idx - 1) * 2.0
    p_roi.text(-0.3, yb + 0.42, nm, size=11.5, anchor="end", fill=INK, weight=600)
    p_roi.rect(0, yb, max(sc, 0.15), 0.85, col, opacity=0.82, step=idx)
    p_roi.text(max(sc, 0.15) + 0.25, yb + 0.42, f"{num(sc, 2)} / 10", size=12, fill=col, weight=700, step=idx)
p_roi.line([(6.0, 0.3), (6.0, 6.7)], NAVY, 1.8, dash="5 4", step=1)
p_roi.text(6.15, 6.65, "seuil Go (6,0)", size=10.5, fill=NAVY, weight=600, step=1)

S.section(
    "Évaluation chiffrée de trois projets candidats",
    cols(
        stack(
            tbl(
                ["Projet candidat", "G<sub>DICE</sub>", "G<sub>spatial</sub>", "F<sub>usage</sub>", "C<sub>friction</sub>", "Score net"],
                [
                    [nm, num(d, 1), num(sp, 1), num(u, 1), num(fr, 1), f"<b>{num(sc, 2)}</b>"]
                    for (nm, d, sp, u, fr, _), sc in zip(projets, scores_proj)
                ],
                cls="c",
                steps=[1, 2, 3],
            ),
            co("ex", "Analyse des résultats", ul([
                f"<b>Projet A ({num(scores_proj[0], 2)}) — Go immédiat</b> : danger mortel évité + gestuelle spatiale dans l’armoire + session courte de 25 min (faible friction).",
                f"<b>Projet B ({num(scores_proj[1], 2)}) — Pilote ciblé</b> : fort gain spatial mains libres, mais friction ergonomique plus haute (port prolongé en atelier → exiger lunettes OST légères).",
                f"<b>Projet C ({num(scores_proj[2], 2)}) — No-Go franc</b> : aucun gain DICE ni spatial, forte friction pour lire des documents RH : un portail web fait 10× mieux.",
            ])),
        ),
        stack(
            p_roi.svg(clip=False),
            caption("Application directe de la formule Score = 0,35·DICE + 0,25·Spatial + 0,20·Usage − 0,20·Friction."),
        ),
        c="1.2fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Dans un comité d’investissement réel, présenter cette grille et oser recommander un « No-Go » sur le "
    "projet C donne immédiatement une énorme crédibilité d’ingénieur face aux effets de mode (« hype »).",
)

S.vote(
    "Arbitrage DICE en entreprise",
    "Une école de chirurgie souhaite entraîner ses internes à la pose de vis pédiculaires vertébrales sous contrôle "
    "radioscopique, geste où une erreur de 3 mm lèse la moelle épinière et expose l’équipe aux rayons X lors des "
    "répétitions. Quels piliers DICE justifient le plus directement un simulateur XR haptique ?",
    [
        "Aucun : une vidéo YouTube commentée offre le même transfert moteur bimanuel",
        "Dangereux, Contre-productif et Coûteux (zéro irradiation X, aucun risque patient, répétition illimitée du geste 3D)",
        "Uniquement l’effet marketing de recrutement des étudiants",
        "La vidéo 360° monoscopique suffit puisque la colonne vertébrale est fixe",
    ],
    "B",
    "C’est un cas d’école DICE : irradiation X et lésion médullaire (Dangereux / Contre-productif sur patient réel), "
    "visualisation optionnelle de la trajectoire interne osseuse pendant l’apprentissage (Impossible au réel sans rayons X) "
    "et économie de temps de bloc opératoire et de fantômes jetables (Coûteux).",
)

S.exercise(
    3, "Audit complet d’un cahier des charges XR hospitalier",
    qbox("Un CHU envisage un système d’aide à la ponction-biopsie hépatique : le radiologue doit voir l’aiguille réelle "
         "dans sa main et la trajectoire virtuelle vers la lésion recalée en 3D sur l’échographie/scanner du patient "
         "respirant, tout en conservant un contact visuel direct et sécurisé avec le bloc en cas de coupure électrique.")
    + ul([
        "1. Qualifiez ce système dans la taxonomie 3D de Milgram (valeurs qualitatives de EWK, RF, EPM et segment du continuum).",
        "2. Pourquoi une architecture <b>Optical See-Through (OST)</b> s’impose-t-elle ici face à un casque Video See-Through (VST) grand public ?",
        "3. Identifiez deux sources critiques de rupture de présence / d’erreur clinique liées à la boucle temps réel.",
    ]),
    corr([
        "<b>1. Taxonomie</b> : segment <b>Réalité Mixte (MR)</b>. <b>EWK très élevé</b> (recalage déformable temps réel patient + suivi 6 DoF de l’aiguille), "
        "<b>EPM élevé</b> (vue égocentrique 6 DoF stéréoscopique colocalisée), <b>RF modérée</b> (rendu graphique filaire/semi-transparent sobre pour ne jamais masquer les tissus réels).",
        "<b>2. Imposition de l’OST (fail-safe)</b> : en cas de batterie vide, de plantage logiciel ou de latence caméra, des verres transparents laissent "
        "instantanément la vue directe et sans paralaxe sur le patient et l’aiguille (sécurité vitale), là où un VST deviendrait noir ou figé.",
        "<b>3. Risques temps réel</b> : (a) latence de recalage respiratoire &gt; 20–30 ms décalant la cible virtuelle de plusieurs millimètres ; "
        "(b) conflit de profondeur perceptive (conflit vergence-accommodation ou absence d’indices d’occlusion cohérents faisant paraître la tumeur « flottant au-dessus » de la peau).",
    ], "MR à fort EWK/EPM et RF sobre ; OST obligatoire pour la sécurité fail-safe ; points critiques = latence de recalage et perception de profondeur sous la peau."),
    minutes=12,
    notes="Très bon exercice de synthèse qui prépare directement la séance 2 (conflit vergence-accommodation et occlusion "
    "en chirurgie augmentée) et la séance 3 (optique OST vs VST).",
)

# ==============================================================================================
# SYNTHÈSE
# ==============================================================================================
S.section(
    "Synthèse de la séance 1",
    cols(
        co("key", "Ce qu’il faut retenir", ul([
            "La <b>taxonomie 3D de Milgram (EWK, RF, EPM)</b> remplace avantageusement les slogans : la MR exige un <b>EWK géométrique élevé</b> et un <b>EPM 6 DoF</b>.",
            "L’<b>immersion</b> caractérise le matériel ; la <b>présence</b> combine <b>Place Illusion (PI)</b> (contingences sensori-motrices) et <b>Plausibility Illusion (Psi)</b> (cohérence causale et sociale).",
            "L’<b>incarnation</b> repose sur auto-localisation, agence (&lt; 100 ms) et propriété corporelle, ouvrant la <b>flexibilité homonculaire</b> et l’<b>effet Protée</b>.",
            "La latence <b>L<sub>MTP</sub> &lt; 20 ms</b> impose 90–120 Hz, <b>Late Latching</b>, <b>prédiction inertielle</b> et <b>ATW</b> face à la quantification V-Sync.",
            "Un projet XR ne se lance qu’après passage au crible <b>DICE</b> et comparaison honnête face aux écrans 2D.",
        ])),
        cards([
            ("Prochaine séance · Perception humaine", "Pourquoi un écran net à 1,5 m fatigue-t-il l’œil quand un objet "
             "s’approche à 40 cm ? Combien de pixels par degré (PPD) faut-il pour égaler la fovéa, et comment "
             "deux haut-parleurs simulent-ils une sphère sonore 3D complète (HRTF) ?", NAVY,
             "Séance 2 : Vision binoculaire, VAC, PPD, audio 3D & vestibule"),
        ], n=1),
        c="1.35fr 0.9fr",
    ),
    notes="Clore la séance en invitant les étudiants à observer d’ici la semaine prochaine leurs propres réflexes "
    "visuels : fermer alternativement un œil pour voir la disparité proche vs lointaine, et tester le réflexe "
    "vestibulo-oculaire (lire son doigt immobile en secouant la tête vs secouer son doigt devant sa tête immobile !).",
)

if __name__ == "__main__":
    S.write()
