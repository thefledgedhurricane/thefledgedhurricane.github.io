"""XR · Séance 10 : Confort, cybermaladie (SSQ), accessibilité (W3C XAUR) et éthique biométrique en XR."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session,
                 caption, cards, co, code, cols, corr, eq, esc, legend, lead, num, qbox, stack, steps_row, tbl,
                 traced_code, ul)

S = Session(
    "realite-etendue",
    "s10-confort-cybermaladie-ethique",
    "Confort, cybermaladie et éthique en XR",
    "Modèle interne d’efférence et conflit sensoriel, flux optique et vignettage shader, calcul complet du SSQ, accessibilité (W3C XAUR), biométrie 6 DoF et vie privée",
    part="Facteurs humains, données et projet",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Concevoir des systèmes sûrs, confortables et éthiques",
    steps_row([
        ("Neurophysiologie", "Copie d’efférence, conflit sensoriel, VOR et posture"),
        ("Flux optique", "Géométrie rétinienne, accélérations et accumulation"),
        ("Remédiation", "Vignettage GLSL, snap turn, horizon stable, 90 Hz"),
        ("Mesure SSQ", "Sous-échelles N, O, D, profil VR et ΔSSQ"),
        ("XAUR & Éthique", "Accessibilité W3C, ré-identification 6 DoF et sûreté"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "formaliser la cybermaladie par le <b>modèle prédictif interne (copie d’efférence)</b>, l’<b>instabilité posturale</b> et le glissement du <b>VOR</b> ;",
        "quantifier la vitesse angulaire du <b>flux optique sphérique</b> et expliquer le rôle dominant de la périphérie rétinienne ;",
        "implémenter un <b>vignettage dynamique stéréo</b> en shader GLSL et dimensionner le maintien du plancher à <b>90 Hz</b> ;",
        "calculer sans erreur les scores <b>SSQ</b> (Kennedy et al., 1993) et interpréter la signature <b>D &gt; O &gt; N</b> propre à la VR ;",
        "appliquer le référentiel <b>W3C XAUR</b> et protéger la <b>biométrie cinématique 6 DoF</b> (Nair et al., 2023) dès l’architecture.",
    ])),
    notes="Cette dixième séance ouvre la quatrième partie du cours dédiée aux facteurs humains, aux données comportementales "
    "et à l’ingénierie complète de projet. Un casque techniquement brillant mais qui provoque des nausées en 4 minutes ou "
    "expose l’empreinte biométrique de ses utilisateurs est un échec d’ingénierie.",
)

# ==============================================================================================
S.chapter("Neurophysiologie de la cybermaladie", "Modèle interne d’efférence, instabilité posturale et réflexe vestibulo-oculaire")

S.section(
    "Du mal des transports à la cybermaladie",
    cols(
        stack(
            lead("La <b>cybermaladie</b> partage les voies autonomes de la cinétose (pâleur, sueurs froides, nausée, "
                 "désorientation), mais inverse le rapport entre capteurs visuels et vestibulaires."),
            tbl(["Situation", "Signal visuel", "Oreille interne", "Conflit sensoriel"], [
                ["Marche réelle", "Flux cohérent", "Accélérations réelles", "Aucun (erreur nulle)"],
                ["Lecture en voiture", "Cabine statique", "Virages &amp; freinages", "Vestibulaire &gt; Visuel"],
                ["Locomotion VR au stick", "Vection plein champ", "Corps immobile (0 m/s²)", "Visuel &gt; Vestibulaire"],
                ["VR avec latence &gt; 25 ms", "Image retardée", "Rotation tête immédiate", "Déphasage temporel"],
            ], cls="dense"),
        ),
        stack(
            co("def", "Les deux capteurs inertiels biologiques", ul([
                "<b>Canaux semi-circulaires</b> (3 anneaux orthogonaux) : détectent les <b>accélérations angulaires</b> (lacet, tangage, roulis).",
                "<b>Organes otolithiques</b> (utricule et saccule) : détectent l’<b>accélération linéaire</b> résultante <b>a − g</b> (gravité + translation).",
                "<b>Proprioception</b> (muscles, voûte plantaire) : confirme l’appui gravitaire et l’effort locomoteur.",
            ])),
            co("warn", "Conséquence fondamentale", "À <b>vitesse rectiligne constante</b> (a = 0), les otolithes ne "
               "mesurent que la gravité : ce sont les <b>transitions</b> (démarrages, freinages, virages) qui maximisent le conflit.",
               tight=True),
        ),
        c="1.18fr 1fr",
    ),
    tag="Cours",
    notes="Bien faire contraster lecture en voiture (l’œil voit une page fixe alors que le labyrinthe vestibulaire "
    "subit les virages) et locomotion virtuelle au joystick (l’œil perçoit une course à 4 m/s alors que les otolithes "
    "signalent une immobilité absolue).",
)


def efference_diagram():
    parts = [
        f'<defs><marker id="arr-n" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{NAVY}"/></marker>'
        f'<marker id="arr-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{AMBER}"/></marker>'
        f'<marker id="arr-r" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker></defs>'
    ]

    def box(x, y, w, h, t1, t2, stroke, fill="#fff", tc=INK):
        return (
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<text x="{x + w/2}" y="{y + (19 if t2 else h/2)}" font-size="12.5" font-weight="700" text-anchor="middle" '
            f'dominant-baseline="central" style="fill:{tc}">{esc(t1)}</text>'
            + (f'<text x="{x + w/2}" y="{y + 37}" font-size="11" text-anchor="middle" dominant-baseline="central" '
               f'style="fill:{INK2}">{esc(t2)}</text>' if t2 else "")
        )

    # Step 1: Motor command & body/HMD
    parts.append(
        '<g class="rv" data-step="1">'
        + box(14, 34, 132, 54, "Cortex moteur", "Commande u(t)", NAVY, CANVAS, NAVY)
        + f'<line x1="146" y1="61" x2="210" y2="61" stroke="{NAVY}" stroke-width="2.2" marker-end="url(#arr-n)"/>'
        + box(214, 34, 152, 54, "Corps + Casque XR", "Mouvement & rendu", NAVY, "#fff", INK)
        + f'<line x1="366" y1="61" x2="430" y2="61" stroke="{NAVY}" stroke-width="2.2" marker-end="url(#arr-n)"/>'
        + f'<text x="415" y="45" font-size="11" font-weight="600" text-anchor="end" style="fill:{NAVY}">s(t) réel</text>'
        + "</g>"
    )
    # Step 2: Efference copy & internal forward model
    parts.append(
        '<g class="rv" data-step="2">'
        + f'<path d="M174,61 L174,166 L210,166" fill="none" stroke="{AMBER}" stroke-width="2.2" marker-end="url(#arr-a)"/>'
        + f'<text x="168" y="122" font-size="11" font-weight="600" text-anchor="end" style="fill:{AMBER}">Copie d’efférence</text>'
        + box(214, 139, 152, 54, "Modèle interne", "Cervelet : prédit ŝ(t)", AMBER, "#FFFBF2", AMBER)
        + f'<path d="M366,166 L452,166 L452,85" fill="none" stroke="{AMBER}" stroke-width="2.2" marker-end="url(#arr-a)"/>'
        + f'<text x="410" y="182" font-size="11" font-weight="600" text-anchor="middle" style="fill:{AMBER}">− ŝ(t) attendu</text>'
        + "</g>"
    )
    # Step 3: Comparator & mismatch error -> cybersickness
    parts.append(
        '<g class="rv" data-step="3">'
        + f'<circle cx="452" cy="61" r="20" fill="#FFF5F4" stroke="{RED}" stroke-width="2.3"/>'
        + f'<text x="452" y="61" font-size="15" font-weight="700" text-anchor="middle" dominant-baseline="central" style="fill:{RED}">Σ</text>'
        + f'<line x1="452" y1="41" x2="452" y2="16" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3 3"/>'
        + f'<text x="452" y="10" font-size="10.5" font-weight="600" text-anchor="middle" style="fill:{RED}">Conflit ε(t) = s(t) − ŝ(t)</text>'
        + f'<path d="M472,61 L512,61 L512,232 L388,232" fill="none" stroke="{RED}" stroke-width="2.3" marker-end="url(#arr-r)"/>'
        + box(182, 208, 202, 48, "Intégrateur végétatif", "Nausée, sueurs, vertige", RED, "#FFF5F4", RED)
        + "</g>"
    )
    return f'<svg class="fig" viewBox="0 0 532 268" role="img" aria-label="Modèle interne et copie d’efférence">{"".join(parts)}</svg>'


S.section(
    "Le modèle prédictif interne et la copie d’efférence",
    cols(
        stack(
            efference_diagram(),
            caption("Modèle d’Oman (1990) &amp; Reason (1978) : le cervelet compare les afférences mesurées s(t) aux "
                    "afférences prédites ŝ(t) à partir de la copie d’efférence motrice."),
        ),
        stack(
            eq("ε(t) = [ s<sub>vis</sub>(t), s<sub>vest</sub>(t) ] − ŝ( u(t) )"),
            co("def", "Pourquoi l’action volontaire protège", "Le conducteur d’une voiture est rarement malade : sa "
               "<b>copie d’efférence</b> anticipe le virage 150 ms avant lui. Le passager (ou le joueur subissant une "
               "caméra scriptée) reçoit un flux visuel <b>sans commande motrice</b> : ε(t) explose.", tight=True),
            co("key", "Règle absolue en XR", "Ne <b>jamais</b> animer la caméra sans action directe de l’utilisateur "
               "(pas de cinématique à la 1<sup>re</sup> personne, pas de secousse de tête de marche).", tight=True),
        ),
        c="1.18fr 1fr",
    ),
    tag="Animé",
    notes="Dérouler les 3 étapes au projecteur : 1) boucle motrice directe, 2) copie d’efférence vers le modèle "
    "prédictif cérébelleux, 3) résidu sensoriel ε(t) intégré dans les noyaux vestibulaires et le système nerveux autonome.",
)

# Postural sway figure (Riccio & Stoffregen, 1991)
p_sway = Plot(0, 10, 0, 42, w=460, h=255, pad=(48, 18, 16, 40), label="Oscillation posturale avant nausée")
p_sway.axes(xticks=[0, 2, 4, 6, 8, 10], yticks=[0, 10, 20, 30, 40], xlabel="temps d’exposition (min)",
            ylabel="écart-type COP (mm)", fmt=lambda v: num(v, 0))
p_sway.fn(lambda t: 6.5 + 1.1 * math.sin(1.3 * t) * 0.4 + 0.35 * t, NAVY, 2.4, step=1)
p_sway.fn(lambda t: 7.5 + 1.8 * t + 0.22 * (max(0.0, t - 3.0) ** 2.1), RED, 2.6, step=2)
p_sway.line([(5.2, 0), (5.2, 42)], AMBER, 1.7, dash="5 4", step=3)
p_sway.text(5.05, 36, "oscillation précède", size=11, anchor="end", fill=AMBER, weight=600, step=3)
p_sway.text(5.05, 31, "la nausée déclarée →", size=11, anchor="end", fill=AMBER, weight=600, step=3)

S.section(
    "Théorie de l’instabilité posturale (Riccio & Stoffregen)",
    cols(
        stack(
            p_sway.svg(),
            legend([
                (NAVY, "Utilisateur assis ou stable (SSQ final &lt; 12)", "line"),
                (RED, "Debout en vection : dérive du centre de pression (COP)", "line"),
            ]),
        ),
        stack(
            co("def", "L’instabilité précède le symptôme", "Pour Riccio &amp; Stoffregen (1991), la cybermaladie n’est "
               "pas qu’un conflit abstrait : elle survient quand l’utilisateur <b>perd la régulation fine de sa posture</b> "
               "(oscillations basses fréquences 0,1–0,5 Hz du centre de pression plantaire)."),
            ul([
                "<b>Signature précoce</b> : la variance posturale (et le micro-tangage du casque) augmente <b>30 à 90 s avant</b> le premier signalement verbal de malaise.",
                "<b>Implication UX</b> : offrir un <b>mode assis</b> ou un appui physique réduit mécaniquement l’amplitude du balancement et retarde l’inconfort.",
            ]),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
    notes="Point très utile à relier à la séance 11 : on peut détecter cette dérive posturale directement à partir "
    "du signal 6 DoF de la tête (oscillation médio-latérale à 0,2 Hz) sans plateforme de force externe !",
)

S.section(
    "Réflexe vestibulo-oculaire (VOR) et latence photonique",
    cols(
        stack(
            lead("Quand la tête pivote à la vitesse angulaire <b>θ̇<sub>tête</sub></b>, le réflexe vestibulo-oculaire "
                 "(latence biologique ~7 ms) contre-pivote les yeux en sens opposé pour stabiliser l’image fovéale."),
            eq("G<sub>VOR</sub> = − <sup>θ̇<sub>œil</sub></sup>⁄<sub>θ̇<sub>tête</sub></sub> ≈ 1,0 &nbsp;&nbsp;⇒&nbsp;&nbsp; Δθ<sub>glissement</sub> = |θ̇<sub>tête</sub>| · τ<sub>MTP</sub>"),
            co("ex", "Rotation normale de la tête à 120°/s", "Si la latence mouvement-à-photon vaut <b>τ<sub>MTP</sub> = 25 ms</b>, "
               "le monde virtuel accuse un retard angulaire de <b>120 × 0,025 = 3,0°</b> sur la rétine : la scène semble "
               "« flotter » comme si les murs bougeaient.", tight=True),
        ),
        stack(
            tbl(["Latence MTP", "Glissement à 120°/s", "Effet sur le réflexe VOR"], [
                ["7 ms", "0,84°", "Imperceptible (avec Timewarp ATW)"],
                ["15 ms", "1,80°", "Limite haute confortable en casque VR"],
                ["25 ms", "3,00°", "Instabilité visuelle, fatigue oculomotrice"],
                ["45 ms", "5,40°", "Adaptation forcée du gain VOR → nausée rapide"],
            ], cls="dense c", hl_rows=(1,)),
            co("warn", "Désadaptation au retrait du casque", "Si le cerveau recalibre son gain G<sub>VOR</sub> pendant "
               "30 minutes pour compenser une mauvaise latence, l’utilisateur ressent un <b>vertige résiduel</b> en "
               "revenant dans le monde réel !", tight=True),
        ),
        c="1.12fr 1fr",
    ),
    tag="Cours",
    notes="Rappeler le lien avec la séance 6 : l’Asynchronous Timewarp (ATW) sert précisément à ramener τ_MTP en "
    "rotation sous la barre des 10–15 ms pour protéger le réflexe vestibulo-oculaire.",
)

# ==============================================================================================
S.chapter("Flux optique, vection et facteurs quantitatifs", "Géométrie sphérique du flux rétinien, accélérations et accumulation temporelle")

# Spherical optical flow plot: |theta_dot(alpha)| = (v / d_perp) * sin^2(alpha) for a wall at lateral distance d_perp
# Wait: both point at distance r: |theta_dot| = v * sin(alpha) / r, AND for a flat wall parallel to v at distance D,
# r = D / sin(alpha), so |theta_dot| = (v / D) * sin^2(alpha)! Showing both makes the physics crystal-clear!
p_flow = Plot(0, 90, 0, 180, w=455, h=260, pad=(50, 18, 16, 40), label="Flux optique rétinien selon l’excentricité")
p_flow.axes(xticks=[0, 15, 30, 45, 60, 75, 90], yticks=[0, 45, 90, 135, 180],
            xlabel="excentricité rétinienne α (°)", ylabel="flux |θ̇| (°/s)", fmt=lambda v: num(v, 0))
# v = 3 m/s; narrow corridor wall D = 1.0 m -> |theta_dot| = deg(3/1.0 * sin^2(alpha)) = 171.9 * sin^2(alpha)
# wide hall wall D = 3.0 m -> 57.3 * sin^2(alpha)
p_flow.rect(55, 0, 35, 180, AMBER, opacity=0.14, step=2)
p_flow.text(72.5, 166, "zone vignettage", size=10.5, anchor="middle", fill=AMBER, weight=600, step=2)
p_flow.fn(lambda a: math.degrees((3.0 / 1.0) * (math.sin(math.radians(a)) ** 2)), RED, 2.6, step=1)
p_flow.fn(lambda a: math.degrees((3.0 / 3.0) * (math.sin(math.radians(a)) ** 2)), NAVY, 2.4, step=1)

S.section(
    "Géométrie sphérique du flux optique rétinien",
    cols(
        stack(
            p_flow.svg(),
            legend([
                (RED, "Couloir étroit (mur à D = 1 m, v = 3 m/s)", "line"),
                (NAVY, "Salle large (mur à D = 3 m, v = 3 m/s)", "line"),
            ]),
        ),
        stack(
            eq("|θ̇| = <sup>v · sin α</sup>⁄<sub>r</sub> &nbsp;&nbsp;⇒<sub>mur à D</sub>&nbsp;&nbsp; |θ̇(α)| = <sup>v</sup>⁄<sub>D</sub> sin² α"),
            co("def", "Pourquoi la périphérie domine la vection", "<p>Un point situé à la distance <b>r</b> et à l’angle "
               "<b>α</b> de l’axe de marche défile à <b>v·sin(α)/r</b> rad/s. Le long d’un mur latéral (r = D/sin α) "
               "ou du sol, le flux est nul droit devant (α = 0°) et <b>maximal à α = 90°</b> (172°/s à 1 m !).</p>",
               tight=True),
            co("tip", "Voie magnocellulaire périphérique", "La rétine périphérique est riche en bâtonnets et cellules "
               "magnocellulaires câblées pour détecter le mouvement global (<b>vection</b>) : masquer au-delà de 55° "
               "coupe le pic de flux sans gêner la tâche centrale.", tight=True),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Cette équation toute simple |θ̇| = (v/D) sin²α explique immédiatement trois règles de level design VR : "
    "éviter les couloirs étroits texturés, limiter la vitesse linéaire v ≤ 2,5–3 m/s, et vignetter au-delà de 55°.",
)

# Acceleration vs crisp constant velocity plot
p_acc = Plot(0, 5.0, 0, 3.6, w=455, h=255, pad=(48, 18, 16, 40), label="Profil de vitesse linéaire et conflit otolithique")
p_acc.axes(xticks=[0, 1, 2, 3, 4, 5], yticks=[0, 1, 2, 3], xlabel="temps (s)", ylabel="vitesse v (m/s)", fmt=lambda v: num(v, 0))


def v_smooth(t):
    if t < 1.8:
        u = t / 1.8
        return 3.0 * (3 * u * u - 2 * u * u * u)
    if t > 3.2:
        u = (5.0 - t) / 1.8
        return 3.0 * (3 * u * u - 2 * u * u * u)
    return 3.0


def v_crisp(t):
    if t < 0.2:
        return 0.0
    if t < 0.32:
        return 3.0 * (t - 0.2) / 0.12
    if t > 4.8:
        return 0.0
    if t > 4.68:
        return 3.0 * (4.8 - t) / 0.12
    return 3.0


p_acc.rect(0.0, 0, 1.8, 3.6, RED, opacity=0.11, step=1)
p_acc.rect(3.2, 0, 1.8, 3.6, RED, opacity=0.11, step=1)
p_acc.fn(v_smooth, RED, 2.5, step=1, n=200)
p_acc.fn(v_crisp, GREEN, 2.6, step=2, n=220)

S.section(
    "Accélération contre vitesse constante",
    cols(
        stack(
            p_acc.svg(),
            legend([
                (RED, "Rampe douce 1,8 s : 3,6 s d’erreur otolithique !", "line"),
                (GREEN, "Échelon franc (0,12 s) + palier à a = 0 m/s²", "line"),
            ]),
        ),
        stack(
            co("warn", "Fausse bonne idée : « adoucir » l’accélération", "En animation 2D/cinéma, un <em>ease-in / ease-out</em> "
               "de 2 secondes est esthétique. En VR, il prolonge pendant 2 secondes la période où <b>a<sub>visuel</sub> ≠ 0</b> "
               "alors que les otolithes mesurent <b>a<sub>réel</sub> = 0</b> !"),
            ul([
                "<b>En translation continue</b> : atteindre la vitesse cible quasi instantanément (&lt; 0,15 s) puis maintenir <b>v constante</b>.",
                "<b>En téléportation</b> : translation instantanée (ou micro-fondu de 60 ms) → intégrale d’accélération perçue nulle.",
                "<b>Proscrire les pentes/escaliers heurtés</b> : lisser le collider de sol en rampe invisible pour éviter les secousses verticales.",
            ]),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="C’est le contre-intuitif n°1 chez les développeurs venant du jeu vidéo classique : les courbes d’accélération "
    "progressives type voiture/inertie rendent les utilisateurs beaucoup plus malades qu’une vitesse quasi binaire.",
)

# Temporal accumulation & habituation plot
p_exp = Plot(0, 60, 0, 55, w=455, h=255, pad=(48, 18, 16, 40), label="Accumulation temporelle et persistance du SSQ")
p_exp.axes(xticks=[0, 15, 30, 45, 60], yticks=[0, 15, 30, 45], xlabel="temps (min)", ylabel="score SSQ moyen", fmt=lambda v: num(v, 0))
p_exp.line([(30, 0), (30, 55)], INK3, 1.4, dash="4 4", step=1)
p_exp.text(29, 50, "retrait casque (30 min)", size=10.5, anchor="end", fill=INK2, step=1)


def ssq_curve(t, s_inf, tau_a, tau_d):
    if t <= 30:
        return s_inf * (1 - math.exp(-t / tau_a))
    s30 = s_inf * (1 - math.exp(-30 / tau_a))
    return s30 * math.exp(-(t - 30) / tau_d)


p_exp.fn(lambda t: ssq_curve(t, 52, 16, 24), RED, 2.6, step=1)
p_exp.fn(lambda t: ssq_curve(t, 28, 18, 20), AMBER, 2.3, dash="6 4", step=2)
p_exp.fn(lambda t: ssq_curve(t, 13, 20, 14), GREEN, 2.5, step=3)

S.section(
    "Accumulation temporelle, habituation et susceptibilité",
    cols(
        stack(
            p_exp.svg(),
            legend([
                (RED, "Jour 1 sans aides (pic 44)", "line"),
                (AMBER, "Jour 4 (habituation)", "line"),
                (GREEN, "Avec vignettage + snap", "line"),
            ]),
        ),
        stack(
            eq("S(t) ≈ S<sub>∞</sub> (1 − e<sup>−t / τ<sub>a</sub></sup>) &nbsp;&nbsp;puis&nbsp;&nbsp; S<sub>post</sub>(Δt) = S(T) e<sup>−Δt / τ<sub>d</sub></sup>"),
            tbl(["Facteur individuel / matériel", "Effet observé en étude utilisateur"], [
                ["Durée d’exposition &gt; 20–30 min", "Croissance quasi monotone des symptômes ; demi-vie τ<sub>d</sub> ≈ 20–30 min après retrait"],
                ["Antécédents migraineux / cinétose", "Susceptibilité initiale 2× à 3× supérieure ; seuil de tolérance bas"],
                ["Écart d’IPD (&gt; 3 mm) ou FoV &gt; 110°", "Hausse marquée du cluster Oculomoteur (IPD) et de la vection (FoV large)"],
                ["Habituation (sessions courtes répétées)", "Baisse de 35–50 % après 4–5 expositions, mais <b>jamais</b> substitut au design"],
            ], cls="dense"),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Insister sur la queue exponentielle après t = 30 min : un participant malade en VR reste souvent nauséeux "
    "20 à 40 minutes après avoir retiré le casque, d’où l’obligation éthique d’arrêter dès les premiers signes.",
)

S.vote(
    "Flux optique et largeur d’architecture",
    "Un joueur avance à v = 3 m/s parallèlement aux murs d’une galerie. L’architecte réduit la demi-largeur D du couloir de 3,0 m à 1,0 m sans changer la vitesse. Comment évolue la vitesse angulaire maximale du flux optique périphérique |θ̇(90°)| ?",
    [
        "Elle est divisée par 3, car les murs sont plus proches",
        "Elle reste identique, car seule la vitesse v du joueur compte",
        "Elle est multipliée par 3 (passant d’environ 57°/s à 172°/s), augmentant fortement la vection",
        "Elle tombe à zéro grâce à la parallaxe binoculaire",
    ],
    "C",
    "D’après |θ̇(α)| = (v / D) sin²α, à α = 90° on a |θ̇| = v / D rad/s : diviser D par 3 triple le flux angulaire "
    "rétinien périphérique (de 1 rad/s ≈ 57,3°/s à 3 rad/s ≈ 171,9°/s).",
    notes="Vote rapide de vérification quantitative avant d’attaquer l’ingénierie des shaders d’atténuation.",
)

# ==============================================================================================
S.chapter("Ingénierie logicielle d’atténuation", "Vignettage radial en shader, rotations discrètes, référentiels stables et plancher 90 Hz")

# Dynamic FoV vignette response curve
p_vig = Plot(0, 4.5, 35, 110, w=455, h=255, pad=(50, 18, 16, 40), label="Ouverture angulaire du vignettage selon la vitesse")
p_vig.axes(xticks=[0, 1, 2, 3, 4], yticks=[40, 60, 80, 100], xlabel="vitesse effective v_eff (m/s)",
           ylabel="FoV ouvert (°)", fmt=lambda v: num(v, 0))


def smoothstep(e0, e1, x):
    u = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return u * u * (3 - 2 * u)


p_vig.fn(lambda v: 104 - (104 - 54) * smoothstep(0.35, 3.2, v), NAVY, 2.8, step=1)
p_vig.fn(lambda v: 104 - (104 - 42) * smoothstep(0.20, 2.4, v), AMBER, 2.3, dash="6 4", step=2)
p_vig.line([(0.35, 35), (0.35, 110)], GREEN, 1.4, dash="3 3", step=1)
p_vig.text(0.45, 43, "zone morte (micro-pas réels)", size=10.5, fill=GREEN, weight=600, step=1)

S.section(
    "Vignettage dynamique du champ visuel",
    cols(
        stack(
            p_vig.svg(),
            legend([
                (NAVY, "Profil standard (104° → 54°)", "line"),
                (AMBER, "Profil confort élevé (104° → 42°)", "line"),
            ]),
        ),
        stack(
            eq("v<sub>eff</sub> = ‖v<sub>stick</sub>‖ + k<sub>ω</sub> |ω<sub>stick</sub>|"),
            eq("R<sub>cible</sub>(v<sub>eff</sub>) = R<sub>max</sub> − ΔR · smoothstep(v<sub>0</sub>, v<sub>1</sub>, v<sub>eff</sub>)"),
            co("key", "Trois détails d’ingénierie décisifs", ul([
                "<b>Zone morte v<sub>0</sub> ≈ 0,35 m/s</b> : ne <em>jamais</em> déclencher le tunnel quand l’utilisateur marche physiquement dans sa pièce (ses otolithes sont déjà cohérents !).",
                "<b>Lissage asymétrique</b> : fermeture rapide (τ<sub>in</sub> = 80 ms) dès le départ au stick, réouverture douce (τ<sub>out</sub> = 350 ms) à l’arrêt.",
                "<b>Bord progressif</b> : dégradé doux de 10–15° ou grille périphérique fixe pour éviter l’effet « judas » claustrophobe.",
            ])),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Insister sur la distinction mouvement physique vs mouvement virtuel : il faut brancher v_eff sur la vitesse "
    "du rig de locomotion virtuelle (joystick), jamais sur la vitesse locale du casque dans le Chaperone !",
)

glsl_vig = """#version 330 core
in vec2 vUV;                    // UV de la passe post-process [0, 1]^2
out vec4 fragColor;
uniform sampler2D uSceneTex;
uniform vec2 uEyeCenter;        // Centre optique projete de l'oeil courant
uniform float uRadius;          // Rayon ouvert lisse (ex. 0.55 -> 0.28)
uniform float uSoftness;        // Largeur du fondu radial (ex. 0.14)
uniform float uAspect;          // Ratio largeur / hauteur du buffer d'oeil

