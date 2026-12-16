"""XR · Séance 2 : Perception humaine, vision stéréoscopique, acuité PPD, audition 3D et systèmes vestibulaire/haptique."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Session, caption, cards,
                 co, code, cols, corr, eq, esc, lead, legend, num, qbox, rv, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s02-perception-visuelle-sensorielle",
    "Perception humaine et stéréoscopie",
    "Champ visuel, disparité binoculaire, zone de Panum, conflit vergence-accommodation, acuité PPD, audition spatiale (ITD/ILD/HRTF), systèmes vestibulaire et haptique",
    part="Fondements et perception",
)

# ==============================================================================================
# OUVERTURE
# ==============================================================================================
S.section(
    "Plan de la séance et objectifs pédagogiques",
    steps_row([
        ("Champ & indices", "Fovéa vs périphérie, cônes/bâtonnets, Cutting & Vishton"),
        ("Stéréo & VAC", "Vergence, disparité, Panum, erreur d’IPD et enveloppe de Shibata"),
        ("Acuité & PPD", "Limite de Nyquist 60 PPD, Pentile vs RGB, typographie en dmm"),
        ("Audio & corps", "Formule de Woodworth, HRTF, ambisonie, vestibule et haptique"),
    ])
    + co("key", "À la fin de cette séance, vous serez capables de…", ul([
        "expliquer l’asymétrie <b>fovéa / périphérie</b> et hiérarchiser les indices de profondeur selon la distance ;",
        "calculer l’<b>angle de vergence</b>, la <b>disparité rétinienne</b> et la distorsion d’échelle induite par un mauvais <b>IPD</b> ;",
        "modéliser en dioptries le <b>conflit vergence-accommodation (VAC)</b> et situer la zone de confort de Shibata ;",
        "relier l’acuité 20/20 à <b>60 PPD</b>, comparer matrices <b>RGB</b> et <b>Pentile</b>, et dimensionner une police lisible en <b>dmm</b> ;",
        "calculer une <b>ITD</b> par la loi de Woodworth, choisir entre <b>HRTF objet</b> et <b>Ambisonie</b>, et analyser les capteurs vestibulaires et mécanorécepteurs cutanés.",
    ])),
    notes="Un casque XR n’est pertinent que s’il respecte la bande passante, la géométrie et les couplages réflexes "
    "du système nerveux humain. Toute cette séance quantifie le « cahier des charges biologique » auquel la séance 3 "
    "(optique et écrans) devra répondre.",
)

# ==============================================================================================
# CHAPITRE 1 : SYSTÈME VISUEL ET HIÉRARCHIE DES INDICES DE PROFONDEUR
# ==============================================================================================
S.chapter("Architecture du système visuel et hiérarchie de profondeur", "De la rétine non uniforme à la loi quantitative de Cutting et Vishton")


def visual_field_svg():
    cx, cy = 240, 215
    parts = []

    def sector(r, a_deg_lo, a_deg_hi, fill, op, stroke="none", sw=1.5):
        # 0 deg = straight up (forward gaze = -90 deg in SVG screen coords)
        pts = [(cx, cy)]
        for k in range(33):
            a = math.radians(-90 + a_deg_lo + (a_deg_hi - a_deg_lo) * k / 32)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d = "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
        return f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>'

    # Step 1: Total horizontal field (~200 deg: -100 to +100) + Binocular overlap (~114 deg: -57 to +57)
    g1 = (
        sector(178, -102, 102, STEEL, 0.16, STEEL, 1.4)
        + sector(178, -57, 57, NAVY, 0.18, NAVY, 1.8)
        + f'<text x="72" y="138" font-size="11" text-anchor="middle" style="fill:{STEEL}" font-weight="600">Croissant</text>'
        + f'<text x="72" y="152" font-size="11" text-anchor="middle" style="fill:{STEEL}" font-weight="600">monoculaire G</text>'
        + f'<text x="408" y="138" font-size="11" text-anchor="middle" style="fill:{STEEL}" font-weight="600">Croissant</text>'
        + f'<text x="408" y="152" font-size="11" text-anchor="middle" style="fill:{STEEL}" font-weight="600">monoculaire D</text>'
        + f'<text x="{cx}" y="58" font-size="11.5" text-anchor="middle" style="fill:{NAVY}" font-weight="700">Recouvrement binoculaire ~114°</text>'
        + f'<text x="{cx}" y="22" font-size="12" text-anchor="middle" style="fill:{INK2}" font-weight="600">Champ humain total ~200°–210°</text>'
    )
    parts.append(rv(g1, 1, tag="g"))

    # Step 2: Typical VR HMD FoV (~106 deg: -53 to +53)
    g2 = (
        sector(148, -53, 53, AMBER, 0.14, AMBER, 2.2)
        + f'<text x="{cx}" y="94" font-size="11.5" text-anchor="middle" style="fill:{AMBER}" font-weight="700">Casque VR typique (~105°)</text>'
    )
    parts.append(rv(g2, 2, tag="g"))

    # Step 3: Macula (±5 deg) and Fovea (±1 deg = 2 deg total)
    g3 = (
        sector(178, -6, 6, GREEN, 0.28, GREEN, 1.6)
        + sector(178, -1.5, 1.5, RED, 0.75, RED, 1.8)
        + f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="30" stroke="{RED}" stroke-width="1.6" stroke-dasharray="4 3"/>'
        + f'<text x="{cx + 88}" y="128" font-size="11" style="fill:{RED}" font-weight="700">Fovéa : 2° (acuité max)</text>'
        + f'<text x="{cx + 88}" y="144" font-size="11" style="fill:{GREEN}" font-weight="600">Macula : ~8–10° (lecture)</text>'
    )
    parts.append(rv(g3, 3, tag="g"))

    # Head & eyes icon at bottom
    head = (
        f'<ellipse cx="{cx}" cy="{cy + 14}" rx="28" ry="22" fill="{CANVAS}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="{cx - 11}" cy="{cy}" r="4.5" fill="{NAVY}"/>'
        f'<circle cx="{cx + 11}" cy="{cy}" r="4.5" fill="{NAVY}"/>'
    )
    parts.append(head)
    return f'<svg class="fig" viewBox="0 0 480 255" role="img" aria-label="Géométrie horizontale du champ visuel humain">{"".join(parts)}</svg>'


S.section(
    "Géométrie angulaire du champ visuel humain",
    cols(
        stack(
            visual_field_svg(),
            caption("Vue de dessus du champ visuel horizontal les yeux fixes (sans rotation de tête)."),
        ),
        stack(
            tbl(
                ["Zone angulaire", "Ouverture", "Rôle fonctionnel dominant"],
                [
                    ["Fovéola / Fovéa", "1° à 2°", "Acuité 20/20, lecture fine, discrimination chromatique"],
                    ["Parafovéa / Macula", "5° à 10°", "Reconnaissance de formes, guidage des prochaines saccades"],
                    ["Zone binoculaire", "~114°", "Stéréopsie (fusion des disparités gauche/droite)"],
                    ["Périphérie lointaine", "114° → 210°", "Flux optique, équilibre postural, alerte de mouvement"],
                ],
                cls="dense",
                steps=[1, 2, 3, 3],
            ),
            co("key", "L’effet « masque de plongée »", "Un casque de 100–110° couvre presque toute la zone "
               "stéréoscopique mais ampute <b>~90° de croissants périphériques</b>, réduisant l’estimation naturelle "
               "de vitesse de marche et l’ancrage postural.", tight=True),
        ),
        c="1.1fr 1.05fr",
    ),
    tag="Animé",
    notes="Petit test immédiat en amphi : bras tendu, la largeur de votre pouce couvre environ 2° d’angle visuel ! "
    "Toute notre impression de voir le monde « net partout » est une reconstruction mémorielle entretenue par 3 à 4 "
    "saccades oculaires par seconde.",
)


# Figure 2 : Densité des photorécepteurs (Østerberg, 1935)
def cone_density(ecc):
    return 160.0 * math.exp(-abs(ecc) / 1.8) + 7.5 * math.exp(-abs(ecc) / 28.0)


def rod_density(ecc):
    if 13.0 < ecc < 17.5:  # tache aveugle (papille optique) côté nasal
        return 0.0
    a = abs(ecc)
    if a < 0.8:
        return 0.0
    return 162.0 * ((a / 18.0) ** 1.7) * math.exp(1.7 * (1.0 - a / 18.0))


p_ret = Plot(-45, 45, 0, 175, w=490, h=280, pad=(52, 18, 18, 40), label="Densité des cônes et bâtonnets selon l’excentricité rétinienne")
p_ret.axes(xticks=[-40, -20, 0, 20, 40], yticks=[0, 40, 80, 120, 160],
           xlabel="excentricité rétinienne (°)", ylabel="densité (×1 000 / mm²)", fmt=lambda v: num(v, 0))
p_ret.rect(13.0, 0, 4.5, 175, LINE, opacity=0.45, step=2)
p_ret.text(15.2, 164, "papille (tache aveugle)", size=10.5, anchor="start", fill=INK3, weight=600, step=2)
p_ret.fn(cone_density, RED, 2.7, n=220, step=1)
# Rods drawn in two segments around the blind spot
p_ret.fn(rod_density, NAVY, 2.5, n=140, lo=-45, hi=12.9, step=2)
p_ret.fn(rod_density, NAVY, 2.5, n=90, lo=17.6, hi=45, step=2)
p_ret.text(2.5, 152, "Cônes : pic ~160 000 / mm² à 0°", size=11.5, fill=RED, weight=700, step=1)
p_ret.text(-42, 148, "Bâtonnets : pic ~155 000 / mm² à ±18°", size=11.5, fill=NAVY, weight=700, step=2)

S.section(
    "Distribution des cônes et bâtonnets : pourquoi la périphérie gouverne le mouvement",
    cols(
        stack(
            p_ret.svg(),
            legend([(RED, "cônes (L, M, S — couleur & haute acuité)", "line"),
                    (NAVY, "bâtonnets (scotopique & dynamique rapide)", "line")]),
        ),
        stack(
            co("def", "Deux spécialisations complémentaires", ul([
                "<b>Fovéa (0°)</b> : 100 % cônes serrés, câblage quasi 1:1 vers les cellules ganglionnaires → haute fréquence spatiale (détails), réponse temporelle plus lente.",
                "<b>Périphérie (15°–60°)</b> : forte convergence spatiale vers la voie <b>magnocellulaire</b> → faible acuité, mais <b>sensibilité maximale au papillotement (flicker &gt; 75 Hz) et au flux optique</b> !",
            ])),
            co("tip", "Deux conséquences majeures en ingénierie XR", "1) <b>Rendu fovéal (Foveated Rendering)</b> : "
               "avec eye-tracking, on peut diviser par 4 à 8 la densité de shading au-delà de 15° sans perte visible.<br>"
               "2) <b>Vignette dynamique anti-nausée</b> : masquer temporairement la périphérie en déplacement réduit "
               "fortement la vection et la cybermaladie.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Beaucoup d’étudiants s’étonnent de mieux percevoir le scintillement d’un néon ou d’un écran 60 Hz du coin "
    "de l’œil qu’en le fixant de face : c’est la signature directe de la voie magnocellulaire périphérique !",
)


# Figure 3 : Hiérarchie de Cutting & Vishton (1995) en fonction de log10(d)
def cue_occ(ld):
    return 2.25


def cue_disp(ld):
    # Fort de 0.3 m (-0.5) à 10 m (1.0), chute au-delà
    return 2.05 / (1.0 + math.exp(2.2 * (ld - 0.95)))


def cue_mpar(ld):
    return 1.88 / (1.0 + math.exp(1.7 * (ld - 1.25)))


def cue_relsize(ld):
    return 1.18 + 0.12 * ld


def cue_acc(ld):
    return 1.35 / (1.0 + math.exp(3.4 * (ld - 0.22)))


def cue_aerial(ld):
    return 0.18 + 1.25 / (1.0 + math.exp(-2.8 * (ld - 1.45)))


p_cv = Plot(-0.7, 2.0, 0, 2.5, w=510, h=290, pad=(48, 20, 20, 42), label="Efficacité relative des indices de profondeur selon Cutting et Vishton (1995)")
p_cv.axes(xticks=[-0.7, 0.0, 0.3, 1.0, 1.48, 2.0], yticks=[0, 0.5, 1.0, 1.5, 2.0],
          xlabel="distance log₁₀ d  (0,2 m · 1 m · 2 m · 10 m · 30 m · 100 m)",
          ylabel="sensibilité relative (just-noticeable Δd/d)",
          fmt=lambda v: {(-0.7): "0,2 m", 0.0: "1 m", 0.3: "2 m", 1.0: "10 m", 1.48: "30 m", 2.0: "100 m"}.get(round(v, 2), num(v, 1)))
p_cv.rect(-0.7, 0, 1.0, 2.5, GREEN, opacity=0.06, step=1)
p_cv.rect(0.3, 0, 1.18, 2.5, STEEL, opacity=0.05, step=1)
p_cv.text(-0.2, 2.38, "Espace personnel", size=10.5, anchor="middle", fill=GREEN, weight=700, step=1)
p_cv.text(0.89, 2.38, "Espace d’action (2–30 m)", size=10.5, anchor="middle", fill=STEEL, weight=700, step=1)
p_cv.text(1.74, 2.38, "Vista", size=10.5, anchor="middle", fill=INK2, weight=700, step=1)

p_cv.fn(cue_occ, INK, 2.6, step=1)
p_cv.fn(cue_disp, NAVY, 2.6, step=2)
p_cv.fn(cue_mpar, GREEN, 2.5, step=2)
p_cv.fn(cue_acc, RED, 2.2, dash="5 3", step=2)
p_cv.fn(cue_relsize, AMBER, 2.3, step=3)
p_cv.fn(cue_aerial, VIOLET, 2.2, dash="3 3", step=3)

p_cv.text(1.32, 2.15, "Occlusion", size=11, fill=INK, weight=700, step=1)
p_cv.text(0.12, 1.93, "Disparité binoculaire", size=11, fill=NAVY, weight=700, step=2)
p_cv.text(0.72, 1.56, "Parallaxe 6 DoF", size=11, fill=GREEN, weight=700, step=2)
p_cv.text(-0.55, 0.88, "Accomm./Verg.", size=10.5, fill=RED, weight=600, step=2)
p_cv.text(1.30, 1.46, "Taille relative", size=11, fill=AMBER, weight=700, step=3)
p_cv.text(1.50, 0.90, "Persp. atmosph.", size=10.5, fill=VIOLET, weight=600, step=3)

S.section(
    "Hiérarchie quantitative des indices de profondeur (Cutting & Vishton)",
    cols(
        stack(
            p_cv.svg(),
            caption("Seuil relatif de discrimination de profondeur selon l’échelle logarithmique des distances (0,2 m à 100 m)."),
        ),
        stack(
            co("key", "Trois lois fondamentales pour la 3D temps réel", ul([
                "<b>1. L’occlusion domine à toute distance</b> : un hologramme AR dessiné par-dessus une main plus proche paraît immédiatement collé devant elle, quelle que soit sa disparité stéréo.",
                "<b>2. Stéréopsie &amp; parallaxe dominent à portée de bras (&lt; 2 m)</b> : indispensables pour saisir, suturer ou assembler.",
                "<b>3. Au-delà de 20–30 m, les deux yeux voient quasi la même image</b> : ombres au sol, perspective linéaire et brume atmosphérique prennent le relais.",
            ])),
            co("tip", "Optimisation GPU distante", "Au-delà de 40–50 m (<i>Vista space</i>), un décor rendu dans une "
               "texture stéréo simplifiée ou une skybox haute définition est géométriquement indiscernable d’un maillage "
               "complet.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Référence académique incontournable : Cutting, J. E., & Vishton, P. M. (1995), « Perceiving layout and "
    "knowing distances: The integration, relative potency, and contextual use of different information about depth ».",
)

S.section(
    "Les trois espaces égocentriques et leurs exigences XR",
    tbl(
        ["Espace (Cutting)", "Plage métrique", "Indices rois", "Exigences critiques pour le développeur XR"],
        [
            ["Espace personnel", "0,2 m – 2,0 m", "Occlusion, disparité fine, parallaxe, vergence", "IPD exact, occlusion des mains temps réel, attention aiguë au conflit VAC sous 0,8 m"],
            ["Espace d’action", "2,0 m – 30 m", "Occlusion, parallaxe de marche, hauteur dans le champ, ombres", "Ombres de contact au sol (ancrage vertical), suivi 6 DoF sans dérive d’échelle"],
            ["Espace panoramique (Vista)", "&gt; 30 m", "Taille familière, perspective aérienne, occlusion", "Cohérence d’éclairage, brume atmosphérique, horizon parfaitement aligné sur la gravité"],
        ],
        steps=[1, 2, 3],
    )
    + co("warn", "L’objet « flottant » en réalité augmentée", "Sans <b>ombre portée de contact</b> sur la table réelle "
         "(<i>ambient occlusion / drop shadow</i>), même un modèle 3D parfaitement suivi en SLAM semble léviter à "
         "une distance ambiguë !", tight=True),
    tag="Animé",
)

S.vote(
    "Rétine périphérique et rendu fovéal",
    "Pourquoi le rendu fovéal suivi à l’œil (Eye-Tracked Foveated Rendering) peut-il réduire massivement la résolution "
    "de shading à 25° d’excentricité, mais ne doit surtout PAS y introduire de clignotement temporel (aliasing temporel) ?",
    [
        "Parce que la rétine périphérique n’a aucun photorécepteur au-delà de 20°",
        "Parce que la périphérie a une faible densité de cônes (basse acuité spatiale) mais une haute sensibilité magnocellulaire au mouvement et au flicker",
        "Parce que le cristallin bloque les basses fréquences temporelles au centre",
        "Parce que la tache aveugle recouvre toute la zone située au-delà de 25°",
    ],
    "B",
    "La chute brutale de la densité de cônes hors de la fovéa rend le flou spatial périphérique invisible, mais la "
    "voie magnocellulaire nourrie par les bâtonnets et grands champs récepteurs détecte immédiatement tout "
    "scintillement de pixels (<i>temporal shimmering</i>) : il faut donc filtrer temporellement (TAA) la zone périphérique !",
    notes="Point d’ingénierie graphique réel : en Foveated Rendering, le principal défaut visuel n’est pas le flou "
    "périphérique, mais le scintillement (specular aliasing) des pixels sous-échantillonnés, qui attire aussitôt une saccade réflexe !",
)

# ==============================================================================================
# CHAPITRE 2 : GÉOMÉTRIE ÉPIPOLAIRE BINOCULAIRE, DISPARITÉ ET VAC
# ==============================================================================================
S.chapter("Géométrie épipolaire binoculaire, disparité et VAC", "Vergence, fusion de Panum, distorsion d’échelle par l’IPD et conflit dioptrique")


def epipolar_svg():
    # O_L = (130, 210), O_R = (330, 210), IPD = 200 px schematic
    olx, rx_o, oy = 135, 335, 208
    mx = (olx + rx_o) / 2  # 235
    p0y = 74               # fixation P0 at d0
    p1y = 122              # nearer object P1 at d < d0 (crossed disparity)
    p2y = 32               # farther object P2 at d > d0 (uncrossed disparity)

    out = []
    # Step 1: Eyes, IPD, Fixation point P0 and vergence angle theta_0
    g1 = (
        f'<circle cx="{olx}" cy="{oy}" r="22" fill="{CANVAS}" stroke="{NAVY}" stroke-width="2"/>'
        f'<circle cx="{rx_o}" cy="{oy}" r="22" fill="{CANVAS}" stroke="{NAVY}" stroke-width="2"/>'
        f'<circle cx="{olx}" cy="{oy}" r="3.5" fill="{NAVY}"/>'
        f'<circle cx="{rx_o}" cy="{oy}" r="3.5" fill="{NAVY}"/>'
        f'<line x1="{olx}" y1="{oy + 32}" x2="{rx_o}" y2="{oy + 32}" stroke="{INK}" stroke-width="1.6"/>'
        f'<text x="{mx}" y="{oy + 46}" font-size="12" text-anchor="middle" style="fill:{INK}" font-weight="700">IPD (O_L – O_R ≈ 63 mm)</text>'
        f'<line x1="{mx}" y1="{oy}" x2="{mx}" y2="18" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="4 3"/>'
        f'<line x1="{olx}" y1="{oy}" x2="{mx}" y2="{p0y}" stroke="{NAVY}" stroke-width="2.2"/>'
        f'<line x1="{rx_o}" y1="{oy}" x2="{mx}" y2="{p0y}" stroke="{NAVY}" stroke-width="2.2"/>'
        f'<circle cx="{mx}" cy="{p0y}" r="6" fill="{NAVY}"/>'
        f'<text x="{mx + 12}" y="{p0y + 4}" font-size="12" style="fill:{NAVY}" font-weight="700">P₀ (fixation d₀, θ₀)</text>'
    )
    out.append(rv(g1, 1, tag="g"))

    # Step 2: Panum band around horopter + nearer point P1 (crossed) + farther point P2 (uncrossed)
    g2 = (
        f'<ellipse cx="{mx}" cy="{p0y + 52}" rx="155" ry="52" fill="none" stroke="{GREEN}" stroke-width="10" opacity="0.16"/>'
        f'<text x="392" y="96" font-size="11" style="fill:{GREEN}" font-weight="700">Aire de Panum</text>'
        f'<text x="392" y="110" font-size="10.5" style="fill:{GREEN}">(fusion stéréo)</text>'
        f'<line x1="{olx}" y1="{oy}" x2="{mx}" y2="{p1y}" stroke="{AMBER}" stroke-width="1.9" stroke-dasharray="5 3"/>'
        f'<line x1="{rx_o}" y1="{oy}" x2="{mx}" y2="{p1y}" stroke="{AMBER}" stroke-width="1.9" stroke-dasharray="5 3"/>'
        f'<circle cx="{mx}" cy="{p1y}" r="5.5" fill="{AMBER}"/>'
        f'<text x="{mx + 12}" y="{p1y + 4}" font-size="11.5" style="fill:{AMBER}" font-weight="700">P₁ proche (δ &gt; 0 croisée)</text>'
        f'<line x1="{olx}" y1="{oy}" x2="{mx}" y2="{p2y}" stroke="{VIOLET}" stroke-width="1.7" stroke-dasharray="3 3"/>'
        f'<line x1="{rx_o}" y1="{oy}" x2="{mx}" y2="{p2y}" stroke="{VIOLET}" stroke-width="1.7" stroke-dasharray="3 3"/>'
        f'<circle cx="{mx}" cy="{p2y}" r="5.5" fill="{VIOLET}"/>'
        f'<text x="{mx + 12}" y="{p2y + 4}" font-size="11.5" style="fill:{VIOLET}" font-weight="700">P₂ loin (δ &lt; 0 non croisée)</text>'
    )
    out.append(rv(g2, 2, tag="g"))
    return f'<svg class="fig" viewBox="0 0 485 262" role="img" aria-label="Géométrie épipolaire binoculaire, vergence et aire de Panum">{"".join(out)}</svg>'


S.section(
    "Géométrie épipolaire binoculaire et angle de vergence",
    cols(
        stack(
            epipolar_svg(),
            caption("Rayons principaux reliant les points nodaux O_L et O_R (séparés par l’IPD) au point fixé P₀."),
        ),
        stack(
            eq("θ(d)  =  2 · arctan( <sup>IPD</sup>⁄<sub>2d</sub> )   ≈   <sup>IPD</sup>⁄<sub>d</sub>  (en radians, si d ≫ IPD)"),
            co("def", "Écart interpupillaire (IPD)", "Distance entre les centres optiques des deux pupilles : "
               "moyenne adulte <b>~63 mm</b>, mais 95 % de la population s’étale de <b>52 mm à 74 mm</b> ! Pour "
               "d = 0,5 m et IPD = 63 mm, les axes oculaires convergent de <b>θ = 7,21°</b> ; à l’infini, θ → 0° (rayons parallèles)."),
            co("key", "Horoptère géométrique", "Ensemble des points de l’espace projetant sur des loci rétiniens "
               "exactement correspondants (cercle de Vieth-Müller passant par P₀, O<sub>L</sub> et O<sub>R</sub>).", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
    notes="Faire calculer mentalement l’approximation aux petits angles : IPD ≈ 0,063 m, à d = 1 m → θ ≈ 0,063 rad ≈ 3,6°. "
    "À d = 10 m → θ ≈ 0,36°. C’est rapide et très fiable dès que d ≥ 0,3 m.",
)

S.section(
    "Disparité rétinienne, aire fusionnelle de Panum et diplopie",
    cols(
        stack(
            eq("δ  =  θ(d) − θ(d<sub>0</sub>)   ≈   IPD · ( <sup>1</sup>⁄<sub>d</sub> − <sup>1</sup>⁄<sub>d<sub>0</sub></sub> )  [rad]"),
            cards([
                ("Disparité croisée (δ &gt; 0, d &lt; d₀)", "L’objet est <b>devant</b> le plan fixé : les axes "
                 "se croisent en amont de P₀ (« jaillissement » hors de l’écran).", AMBER, None),
                ("Disparité non croisée (δ &lt; 0, d &gt; d₀)", "L’objet est <b>derrière</b> le plan fixé : "
                 "profondeur en retrait (« fenêtre »). Si θ(d) devenait négatif, les yeux devraient diverger !", VIOLET, None),
            ], n=2),
        ),
        stack(
            co("def", "Aire fusionnelle de Panum &amp; diplopie", "Autour de l’horoptère (δ = 0), le cortex visuel V1 "
               "fusionne en un objet unique toute disparité inférieure à <b>|δ| ≤ 10 à 20 minutes d’arc</b> au centre "
               "(davantage en périphérie). Au-delà, l’image se dédouble : c’est la <b>diplopie</b>."),
            co("tip", "Hyperacuité stéréoscopique", "Le seuil minimal de détection de disparité (<i>stéréoacuité</i>) "
               "descend chez l’humain à <b>5–10 secondes d’arc</b> — soit un relief de <b>0,2 mm à 50 cm</b> de distance !",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Rappeler les conversions angulaires indispensables : 1° = 60 minutes d’arc (60′) = 3 600 secondes d’arc (3 600″). "
    "Une stéréoacuité de 10″ est six fois plus fine que le diamètre d’un seul cône fovéal (hyperacuité corticale) !",
)

# Calcul pas à pas : erreur d'IPD (utilisateur 58 mm dans casque bloqué à 65 mm)
ipd_u, ipd_h = 58.0, 65.0
scale_k = ipd_u / ipd_h  # 0.8923

S.section(
    "Mauvais réglage d’IPD et distorsion d’échelle du monde",
    cols(
        stack(
            qbox("<b>Cas concret :</b> une utilisatrice d’<b>IPD<sub>réel</sub> = 58 mm</b> chausse un casque réglé "
                 "matériellement et logiciellement sur <b>IPD<sub>casque</sub> = 65 mm</b> (lentilles centrées à 65 mm, "
                 "caméras virtuelles écartées de 65 mm)."),
            tbl(
                ["Étape géométrique", "Formule / Mécanisme", "Valeur numérique"],
                [
                    ["1. Angle rendu pour un objet à d<sub>virt</sub> = 1,0 m", "θ<sub>rendu</sub> ≈ IPD<sub>casque</sub> / d<sub>virt</sub>", f"{num(math.degrees(0.065/1.0), 2)}° (65 mrad)"],
                    ["2. Distance interprétée par le cerveau (IPD 58 mm)", "d<sub>perçue</sub> = IPD<sub>réel</sub> / θ<sub>rendu</sub> = (58/65)·d<sub>virt</sub>", f"<b>{num(scale_k, 3)} m</b> (−10,8 %)"],
                    ["3. Effet inverse (utilisateur 71 mm dans casque 63 mm)", "d<sub>perçue</sub> = (71/63)·d<sub>virt</sub>", f"<b>{num(71/63, 3)} m</b> (+12,7 %)"],
                    ["4. Objet virtuel à l’infini (d<sub>virt</sub> → ∞)", "Écart entre centres d’écrans (65 mm) &gt; yeux (58 mm)", "Divergence forcée de 7 mm !"],
                ],
                cls="dense",
                steps=[1, 2, 3, 4],
            ),
        ),
        stack(
            eq("d<sub>perçue</sub>  =  ( <sup>IPD<sub>utilisateur</sub></sup>⁄<sub>IPD<sub>casque</sub></sub> ) · d<sub>virtuelle</sub>"),
            co("warn", "Syndrome des géants / lilliputiens &amp; divergence", ul([
                "Si <b>IPD<sub>casque</sub> &gt; IPD<sub>réel</sub></b> : tout semble ~11 % plus petit et plus proche (effet « maison de poupée »), et regarder l’horizon force les muscles droits externes en <b>divergence</b> non naturelle (céphalées rapides).",
                "Si <b>IPD<sub>casque</sub> &lt; IPD<sub>réel</sub></b> : le monde paraît surdimensionné (effet « nain chez les géants »).",
            ])),
            co("tip", "Importance du réglage mécanique motorisé", "Déplacer logiciellement l’image sans bouger les "
               "lentilles décale l’œil hors du centre optique (aberrations + <i>pupil swim</i>) : un chariot mécanique "
               "continu (54–72 mm) reste la référence.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Souligner l’aspect d’inclusion et d’équité ergonomique : les casques économiques à IPD fixe de 64–65 mm "
    "pénalisent statistiquement beaucoup plus les femmes et les adolescents (dont l’IPD médian est autour de 59–61 mm), "
    "expliquant une part documentée de l’écart de cybermaladie observé dans les études anciennes !",
)

S.exercise(
    1, "Disparité binoculaire, limite de Panum et erreur d’IPD",
    qbox("Un opérateur d’<b>IPD = 64 mm</b> fixe un panneau d’instruments virtuel situé à <b>d₀ = 1,60 m</b>. "
         "Une alerte jaillissante s’affiche simultanément en avant du panneau à la distance <b>d₁ = 0,80 m</b>.")
    + ul([
        "1. Calculez les angles de vergence θ(d₀) et θ(d₁) en degrés et en minutes d’arc (1° = 60′).",
        "2. Calculez la disparité binoculaire δ = θ(d₁) − θ(d₀) en minutes d’arc. L’opérateur peut-il voir simultanément le panneau fixé et l’alerte sans vision double (seuil de Panum fovéal ≈ 20′) ?",
        "3. Si les caméras virtuelles du moteur 3D étaient accidentellement configurées à 32 mm d’écart au lieu de 64 mm, à quelle taille/distance apparente une table virtuelle de 1,0 m semblerait-elle ?",
    ]),
    corr([
        f"<b>1. Angles de vergence</b> : θ(1,60) = 2·arctan(0,032 / 1,60) = <b>{num(2*math.degrees(math.atan(0.032/1.60)), 2)}°</b> "
        f"= <b>{num(2*math.degrees(math.atan(0.032/1.60))*60, 1)}′</b>. "
        f"θ(0,80) = 2·arctan(0,032 / 0,80) = <b>{num(2*math.degrees(math.atan(0.032/0.80)), 2)}°</b> = <b>{num(2*math.degrees(math.atan(0.032/0.80))*60, 1)}′</b>.",
        f"<b>2. Disparité &amp; diplopie</b> : δ = {num(2*math.degrees(math.atan(0.032/0.80))*60, 1)}′ − {num(2*math.degrees(math.atan(0.032/1.60))*60, 1)}′ "
        f"= <b>+{num((2*math.degrees(math.atan(0.032/0.80)) - 2*math.degrees(math.atan(0.032/1.60)))*60, 1)}′</b> (croisée). "
        "Comme +137,5′ ≫ 20′, tant que le regard reste fixé sur 1,60 m, l’alerte à 0,80 m est perçue <b>dédoublée (diplopie physiologique)</b>, "
        "obligeant un mouvement de vergence pour basculer d’un plan à l’autre !",
        "<b>3. Caméras à 32 mm</b> : d<sub>perçue</sub> = (64 / 32)·d<sub>virt</sub> = <b>2,0 × d<sub>virt</sub></b> : la table paraîtra deux fois plus grande et deux fois plus éloignée (monde de géants).",
    ], "θ₀ = 2,29° (137,5′), θ₁ = 4,58° (274,9′), δ = +137,4′ ≫ 20′ → diplopie simultanée ; caméras à 32 mm → monde 2× trop grand."),
    minutes=12,
    notes="Conséquence UX directe de la question 2 : ne jamais superposer un réticule HUD à 0,6 m devant une cible "
    "visée à 15 m ! Le tireur verra soit deux réticules, soit deux cibles. Le réticule virtuel doit être projeté à "
    "la distance même de la cible intersectée par raycast !",
)

S.section(
    "Le conflit vergence-accommodation (VAC) en dioptries",
    cols(
        stack(
            lead("En optique ophtalmique, la demande de mise au point s’exprime en <b>dioptries (D)</b>, inverse de la "
                 "distance métrique :"),
            eq("D  =  <sup>1</sup>⁄<sub>d (en mètres)</sub>     ⇒     ΔD<sub>VAC</sub>  =  | <sup>1</sup>⁄<sub>d<sub>objet</sub></sub> − <sup>1</sup>⁄<sub>d<sub>focal</sub></sub> |"),
            co("def", "Le réflexe croisé naturel (liens AC/A et CA/C)", "Dans le monde physique, vergence et "
               "accommodation sont reliées par un couplage neurologique réflexe dans le tronc cérébral : converger à "
               "0,4 m (2,5 D) contracte automatiquement le muscle ciliaire à 2,5 D."),
        ),
        stack(
            co("warn", "La contrainte de l’écran à focale fixe", "Dans un casque standard, l’image virtuelle de la "
               "dalle est formée à une distance optique fixe <b>d<sub>focal</sub> ≈ 1,5 m</b> (soit <b>D<sub>focal</sub> = 0,67 D</b>). "
               "Pour inspecter un objet virtuel tenu en main à <b>0,33 m (3,0 D)</b>, le cerveau doit forcer la vergence "
               "à 3,0 D tout en retenant le cristallin à 0,67 D (<b>ΔD = 2,33 D</b>) !"),
            co("tip", "Symptômes cliniques du VAC", "Flou intermittent lors des changements de plan, asthénopie "
               "(fatigue oculaire), céphalées frontales après 20 minutes de manipulation proche.", tight=True),
        ),
        c="1.05fr 1.1fr",
    ),
    tag="Cours",
)

# Figure 4 : Enveloppe de confort de Percival / Shibata (2011) en espace dioptrique
df_hmd = 1.5
Df = 1.0 / df_hmd  # 0.667 D
tol_D = 0.35       # ±0.35 D zone de confort de Shibata

p_vac = Plot(0, 3.2, 0, 3.2, w=480, h=290, pad=(52, 22, 18, 42), label="Zone de confort de Shibata dans le plan accommodation-vergence (dioptries)")
p_vac.axes(xticks=[0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0], yticks=[0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
           xlabel="demande d’accommodation D_a = 1/d_focal (D)", ylabel="demande de vergence D_v = 1/d_objet (D)",
           fmt=lambda v: num(v, 1))

# Bande diagonale naturelle ±0.35 D (polygone SVG)
poly_pts = [(0, 0.35), (2.85, 3.2), (3.2, 3.2), (3.2, 2.85), (0.35, 0), (0, 0)]
poly_svg = " ".join(f"{p_vac.sx(x):.1f},{p_vac.sy(y):.1f}" for x, y in poly_pts)
p_vac.raw(f'<polygon points="{poly_svg}" fill="{GREEN}" opacity="0.14"/>', step=1)
p_vac.line([(0, 0), (3.2, 3.2)], GREEN, 2.2, dash="5 4", step=1)
p_vac.text(2.15, 2.55, "vision naturelle (D_v = D_a ± 0,35 D)", size=11, anchor="middle", fill=GREEN, weight=700, step=1)

# Droite verticale du casque à focale fixe D_a = 0.67 D
p_vac.line([(Df, 0), (Df, 3.2)], NAVY, 2.2, step=2)
# Segment vert confortable sur le casque : D_v in [0.67 - 0.35, 0.67 + 0.35] = [0.32, 1.02] -> d in [0.98 m, 3.16 m]
p_vac.line([(Df, Df - tol_D), (Df, Df + tol_D)], GREEN, 6.0, step=2)
p_vac.line([(Df, Df + tol_D), (Df, 3.2)], RED, 3.5, step=3)
p_vac.dots([(Df, 2.5)], RED, r=6, step=3)
p_vac.text(Df + 0.10, 2.5, "objet à 0,4 m (2,5 D) : hors zone !", size=11, fill=RED, weight=700, step=3)
p_vac.dots([(Df, Df)], GREEN, r=6, step=2)
p_vac.text(Df + 0.10, 0.68, "zone confort [1,0 m – 3,1 m]", size=11.5, fill=GREEN, weight=700, step=2)
p_vac.text(Df + 0.08, 0.14, "plan focal HMD = 1,5 m (0,67 D)", size=10.5, fill=NAVY, weight=600, step=2)

S.section(
    "Enveloppe de confort dioptrique de Shibata et règles UI",
    cols(
        stack(
            p_vac.svg(),
            caption("Modèle de Shibata et al. (2011) : la tolérance sans fatigue est d’environ ±0,3 à ±0,4 D autour de D_v = D_a."),
        ),
        stack(
            co("key", "Déduction mathématique de la zone UI [1 m – 3 m]",
               f"Avec <b>D<sub>focal</sub> = 1 / 1,5 ≈ 0,67 D</b> et une marge <b>±0,35 D</b>, la demande de vergence "
               f"confortable vérifie <b>D<sub>v</sub> ∈ [0,32 ; 1,02] D</b>, soit en inversant : "
               f"<b>d ∈ [{num(1/(Df+tol_D), 2)} m ; {num(1/(Df-tol_D), 1)} m]</b> (jusqu’à l’infini si la tolérance asymétrique lointaine atteint −0,67 D) !"),
            cards([
                ("Solutions UX immédiates", "Placer panneaux et textes entre <b>1,2 m et 2,5 m</b> ; proscrire les menus "
                 "soudés à 35 cm ; limiter la durée des inspections à bout de doigts.", GREEN, None),
                ("Architectures optiques anti-VAC", "<b>Varifocal</b> (actionneur mécanique asservi à l’eye-tracking, ex. Half-Dome), "
                 "<b>Multifocal</b> (empilement de plans focaux rapides) et <b>Champs lumineux / Holographie</b>.", VIOLET, None),
            ], n=1, small=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Insister sur l’unité dioptrique : entre 2 m (0,5 D) et l’infini (0 D), il n’y a que 0,5 D d’écart ! "
    "En revanche, entre 1 m (1 D) et 0,25 m (4 D), il y a 3,0 D d’écart ! Tout le danger du VAC est concentré sous 80 cm.",
)

# ==============================================================================================
# CHAPITRE 3 : RÉSOLUTION ANGULAIRE, PPD ET ÉCHANTILLONNAGE SOUS-PIXEL
# ==============================================================================================
S.chapter("Résolution angulaire, PPD et échantillonnage sous-pixel", "De la limite de Nyquist rétinienne (60 PPD) au dimensionnement typographique")

S.section(
    "Acuité de Snellen 20/20, MAR et limite de Nyquist (60 PPD)",
    cols(
        stack(
            lead("La résolution totale d’une dalle (« 4K par œil ») ne veut rien dire sans l’angle sur lequel les "
                 "lentilles l’étalent. L’unité universelle en XR est le <b>PPD (Pixels Per Degree)</b>."),
            eq("MAR<sub>20/20</sub> = 1′ = <sup>1</sup>⁄<sub>60</sub>°   ⇒   f<sub>max</sub> = 30 cycles/degré   ⇒   PPD<sub>Nyquist</sub> = 60 px/°"),
            co("def", "Démonstration par Shannon-Nyquist", "Sur un optotype de Snellen (lettre <b>E</b> de hauteur 5′), "
               "chaque barre noire et chaque interstice blanc sous-tend <b>1 minute d’arc (MAR)</b>. Un cycle complet "
               "(1 barre noire + 1 blanche) mesure donc <b>2′ = 1/30°</b>, ce qui exige au minimum <b>2 pixels par cycle "
               "= 60 pixels par degré</b>."),
        ),
        stack(
            tbl(
                ["Seuil perceptif", "Valeur angulaire", "Équivalent PPD"],
                [
                    ["Basse vision légale (20/200)", "MAR = 10′", "6 PPD"],
                    ["Casques VR 1re gén. (2016)", "MAR ≈ 5′", "~11–13 PPD"],
                    ["Casques MR LCD actuels", "MAR ≈ 2,6′", "~22–25 PPD"],
                    ["Acuité standard 20/20 (10/10)", "MAR = 1,0′", "<b>60 PPD</b>"],
                    ["Acuité maximale jeune adulte (20/12)", "MAR ≈ 0,6′", "~90–100 PPD"],
                ],
                cls="dense",
            ),
            co("warn", "Hyperacuité Vernier", "L’œil détecte un décrochement (crénelage / aliasing d’une ligne droite) "
               "jusqu’à <b>5–10″</b> (~300 PPD équivalent) : même à 60 PPD, l’<b>anti-aliasing (MSAA 4×)</b> reste vital !",
               tight=True),
        ),
        c="1.1fr 1.05fr",
    ),
    tag="Cours",
    notes="Point clé : en France, l’acuité 20/20 anglo-saxonne correspond exactement à 10/10 sur l’échelle de Monoyer "
    "(et un sujet jeune bien corrigé atteint couramment 12/10 à 15/10, soit 72 à 90 PPD !).",
)

# Figure 5 : Courbes PPD moyen vs FoV
p_ppd = Plot(80, 128, 0, 70, w=480, h=280, pad=(48, 20, 18, 40), label="PPD horizontal moyen selon la largeur de dalle et le FoV")
p_ppd.axes(xticks=[80, 90, 100, 110, 120], yticks=[0, 15, 30, 45, 60],
           xlabel="FoV horizontal monoculaire (°)", ylabel="PPD moyen (px / °)", fmt=lambda v: num(v, 0))
p_ppd.line([(80, 60), (128, 60)], RED, 2.0, dash="6 4", step=1)
p_ppd.text(126, 63.5, "seuil rétinien 20/20 (60 PPD)", size=11, anchor="end", fill=RED, weight=700, step=1)

ppd_curves = [
    (1832, "1832 px (Quest 2)", STEEL, 1),
    (2064, "2064 px (Quest 3)", NAVY, 2),
    (3660, "3660 px (Vision Pro Micro-OLED)", GREEN, 2),
    (6300, "6300 px (cible 60 PPD @ 105°)", AMBER, 3),
]
for px_w, lbl, col, st in ppd_curves:
    p_ppd.fn(lambda f, r=px_w: r / f, col, 2.5, lo=82, hi=126, step=st)
    yv = px_w / 83.0
    if yv < 67:
        p_ppd.text(83, yv + 2.3, lbl, size=10.8, fill=col, weight=700, step=st)
    else:
        p_ppd.text(101, px_w / 101 + 2.5, lbl, size=10.8, fill=col, weight=700, step=st)

S.section(
    "Compromis FoV / PPD et distinction PPD crête versus PPD moyen",
    cols(
        stack(
            p_ppd.svg(),
            caption("À nombre de pixels constant, élargir le champ de vision dilue mécaniquement la densité angulaire."),
        ),
        stack(
            eq("PPD<sub>moyen</sub> = <sup>N<sub>px</sub></sup>⁄<sub>FoV</sub>      ≠      PPD<sub>crête</sub> (au centre optique)"),
            co("def", "Pourquoi le PPD crête dépasse le PPD moyen", "La distorsion optique de la lentille étire "
               "davantage la périphérie et concentre l’échantillonnage au centre : un casque de <b>PPD<sub>moyen</sub> ≈ 20</b> "
               "atteint typiquement <b>24–25 PPD au centre fovéal</b> et tombe à 14 PPD sur les bords."),
            co("ex", "Comparaison bureau vs casque", "Un écran 27″ 4K (3840 px) vu à 65 cm occupe <b>49°</b> de champ, "
               "soit <b>78 PPD</b> ! Pour offrir la même finesse de texte sur 110° en VR, il faudrait <b>8 580 px par œil</b>.",
               tight=True),
        ),
        c="1.12fr 1fr",
    ),
    tag="Animé",
    notes="Attention aux fiches marketing des constructeurs : elles annoncent presque toujours le « Peak PPD » central "
    "(par ex. 25 PPD ou 35–40 PPD) et non le ratio brut N_px / FoV !",
)


def subpixel_svg():
    out = []
    # Left panel: RGB Stripe (3x2 pixels, high fill factor)
    g1 = [f'<text x="115" y="20" font-size="12.5" text-anchor="middle" style="fill:{INK}" font-weight="700">RGB Stripe (3 sous-px / px)</text>']
    cols_rgb = [RED, GREEN, "#2B6CB0"]
    for row in range(2):
        for col in range(3):
            x0, y0 = 28 + col * 60, 36 + row * 62
            g1.append(f'<rect x="{x0}" y="{y0}" width="54" height="54" rx="3" fill="#1B1E24"/>')
            for s_i, c_hex in enumerate(cols_rgb):
                g1.append(f'<rect x="{x0 + 3 + s_i * 17}" y="{y0 + 3}" width="14" height="48" rx="1.5" fill="{c_hex}"/>')
    g1.append(f'<text x="115" y="176" font-size="11" text-anchor="middle" style="fill:{GREEN}" font-weight="600">100 % R, 100 % G, 100 % B · Fill factor élevé</text>')
    out.append(rv("".join(g1), 1, tag="g"))

    # Right panel: Diamond Pentile RG-BG (2 subpixels/pixel, larger black gaps)
    g2 = [f'<text x="355" y="20" font-size="12.5" text-anchor="middle" style="fill:{INK}" font-weight="700">Diamond Pentile (2 sous-px / px)</text>']
    for row in range(2):
        for col in range(3):
            x0, y0 = 268 + col * 60, 36 + row * 62
            g2.append(f'<rect x="{x0}" y="{y0}" width="54" height="54" rx="3" fill="#1B1E24"/>')
            # Green small diamond every pixel + alternating Red or Blue larger diamond
            g2.append(f'<polygon points="{x0+16},{y0+15} {x0+25},{y0+27} {x0+16},{y0+39} {x0+7},{y0+27}" fill="{GREEN}"/>')
            rb_col = RED if (row + col) % 2 == 0 else "#2B6CB0"
            g2.append(f'<polygon points="{x0+40},{y0+10} {x0+51},{y0+27} {x0+40},{y0+44} {x0+29},{y0+27}" fill="{rb_col}"/>')
    g2.append(f'<text x="355" y="176" font-size="11" text-anchor="middle" style="fill:{AMBER}" font-weight="600">100 % G, mais 50 % R et 50 % B (−29 % en 1D)</text>')
    out.append(rv("".join(g2), 2, tag="g"))
    return f'<svg class="fig" viewBox="0 0 475 192" role="img" aria-label="Comparaison des matrices sous-pixels RGB Stripe et Diamond Pentile">{"".join(out)}</svg>'


S.section(
    "Facteur de remplissage (Fill Factor), SDE et matrices RGB vs Pentile",
    cols(
        stack(
            subpixel_svg(),
            caption("À définition nominale égale (N×M pixels), une dalle Pentile compte un tiers de sous-pixels en moins."),
        ),
        stack(
            co("def", "Effet de moustiquaire (Screen-Door Effect — SDE)", "La loupe HMD grossit l’espace mort non "
               "émissif (<i>black matrix</i> : pistes électriques entre sous-pixels). Un faible <b>facteur de "
               "remplissage</b> dessine une grille noire visible sur les aplats clairs."),
            co("warn", "Résolution effective d’une matrice Pentile", "L’œil humain tire sa finesse de luminance du "
               "canal vert (100 % présent), mais sur du texte rouge/bleu ou des contours contrastés, la densité R et B "
               "divisée par 2 abaisse la fréquence de Nyquist linéaire d’un facteur <b>1/√2 ≈ 0,71</b> (−29 %) !",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Historique instructif : le passage de l’OLED Pentile (Rift CV1 / Vive / Quest 1) au Fast-LCD RGB Stripe "
    "(Valve Index / Quest 2) a spectaculairement réduit le Screen-Door Effect au-delà de ce que suggérait la seule hausse de pixels.",
)

dmm_code = """import math

