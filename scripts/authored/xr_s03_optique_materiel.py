"""XR · Séance 3 : Matériel, optique et technologies d’affichage XR."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Session, caption, cards,
                 co, code, cols, corr, eq, legend, lead, num, qbox, reveal, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s03-materiel-optique-affichage",
    "Matériel, optique et affichage XR",
    "Équation des lentilles, eyebox, Fresnel vs pancake, polarisation, distorsion de Brown-Conrady, dalles micro-OLED, guides d’ondes TIR, OST vs VST et bilan thermique",
    part="Fondements et perception",
)

S.section(
    "Sous le capot optique et matériel d’un casque XR",
    steps_row([
        ("Optique VR", "Lentille mince, eyebox, Fresnel vs pancake polarisé"),
        ("Distorsion", "Brown-Conrady, sur-échantillonnage et aberration chromatique"),
        ("Écrans", "Basse persistance, flou rétinien, LCD / OLED / micro-OLED"),
        ("AR & SoC", "Guides d’ondes TIR (OST), passthrough (VST), bilan thermique"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "appliquer la <b>relation de conjugaison</b> d’une loupe VR et dimensionner champ de vision, <b>eye relief</b> et <b>eyebox</b> ;",
        "tracer le trajet polarisé d’une <b>optique pancake</b> et démontrer sa limite de rendement de 25 % ;",
        "calculer une <b>pré-distorsion en barillet</b> (Brown-Conrady) et écrire son shader GLSL à 3 canaux ;",
        "quantifier le <b>flou rétinien</b> en basse persistance et le bilan lumineux en nits (loi de Talbot-Plateau) ;",
        "calculer l’angle critique de <b>réflexion totale interne (TIR)</b> d’un guide d’ondes AR et comparer OST vs VST.",
    ])),
    notes="Cette séance fait le lien entre optique géométrique, électronique d’affichage et shaders GPU. "
    "Un ingénieur XR qui ignore la lentille et le budget thermique ne comprend pas pourquoi il faut sur-échantillonner "
    "à 1,4× ni pourquoi un casque autonome plafonne autour de 10 W.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Optique VR : loupe, eyebox et champ de vision", "Former une image virtuelle nette à 1,5 m")

# Optical ray diagram SVG: Panel at d_o < f -> Lens -> Virtual image at d_i = -1.5 m, eye relief & eyebox
p = Plot(-5.5, 5.5, -2.6, 2.8, w=760, h=300, pad=(16, 16, 16, 16), label="Schéma optique d'une loupe VR et de l'eyebox")
# Optical axis
p.line([(-5.2, 0), (5.2, 0)], LINE, 1.4, dash="6 4")
# Virtual image (far left, magnified)
p.line([(-4.6, 0), (-4.6, 1.9)], STEEL, 3.0, dash="5 3", arrow=True, step=3)
p.text(-4.6, 2.25, "Image virtuelle (dᵢ ≈ −1,5 m)", size=11.5, anchor="middle", fill=STEEL, weight=600, step=3)
# Display panel at d_o < f
p.line([(-1.2, -1.1), (-1.2, 1.1)], NAVY, 4.0, step=1)
p.line([(-1.2, 0), (-1.2, 0.85)], AMBER, 3.0, arrow=True, step=1)
p.text(-1.2, -1.45, "Dalle (dₒ < f)", size=11.5, anchor="middle", fill=NAVY, weight=600, step=1)
# Thin convex lens at x=1.0
p.line([(1.0, -1.6), (1.0, 1.6)], GREEN, 3.2, step=1)
p.text(1.0, -1.95, "Lentille (f ≈ 40 mm)", size=11.5, anchor="middle", fill=GREEN, weight=600, step=1)
# Rays from object tip (-1.2, 0.85)
p.line([(-1.2, 0.85), (1.0, 0.85), (3.9, 0.0)], RED, 1.8, step=2)
p.line([(-1.2, 0.85), (1.0, 0.0), (3.9, -1.12)], RED, 1.8, step=2)
# Back-traced virtual rays
p.line([(1.0, 0.85), (-4.6, 1.9)], STEEL, 1.3, dash="3 3", step=3)
p.line([(1.0, 0.0), (-4.6, 1.9)], STEEL, 1.3, dash="3 3", step=3)
# Eye & eyebox
p.rect(3.3, -0.65, 0.85, 1.3, VIOLET, opacity=0.16, stroke=VIOLET, step=4)
p.dots([(3.9, 0.0)], INK, r=7, step=4)
p.text(3.75, 1.05, "Eyebox (10–14 mm)", size=11.5, anchor="middle", fill=VIOLET, weight=600, step=4)
p.line([(1.0, -1.2), (3.9, -1.2)], INK2, 1.6, arrow=True, step=4)
p.text(2.45, -1.55, "Eye relief (12–18 mm)", size=11, anchor="middle", fill=INK2, weight=600, step=4)

S.section(
    "La lentille VR fonctionne en loupe",
    stack(
        p.svg(clip=False),
        cols(
            eq("<sup>1</sup>⁄<sub>f</sub> = <sup>1</sup>⁄<sub>d<sub>o</sub></sub> + <sup>1</sup>⁄<sub>d<sub>i</sub></sub> &nbsp;&nbsp;(d<sub>i</sub> < 0)"),
            co("def", "Pourquoi ne pas regarder l’écran nu ?", "L’œil adulte ne peut accommoder en deçà de ~15–25 cm "
               "(<em>punctum proximum</em>). En plaçant la dalle légèrement à l’intérieur de la focale (<b>dₒ < f</b>), "
               "la lentille projette une <b>image virtuelle droite et agrandie</b> à une distance confortable (dᵢ ≈ −1,3 à −2 m)."),
            c="0.95fr 1.35fr",
        ),
    ),
    tag="Animé",
    notes="Rappeler la convention des signes : distance d_i négative = image virtuelle du même côté que l’écran. "
    "Plus f est court, plus le casque est compact, mais plus les aberrations géométriques et chromatiques explosent.",
)

S.section(
    "Champ de vision, eye relief et eyebox",
    cols(
        stack(
            eq("FoV ≈ 2 · arctan( <sup>W<sub>dalle</sub></sup>⁄<sub>2 f</sub> )"),
            co("def", "Trois grandeurs ergonomiques clés", ul([
                "<b>Eye relief</b> (12–18 mm) : distance entre la face arrière de la lentille et la cornée (doit accueillir des lunettes de vue).",
                "<b>Eyebox / pupille de sortie</b> (10–14 mm) : volume 3D dans lequel la pupille peut bouger sans vignettage ni flou.",
                "<b>Sweet spot</b> : zone centrale où la netteté et la correction optique restent optimales.",
            ])),
        ),
        stack(
            co("warn", "Pupil swim (nage pupillaire)", "Quand l’œil pivote dans son orbite, la pupille se déplace de "
               "±4 mm latéralement (le centre de rotation est ~12 mm derrière la cornée). Avec une lentille à forte "
               "distorsion, les lignes droites semblent onduler légèrement lors des rotations oculaires : c’est le "
               "<b>pupil swim</b>."),
            co("tip", "Correction dynamique par eye-tracking", "Les casques équipés de suivi oculaire peuvent adapter "
               "la maille de pré-distorsion en temps réel selon la position exacte de la pupille.", tight=True),
        ),
    ),
    tag="Cours",
)

# Hand calculation: thin lens + FoV
f_mm = 42.0
di_mm = -1500.0
do_mm = 1.0 / (1.0 / f_mm - 1.0 / di_mm)
M_ang = abs(di_mm / do_mm)
w_panel = 56.0
fov_h = 2 * math.degrees(math.atan(w_panel / (2 * f_mm)))

S.section(
    "Dimensionner une optique VR pas à pas",
    cols(
        stack(
            qbox("<b>Cahier des charges :</b> focale f = 42 mm, image virtuelle souhaitée à dᵢ = −1,50 m (−1 500 mm), "
                 "largeur utile de dalle par œil W = 56 mm."),
            tbl(["Grandeur", "Formule", "Valeur"], [
                ["Distance dalle-lentille dₒ", "(1/42 + 1/1500)⁻¹", f"{num(do_mm, 2)} mm"],
                ["Écart sous le foyer f − dₒ", "42,00 − 40,86", f"{num(f_mm - do_mm, 2)} mm"],
                ["Grandissement linéaire |dᵢ/dₒ|", "1500 / 40,86", f"× {num(M_ang, 1)}"],
                ["Champ de vision horizontal", "2·arctan(56 / 84)", f"{num(fov_h, 1)}°"],
            ], cls="c", steps=[1, 2, 3, 4]),
        ),
        stack(
            co("ex", "Sensibilité mécanique extrême", f"Un décalage mécanique de seulement <b>{num(f_mm - do_mm, 2)} mm</b> "
               "déplace l’image virtuelle de 1,5 m à l’infini ! La tolérance d’assemblage d’un bloc optique VR se "
               "mesure en dizaines de micromètres."),
            co("tip", "Taille apparente de l’écran", f"À 1,5 m, une dalle de 5,6 cm grossie ×{num(M_ang, 1)} paraît "
               f"mesurer <b>{num(w_panel * M_ang / 1000, 2)} m de large</b> !", tight=True),
        ),
    ),
    tag="Exécution pas à pas",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Fresnel contre Pancake : la révolution du repliement", "Réduire l’épaisseur au prix de la lumière")

S.section(
    "Lentilles asphériques, de Fresnel et pancake",
    tbl(
        ["Architecture optique", "Épaisseur du bloc", "Rendement lumineux", "Défauts typiques & usage"],
        [
            ["Asphérique simple", "Élevée (~45–60 mm)", "> 90 %", "Lourde, épaisse en bordure, aberration chromatique forte (casques 1ʳᵉ gén.)"],
            ["Lentille de Fresnel", "Moyenne (~40–50 mm)", "~85 %", "Halos lumineux (« god rays ») sur les arêtes concentriques, sweet spot étroit (Quest 2, Vive)"],
            ["Optique Pancake", "Très fine (~18–25 mm)", "~10 – 15 %", "Netteté bord à bord, casque 2× plus fin, mais exige dalle ultra-lumineuse (Quest 3, Vision Pro)"],
        ],
        steps=[1, 2, 3],
    )
    + co("def", "D’où viennent les « god rays » de Fresnel ?", "Une lentille de Fresnel découpe une surface courbe "
         "en anneaux plats concentriques. Les parois quasi verticales entre deux anneaux (<em>draft facets</em>) ne "
         "réfractent pas correctement la lumière : sur un texte blanc sur fond noir, elles diffusent des rayons "
         "parasites en étoile.", tight=True),
    tag="Animé",
)

# Pancake polarization-folding SVG ray diagram
p = Plot(0, 100, 0, 52, w=760, h=290, pad=(12, 12, 12, 12), label="Trajet lumineux plié dans une optique pancake")
# Optical elements
els = [
    (8, "Dalle\n+ Pol. Lin.", NAVY),
    (36, "Lame λ/4\n(QWP 1)", STEEL),
    (56, "Miroir 50/50\n(Half-mirror)", AMBER),
    (74, "Lame λ/4\n(QWP 2)", STEEL),
    (88, "Pol. Réfl.\n(RP)", GREEN),
]
for x, lbl, col in els:
    p.rect(x - 2, 10, 4, 34, col, opacity=0.22, stroke=col)
    ls = lbl.split("\n")
    p.text(x, 6.2, ls[0], size=10.5, anchor="middle", fill=col, weight=600)
    p.text(x, 2.5, ls[1], size=9.5, anchor="middle", fill=INK2)

# Step 1: 100% -> 50% through half-mirror
p.line([(10, 34), (56, 34)], NAVY, 2.8, arrow=True, step=1)
p.text(30, 37.5, "100 % (pol. S)", size=11, anchor="middle", fill=NAVY, weight=600, step=1)
p.line([(56, 34), (86, 34)], AMBER, 2.4, arrow=True, step=1)
p.text(71, 37.5, "50 % (perte 50 %)", size=11, anchor="middle", fill=AMBER, weight=600, step=1)

# Step 2: Reflects off Reflective Polarizer back to Half-Mirror (bounce 1)
p.line([(86, 33), (58, 26)], RED, 2.4, arrow=True, step=2)
p.text(73, 25.5, "Réflexion RP", size=10.5, anchor="middle", fill=RED, weight=600, step=2)

# Step 3: Reflects off Half-Mirror (50% of 50% = 25%), passes QWP2 again -> flips polarization S -> P!
p.line([(58, 25), (86, 18)], GREEN, 2.4, arrow=True, step=3)
p.text(72, 17.5, "25 % (pol. P !)", size=11, anchor="middle", fill=GREEN, weight=600, step=3)

# Step 4: Exits through Reflective Polarizer to the eye
p.line([(90, 18), (99, 18)], GREEN, 3.0, arrow=True, step=4)
p.text(94, 24, "Vers l’œil\n(≤ 25 %)", size=10.5, anchor="middle", fill=GREEN, weight=600, step=4)

S.section(
    "Physique du repliement polarisé (optique pancake)",
    stack(
        p.svg(clip=False),
        cols(
            co("key", "Pourquoi le trajet est-il 3× plus long que le boîtier ?", "La lumière parcourt la cavité "
               "<b>trois fois</b> (aller, retour vers le miroir semi-réfléchissant, puis sortie), ce qui divise par "
               "plus de deux la distance physique entre dalle et œil !"),
            co("warn", "Preuve de la limite de 25 %", "À la première traversée du miroir 50/50, 50 % est perdu. "
               "Lors de la réflexion retour sur ce même miroir, encore 50 % est perdu : <b>0,5 × 0,5 = 25 % maximum "
               "théorique</b> (et ~10–14 % réels avec polariseurs et anti-reflets).", tight=True),
        ),
    ),
    tag="Animé",
    notes="Chaque passage dans la lame quart d’onde (λ/4) convertit linéaire ↔ circulaire ; un aller-retour équivaut "
    "à une lame demi-onde (λ/2) qui fait pivoter la polarisation linéaire de 90° (S → P), permettant enfin au rayon "
    "de traverser le polariseur réfléchissant à la troisième traversée !",
)

S.vote(
    "Efficacité des optiques pancake",
    "Quelle combinaison physique explique pourquoi une optique pancake transmet au mieux 25 % (en pratique ~12 %) de la lumière polarisée issue de la dalle ?",
    [
        "La lumière traverse deux fois un miroir semi-réfléchissant 50/50 (0,5 × 0,5 = 0,25), en plus des pertes des filtres",
        "Les pixels verts sont éteints pour économiser la batterie",
        "La lentille absorbe volontairement les rayons centraux",
        "Le verre bloque 75 % des angles droits",
    ],
    "A",
    "Le miroir 50/50 laisse passer 50 % au premier passage puis ne réfléchit que 50 % du faisceau retourné par le "
    "polariseur réfléchissant, plafonnant le rendement idéal à 25 %.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Distorsion optique et pré-correction GPU", "Brown-Conrady, sur-échantillonnage et aberration chromatique")

# Barrel pre-distortion SVG plot
k1, k2 = -0.24, -0.05
def distort(x, y):
    r2 = x * x + y * y
    f = 1.0 + k1 * r2 + k2 * r2 * r2
    return x * f, y * f

p = Plot(-1.12, 1.12, -1.12, 1.12, w=480, h=340, pad=(36, 14, 14, 34), label="Pré-distorsion en barillet et aberration chromatique")
p.axes(xticks=[-1, -0.5, 0, 0.5, 1], yticks=[-1, -0.5, 0, 0.5, 1], xlabel="x", ylabel="y", grid=False, fmt=lambda v: num(v, 1))
grid_vals = [-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9]
for g in grid_vals:
    p.line([(-0.9, g), (0.9, g)], LINE, 1.2, dash="4 3", step=1)
    p.line([(g, -0.9), (g, 0.9)], LINE, 1.2, dash="4 3", step=1)
for g in grid_vals:
    hpts = [distort(-0.9 + 1.8 * i / 32, g) for i in range(33)]
    vpts = [distort(g, -0.9 + 1.8 * i / 32) for i in range(33)]
    p.line(hpts, NAVY, 1.9, step=2)
    p.line(vpts, NAVY, 1.9, step=2)
cx, cy = 0.9, 0.9
for col, dk in ((RED, -0.025), (GREEN, 0.0), (STEEL, 0.025)):
    r2 = cx * cx + cy * cy
    f = 1.0 + (k1 + dk) * r2 + k2 * r2 * r2
    p.dots([(cx * f, cy * f)], col, r=5.5, step=3)
p.text(0.55, 0.88, "R, G, B décalés", size=11, anchor="end", fill=RED, weight=600, step=3)

S.section(
    "Modèle radial de Brown-Conrady",
    cols(
        stack(p.svg(), legend([(LINE, "rendu linéaire", "line"), (NAVY, "pré-distordu (barillet)", "line")])),
        stack(
            co("def", "Coussinet optique ↔ Barillet logiciel", "Une lentille convergente courte étire les bords "
               "(<b>distorsion en coussinet</b>). Le compositeur pré-déforme donc l’image en sens inverse "
               "(<b>barillet</b>, k₁ < 0) pour que les lignes droites redeviennent droites sur la rétine."),
            eq("r<sub>d</sub> = r · (1 + k<sub>1</sub>r² + k<sub>2</sub>r⁴ + k<sub>3</sub>r⁶)"),
            co("key", "Pourquoi sur-échantillonner à ~1,4× ?", "La pré-distorsion comprime les bords mais "
               "<b>étire le centre</b> lors du ré-échantillonnage optique. Pour garantir un ratio 1:1 pixel rendu / "
               "pixel écran au centre de la fovéa, la cible GPU doit être ~1,35× à 1,5× plus large que la dalle !", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Animé",
)

shader_src = """// Fragment shader de pré-distorsion radiale + aberration chromatique (CA)
uniform sampler2D uEyeBuffer;
uniform vec3 uK1;  // (k1_R, k1_G, k1_B) ex. (-0.255, -0.240, -0.225)
uniform float uK2;
in vec2 vUV;
out vec4 fragColor;