void main() {
    vec4 scene = texture(uSceneTex, vUV);
    vec2 d = (vUV - uEyeCenter) * vec2(uAspect, 1.0);
    float mask = smoothstep(uRadius, uRadius + uSoftness, length(d));
    vec3 cage = vec3(0.04, 0.05, 0.07);   // Gris sombre neutre (evite smearing OLED)
    fragColor = vec4(mix(scene.rgb, cage, mask), 1.0);
}"""

S.section(
    "Shader GLSL de vignettage radial stéréo",
    traced_code(
        glsl_vig,
        "comfort_vignette.frag",
        [
            (4, "<b>uEyeCenter</b> est propre à l’œil gauche ou droit (asymétrie du frustum stéréo) : centrer sur (0.5, 0.5) créerait une rivalité binoculaire !"),
            (11, "Correction du ratio d’aspect du render target par œil pour obtenir un anneau isotrope en degrés visuels."),
            (12, "<b>smoothstep</b> produit une transition Hermite C¹ entre la fovéa intacte (mask = 0) et la périphérie masquée (mask = 1)."),
            (13, "On mélange vers un gris très sombre (4–7 %) plutôt qu’un noir pur 0 % afin d’éviter le <em>black smearing</em> sur dalles OLED."),
        ],
        size="xs",
        lang="glsl",
    ),
    tag="Animé",
    notes="Détail pro très apprécié en entretien ou projet : en rendu stéréo asymétrique, l’axe optique projeté n’est "
    "pas exactement à UV = (0.5, 0.5). Si les deux vignettes ne sont pas alignées sur l’axe optique de chaque œil, "
    "l’utilisateur perçoit deux bords décalés très fatigants.",
)

S.section(
    "Snap Turn, référentiels fixes et verrouillage d’horizon",
    cols(
        cards([
            ("Snap Turn (rotation crantée)", "Pivote le repère par sauts discrets de <b>30° ou 45°</b> (souvent accompagnés "
             "d’un micro-fondu de 60 ms), supprimant le balayage continu des canaux semi-circulaires.", NAVY,
             "Réglage par défaut obligatoire"),
            ("Référentiels stables (Rest Frames)", "Un élément lié au corps — <b>cockpit, visière subtile, arête nasale "
             "virtuelle ou grille au sol</b> — fournit au cerveau un ancrage stationnaire concordant avec l’oreille interne.", GREEN,
             "Réduit le SSQ de 25 à 40 % en véhicule"),
        ], n=1, small=True),
        stack(
            co("def", "Verrouillage d’horizon (Horizon Locking)", "Dans un simulateur de conduite sur terrain bosselé ou "
               "de vol, on dissocie le châssis du véhicule et le repère de la caméra : le véhicule tangue et roule devant "
               "le joueur, mais <b>l’horizon visuel reste horizontal</b>."),
            eq("q<sub>cam</sub> = Yaw(q<sub>véhicule</sub>) · q<sub>tête_locale</sub> &nbsp;&nbsp;(tangage/roulis châssis filtrés)"),
            co("warn", "Le roulis virtuel est le poison n°1", "Une inclinaison en roulis (roll) imposée contredit "
               "directement le vecteur gravité mesuré par les otolithes : malaise quasi immédiat.", tight=True),
        ),
        c="1fr 1.1fr",
    ),
    tag="Cours",
    notes="Exemple concret : dans les jeux de rallye VR (Dirt Rally, Gran Turismo VR), l’option « Lock camera to horizon » "
    "fait la différence entre 3 minutes de jeu et 1 heure confortable.",
)

S.section(
    "Défendre le plancher des 90 Hz : résolution dynamique",
    cols(
        stack(
            lead("À <b>90 Hz</b>, le budget total est de <b>11,11 ms</b> par trame. Si le GPU déborde à 12,5 ms, le "
                 "compositeur bascule brutalement à <b>45 Hz reprojectés</b> (ASW / SpaceWarp), dédoublant les contours en mouvement."),
            tbl(["Charge GPU mesurée", "Échelle de rendu (DRS)", "Fovéation fixe (FFR)", "Cadence obtenue"], [
                ["&lt; 7,8 ms (marge)", "1,15× (supersampling)", "Niveau 1 (léger)", "90 Hz natifs nets"],
                ["7,8 – 9,5 ms (nominal)", "1,00× (natif)", "Niveau 2 (moyen)", "90 Hz natifs stables"],
                ["9,5 – 10,6 ms (alerte)", "0,85× (−28 % pixels)", "Niveau 3 (élevé)", "90 Hz préservés"],
                ["Non régulé (&gt; 11,1 ms)", "1,00× figé", "Désactivée", "Chute à 45 Hz → nausée !"],
            ], cls="dense c", hl_rows=(2,)),
        ),
        stack(
            code("""// Boucle d'asservissement DRS (Unity / OpenXR)