def min_font_xr(ppd: float, dist_m: float, min_px: int = 16):
    ang_deg = min_px / ppd                        # hauteur angulaire minimale (°)
    height_mm = 2 * dist_m * math.tan(math.radians(ang_deg / 2)) * 1000
    dmm = height_mm / dist_m                      # mm indépendants de la distance (1 dmm = 1 mm à 1 m)
    return round(ang_deg, 2), round(height_mm, 1), round(dmm, 1)

for name, ppd in [("Quest 3 (~25 PPD)", 25.0), ("Micro-OLED (~38 PPD)", 38.0), ("Rétine (60 PPD)", 60.0)]:
    print(f"{name:22s} -> {min_font_xr(ppd, dist_m=1.8)}")"""

dmm_out = """Quest 3 (~25 PPD)      -> (0.64, 20.1, 11.2)
Micro-OLED (~38 PPD)   -> (0.42, 13.2, 7.4)
Rétine (60 PPD)        -> (0.27, 8.4, 4.7)"""

S.section(
    "Dimensionnement typographique en XR : l’unité dmm",
    cols(
        traced_code(
            dmm_code,
            "typography_dmm.py",
            [
                (2, "Pour lire confortablement sans plisser les yeux en mouvement, un corps de caractère latin exige environ <b>14 à 18 pixels</b> de hauteur totale (<i>cap-height + jambages</i>)."),
                (3, "La hauteur angulaire requise vaut simplement <code class=\"i\">min_px / ppd</code> : à 25 PPD, 16 px sous-tendent <b>0,64°</b> (38′)."),
                (4, "La taille physique dans la scène 3D grandit linéairement avec la distance de pose du panneau (<code class=\"i\">dist_m = 1,8 m</code>)."),
                (5, "Le <b>dmm</b> (<i>distance-independent millimeter</i>, Google/Meta UX) vaut 1 mm à 1 m (≈ 0,0573°) : une règle unique en dmm reste lisible à toute distance !"),
                (9, "À 1,8 m sur un casque 25 PPD, les lettres du corps de texte doivent mesurer au moins <b>20,1 mm</b> (~11 dmm, mais on recommande ≥ 16–20 dmm pour le confort rapide)."),
            ],
            out=dmm_out,
            size="xs",
        ),
        stack(
            eq("1 dmm  =  1 mm à 1 m  ≈  3,44′  ≈  0,0573°"),
            co("tip", "Charte typographique spatiale pratique", ul([
                "<b>Corps de lecture continu</b> : ≥ 20–24 dmm sur casque 25 PPD (≥ 14 dmm sur Micro-OLED 38+ PPD).",
                "<b>Polices sans-serif</b> à chasse généreuse (Inter, Roboto, SF Pro), contraste élevé, jamais de filet de 1 px.",
                "<b>Signed Distance Fields (SDF / TextMeshPro)</b> + mipmapping anisotrope obligatoire pour éviter le scintillement en rotation.",
            ])),
        ),
        c="1.28fr 0.92fr",
    ),
    tag="Animé",
    notes="Mentionner absolument le rendu de texte par Signed Distance Fields (SDF) : un texte bitmap classique bave "
    "ou scintille atrocement dès que la tête bouge d’un demi-degré en VR.",
)

S.vote(
    "Matrices sous-pixels et lisibilité",
    "Deux écrans annoncent exactement 2 000 × 2 000 pixels sur un FoV de 100° (20 PPD nominaux). L’écran 1 utilise "
    "une matrice RGB Stripe à fort facteur de remplissage ; l’écran 2 utilise une matrice Diamond Pentile RG-BG. "
    "Qu’observe-t-on sur une interface affichant de fines lignes magenta (R+B) sur fond noir ?",
    [
        "Une netteté strictement identique car le nombre de pixels logiques est le même",
        "L’écran 2 (Pentile) affiche des contours crénelés et un effet de grille plus marqué car il possède deux fois moins de sous-pixels rouges et bleus",
        "L’écran 2 est 50 % plus net grâce à la géométrie en losange",
        "Le PPD passe à 60 sur les deux écrans grâce aux trois canaux couleur",
    ],
    "B",
    "Le magenta (R + B, vert éteint) est le pire cas d’une matrice Pentile RG-BG : seuls les sous-pixels rouges et "
    "bleus (chacun présent une fois tous les deux pixels) s’allument, réduisant drastiquement l’échantillonnage réel.",
)

S.exercise(
    2, "Dimensionner une dalle et une typographie pour un bureau virtuel",
    qbox("Vous concevez une application de bureau virtuel affichant un écran de code source placé à <b>d = 1,40 m</b> "
         "(au voisinage du plan focal de 1,50 m). L’utilisateur porte un casque Micro-OLED offrant <b>3 600 pixels "
         "horizontaux</b> sur un FoV horizontal de <b>96°</b> (facteur de concentration optique central <b>×1,15</b>).")
    + ul([
        "1. Calculez le PPD moyen horizontal, puis le PPD crête au centre du champ.",
        "2. Quelle fraction (%) de l’acuité humaine 20/20 (60 PPD) ce casque atteint-il au centre ?",
        "3. Pour garantir <b>18 pixels</b> de hauteur par ligne de code au centre du champ, calculez l’angle sous-tendu, la hauteur en <b>dmm</b> et la hauteur physique en millimètres du caractère à 1,40 m.",
    ]),
    corr([
        f"<b>1. PPD</b> : PPD<sub>moyen</sub> = 3600 / 96 = <b>{num(3600/96, 1)} PPD</b>. "
        f"Au centre optique : PPD<sub>crête</sub> = 37,5 × 1,15 = <b>{num(37.5*1.15, 2)} PPD</b>.",
        f"<b>2. Ratio face à 20/20</b> : 43,125 / 60 = <b>{num(43.125/60*100, 1)} %</b> de l’acuité fovéale standard (suffisant pour travailler sur du texte, bien que pas encore indiscernable d’un écran Retina de bureau).",
        f"<b>3. Hauteur typographique</b> : α = 18 / 43,125 = <b>{num(18/43.125, 3)}°</b>. "
        f"À 1 m, h<sub>1m</sub> = 2·tan(0,4174° / 2)·1000 ≈ <b>{num(2*math.tan(math.radians(18/43.125/2))*1000, 2)} dmm</b>. "
        f"À d = 1,40 m : h = 7,28 × 1,40 ≈ <b>{num(2*1.4*math.tan(math.radians(18/43.125/2))*1000, 1)} mm</b> (~1,0 cm).",
    ], "PPD moyen = 37,5, PPD crête = 43,1 (71,9 % de 20/20) ; police minimale ≈ 7,3 dmm soit 10,2 mm à 1,40 m."),
    minutes=10,
)

# ==============================================================================================
# CHAPITRE 4 : AUDITION SPATIALE 3D
# ==============================================================================================
S.chapter("Audition spatiale 3D : psychoacoustique et rendu binaural", "Loi sphérique de Woodworth, HRTF, cône de confusion et ambisonie")

# Figure 6 : Courbe ITD de Woodworth pour r = 0,0875 m, c = 343 m/s
r_head, c_sound = 0.0875, 343.0


def woodworth_us(az_deg):
    th = math.radians(az_deg)
    return (r_head / c_sound) * (th + math.sin(th)) * 1e6


def naive_sin_us(az_deg):
    th = math.radians(az_deg)
    return (2 * r_head / c_sound) * math.sin(th) * 1e6


p_itd = Plot(0, 90, 0, 720, w=470, h=275, pad=(54, 20, 18, 40), label="Différence interaurale de temps (ITD) selon le modèle sphérique de Woodworth")
p_itd.axes(xticks=[0, 15, 30, 45, 60, 75, 90], yticks=[0, 150, 300, 450, 600],
           xlabel="azimut latéral θ (°)", ylabel="ITD Δt (µs)", fmt=lambda v: num(v, 0))
p_itd.fn(woodworth_us, NAVY, 2.7, step=1)
p_itd.fn(naive_sin_us, STEEL, 2.0, dash="5 4", step=2)
p_itd.dots([(90, woodworth_us(90))], AMBER, r=6, step=1)
p_itd.text(88, woodworth_us(90) + 34, f"θ = 90° → {num(woodworth_us(90), 0)} µs", size=11.5, anchor="end", fill=AMBER, weight=700, step=1)
p_itd.text(32, 430, "Woodworth : (r/c)·(θ + sin θ)", size=11, fill=NAVY, weight=700, step=1)
p_itd.text(44, 235, "onde plane sans contournement : (2r/c)·sin θ", size=10.5, fill=STEEL, weight=600, step=2)

S.section(
    "Indices binauraux : formule de Woodworth (ITD) et théorie Duplex",
    cols(
        stack(
            p_itd.svg(),
            caption("Calculé pour un rayon crânien moyen r = 8,75 cm et c = 343 m/s (air à 20 °C)."),
        ),
        stack(
            eq("Δt<sub>ITD</sub>(θ)  =  <sup>r</sup>⁄<sub>c</sub> · ( θ + sin θ )     (θ ∈ [0, <sup>π</sup>⁄<sub>2</sub>] rad)"),
            co("def", "Théorie Duplex de Lord Rayleigh", ul([
                "<b>Basses fréquences (&lt; 1,5 kHz) — ITD</b> : l’onde contourne le crâne par diffraction (trajet r·sin θ + arc r·θ). Le tronc cérébral détecte des écarts de phase dès <b>10–15 µs</b> !",
                "<b>Hautes fréquences (&gt; 1,5 kHz) — ILD</b> : dès que λ &lt; diamètre crânien (343 / 1500 ≈ 23 cm), la tête projette une <b>ombre acoustique</b> atténuant l’oreille opposée jusqu’à <b>20 dB</b>.",
            ])),
            co("tip", "Pourquoi l’ITD échoue au-dessus de 1,5 kHz", "Quand la demi-longueur d’onde devient inférieure "
               "à l’écart entre oreilles, le déphasage devient ambigu (repliement de phase 2π).", tight=True),
        ),
        c="1.12fr 1fr",
    ),
    tag="Animé",
    notes="Faire admirer l’origine géométrique des deux termes de Woodworth : r·sin θ est le retard de marche en "
    "ligne droite jusqu’au plan tangent, et r·θ est l’arc rampant le long du crâne sphérique jusqu’à l’oreille opposée !",
)

S.section(
    "Filtrage spectral du pavillon (HRTF) et cône de confusion",
    cols(
        stack(
            lead("ITD et ILD ne dépendent en première approximation que de l’angle latéral : tous les points d’un "
                 "<b>cône centré sur l’axe interaural</b> partagent les mêmes valeurs !"),
            eq("y<sub>L</sub>(t) = (s ∗ h<sub>L</sub>(φ, elevation))(t) ,    y<sub>R</sub>(t) = (s ∗ h<sub>R</sub>(φ, elevation))(t)"),
            co("def", "HRTF (Head-Related Transfer Function)", "Paire de réponses fréquentielles (ou impulsionnelles "
               "<b>HRIR</b> de 128 à 512 échantillons) modélisant les micro-réflexions et <b>encoches spectrales "
               "(4 à 12 kHz)</b> créées par les replis asymétriques du pavillon externe (<i>pinna</i>) et des épaules."),
        ),
        stack(
            cards([
                ("Lever le cône de confusion en XR", "Un micro-pivotement réflexe de la tête de 5° vers la droite "
                 "augmente l’ITD d’une source située <b>derrière</b> mais diminue celle d’une source située <b>devant</b> : "
                 "le couplage <b>HRTF + suivi 6 DoF</b> élimine instantanément les inversions avant/arrière !", GREEN, None),
                ("HRTF personnalisée vs générique", "Les pavillons varient fortement d’un individu à l’autre : les "
                 "runtimes modernes infèrent désormais une HRTF personnalisée à partir d’un scan optique des oreilles.", VIOLET, None),
            ], n=1),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Rappeler le rôle fondamental de l’audio 3D en ergonomie XR : notre FoV visuel en casque est limité à ~105°, "
    "alors que notre FoV auditif est de 360° sphérique ! C’est le son spatialisé qui guide le regard vers un événement hors champ.",
)

S.section(
    "Architectures de rendu audio XR : Objet binaural, Ambisonie et salle",
    stack(
        tbl(
            ["Approche", "Principe mathématique", "Coût CPU", "Forces &amp; cas d’usage"],
            [
                ["Binaural orienté objet", "Convolution HRIR dédiée pour chacune des N sources ponctuelles", "∝ N sources", "Précision angulaire maximale sur les 8–32 sources prioritaires (voix, outils)"],
                ["Ambisonie (FOA / HOA)", "Décomposition du champ sonore sur les harmoniques sphériques d’ordre L : (L+1)² canaux", "Indépendant de N !", "Rotation 3 DoF par simple produit matriciel ! Idéal pour ambiances, foules, lits sonores"],
                ["Réflexions précoces + réverb.", "Lancer de rayons acoustiques sur la géométrie 3D de la pièce (15–80 ms)", "Modéré (géométrie)", "Crucial pour l’<b>externalisation</b> (sortir le son « de l’intérieur du crâne ») et la distance"],
            ],
            cls="dense",
        ),
        cols(
            eq("Canaux Ambisoniques à l’ordre L :   N<sub>ch</sub> = (L + 1)²    (FOA L=1 → 4 ch · HOA L=3 → 16 ch)"),
            co("warn", "Le syndrome du son « dans la tête »", "Une HRTF anéchoïque sèche sans réflexions précoces "
               "cohérentes avec la salle virtuelle (ou réelle en MR !) semble provenir de l’intérieur des écouteurs.",
               tight=True),
            c="1fr 1.1fr",
        ),
    ),
    tag="Cours",
    notes="Architecture standard d’un moteur audio XR moderne (Steam Audio, Meta XR Audio, Resonance) : convolution "
    "HRTF directe sur les 12 sources principales + encodage Ambisonique d’ordre 3 (16 canaux) pour les 80 sources secondaires + réverbération géométrique.",
)

S.exercise(
    3, "Formule de Woodworth et budget d’un bus Ambisonique",
    qbox("On modélise la tête d’un auditeur par une sphère de rayon <b>r = 0,0875 m</b> dans l’air (<b>c = 343 m/s</b>). "
         "Une alarme virtuelle retentit à un azimut de <b>θ = 60°</b> à droite dans le plan horizontal.")
    + ul([
        "1. Convertissez θ en radians et calculez la différence interaurale de temps <b>Δt<sub>ITD</sub></b> par la formule de Woodworth (en microsecondes).",
        "2. À 48 kHz de fréquence d’échantillonnage audio, à combien d’échantillons numériques entiers correspond ce retard ?",
        "3. La scène comporte 120 sources d’ambiance encodées dans un seul bus Ambisonique d’ordre <b>L = 3</b>. Combien de canaux audio le moteur doit-il faire tourner et décoder en binaural quand la tête pivote ?",
    ]),
    corr([
        f"<b>1. ITD à 60°</b> : θ = π / 3 ≈ 1,0472 rad et sin(60°) ≈ 0,8660. "
        f"Δt = (0,0875 / 343) × (1,0472 + 0,8660) = 0,0002551 × 1,9132 ≈ <b>{num(woodworth_us(60), 1)} µs</b> (0,488 ms).",
        f"<b>2. Échantillons à 48 kHz</b> : N<sub>samp</sub> = 48 000 × 0,000488 = <b>{num(48000 * woodworth_us(60) * 1e-6, 1)} échantillons</b> (~23 samples, plus interpolation fractionnaire).",
        "<b>3. Ambisonie d’ordre L = 3</b> : N<sub>ch</sub> = (3 + 1)² = <b>16 canaux</b> seulement, au lieu de 120 convolutions HRTF indépendantes (gain CPU d’un facteur ~7,5) !",
    ], "Δt ≈ 488 µs (~23,4 échantillons à 48 kHz) ; HOA ordre 3 = 16 canaux au lieu de 120 sources."),
    minutes=10,
)

# ==============================================================================================
# CHAPITRE 5 : SYSTÈMES VESTIBULAIRE, PROPRIOCEPTIF ET HAPTIQUE
# ==============================================================================================
S.chapter("Systèmes vestibulaire, proprioceptif et haptique", "Inertie biologique, ambiguïté inclinaison-translation et mécanorécepteurs")

S.section(
    "Le système vestibulaire : notre centrale inertielle biologique",
    cols(
        cards([
            ("3 Canaux semi-circulaires (rotations)", "Trois anneaux orthogonaux remplis d’endolymphe défléchissant "
             "une membrane gélatineuse (<i>cupule</i>). Capteurs d’<b>accélération angulaire</b> intégrée mécaniquement "
             "en vitesse sur les mouvements brefs.", NAVY,
             "Constante de temps de dérive τ ≈ 5 à 15 s"),
            ("2 Organes otolithiques (translations &amp; g)", "L’<b>utricule</b> (plan horizontal) et le <b>saccule</b> "
             "(plan vertical) portent des cristaux de carbonate de calcium (otoconies) sensibles à la <b>force "
             "spécifique gravito-inertielle</b>.", AMBER,
             "Mesurent f = a − g (principe d’équivalence)"),
        ], n=2),
        stack(
            eq("<b>f</b><sub>otolithes</sub>  =  <b>a</b><sub>linéaire</sub> − <b>g</b>"),
            co("warn", "Cécité à la vitesse constante", "Une fois l’endolymphe stabilisée à vitesse constante (train "
               "lancé à 300 km/h en ligne droite), canaux et otolithes n’émettent <b>aucun signal de mouvement</b> : "
               "ce sont les accélérations et décélérations qui créent les conflits !", tight=True),
        ),
        c="1.2fr 0.95fr",
    ),
    tag="Cours",
    notes="Conséquence pratique de la cécité à la vitesse constante : si l’on doit absolument déplacer l’utilisateur "
    "au joystick en VR, il faut passer instantanément de 0 à vitesse constante (sans rampe progressive d’accélération de 2 secondes !).",
)

S.section(
    "Ambiguïté inclinaison-translation et vection visuelle",
    cols(
        stack(
            lead("Exactement comme un accéléromètre MEMS sans gyroscope, les otolithes seuls ne distinguent pas une "
                 "<b>accélération linéaire vers l’avant</b> d’une <b>inclinaison statique de la tête en arrière</b> !"),
            co("ex", "Exploitation dans les simulateurs de vol et de conduite", "Une plateforme mécanique à vérins "
               "(hexapode Stewart) donne une impulsion brève vers l’avant puis <b>incline doucement la cabine de 12° "
               "en arrière</b> sous le seuil des canaux semi-circulaires : la composante de gravité <i>g·sin(12°) ≈ 0,21 g</i> "
               "entretient l’illusion d’une poussée continue sur piste !"),
        ),
        stack(
            co("def", "Vection (illusion visuelle d’auto-mouvement)", "Un large flux optique périphérique (comme le "
               "train voisin qui démarre en gare) convainc le cortex visuel que votre propre corps accélère."),
            co("warn", "Le conflit visuo-vestibulaire en VR", "Vection visuelle intense (flux périphérique d’accélération) "
               "+ signal vestibulaire nul (corps assis immobile) = discordance sensorielle interprétée par le système "
               "autonome et déclenchant pâleur, sueurs froides et nausées.", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Cours",
    notes="En séance 10, nous verrons comment contrer ce conflit par téléportation, rotation par crans (snap-turning), "
    "cadre de référence fixe (« nez virtuel » / cockpit) et vignettage périphérique dynamique.",
)

# Figure 7 : Sensibilité fréquentielle vibrotactile (seuil de déplacement en fonction de la fréquence)
def thresh_merkel(lf):
    f = 10 ** lf
    return 1.35 - 0.35 * math.exp(-((lf - 0.6) / 0.55) ** 2)


def thresh_meissner(lf):
    return 1.55 - 1.15 * math.exp(-((lf - 1.55) / 0.45) ** 2)  # pic ~35 Hz


def thresh_pacini(lf):
    return 1.65 - 2.25 * math.exp(-((lf - 2.38) / 0.42) ** 2)  # pic ~240 Hz (< 0.2 µm !)


p_hap = Plot(0, 3.0, -0.8, 1.8, w=460, h=260, pad=(52, 18, 18, 40), label="Seuil de détection vibrotactile cutané selon la fréquence")
p_hap.axes(xticks=[0, 1, 2, 2.38, 3], yticks=[-0.5, 0, 0.5, 1.0, 1.5],
           xlabel="fréquence log₁₀ f  (1 Hz · 10 Hz · 100 Hz · 240 Hz · 1 kHz)",
           ylabel="seuil log₁₀ amplitude (µm)",
           fmt=lambda v: {0.0: "1 Hz", 1.0: "10", 2.0: "100", 2.38: "240 Hz", 3.0: "1 kHz"}.get(round(v, 2), num(v, 1)))
p_hap.fn(thresh_merkel, STEEL, 2.1, lo=0.0, hi=1.8, step=1)
p_hap.fn(thresh_meissner, AMBER, 2.3, lo=0.4, hi=2.3, step=1)
p_hap.fn(thresh_pacini, GREEN, 2.7, lo=1.2, hi=2.95, step=2)
p_hap.dots([(2.38, thresh_pacini(2.38))], GREEN, r=6, step=2)
p_hap.text(2.38, thresh_pacini(2.38) - 0.16, "Corpuscules de Pacini (~240 Hz, < 0,3 µm)", size=10.5, anchor="middle", fill=GREEN, weight=700, step=2)
p_hap.text(1.35, 0.25, "Meissner (~35 Hz)", size=10.5, fill=AMBER, weight=700, step=1)
p_hap.text(0.45, 1.15, "Merkel (< 5 Hz)", size=10.5, fill=STEEL, weight=700, step=1)

S.section(
    "Haptique cutanée versus kinesthésique : les 4 mécanorécepteurs",
    cols(
        stack(
            p_hap.svg(),
            tbl(
                ["Récepteur (peau glabre)", "Adaptation", "Stimulus clé"],
                [
                    ["Merkel (SA-I)", "Lente", "Pression soutenue, arêtes fines, braille (&lt; 5 Hz)"],
                    ["Ruffini (SA-II)", "Lente", "Étirement tangentiel de la peau, cisaillement"],
                    ["Meissner (RA-I)", "Rapide", "Glissement de texture, micro-accroche (20–50 Hz)"],
                    ["Pacini (RA-II)", "Très rapide", "Vibrations d’impact d’outil transmis (100–400 Hz, pic <b>~240 Hz</b>)"],
                ],
                cls="dense",
            ),
        ),
        stack(
            co("def", "Cutané (tactile) vs Kinesthésique (retour d’effort)", ul([
                "<b>Cutané</b> : actionneurs vibrotactiles de manettes (<b>LRA</b> / <b>VCA</b> large bande accordés vers 160–250 Hz sur les corpuscules de Pacini) → excellente illusion de texture et de choc, mais la main traverse le mur.",
                "<b>Kinesthésique</b> : moteurs/exosquelettes bloquant réellement l’articulation (bras Phantom / Virtuose) → exige une boucle d’asservissement à <b>1 000 Hz</b> pour simuler une paroi rigide sans instabilité !",
            ])),
            co("tip", "Pseudo-haptique (Lécuyer)", "Ralentir visuellement la main virtuelle au contact d’un ressort "
               "dur trompe la proprioception et crée une sensation réelle de résistance mécanique sans moteur !",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Mentionner les travaux fondateurs d’Anatole Lécuyer (Inria) sur l’haptique pseudo-haptique : la vision "
    "domine tellement la proprioception qu’un ratio C/D (Control/Display) ralenti fait ressentir du poids ou de la friction.",
)

S.vote(
    "Récepteurs cutanés et actionneurs de contrôleurs XR",
    "Pourquoi les actionneurs linéaires résonants (LRA) et bobines acoustiques (VCA) intégrés aux manettes VR ont-ils "
    "une fréquence propre choisie autour de 160–250 Hz, et pourquoi une boucle de retour d’effort rigide exige-t-elle 1 kHz ?",
    [
        "Parce que l’oreille humaine n’entend rien sous 250 Hz",
        "Parce que les corpuscules de Pacini présentent leur sensibilité maximale (~0,2 µm) vers 200–250 Hz, et qu’un mur virtuel échantillonné à 60 Hz entre en oscillation active instable",
        "Parce que le Bluetooth ne transmet que des multiples de 250 Hz",
        "Parce que les disques de Merkel ne répondent qu’au-dessus de 500 Hz",
    ],
    "B",
    "Les corpuscules de Pacini détectent des vibrations sub-micrométriques autour de 200–250 Hz (idéal pour les chocs "
    "d’outils et micro-textures), tandis qu’en haptique kinesthésique (loi F = −k·Δx), un retard d’échantillonnage "
    "de 15 ms injecte de l’énergie à chaque rebond et fait vibrer violemment le bras robotisé.",
)

S.exercise(
    4, "Conflit visuo-vestibulaire et conception de retour multisensoriel",
    qbox("Dans un simulateur VR de chariot élévateur, la caméra virtuelle accélère linéairement de 0 à 4 m/s en "
         "<b>2,0 secondes</b> (a = 2,0 m/s²) puis roule à vitesse constante de 4 m/s pendant 10 secondes, tandis que "
         "l’opérateur réel est assis immobile sur une chaise fixe.")
    + ul([
        "1. Décrivez précisément les signaux émis par la rétine périphérique et par les otolithes pendant la phase [0 ; 2 s], puis pendant la phase [2 ; 12 s]. Quelle phase provoque le pic de conflit sensoriel ?",
        "2. Quelle inclinaison statique en arrière φ d’un siège motorisé imiterait sur les otolithes cette accélération horizontale de 2,0 m/s² (g = 9,81 m/s²) ?",
        "3. Comment enrichir l’arrêt contre une butée métallique sans exosquelette kinesthésique ?",
    ]),
    corr([
        "<b>1. Analyse par phase</b> : sur <b>[0 ; 2 s]</b>, le flux optique périphérique indique a = +2,0 m/s² alors que les otolithes mesurent a<sub>lin</sub> = 0 (force spécifique purement verticale −g) : <b>conflit visuo-vestibulaire maximal</b> ! "
        "Sur <b>[2 ; 12 s]</b> à vitesse constante (a = 0), un vrai passager en mouvement rectiligne uniforme aurait lui aussi un signal otolithique d’accélération nul : le conflit diminue fortement.",
        f"<b>2. Inclinaison équivalente (tilt-translation)</b> : on cherche g·sin(φ) = a ⇒ sin(φ) = 2,0 / 9,81 ≈ 0,2039, soit <b>φ ≈ {num(math.degrees(math.asin(2.0/9.81)), 1)}°</b> vers l’arrière (appliquée avec un vignettage visuel ou cabine fermée).",
        "<b>3. Choc multimodal sans exosquelette</b> : combiner une impulsion transitoire VCA à <b>~220 Hz</b> amortie en 25 ms (Pacini) + un son d’impact spatialisé HRTF à l’avant + un léger arrêt pseudo-haptique du volant.",
    ], "Conflit concentré sur la rampe [0 ; 2 s] ; inclinaison otolithique équivalente φ ≈ 11,8° ; impact multimodal Pacini 220 Hz + HRTF."),
    minutes=12,
)

# ==============================================================================================
# SYNTHÈSE
# ==============================================================================================
S.section(
    "Synthèse de la séance 2",
    cols(
        co("key", "Ce qu’il faut retenir", ul([
            "La <b>fovéa (2°)</b> concentre les cônes (acuité <b>60 PPD</b>), tandis que la <b>périphérie</b> gouverne le flux optique, le flicker et la vection.",
            "L’<b>occlusion</b> prime à toute distance ; la <b>disparité</b> δ = θ(d) − θ(d₀) et la <b>parallaxe 6 DoF</b> dominent sous 10 m, dans la limite de fusion de <b>Panum (~20′)</b>.",
            "Un écart d’<b>IPD</b> déforme l’échelle du monde selon d<sub>perçue</sub> = (IPD<sub>user</sub> / IPD<sub>casque</sub>)·d ; le <b>VAC</b> impose de placer l’UI dans la zone de Shibata (<b>~1 à 3 m</b>).",
            "L’audio 3D combine <b>ITD de Woodworth</b> (&lt; 1,5 kHz), <b>ILD</b> (&gt; 1,5 kHz), <b>HRTF</b> + rotation 6 DoF et réflexions de salle (ou bus <b>Ambisoniques (L+1)²</b>).",
            "Les <b>otolithes</b> mesurent a − g (ambiguïté inclinaison/translation) ; l’haptique vibrotactile cible la résonance des corpuscules de <b>Pacini (~240 Hz)</b>.",
        ])),
        cards([
            ("Prochaine séance · Optique &amp; Matériel", "Comment former une image virtuelle à 1,5 m avec une dalle "
             "placée à 22 mm de la cornée ? Pourquoi une optique Pancake perd-elle 88 % des photons, et comment "
             "fonctionnent les guides d’ondes diffractifs TIR en réalité augmentée ?", NAVY,
             "Séance 3 : Lentilles, polarisation pancake, Brown-Conrady, Micro-OLED & guides d’ondes"),
        ], n=1),
        c="1.35fr 0.9fr",
    ),
)

if __name__ == "__main__":
    S.write()