vec2 warp(vec2 uv, float k1) {
    float r2 = dot(uv, uv);
    return uv * (1.0 + k1 * r2 + uK2 * r2 * r2) * 0.5 + 0.5;
}
void main() {
    vec2 centered = vUV * 2.0 - 1.0;
    float r = texture(uEyeBuffer, warp(centered, uK1.r)).r;
    float g = texture(uEyeBuffer, warp(centered, uK1.g)).g;
    float b = texture(uEyeBuffer, warp(centered, uK1.b)).b;
    fragColor = vec4(r, g, b, 1.0);
}"""

S.section(
    "Shader GLSL de pré-distorsion et correction chromatique",
    traced_code(
        shader_src,
        "lens_warp_ca.frag",
        [
            (2, "Trois coefficients k₁ distincts compensent la dispersion de l’indice de réfraction n(λ) entre rouge, vert et bleu."),
            (8, "On évalue r² = dot(uv, uv) sans racine carrée, car le polynôme radial ne contient que des puissances paires."),
            (13, "Trois lectures de texture indépendantes réalignent les franges R, G et B en bord de champ."),
        ],
        lang="glsl",
    ),
    tag="Animé",
    notes="En production, les runtimes OpenXR pré-calculent souvent une grille de sommets (distortion mesh) dont "
    "les attributs UV contiennent directement les coordonnées pré-distordues R, G et B interpolées par le rasteriseur, "
    "ce qui évite d’évaluer le polynôme à chaque pixel.",
)

S.exercise(
    1, "Pré-distorsion radiale et résolution de rendu",
    qbox("Une optique VR est compensée par <b>r_d = r · (1 + k₁r² + k₂r⁴)</b> avec <b>k₁ = −0,22</b> et <b>k₂ = −0,04</b>. "
         "La dalle physique affiche <b>2 000 × 2 000 px</b> par œil et le facteur de sur-échantillonnage central recommandé est <b>1,4×</b> par axe.")
    + ul([
        "Calculez r_d et le taux de contraction r_d / r pour r = 0,20 (centre) et r = 0,90 (périphérie).",
        "Calculez la résolution de rendu GPU par œil et le nombre total de pixels à ombrer pour les deux yeux à 90 Hz (en mégapixels/s).",
    ]),
    corr([
        f"À r = 0,20 : f = 1 − 0,22(0,04) − 0,04(0,0016) = {num(1 - 0.22*0.04 - 0.04*0.0016, 4)} → r_d = <b>{num(0.2*(1 - 0.22*0.04 - 0.04*0.0016), 4)}</b> (99,1 %).",
        f"À r = 0,90 : f = 1 − 0,22(0,81) − 0,04(0,6561) = {num(1 - 0.22*0.81 - 0.04*0.6561, 4)} → r_d = <b>{num(0.9*(1 - 0.22*0.81 - 0.04*0.6561), 4)}</b> (79,6 %).",
        "Résolution rendue par œil : 1,4 × 2 000 = <b>2 800 × 2 800 = 7,84 Mpx</b> par œil (soit <b>15,68 Mpx</b> pour les deux yeux !).",
        "Débit pixel à 90 Hz : 15,68 × 90 ≈ <b>1 411 Mpx/s</b> (1,41 gigapixel/s — presque le double d’un écran 4K à 60 Hz !).",
    ], "r_d(0,2) = 0,198 ; r_d(0,9) = 0,716 ; rendu 2 800×2 800/œil → 1,41 Gpx/s à 90 Hz."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Écrans, basse persistance et bilan lumineux", "Du sample-and-hold au micro-OLED")

# Computed SVG plot: Retinal motion blur (degrees) vs head angular velocity for sample-and-hold vs low persistence
p = Plot(0, 300, 0, 3.6, w=760, h=300, label="Flou de mouvement rétinien selon la vitesse de rotation de la tête")
p.axes(xticks=[0, 50, 100, 150, 200, 250, 300], yticks=[0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
       xlabel="vitesse angulaire de la tête ω (°/s)", ylabel="flou rétinien Δθ (°)", fmt=lambda v: num(v, 1))
p.fn(lambda w: w * (1 / 90.0), RED, 2.8, step=1)
p.text(285, 285 / 90.0 + 0.18, "Sample-and-hold 90 Hz (11,1 ms)", size=11.5, anchor="end", fill=RED, weight=600, step=1)
p.fn(lambda w: w * 0.002, AMBER, 2.4, step=2)
p.text(292, 292 * 0.002 + 0.18, "Basse persistance 2,0 ms", size=11.5, anchor="end", fill=AMBER, weight=600, step=2)
p.fn(lambda w: w * 0.001, GREEN, 2.6, step=3)
p.text(292, 292 * 0.001 - 0.16, "Basse persistance 1,0 ms", size=11.5, anchor="end", fill=GREEN, weight=600, step=3)
p.dots([(200, 200 / 90.0), (200, 200 * 0.0015)], NAVY, r=5, step=3)

S.section(
    "Basse persistance et loi du flou rétinien",
    stack(
        p.svg(),
        cols(
            eq("Δθ<sub>flou</sub> = ω<sub>tête</sub> · τ<sub>illum</sub>"),
            co("def", "Pourquoi flasher l’écran 1 à 2 ms seulement ?", "En suivi visuel d’un objet fixe pendant que "
               "la tête tourne à 200°/s, un écran allumé toute la trame (11,1 ms) traîne l’image sur <b>2,22°</b> "
               "(~40 pixels flous !). En n’illuminant la dalle que <b>1,5 ms</b> (rapport cyclique 13,5 %), le flou "
               "tombe à <b>0,30°</b> : l’image reste cristalline."),
            c="0.9fr 1.35fr",
        ),
    ),
    tag="Animé",
)

S.section(
    "Technologies de dalles : LCD, OLED, micro-OLED, micro-LED",
    tbl(
        ["Technologie", "Densité (PPI)", "Luminance crête", "Forces & contraintes en XR"],
        [
            ["Fast-Switch LCD", "800 – 1 200", "~500 – 1 000 nits", "Rétroéclairage stroboscopique puissant (idéal pancake), économique, noirs gris"],
            ["AMOLED / OLED", "600 – 1 000", "~300 – 600 nits", "Contraste infini, mais risque de « black smear » (transition lentement sortie du noir)"],
            ["Micro-OLED (OLEDoS)", "3 000 – 4 000+", "3 000 – 10 000 nits", "Gravé sur silicium (~1,3″), très haut PPD, cher, exige forte optique courte focale"],
            ["Micro-LED", "5 000+", "> 100 000 nits", "Seule source assez lumineuse pour les lunettes AR extérieures à guides d’ondes (< 1 % rendement)"],
        ],
        cls="dense",
        steps=[1, 2, 3, 4],
    )
    + co("key", "Loi de Talbot-Plateau : le bilan en nits", "La luminance perçue par l’œil vaut "
         "<b>L_œil = L_dalle × D_persistance × η_optique</b>. Avec une optique pancake (η = 12 %) et une basse "
         "persistance (D = 15 %), seule <b>1,8 %</b> de la luminance crête atteint la rétine : pour percevoir "
         "100 nits confortables, la dalle doit émettre <b>~5 500 nits</b> !", tight=True),
    tag="Animé",
)

S.exercise(
    2, "Bilan de luminance et flou rétinien d’un casque pancake",
    qbox("Un casque micro-OLED fonctionne à <b>90 Hz</b> avec une optique pancake de rendement <b>η = 12 %</b>. "
         "On souhaite délivrer <b>L_œil = 120 nits</b> à l’œil tout en limitant le flou rétinien à <b>Δθ ≤ 0,35°</b> "
         "pour une rotation de tête à <b>ω = 200°/s</b>.")
    + ul([
        "Calculez la durée d’illumination maximale τ_max (en ms) et le rapport cyclique D = τ_max / T.",
        "Déduisez la luminance crête minimale L_dalle que la dalle micro-OLED doit fournir.",
    ]),
    corr([
        f"Temps d’illumination max : τ_max = Δθ / ω = 0,35 / 200 = 0,00175 s = <b>1,75 ms</b>.",
        f"À 90 Hz (T = 11,11 ms) : rapport cyclique D = 1,75 / 11,11 = <b>{num(1.75/11.111*100, 1)} %</b>.",
        f"Loi de Talbot-Plateau : L_dalle = L_œil / (D · η) = 120 / (0,1575 × 0,12) = <b>{num(120/(0.1575*0.12), 0)} nits</b>.",
    ], "τ_max = 1,75 ms (D = 15,8 %) ; dalle requise ≈ 6 350 nits."),
    minutes=8,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Optique AR (OST), guides d’ondes et passthrough (VST)", "Superposer le virtuel sur le monde physique")

# Waveguide Total Internal Reflection (TIR) SVG schematic
p = Plot(0, 100, 0, 48, w=760, h=260, pad=(14, 14, 14, 14), label="Guide d'ondes diffractif AR par réflexion totale interne")
# Glass substrate
p.rect(10, 16, 80, 14, STEEL, opacity=0.16, stroke=STEEL)
p.text(50, 33.5, "Substrat verre haut indice (n ≈ 1,7 – 2,0)", size=11.5, anchor="middle", fill=STEEL, weight=600)
# Micro-projector
p.rect(12, 36, 14, 8, NAVY, opacity=0.22, stroke=NAVY, step=1)
p.text(19, 40, "Micro-proj.", size=10.5, anchor="middle", fill=NAVY, weight=600, step=1)
# In-coupling grating
p.rect(15, 29.5, 8, 1.5, AMBER, opacity=0.9, step=1)
p.text(19, 12.5, "Réseau d’entrée", size=10.5, anchor="middle", fill=AMBER, weight=600, step=1)
# TIR bounces inside glass
p.line([(19, 36), (19, 30), (31, 16), (43, 30), (55, 16), (67, 30), (79, 16)], RED, 2.3, step=2)
p.text(43, 22.5, "θ > θc (TIR)", size=11, anchor="middle", fill=RED, weight=600, step=2)
# Out-coupling grating + EPE rays toward eye
p.rect(52, 15, 30, 1.5, GREEN, opacity=0.9, step=3)
p.text(67, 37.5, "Réseau d’extraction (EPE)", size=11, anchor="middle", fill=GREEN, weight=600, step=3)
for x_out in (55, 67, 79):
    p.line([(x_out, 16), (x_out, 5)], GREEN, 2.0, arrow=True, step=3)
p.text(67, 2.0, "Œil (eyebox élargie + lumière réelle transmise)", size=11, anchor="middle", fill=INK, weight=600, step=3)

S.section(
    "Guides d’ondes diffractifs (OST) et réflexion totale interne",
    stack(
        p.svg(clip=False),
        cols(
            eq("sin θ<sub>c</sub> = <sup>n<sub>air</sub></sup>⁄<sub>n<sub>verre</sub></sub> &nbsp;&nbsp;⇒&nbsp;&nbsp; θ<sub>c</sub> = arcsin(1 / n)"),
            co("def", "Principe d’un verre AR mince (1–2 mm)", "Un micro-projecteur dans la branche injecte l’image "
               "via un réseau diffractif au-delà de l’angle critique <b>θc</b> : la lumière rebondit par <b>réflexion "
               "totale interne (TIR)</b> puis est extraite progressivement devant l’œil (<em>Exit Pupil Expansion</em>)."),
            c="1.05fr 1.3fr",
        ),
    ),
    tag="Animé",
    notes="Plus l’indice de réfraction n du substrat est élevé (verre 1,7 → carbure de silicium SiC 2,6 !), plus "
    "l’angle critique θ_c est petit et plus le champ de vision (FoV) transportable dans le guide d’ondes est large.",
)

S.section(
    "Limites des guides d’ondes : FoV, arc-en-ciel et contraste en plein jour",
    cols(
        cards([
            ("Rendement < 1 %", "Les pertes de couplage/extraction laissent passer moins de 1 % de la lumière du "
             "projecteur : d’où le besoin de micro-LED > 100 000 nits.", RED, "Autonomie et thermique"),
            ("Effet arc-en-ciel", "Les réseaux diffractifs dévient différemment R, G et B : la lumière ambiante peut "
             "créer des reflets irisés parasites.", AMBER, "3 couches R/G/B empilées"),
            ("Contraste additif", "En extérieur (~5 000 nits ambiants), un texte virtuel de 500 nits n’a qu’un "
             "contraste de 1,1:1 → nécessite un verre à <b>gradation électrochrome</b>.", NAVY, "C = (L_virt + T·L_amb) / (T·L_amb)"),
        ], n=1, small=True),
        tbl(["Combineur OST", "Épaisseur", "FoV typique", "Rendement"], [
            ["Birdbath (miroir courbe)", "Épais (15–25 mm)", "45° – 55°", "~15 – 25 %"],
            ["Prisme freeform", "Moyen (8–12 mm)", "35° – 50°", "~20 – 40 %"],
            ["Guide d’ondes diffractif (SRG)", "Très fin (1–2 mm)", "30° – 55°", "0,5 – 2 %"],
            ["Guide d’ondes réflectif (Lumus)", "Fin (2–3 mm)", "40° – 55°", "5 – 15 %"],
        ], cls="dense", steps=[1, 2, 3, 4]),
    ),
    tag="Animé",
)

S.section(
    "Optical See-Through (OST) contre Video See-Through (VST)",
    tbl(
        ["Critère d’ingénierie", "OST (lunettes transparentes)", "VST (casque passthrough)"],
        [
            ["Latence sur le monde réel", "0 ms (lumière naturelle directe)", "10 à 18 ms (caméra → ISP → reprojection → écran)"],
            ["Champ de vision AR", "Étroit (30° – 55°)", "Large (95° – 115°, identique à la VR)"],
            ["Occlusion & affichage du noir", "Optique additive : impossible sans pixel dimming", "Parfaite pixel par pixel via z-buffer & profondeur"],
            ["Erreur de parallaxe caméras", "Aucune (yeux directs)", "Décalage caméra/pupille corrigé par reprojection 3D (warping possible sur mains proches)"],
            ["Sécurité en cas de panne", "Vision réelle préservée", "Cécité immédiate (écran noir)"],
            ["Exemples représentatifs", "HoloLens 2, Magic Leap 2, lunettes AR", "Apple Vision Pro, Meta Quest 3, Varjo XR-4"],
        ],
        cls="dense",
        steps=[1, 2, 3, 4, 5, 6],
    ),
    tag="Animé",
)

S.exercise(
    3, "Angle critique TIR et contraste d’une lunette AR en extérieur",
    qbox("Un guide d’ondes AR utilise un verre d’indice <b>n = 1,75</b> (air : n₀ = 1,00) avec une transmission "
         "ambiante <b>T = 80 %</b>. L’image virtuelle délivre <b>L_virt = 600 nits</b> à l’œil.")
    + ul([
        "Calculez l’angle critique θc de réflexion totale interne dans le verre.",
        "Calculez le rapport de contraste C = (L_virt + T·L_amb) / (T·L_amb) en bureau (L_amb = 150 nits) puis en plein soleil (L_amb = 4 000 nits).",
        "Quel taux de transmission T′ d’un filtre électrochrome faudrait-il pour retrouver un contraste C ≥ 2,5 en plein soleil ?",
    ]),
    corr([
        f"Angle critique : θc = arcsin(1 / 1,75) = <b>{num(math.degrees(math.asin(1/1.75)), 1)}°</b>.",
        f"En bureau (L_amb = 150) : T·L_amb = 120 nits → C = (600 + 120) / 120 = <b>6,0 : 1</b> (très lisible).",
        f"En plein soleil (L_amb = 4 000) : T·L_amb = 3 200 nits → C = (600 + 3200) / 3200 = <b>{num(3800/3200, 2)} : 1</b> (quasi illisible !).",
        "Pour C ≥ 2,5 : 1 + 600 / (T′·4000) ≥ 2,5 ⇒ 600 / (4000·T′) ≥ 1,5 ⇒ <b>T′ ≤ 10 %</b> (verre teinté électrochrome sombre).",
    ], "θc = 34,8° ; bureau C = 6,0 ; soleil C = 1,19 ; filtre électrochrome T′ ≤ 10 % requis."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Architecture SoC autonome et budget thermique", "Faire tenir la XR dans 10 watts sur le visage")

# Power budget breakdown plot (10.5 W total standalone headset)
power_items = [
    ("SoC GPU + CPU", 4.2, NAVY),
    ("Écrans + rétroécl.", 2.6, AMBER),
    ("Caméras SLAM + DSP", 1.8, GREEN),
    ("Mémoire LPDDR5", 1.0, STEEL),
    ("Wi-Fi / Audio / Misc", 0.9, VIOLET),
]
p = Plot(0, 11.5, 0, 8, w=760, h=220, pad=(20, 20, 16, 42), label="Répartition de la puissance d'un casque XR autonome (~10,5 W)")
p.axes(xticks=[0, 2, 4, 6, 8, 10], yticks=[], xlabel="puissance consommée (W)", grid=True, fmt=lambda v: num(v, 0))
x = 0.0
for idx, (lbl, w_val, col) in enumerate(power_items, 1):
    p.rect(x, 2.5, w_val, 3.0, col, opacity=0.85, step=idx)
    p.text(x + w_val / 2, 4.0, f"{num(w_val, 1)} W", size=11, anchor="middle", fill="#FFFFFF", weight=600, step=idx)
    p.text(x + w_val / 2, 6.6 if idx % 2 else 1.2, lbl, size=10.5, anchor="middle", fill=col, weight=600, step=idx)
    x += w_val

S.section(
    "Le mur thermique des 10 watts sur casque autonome",
    stack(
        p.svg(clip=False),
        cols(
            co("warn", "Pourquoi pas un GPU de 300 W ?", "La peau humaine tolère mal une température de surface "
               "> 42 °C. Un casque autonome dissipe au total <b>8 à 12 W</b> avec un micro-ventilateur silencieux "
               "— soit <b>30 fois moins</b> qu’une carte graphique PC !"),
            co("def", "Autonomie et batterie", "Avec une batterie embarquée typique de <b>18 à 20 Wh</b> (~70–90 g) "
               "et une consommation moyenne de 10,5 W, l’autonomie pratique est d’environ <b>1 h 45 à 2 h</b> "
               "(ou déportée à la ceinture pour alléger la tête).", tight=True),
        ),
    ),
    tag="Animé",
)

S.section(
    "Architectures de calcul : autonome, PC-VR et split-rendering",
    cards([
        ("Autonome (Standalone)", "SoC ARM + GPU tile-based + NPU/DSP SLAM dédiés. Zéro câble, déploiement "
         "immédiat, mais budget GPU/VRAM strict (~10 W).", GREEN, "Quest 3, Pico 4 Ultra"),
        ("PC-VR (DisplayPort / Wi-Fi 6E)", "Rendu sur GPU de bureau (250–450 W). Fidélité maximale pour "
         "simulateurs et laboratoires ; en sans-fil, encodage AV1/HEVC + ATW local (~15–25 ms).", NAVY, "SteamVR, Varjo, Air Link"),
        ("Split / Cloud XR", "Rendu lourd sur serveur edge, streaming vidéo + carte de profondeur, reprojection "
         "locale sur le casque pour masquer la gigue réseau.", VIOLET, "NVIDIA CloudXR, 5G privée"),
    ], n=3),
    tag="Cours",
)

S.vote(
    "Flou de mouvement et persistance",
    "Vous portez un casque VR à 90 Hz. Lorsque vous tournez rapidement la tête, les textes nets deviennent flous et bavent horizontalement. Quelle cause matérielle est la plus directe ?",
    [
        "La persistance d’illumination de l’écran est trop longue (mode sample-and-hold au lieu de basse persistance ~1,5 ms)",
        "Le champ de vision est trop étroit",
        "L’IPD est réglé à 63 mm",
        "Les lentilles pancake ont un rendement trop élevé",
    ],
    "A",
    "En sample-and-hold (11,1 ms allumé), l’œil qui poursuit un objet fixe fait glisser l’image statique de la "
    "dalle sur la rétine pendant toute la durée de la trame.",
)

S.vote(
    "Optique additive OST",
    "Pourquoi des lunettes AR à guide d’ondes classique (OST) ne peuvent-elles pas rendre un objet virtuel parfaitement noir et opaque devant un mur blanc éclairé ?",
    [
        "Parce que le noir n’existe pas dans le format RGB",
        "Parce que le guide d’ondes est additif : envoyer (0, 0, 0) n’ajoute aucun photon mais n’absorbe pas la lumière du mur derrière",
        "Parce que l’angle critique TIR bloque la couleur noire",
        "Parce que le GPU mobile ne supporte pas le noir",
    ],
    "B",
    "Il faut une couche supplémentaire de gradation locale (pixel dimming / LCD occultant) pour bloquer la lumière "
    "réelle derrière un objet virtuel sombre.",
)

S.exercise(
    4, "Arbitrer une architecture matérielle complète",
    qbox("Sélectionnez et justifiez l’architecture matérielle complète (<b>OST guide d’ondes</b>, <b>VST autonome</b> "
         "ou <b>PC-VR Wi-Fi 6E</b>) pour trois déploiements :")
    + ul([
        "1. Maintenance de turbines aéronautiques pendant 4 h dans un hangar éclairé, sécurité physique critique si batterie vide.",
        "2. Showroom automobile : poser une carrosserie virtuelle noire brillante opaque au milieu d’un hall réel, sans câble.",
        "3. Expérience de neurosciences en salle 6 m × 6 m exigeant un rendu photoréaliste complexe à 120 Hz constants.",
    ]),
    corr([
        "<b>1. Maintenance 4 h / sécurité</b> : <b>OST à guide d’ondes</b> (+ batterie ceinture) — vision réelle conservée à 0 ms même en cas de panne, poids réduit pour port prolongé.",
        "<b>2. Carrosserie noire opaque en hall réel</b> : <b>VST autonome</b> — seul le passthrough vidéo offre l’occlusion pixel par pixel et le noir profond (impossible en OST additif), sans câble.",
        "<b>3. Neurosciences 6×6 m, photoréaliste 120 Hz</b> : <b>PC-VR sans fil (Wi-Fi 6E / 60 GHz dédié)</b> — puissance GPU de bureau (300+ W) combinée à la liberté de marche complète sans câble.",
    ], "1: OST (+ batterie ceinture) · 2: VST autonome · 3: PC-VR sans fil Wi-Fi 6E."),
    minutes=8,
)

S.section(
    "Synthèse de la séance",
    co("key", "À retenir", ul([
        "La lentille VR place l’écran juste sous f (<b>1/f = 1/dₒ + 1/dᵢ</b>) pour projeter une image virtuelle confortable (~1,5 m).",
        "L’optique <b>pancake</b> réduit l’épaisseur de moitié mais limite la transmission à ~12 % ; combinée à la <b>basse persistance</b> (~15 %), elle impose des dalles ultra-lumineuses.",
        "La <b>pré-distorsion en barillet</b> (Brown-Conrady) corrige coussinet + aberration chromatique R/G/B et requiert un sur-échantillonnage ~1,4×.",
        "En AR, les <b>guides d’ondes TIR (OST)</b> privilégient la sécurité et la finesse ; le <b>passthrough VST</b> privilégie FoV large et occlusion parfaite.",
    ])),
)

S.write()