float gpuMs = FrameTimingManager.GetGpuTimer();
if (gpuMs > 9.6f)
    scale = Mathf.Max(0.75f, scale - 0.05f);
else if (gpuMs < 7.5f)
    scale = Mathf.Min(1.15f, scale + 0.02f);
XRSettings.eyeTextureResolutionScale = scale;""", "DynamicResolutionXR.cs", size="xs", lang="csharp"),
            co("tip", "Hystérésis indispensable", "Baisser l’échelle vite (−0,05) dès 9,6 ms mais remonter lentement "
               "(+0,02 sous 7,5 ms) évite tout pompage visuel de netteté.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Une image légèrement plus douce à 0,85× mais verrouillée à 90 Hz constants est infiniment plus confortable "
    "qu’une image ultra-nette qui oscille entre 90 Hz et 45 Hz trois fois par minute.",
)

S.exercise(
    1, "Dimensionner un vignettage lié au flux optique",
    qbox("Un jeu d’exploration VR déplace l’avatar à <b>v = 3,5 m/s</b> dans une ruelle dont les façades sont situées à "
         "<b>D = 1,2 m</b> de part et d’autre du joueur. Sans vignettage, le casque affiche un demi-champ horizontal "
         "périphérique allant jusqu’à <b>α<sub>max</sub> = 52°</b> de chaque côté (et <b>α = 75°</b> en grand FoV).")
    + ul([
        "Calculez la vitesse angulaire du flux optique sur les façades à <b>α = 75°</b> puis à <b>α = 30°</b> avec |θ̇(α)| = (v / D) sin²α (convertir en °/s via 180/π ≈ 57,3).",
        "Quel rayon angulaire maximal α<sub>vig</sub> faut-il conserver ouvert pour plafonner le flux optique des façades à <b>50°/s</b> ?",
    ]),
    corr([
        f"Coefficient de base : (v / D) × (180/π) = (3,5 / 1,2) × 57,296 ≈ <b>{num(math.degrees(3.5 / 1.2), 1)} °/s</b>.",
        f"À <b>α = 75°</b> : sin²(75°) ≈ 0,933 → |θ̇(75°)| ≈ 167,1 × 0,933 = <b>{num(math.degrees(3.5 / 1.2) * (math.sin(math.radians(75))**2), 1)} °/s</b> (vection périphérique massive).",
        f"À <b>α = 30°</b> : sin²(30°) = 0,25 → |θ̇(30°)| ≈ 167,1 × 0,25 = <b>{num(math.degrees(3.5 / 1.2) * 0.25, 1)} °/s</b>.",
        f"Seuil 50°/s : sin²(α<sub>vig</sub>) ≤ 50 / 167,11 = 0,2992 ⇒ sin(α<sub>vig</sub>) ≤ 0,547 ⇒ <b>α<sub>vig</sub> ≈ {num(math.degrees(math.asin(math.sqrt(50 / math.degrees(3.5 / 1.2)))), 1)}°</b> (soit un cône total ouvert d’environ 66°).",
    ], "Flux de 155,9 °/s à 75° contre 41,8 °/s à 30° ; ouvrir un demi-angle α_vig ≈ 33,2° (66° total) plafonne le flux sous 50 °/s."),
    minutes=8,
    notes="Faire remarquer aux étudiants comme la loi en sin²α travaille en notre faveur : réduire le demi-champ de "
    "75° à 33° divise le flux optique maximal par plus de 3 tout en laissant toute la vision centrale/parafovéale libre !",
)

# ==============================================================================================
S.chapter("Mesure psychométrique : le questionnaire SSQ", "Protocole de Kennedy et al. (1993), sous-échelles chevauchantes, profil VR et suivi rapide")

S.section(
    "Architecture du Simulator Sickness Questionnaire (SSQ)",
    cols(
        stack(
            lead("Établi par <b>Kennedy et al. (1993)</b> sur 1 119 expositions en simulateurs navals et aériens, le "
                 "<b>SSQ</b> évalue <b>16 symptômes</b> cotés de <b>0</b> (aucun) à <b>3</b> (sévère), répartis en "
                 "<b>3 groupes chevauchants de 7 items</b>."),
            tbl(["Symptôme (exemples clés sur les 16)", "Nausée (N)", "Oculomoteur (O)", "Désorientation (D)"], [
                ["Inconfort général (General discomfort)", "●", "●", "—"],
                ["Fatigue / Céphalée / Fatigue visuelle", "—", "● (×3)", "—"],
                ["Difficulté de mise au point / Vision floue", "—", "● (×2)", "● (×2)"],
                ["Nausée (Nausea)", "●", "—", "●"],
                ["Éructations / Salivation / Sueurs / Estomac", "● (×4)", "—", "—"],
                ["Vertige / Tête pleine / Étourdissement", "—", "—", "● (×3)"],
            ], cls="dense c"),
        ),
        stack(
            eq("N = Σ<sub>N</sub> × 9,54 &nbsp;&nbsp;|&nbsp;&nbsp; O = Σ<sub>O</sub> × 7,58"),
            eq("D = Σ<sub>D</sub> × 13,92"),
            eq("TS = (Σ<sub>N</sub> + Σ<sub>O</sub> + Σ<sub>D</sub>) × 3,74"),
            co("warn", "Attention aux items partagés !", "Cinq symptômes appartiennent à <b>deux colonnes</b> à la fois : "
               "dans <b>TS</b>, ils comptent donc <b>double</b> via (Σ<sub>N</sub> + Σ<sub>O</sub> + Σ<sub>D</sub>) — "
               "maximum théorique TS = (21 + 21 + 21) × 3,74 = <b>235,62</b>.", tight=True),
        ),
        c="1.22fr 1fr",
    ),
    tag="Cours",
    notes="Insister fortement sur la formule de TS : l’erreur n°1 dans les mémoires et articles juniors consiste à "
    "additionner les 16 items une seule fois et à multiplier par 3,74, ou pire à additionner N + O + D déjà pondérés !",
)

# SSQ profile comparison across environments: Sea/Air vs Flight Sim vs VR Raw vs VR Comfort
cats = ["Nausée (N)", "Oculomoteur (O)", "Désorientation (D)", "Total (TS)"]
prof_sea = [46.0, 22.0, 29.0, 35.0]     # N > D > O (motion/sea)
prof_vr_raw = [38.2, 45.5, 83.5, 59.8]  # sN=4, sO=6, sD=6 -> D >> O > N
prof_vr_ok = [9.5, 15.2, 13.9, 15.0]    # sN=1, sO=2, sD=1

p_ssq = Plot(0, 4.4, 0, 95, w=480, h=265, pad=(48, 16, 18, 42), label="Profils SSQ comparés")
p_ssq.axes(xticks=[], yticks=[0, 20, 40, 60, 80], ylabel="score pondéré SSQ", grid=True, fmt=lambda v: num(v, 0))
p_ssq.line([(0, 20), (4.4, 20)], GREEN, 1.6, dash="5 4", step=1)
p_ssq.text(4.32, 23.5, "cible confort (TS &lt; 20)".replace("&lt;", "<"), size=10.5, anchor="end", fill=GREEN, weight=600, step=1)
for i, cname in enumerate(cats):
    cx = 0.62 + i * 1.04
    p_ssq.text(cx, -8, cname.split(" ")[0], size=11.5, anchor="middle", fill=INK, weight=600)
    p_ssq.rect(cx - 0.34, 0, 0.21, prof_sea[i], AMBER, opacity=0.80, step=1)
    p_ssq.rect(cx - 0.10, 0, 0.21, prof_vr_raw[i], RED, opacity=0.84, step=2)
    p_ssq.rect(cx + 0.14, 0, 0.21, prof_vr_ok[i], NAVY, opacity=0.88, step=3)

S.section(
    "Pourquoi la VR produit un profil D > O > N",
    cols(
        stack(
            p_ssq.svg(clip=False),
            legend([
                (AMBER, "Cinétose marine (N > D > O)", "s"),
                (RED, "VR brute sans aides (D >> O > N)", "s"),
                (NAVY, "VR optimisée (TS = 15,0)", "s"),
            ]),
        ),
        stack(
            co("key", "Signature diagnostique du profil SSQ", ul([
                "<b>Cinétose réelle (mer, auto)</b> : stimulation vestibulaire physique intense → <b>N &gt; D &gt; O</b> (vomissements fréquents).",
                "<b>Simulateur sur écran distant</b> : fatigue d’accommodation et scintillement → <b>O &gt; N &gt; D</b>.",
                "<b>Casque VR (HMD)</b> : vection grand champ sans mouvement otolithique + conflit vergence-accommodation (VAC) → <b>D &gt; O &gt; N</b> (Stanney &amp; Kennedy, 1997).",
            ])),
            co("tip", "Lire les sous-scores pour déboguer", "Un pic isolé sur <b>O</b> oriente vers l’optique (IPD, "
               "UI trop proche &lt; 0,8 m, scintillement) ; un pic massif sur <b>D</b> accuse la locomotion ou la latence VOR.",
               tight=True),
        ),
        c="1.12fr 1fr",
    ),
    tag="Animé",
    notes="Cet enseignement de Stanney & Kennedy est capital en ingénierie : le profil (N, O, D) sert d’outil de "
    "diagnostic technique pour savoir s’il faut corriger les polices/distances UI (O) ou la caméra/locomotion (D).",
)

# Worked calculation step-by-step on an actual raw symptom sheet
S.section(
    "Calcul complet d’un bilan SSQ sur une fiche brute",
    cols(
        stack(
            qbox("<b>Fiche post-session d’un testeur</b> (les 10 autres items valent 0) : Inconfort général = <b>1</b>, "
                 "Fatigue visuelle = <b>2</b>, Difficulté de mise au point = <b>1</b>, Nausée = <b>1</b>, "
                 "Sueurs = <b>1</b>, Vertige = <b>2</b>."),
            tbl(["Item non nul", "Note", "Compte N", "Compte O", "Compte D"], [
                ["Inconfort général", "1", "1", "1", "0"],
                ["Fatigue visuelle", "2", "0", "2", "0"],
                ["Mise au point difficile", "1", "0", "1", "1"],
                ["Nausée", "1", "1", "0", "1"],
                ["Sueurs + Vertige (1 ; 2)", "1 ; 2", "1 + 0", "0 + 0", "0 + 2"],
                ["Sommes brutes (Σ)", "8 (brut)", "Σ_N = 3", "Σ_O = 4", "Σ_D = 4"],
            ], cls="dense c", hl_rows=(5,), steps=[1, 1, 2, 2, 3, 4]),
        ),
        stack(
            corr([
                f"<b>Nausée</b> : N = 3 × 9,54 = <b>{num(3 * 9.54, 2)}</b>.",
                f"<b>Oculomoteur</b> : O = 4 × 7,58 = <b>{num(4 * 7.58, 2)}</b>.",
                f"<b>Désorientation</b> : D = 4 × 13,92 = <b>{num(4 * 13.92, 2)}</b>.",
                f"<b>Score Total</b> : TS = (3 + 4 + 4) × 3,74 = 11 × 3,74 = <b>{num(11 * 3.74, 2)}</b>.",
            ], "TS = 41,14 (et non 8 × 3,74 = 29,92 !) : les 3 items partagés portent la somme pondérée de 8 à 11."),
            co("key", "Grille de décision industrielle", "<b>TS &lt; 15</b> : négligeable · <b>15–20</b> : acceptable · "
               "<b>20–40</b> : préoccupant · <b>&gt; 40</b> : bloquant pour la mise en production.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Faire compter la dernière ligne à voix haute : la somme simple des notes vaut 1+2+1+1+1+2 = 8, mais "
    "Σ_N + Σ_O + Σ_D = 3 + 4 + 4 = 11 car Inconfort général (N,O), Mise au point (O,D) et Nausée (N,D) comptent deux fois.",
)

S.section(
    "Protocole ΔSSQ pré/post et échelles rapides en casque",
    cols(
        stack(
            eq("ΔSSQ = SSQ<sub>post</sub> − SSQ<sub>pré</sub>"),
            co("def", "Pourquoi mesurer une ligne de base (baseline) ?", "Un participant fatigué après 6 h d’écran peut "
               "entrer au laboratoire avec <b>Fatigue = 1</b> et <b>Céphalée = 1</b> (soit O<sub>pré</sub> = 15,2 avant "
               "même d’allumer le casque !). Calculer <b>ΔSSQ</b> isole l’effet propre de l’exposition XR."),
            co("warn", "Biais d’amorçage (priming)", "Faire remplir 16 symptômes avant l’essai peut sensibiliser le "
               "participant : en étude contrebalancée, on filtre à l’inclusion (sommeil, absence de migraine) ou on "
               "compare les groupes post-exposition.", tight=True),
        ),
        stack(
            tbl(["Instrument", "Items &amp; durée", "Usage recommandé"], [
                ["SSQ (Kennedy, 1993)", "16 items · 2–3 min", "Bilan complet hors casque post-session"],
                ["CSQ-VR (Kourtesis, 2019)", "6 items · 45 s", "Conçu spécifiquement pour la VR (N, O, V)"],
                ["FMS (Keshavarz, 2011)", "1 note orale 0–20 · 3 s", "Suivi continu toutes les 2 min en casque"],
                ["MISC (Misery Scale)", "1 échelle 0–10 · 5 s", "Critère d’arrêt éthique immédiat (stop à ≥ 6)"],
            ], cls="dense"),
            co("tip", "Combiner FMS + SSQ", "Interroger le <b>FMS (0–20)</b> oralement toutes les 2 minutes capture la "
               "dynamique temporelle sans casser l’immersion, puis le <b>SSQ</b> final détaille les sous-échelles.",
               tight=True),
        ),
        c="1fr 1.12fr",
    ),
    tag="Cours",
    notes="Le critère d’arrêt éthique (MISC ≥ 6 ou FMS ≥ 12) doit obligatoirement figurer dans les dossiers soumis "
    "aux comités d’éthique (CER / IRB) pour toute expérience de locomotion VR.",
)

S.vote(
    "Piège classique du score SSQ Total",
    "Un participant coche uniquement deux symptômes sur sa fiche SSQ : « Nausée » = 2 (présent dans N et D) et « Vision floue » = 1 (présent dans O et D). Quelle est la valeur exacte du score Total TS ?",
    [
        "TS = (2 + 1) × 3,74 = 11,22",
        "TS = (2 + 1 + 3) × 3,74 = 6 × 3,74 = 22,44",
        "TS = 2 × 9,54 + 1 × 7,58 + 3 × 13,92 = 68,42",
        "TS = (2 + 1) / 16 × 100 = 18,75",
    ],
    "B",
    "On calcule d’abord les sommes de chaque colonne : Σ_N = 2, Σ_O = 1, et Σ_D = 2 + 1 = 3. Le score Total vaut "
    "TS = (Σ_N + Σ_O + Σ_D) × 3,74 = (2 + 1 + 3) × 3,74 = 22,44 (jamais la somme des scores déjà pondérés !).",
)

S.exercise(
    2, "Calculer et diagnostiquer deux profils ΔSSQ",
    qbox("Deux prototypes d’une application de visite muséale VR sont évalués sur deux groupes appariés (ligne de base "
         "SSQ<sub>pré</sub> = 0). Moyennes des sommes brutes post-session (15 min) :<br>"
         "• <b>Prototype A</b> : Σ<sub>N</sub> = 0,8 · Σ<sub>O</sub> = 4,5 · Σ<sub>D</sub> = 1,8.<br>"
         "• <b>Prototype B</b> : Σ<sub>N</sub> = 3,2 · Σ<sub>O</sub> = 2,0 · Σ<sub>D</sub> = 5,0.")
    + ul([
        "Calculez les scores pondérés (N, O, D) et le score Total TS pour A et pour B.",
        "Identifiez la cause technique la plus probable sur le Prototype A (où O domine nettement) et sur le Prototype B (où D et N explosent).",
    ]),
    corr([
        f"<b>Prototype A</b> : N = 0,8 × 9,54 = <b>{num(0.8*9.54, 1)}</b> ; O = 4,5 × 7,58 = <b>{num(4.5*7.58, 1)}</b> ; "
        f"D = 1,8 × 13,92 = <b>{num(1.8*13.92, 1)}</b> ; TS = (0,8 + 4,5 + 1,8) × 3,74 = 7,1 × 3,74 = <b>{num(7.1*3.74, 1)}</b>.",
        f"<b>Prototype B</b> : N = 3,2 × 9,54 = <b>{num(3.2*9.54, 1)}</b> ; O = 2,0 × 7,58 = <b>{num(2.0*7.58, 1)}</b> ; "
        f"D = 5,0 × 13,92 = <b>{num(5.0*13.92, 1)}</b> ; TS = (3,2 + 2,0 + 5,0) × 3,74 = 10,2 × 3,74 = <b>{num(10.2*3.74, 1)}</b>.",
        "<b>Diagnostic A (O = 34,1 dominant)</b> : fatigue oculomotrice → cartels explicatifs placés trop près (&lt; 0,7 m, fort conflit VAC), police trop petite/scintillante sans mipmaps ou mauvais réglage IPD.",
        "<b>Diagnostic B (D = 69,6 et N = 30,5)</b> : conflit visuo-vestibulaire massif → rotation lisse au stick, déplacement continu rapide sans vignettage ou chutes de cadence sous 90 Hz.",
    ], "Proto A : TS = 26,6 (problème optique/UI : O = 34,1) · Proto B : TS = 38,1 (problème locomotion/cadence : D = 69,6)."),
    minutes=10,
)

# ==============================================================================================
S.chapter("Accessibilité (W3C XAUR), biométrie 6 DoF et éthique", "Conception inclusive, ré-identification cinématique, Privacy-by-Design et sûreté physique")

S.section(
    "Ingénierie de l’accessibilité XR : le référentiel W3C XAUR",
    cols(
        stack(
            lead("Contrairement au Web 2D où le navigateur adapte le DOM, un moteur 3D qui lie directement les actions "
                 "à la posture physique exclut immédiatement les utilisateurs en fauteuil, fatigables ou à mobilité réduite."),
            tbl(["Axe W3C XAUR", "Obstacle fréquent en VR", "Solution d’ingénierie"], [
                ["Posture &amp; taille", "Interrupteur à 1,75 m inaccessible assis", "Offset vertical calibrable Δy + parité assis/debout"],
                ["Portée motrice", "Objet au sol exigeant de s’accroupir", "Saisie distante par rayon (<em>distance grab</em>) aimanté"],
                ["Endurance", "Maintenir Grip serré pendant 10 min", "Option bascule (<em>toggle grip</em>) sans maintien"],
                ["Orientation 360°", "Indice critique derrière le fauteuil", "Snap turn au stick + rotation virtuelle assistée"],
            ], cls="dense"),
        ),
        stack(
            co("def", "Le standard W3C XAUR", "Les <em>XR Accessibility User Requirements</em> (W3C WAI) étendent les "
               "principes WCAG (Perceptible, Utilisable, Compréhensible, Robuste) aux environnements immersifs 6 DoF."),
            eq("y<sub>cam_virt</sub> = y<sub>capteur</sub> + (h<sub>cible</sub> − h<sub>neutre_mesurée</sub>)"),
            co("tip", "Tester assis sur une chaise fixe", "Une règle simple en studio : chaque niveau doit être "
               "100 % terminable <b>assis sur une chaise non pivotante avec une seule manette</b>.", tight=True),
        ),
        c="1.18fr 1fr",
    ),
    tag="Cours",
    notes="La formule d’offset de hauteur (Eye-Height Offset) est triviale à coder (3 lignes sur le Camera Offset "
    "d’OpenXR), mais change radicalement l’accès pour un utilisateur en fauteuil roulant ou un enfant.",
)

S.section(
    "Contrôles à une main et sous-titres spatialisés 3D",
    cols(
        stack(
            co("key", "Remappage OpenXR et jeu à une main", ul([
                "<b>Action Sets OpenXR</b> : lier la logique métier à des actions abstraites (<code>/actions/main/grab</code>) jamais à un bouton matériel codé en dur.",
                "<b>Mode une main</b> : permettre de combiner déplacement + visée + interaction sur un seul contrôleur (ou <em>gaze-and-pinch</em> sans manette).",
                "<b>Tolérance motrice</b> : filtrer le tremblement des rayons pointeurs (filtre 1€) et élargir les colliders angulaires (&ge; 3°).",
            ])),
        ),
        stack(
            co("def", "Sous-titres spatialisés (Spatial Captions)", ul([
                "<b>Profondeur verrouillée (1,5 à 2,2 m)</b> : ne jamais coller les sous-titres à 30 cm du nez dans le HUD (fatigue VAC sévère et nausée !).",
                "<b>Suivi souple (lazy-follow)</b> : le cartouche suit le regard avec un léger amortissement et ne traverse jamais la géométrie (shader Z-test ajusté + fond sombre à contraste ≥ 7:1).",
                "<b>Guidage directionnel</b> : flèche latérale + nom coloré (palette Okabe-Ito compatible daltonisme) désignant le locuteur hors champ, doublés d’un retour haptique.",
            ])),
        ),
        c="1fr 1.08fr",
    ),
    tag="Cours",
    notes="Les sous-titres collés à l’écran en VR sont l’une des pires erreurs UX : comme la scène derrière est à 5 m "
    "et le texte rendu à une disparité de 0,4 m, l’utilisateur louche en permanence ou voit le texte dédoublé.",
)

S.exercise(
    3, "Mettre en conformité W3C XAUR un poste de formation VR",
    qbox("Un module VR forme des techniciens au diagnostic d’une armoire électrique : l’apprenant doit s’accroupir "
         "à 0,35 m du sol, maintenir la gâchette droite pressée pour tenir le multimètre tout en appuyant de la main "
         "gauche sur un disjoncteur à 1,85 m, et distinguer une LED rouge d’une LED verte au bip sonore.")
    + ul([
        "Relevez <b>4 barrières d’accessibilité</b> distinctes (posturale, bimanuelle/endurance, visuelle, auditive).",
        "Spécifiez pour chacune une modification concrète conforme au référentiel W3C XAUR sans dénaturer l’objectif pédagogique.",
    ]),
    corr([
        "<b>1. Posture &amp; portée verticale (0,35 m à 1,85 m)</b> : ajouter un recalage de hauteur assis/debout, un réglage virtuel d’élévation (monte/baisse la scène au stick) et la saisie à distance par rayon.",
        "<b>2. Saisie bimanuelle maintenue</b> : activer le <b>toggle-grip</b> pour le multimètre + un support aimanté virtuel sur l’armoire permettant de poser/clipser la sonde et d’opérer à une seule main.",
        "<b>3. Codage rouge/vert exclusif (deutéranopie/protanopie)</b> : différencier les voyants par <b>forme/icône</b> (▲ défaut / ● OK), motif clignotant et étiquette textuelle contrastée.",
        "<b>4. Bip sonore seul (surdité / atelier bruyant)</b> : doubler le bip par un indicateur visuel spatialisé (sous-titre « Continuité OK ») et une impulsion haptique sur la manette.",
    ], "Offset hauteur + distance grab · Toggle-grip + porte-sonde · Formes/icônes anti-daltonisme · Redondance visuelle + haptique."),
    minutes=8,
)

# Nair et al. (2023) re-identification curve across 50,000 users
p_priv = Plot(0, 120, 0, 102, w=455, h=255, pad=(48, 18, 16, 40), label="Taux de ré-identification biométrique 6 DoF")
p_priv.axes(xticks=[0, 20, 40, 60, 80, 100, 120], yticks=[0, 25, 50, 75, 100],
            xlabel="durée de télémétrie 6 DoF (s)", ylabel="identification (%)", fmt=lambda v: num(v, 0))
p_priv.fn(lambda t: 94.3 * (1 - math.exp(-t / 24.0)), RED, 2.7, step=1)
p_priv.fn(lambda t: 62.0 * (1 - math.exp(-t / 18.0)), AMBER, 2.2, dash="6 4", step=2)
p_priv.fn(lambda t: 14.0 * (1 - math.exp(-t / 30.0)), GREEN, 2.4, step=3)
p_priv.dots([(100, 94.3 * (1 - math.exp(-100 / 24.0)))], RED, r=5.5, step=1)
p_priv.text(96, 86, "94 % sur 50 000 sujets !", size=11, anchor="end", fill=RED, weight=700, step=1)

S.section(
    "Biométrie comportementale : ré-identification en 100 secondes",
    cols(
        stack(
            p_priv.svg(),
            legend([
                (RED, "Flux 6 DoF brut tête + mains (Nair et al., 2023)", "line"),
                (AMBER, "Proportions statiques seules", "line"),
                (GREEN, "Après normalisation + bruit cinématique", "line"),
            ]),
        ),
        stack(
            co("warn", "L’étude Nair et al. (USENIX Security, 2023)", "Sur plus de <b>50 000 utilisateurs VR</b> (Beat "
               "Saber), <b>100 secondes</b> de simples coordonnées <code>(x, y, z, q)</code> de la tête et des mains — "
               "sans caméra, ni micro, ni identifiant — suffisent à ré-identifier un individu à <b>&gt; 94 %</b> !"),
            ul([
                "<b>Signature anthropométrique</b> : hauteur sol-yeux, envergure maximale des bras, écart interpupillaire (IPD), asymétrie gauche/droite.",
                "<b>Signature cinématique</b> : distributions de vitesses angulaires, spectre de micro-tremblement postural, temps de réaction visuo-moteur.",
                "<b>Statut juridique (RGPD art. 4 &amp; 9)</b> : la télémétrie 6 DoF brute n’est <em>pas</em> anonyme ; c’est une donnée personnelle à potentiel biométrique.",
            ]),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Ce résultat scientifique surprend toujours les ingénieurs : retirer le nom et l’adresse IP d’un fichier CSV "
    "de trajectoires 6 DoF est de la pseudonymisation, absolument pas de l’anonymisation !",
)

S.section(
    "Suivi oculaire, pupillométrie et maillage SLAM du domicile",
    cols(
        cards([
            ("Suivi oculaire & pupillométrie", "Au-delà du point regardé (préférences, lecture), le diamètre pupillaire "
             "et les microsaccades sont modulés par le système nerveux autonome : ils trahissent la <b>charge cognitive</b>, "
             "la fatigue, l’état émotionnel et certains <b>marqueurs neurologiques</b>.", VIOLET,
             "Inférences involontaires non conscientes"),
            ("Maillage SLAM & scène mixte", "En MR, le casque reconstruit le plan 3D du salon et étiquette les meubles "
             "(<code>LIT</code>, <code>ÉCRAN</code>, <code>BERCEAU</code>) : exporter ce graphe révèle la surface du "
             "logement, le niveau de vie et la composition du foyer.", AMBER,
             "Géométrie intime de l’habitat"),
        ], n=1, small=True),
        co("key", "Le principe d’abstraction des APIs (OpenXR / WebXR)", ul([
            "L’application ne reçoit <b>jamais</b> le flux vidéo infrarouge des yeux ni les images brutes des caméras SLAM sans permission système critique.",
            "Préférer les primitives haut niveau : <b>événement de sélection</b> (<code>select</code>) plutôt que rayon oculaire continu à 120 Hz ; <b>plan d’appui abstrait</b> plutôt que scan complet de la pièce.",
            "Interdire toute transmission réseau de télémétrie oculaire ou de maillage domestique vers des régies tierces.",
        ])),
        c="1.05fr 1fr",
    ),
    tag="Cours",
)

anon_py = """import numpy as np

def sanitize_6dof_trace(pos_xyz, dt_in=1/90, eps_noise=0.012):
    # 1. Estimation hauteur debout (95e centile de y) et origine locale
    h_user = np.percentile(pos_xyz[:, 1], 95)
    origin = np.array([pos_xyz[0, 0], 0.0, pos_xyz[0, 2]])
    # 2. Normalisation anthropometrique (efface la taille exacte du sujet)
    normed = (pos_xyz - origin) / max(h_user, 1.2)
    # 3. Sous-echantillonnage 90 Hz -> 15 Hz (coupe le spectre de tremblement > 7.5 Hz)
    sub = normed[::int(round((1 / 15) / dt_in))].copy()
    # 4. Bruit laplacien calibre (confidentialite differentielle cinematique)
    rng = np.random.default_rng(42)
    return sub + rng.laplace(0.0, eps_noise, size=sub.shape)"""

S.section(
    "Défenses Privacy-by-Design et anonymisation cinématique",
    cols(
        stack(
            code(anon_py, "anonymize_6dof.py", size="xs", lang="python"),
            caption("Pipeline type (esprit MetaGuard / Nair et al.) : normalisation par la stature, décimation à 15 Hz "
                    "et injection d’un bruit laplacien préservant la trajectoire macroscopique."),
        ),
        stack(
            co("key", "Quatre garde-fous d’architecture", ul([
                "<b>Inférence locale (On-Device)</b> : exécuter suivi des mains, détection d’attention et filtrage sur le SoC du casque.",
                "<b>Normalisation anthropométrique</b> : adimensionner positions et envergure par la taille du sujet avant export analytique.",
                "<b>Décimation spectrale</b> : passer de 90 Hz à 10–15 Hz supprime les micro-tremblements biométriques tout en conservant le chemin de navigation.",
                "<b>Consentement granulaire &amp; rétention</b> : dissocier le jeu du recueil scientifique, chiffrer au repos et purger les traces brutes.",
            ])),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Faire le pont avec la séance 11 : à 15–20 Hz normalisés, on calcule encore parfaitement la longueur, la "
    "tortuosité, le DTW et les clusters de navigation, tout en réduisant drastiquement le risque de ré-identification !",
)

S.section(
    "Sécurité physique prédictive et éthique psychologique",
    cols(
        stack(
            lead("Une barrière virtuelle (<b>Guardian / Chaperone</b>) purement statique échoue si l’utilisateur tend "
                 "le bras rapidement : l’alerte doit anticiper la distance parcourue pendant le temps de réaction humain."),
            eq("d<sub>alerte</sub> = d<sub>marge</sub> + v<sub>⊥</sub> · τ<sub>réaction</sub> + <sup>v<sub>⊥</sub>²</sup>⁄<sub>2 a<sub>frein</sub></sub>"),
            co("ex", "Fente avant à v<sub>⊥</sub> = 2,2 m/s", "Avec τ<sub>réaction</sub> = 0,25 s, a<sub>frein</sub> = 6 m/s² "
               "et d<sub>marge</sub> = 0,25 m, la grille doit s’afficher dès <b>0,25 + 0,55 + 0,40 = 1,20 m</b> du mur réel !",
               tight=True),
        ),
        stack(
            co("warn", "Risques physiques &amp; psychologiques à maîtriser", ul([
                "<b>Passthrough VST trompeur</b> : la latence caméra (~12–35 ms) et le champ réduit rendent dangereux escaliers, objets tranchants et déplacements extérieurs.",
                "<b>Incarnation &amp; effet Proteus</b> : en VR sociale, une intrusion à &lt; 0,4 m de l’avatar est vécue viscéralement → activer par défaut une <b>bulle personnelle</b> estompant les avatars intrusifs.",
                "<b>Hyper-réalisme émotionnel</b> : éviter les <em>jump scares</em> non annoncés (chutes réelles !) et les simulations traumatiques sans encadrement clinique.",
            ])),
        ),
        c="1.05fr 1.05fr",
    ),
    tag="Cours",
    notes="Mentionner que les grands stores XR (Meta Horizon, SteamVR, Apple VisionOS) imposent désormais dans leur "
    "certification des garde-fous système non contournables sur le Guardian et la bulle personnelle en multijoueur.",
)

S.vote(
    "Architecture respectueuse de la vie privée en suivi oculaire",
    "Une application WebXR collaborative souhaite illuminer le bouton d’interface que l’utilisateur regarde pour faciliter la sélection. Quelle architecture respecte le principe de Privacy-by-Design ?",
    [
        "Envoyer le flux brut des rayons oculaires à 120 Hz au serveur cloud pour qu’il teste les collisions UI",
        "Diffuser les images infrarouges des pupilles aux autres participants de la salle virtuelle",
        "Déléguer le survol et l’événement discret de sélection au runtime local du casque sans jamais transmettre le vecteur regard sur le réseau",
        "Stocker l’historique des diamètres pupillaires dans un cookie analytique publicitaire",
    ],
    "C",
    "C’est exactement le modèle adopté par visionOS et WebXR : le système d’exploitation gère localement le survol "
    "(hover) oculaire et ne transmet à l’application (et a fortiori au serveur) que l’événement discret d’activation.",
)

S.exercise(
    4, "Dimensionner un Guardian prédictif et un export RGPD",
    qbox("Un jeu de sport VR s’utilise dans un salon de <b>2,4 m × 2,4 m</b> (le joueur au centre est à <b>1,20 m</b> "
         "des murs). Un coup droit rapide projette la main vers le mur à <b>v<sub>⊥</sub> = 3,0 m/s</b> (temps de "
         "réaction visuel τ = 0,22 s, décélération musculaire maximale a = 9,0 m/s², marge de sécurité résiduelle 0,20 m). "
         "L’éditeur veut aussi envoyer des statistiques d’entraînement vers son serveur.")
    + ul([
        "Calculez la distance minimale d<sub>alerte</sub> du mur à laquelle le Guardian doit s’allumer. Un espace de 2,4 m de large permet-il d’autoriser ce geste en déplacement libre ?",
        "Listez <b>3 transformations concrètes</b> à appliquer sur le casque avant tout envoi de statistiques au serveur.",
    ]),
    corr([
        f"Distance de réaction : v<sub>⊥</sub> · τ = 3,0 × 0,22 = <b>{num(3.0 * 0.22, 2)} m</b> ; distance de freinage : v<sub>⊥</sub>² / (2a) = 9,0 / 18,0 = <b>0,50 m</b>.",
        f"Seuil total : d<sub>alerte</sub> = 0,20 + 0,66 + 0,50 = <b>{num(0.20 + 0.66 + 0.50, 2)} m</b> du mur ! Or le centre d’une zone de 2,4 m n’est qu’à <b>1,20 m</b> des murs : il faut donc <b>imposer un mode stationnaire</b> (pieds ancrés au tapis central) et interdire les fentes latérales pour les zones &lt; 3 m × 3 m.",
        "<b>Privacy-by-Design</b> : (1) agréger localement en métriques métier (score, vitesse moyenne par manche) au lieu d’envoyer les poses 90 Hz ; (2) si une trace est requise avec consentement explicite, normaliser par la taille/envergure et décimer à ≤ 15 Hz ; (3) ne jamais exporter le polygone SLAM de la pièce.",
    ], "d_alerte = 1,36 m > 1,20 m disponible → imposer un ancrage stationnaire sous 3×3 m ; agréger/normaliser localement sans maillage SLAM."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Synthèse de la séance",
    cols(
        tbl(["Domaine", "Loi ou repère quantitatif", "Décision d’ingénierie"], [
            ["Conflit &amp; VOR", "ε = s − ŝ(u) · Δθ = |θ̇|·τ<sub>MTP</sub>", "0 caméra forcée · τ<sub>MTP</sub> &lt; 15 ms · 90 Hz constants (DRS)"],
            ["Flux optique", "|θ̇(α)| = (v / D) sin²α", "Vitesse constante · Snap Turn 30–45° · Vignettage stéréo GLSL"],
            ["Mesure SSQ", "TS = (Σ<sub>N</sub> + Σ<sub>O</sub> + Σ<sub>D</sub>) × 3,74", "Viser TS &lt; 20 · Diagnostiquer O (optique/UI) vs D (locomotion)"],
            ["Accessibilité", "Référentiel W3C XAUR", "Offset assis/debout · Toggle-grip 1 main · Sous-titres 3D à 1,8 m"],
            ["Vie privée", "&gt; 94 % ré-identifiés en 100 s", "Traitement local · Normalisation stature + 15 Hz · Guardian prédictif"],
        ], cls="dense"),
        co("key", "Prochaine séance (Séance 11)", "Maintenant que nous savons recueillir des trajectoires 6 DoF de "
           "manière confortable et éthique, nous allons les exploiter scientifiquement : <b>filtrage du signal, "
           "cinématique tête/corps, entropie spatiale, DTW, clustering et IA embarquée</b>."),
        c="1.35fr 0.85fr",
    ),
    tag="Synthèse",
)

S.write()
