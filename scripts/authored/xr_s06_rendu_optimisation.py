"""XR · Séance 6 : Rendu temps réel, stéréoscopie, GPU mobile, shaders et reprojection."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Session, caption, cards,
                 co, code, cols, corr, eq, legend, lead, num, qbox, reveal, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s06-rendu-temps-reel-shaders-optimisation",
    "Rendu temps réel, stéréoscopie et optimisation",
    "Pipeline GPU stéréo, frustum asymétrique OpenXR, Reverse-Z, Single-Pass Multiview, GPU mobile tile-based, shaders GLSL, rendu fovéal (VRS), couches compositeur et ATW/ASW",
    part="Mathématiques 3D, suivi et rendu",
)

S.section(
    "Dessiner deux yeux haute densité à 90–120 images par seconde",
    steps_row([
        ("Stéréo & Z", "Frustum asymétrique OpenXR, Reverse-Z, Single-Pass Multiview"),
        ("GPU Mobile", "Architecture tile-based (TBDR), MSAA 4× et bande passante"),
        ("Budget & Shaders", "Tenir 11,1 ms, Late Latching, PBR allégé et lightmaps"),
        ("Techniques XR", "Rendu fovéal (VRS), couches compositeur et ATW / ASW"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "construire une <b>matrice de projection asymétrique</b> à partir des 4 angles <code class=\"i\">XrFovf</code> d’OpenXR ;",
        "démontrer pourquoi <b>Reverse-Z</b> élimine le z-fighting lointain malgré un plan <i>near</i> à 5 cm ;",
        "expliquer le fonctionnement d’un <b>GPU mobile tile-based</b> (et pourquoi Forward + MSAA 4× y surclasse Deferred) ;",
        "écrire un shader <b>Multiview</b> et calculer les gains du <b>rendu fovéal (VRS)</b> et des <b>couches compositeur</b> ;",
        "distinguer l’homographie d’<b>Asynchronous Timewarp (ATW)</b> et la synthèse de trames d’<b>ASW</b>.",
    ])),
    notes="En XR autonome, le rendu est contraint par deux réalités physiques : la stéréoscopie double le travail "
    "pixel, et l’enveloppe thermique de ~10 W interdit tout gaspillage de bande passante mémoire.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Stéréoscopie mathématique, Reverse-Z et Multiview", "Projeter juste sans fatigue ni z-fighting")

# Top-down SVG comparing Toe-In (bad keystone) vs Off-Axis Parallel (good)
p = Plot(0, 100, 0, 48, w=760, h=265, pad=(12, 12, 12, 12), label="Stéréoscopie : Toe-In (à proscrire) contre Off-Axis asymétrique (correct)")
# Left half: Toe-In (bad)
p.text(24, 44, "Toe-In (à proscrire)", size=12, anchor="middle", fill=RED, weight=600)
p.dots([(16, 8), (32, 8)], RED, r=5, step=1)
p.line([(16, 8), (24, 34)], RED, 1.8, dash="4 3", step=1)
p.line([(32, 8), (24, 34)], RED, 1.8, dash="4 3", step=1)
# Tilted image planes crossing!
p.line([(10, 21), (26, 16)], RED, 2.5, step=1)
p.line([(22, 16), (38, 21)], RED, 2.5, step=1)
p.text(24, 38, "plans inclinés → disparité verticale !", size=10.5, anchor="middle", fill=RED, weight=600, step=1)

# Divider
p.line([(50, 4), (50, 44)], LINE, 1.4, dash="4 4")

# Right half: Off-Axis parallel (good)
p.text(75, 44, "Off-Axis parallèle asymétrique (OpenXR)", size=12, anchor="middle", fill=GREEN, weight=600)
p.dots([(66, 8), (84, 8)], GREEN, r=5, step=2)
# Parallel view axes
p.line([(66, 8), (66, 36)], GREEN, 1.6, dash="4 3", step=2)
p.line([(84, 8), (84, 36)], GREEN, 1.6, dash="4 3", step=2)
# Coplanar screen plane
p.line([(56, 22), (94, 22)], NAVY, 2.8, step=2)
# Asymmetric frustum rays
p.line([(66, 8), (57, 22)], STEEL, 1.6, step=2)
p.line([(66, 8), (74, 22)], STEEL, 1.6, step=2)
p.line([(84, 8), (76, 22)], STEEL, 1.6, step=2)
p.line([(84, 8), (93, 22)], STEEL, 1.6, step=2)
p.text(75, 38, "plans coplanaires → zéro disparité verticale", size=10.5, anchor="middle", fill=GREEN, weight=600, step=2)

S.section(
    "Projection stéréo : frustum asymétrique OpenXR",
    stack(
        p.svg(clip=False),
        cols(
            eq("P<sub>00</sub> = <sup>2</sup>⁄<sub>(tan α<sub>R</sub> − tan α<sub>L</sub>)</sub> &nbsp;|&nbsp; P<sub>02</sub> = <sup>tan α<sub>R</sub> + tan α<sub>L</sub></sup>⁄<sub>tan α<sub>R</sub> − tan α<sub>L</sub></sub>"),
            co("def", "Les 4 angles de XrFovf", "Chaque lentille couvre davantage le côté temporal (~55°) que le "
               "côté nasal (~45°). OpenXR expose 4 angles tangents (<b>α_L, α_R, α_U, α_D</b>) donnant directement "
               "la matrice de projection asymétrique sans aucune convergence croisée."),
            c="1.15fr 1.15fr",
        ),
    ),
    tag="Animé",
)

# Reverse-Z vs Standard-Z precision plot
p = Plot(0.05, 50, 0, 1.05, w=760, h=270, label="Distribution de la valeur du tampon de profondeur (Standard-Z contre Reverse-Z)")
p.axes(xticks=[0.05, 10, 20, 30, 40, 50], yticks=[0, 0.25, 0.5, 0.75, 1.0], xlabel="distance réelle z (m)",
       ylabel="valeur stockée dans le Z-buffer", fmt=lambda v: num(v, 2))
zn, zf = 0.05, 50.0
p.fn(lambda z: (zf / (zf - zn)) * (1.0 - zn / z), RED, 2.6, lo=0.05, hi=50.0, step=1)
p.text(32, 0.94, "Standard-Z : 99 % de [0, 1] consommé avant 5 m !", size=11.5, anchor="middle", fill=RED, weight=600, step=1)
p.fn(lambda z: zn / z, GREEN, 2.8, lo=0.05, hi=50.0, step=2)
p.text(28, 0.14, "Reverse-Z (near→1, far→0 en float32) : précision quasi uniforme", size=11.5, anchor="middle", fill=GREEN, weight=600, step=2)

S.section(
    "Précision du tampon de profondeur : pourquoi Reverse-Z",
    stack(
        p.svg(),
        cols(
            co("warn", "Le piège du near = 5 cm en VR", "Pour voir ses mains tout près du visage, on règle "
               "<code class=\"i\">z_near = 0,05 m</code>. En Standard-Z, dès <b>z = 5 m</b>, la profondeur stockée vaut "
               "déjà <b>0,99</b> : tout le reste de la scène (5 m à 50 m) s’entasse dans 1 % des bits → <b>z-fighting</b> "
               "massif sur les murs lointains !"),
            co("key", "L’astuce IEEE-754 de Reverse-Z", "En inversant l’intervalle (<b>near → 1,0</b>, <b>far → 0,0</b>) "
               "dans un Z-buffer flottant 32 bits, la densité exponentielle des flottants près de 0 annule exactement "
               "la compression en 1/z : la précision reste sub-millimétrique jusqu’à des kilomètres !", tight=True),
        ),
    ),
    tag="Animé",
)

mv_shader = """#version 300 es
#extension GL_OVR_multiview2 : require
layout(num_views = 2) in;                // 0 = œil gauche, 1 = œil droit

layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
uniform mat4 uModel;
uniform mat4 uViewProj[2];               // 2 matrices Vue-Projection asymétriques

out vec3 vNormal;
void main() {
    vec4 worldPos = uModel * vec4(aPos, 1.0);
    vNormal = mat3(uModel) * aNormal;
    gl_Position = uViewProj[gl_ViewID_OVR] * worldPos;
}"""

S.section(
    "Single-Pass Instanced / Multiview (GLSL)",
    traced_code(
        mv_shader,
        "stereo_multiview.vert",
        [
            (2, "Déclare au GPU qu’un seul appel de dessin (draw call) rend simultanément les 2 vues stéréo."),
            (7, "Le tampon uniforme contient les deux matrices Vue-Projection asymétriques (gauche et droite)."),
            (13, "gl_ViewID_OVR (0 ou 1) sélectionne automatiquement la bonne caméra et écrit dans la bonne couche du Texture2DArray."),
        ],
        lang="glsl",
    ),
    tag="Animé",
    notes="Single-Pass Multiview réduit jusqu’à 40–50 % le temps CPU du thread de rendu et évite de re-culler la "
    "scène deux fois, sans coût supplémentaire pour le programmeur applicatif une fois activé dans Unity/Unreal.",
)

S.exercise(
    1, "Matrice asymétrique et compression Standard-Z",
    qbox("Dans un casque OpenXR, l’œil gauche a <b>tan α_L = −1,20</b> (temporal) et <b>tan α_R = +0,80</b> (nasal). "
         "Le plan proche est fixé à <b>z_n = 0,05 m</b> et le plan lointain à <b>z_f = 100 m</b>.")
    + ul([
        "Calculez les coefficients horizontaux P₀₀ et P₀₂ de la matrice de projection asymétrique.",
        "En Standard-Z (z_ndc = [z_f / (z_f − z_n)] · [1 − z_n / z]), quelle fraction de l’intervalle [0, 1] est déjà consommée entre 0,05 m et 1,0 m ? Que reste-t-il entre 1 m et 100 m ?",
    ]),
    corr([
        "<b>P₀₀</b> = 2 / (0,80 − (−1,20)) = 2 / 2,00 = <b>1,00</b>.",
        "<b>P₀₂</b> = (0,80 + (−1,20)) / 2,00 = −0,40 / 2,00 = <b>−0,20</b> (décentrement horizontal vers le nez).",
        f"À z = 1,0 m : z_ndc = (100 / 99,95) × (1 − 0,05 / 1,0) = 1,0005 × 0,95 ≈ <b>{num(100/99.95*0.95, 4)}</b>.",
        "<b>95,05 %</b> de toute la dynamique du Z-buffer est consommée dans le premier mètre ! Les 99 mètres suivants se partagent moins de <b>5 %</b> de l’intervalle : d’où l’obligation de Reverse-Z.",
    ], "P₀₀ = 1,00 ; P₀₂ = −0,20 ; 95,05 % du Standard-Z consommé avant 1 m."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Architecture GPU mobile (Tile-Based) et budget 90 Hz", "Optimiser pour 11,1 ms et 10 W")

# TBDR Architecture SVG diagram
p = Plot(0, 100, 0, 44, w=760, h=230, pad=(12, 12, 12, 12), label="Architecture GPU mobile Tile-Based (Adreno / Mali)")
p.rect(2, 12, 19, 20, NAVY, opacity=0.14, stroke=NAVY, step=1)
p.text(11.5, 25, "1. Binning", size=11, anchor="middle", fill=NAVY, weight=600, step=1)
p.text(11.5, 18.5, "Tri par tuiles 32×32", size=9.5, anchor="middle", fill=INK2, step=1)

p.line([(21, 22), (27, 22)], INK2, 1.8, arrow=True, step=2)
p.rect(27, 8, 38, 28, GREEN, opacity=0.14, stroke=GREEN, step=2)
p.text(46, 31.5, "2. Mémoire SRAM sur puce (On-Tile)", size=11, anchor="middle", fill=GREEN, weight=600, step=2)
p.text(46, 23.5, "Couleur + Z-buffer + MSAA 4×", size=10.5, anchor="middle", fill=INK, weight=600, step=2)
p.text(46, 15.5, "Ultra-rapide · quasi 0 W · résolution locale", size=9.5, anchor="middle", fill=INK2, step=2)

p.line([(65, 22), (73, 22)], AMBER, 2.2, arrow=True, step=3)
p.text(69, 27, "1× write", size=9.5, anchor="middle", fill=AMBER, weight=600, step=3)
p.rect(73, 12, 25, 20, RED, opacity=0.14, stroke=RED, step=3)
p.text(85.5, 25, "3. RAM LPDDR5", size=11, anchor="middle", fill=RED, weight=600, step=3)
p.text(85.5, 18.5, "Lente & énergivore", size=9.5, anchor="middle", fill=INK2, step=3)

S.section(
    "GPU mobile Tile-Based : rester sur la puce !",
    stack(
        p.svg(clip=False),
        cols(
            co("key", "Forward + MSAA 4× = roi du casque autonome", "Le GPU découpe l’écran en petites tuiles qui "
               "tiennent entièrement dans sa SRAM interne : le <b>MSAA 4×</b> est résolu <i>avant</i> l’écriture en "
               "RAM externe, ce qui le rend presque gratuit tout en éliminant le scintillement stéréo des arêtes !"),
            co("warn", "Ce qui détruit les performances TBDR", ul([
                "<b>Rendu Deferred</b> : les 4 G-Buffers débordent de la tuile et saturent la LPDDR5.",
                "<b>Post-processing plein écran</b> (Bloom, SSAO, DOF) : force un aller-retour complet RAM → GPU → RAM.",
                "<b>Overdraw transparent</b> : 6 couches de fumée ou d’UI empilées multiplient le coût fragment par 6.",
            ]), tight=True),
        ),
    ),
    tag="Animé",
)

# 90 Hz vs 120 Hz frame budget comparison
p = Plot(0, 14.5, 0, 11, w=760, h=255, pad=(115, 20, 16, 40), label="Budget temps réel d'une trame XR à 90 Hz")
p.axes(xticks=[0, 2, 4, 6, 8, 10, 12, 14], yticks=[], xlabel="temps par trame (ms)", grid=True, fmt=lambda v: num(v, 0))
p.line([(8.33, 0.4), (8.33, 10.6)], VIOLET, 1.8, dash="5 4", step=1)
p.text(8.33, 10.8, "120 Hz (8,3 ms)", size=11, anchor="middle", fill=VIOLET, weight=600, step=1)
p.line([(11.11, 0.4), (11.11, 10.6)], RED, 2.0, dash="5 4", step=1)
p.text(11.11, 10.8, "90 Hz (11,1 ms)", size=11, anchor="middle", fill=RED, weight=600, step=1)

p.text(-0.4, 7.6, "Scène non optimisée", size=11.5, anchor="end", fill=INK, weight=600, step=2)
x = 0.0
for d, col in [(3.4, STEEL), (3.8, AMBER), (6.2, RED)]:
    p.rect(x, 6.4, d, 2.4, col, opacity=0.85, step=2)
    p.text(x + d / 2, 7.6, num(d, 1), size=11, anchor="middle", fill="#FFFFFF", weight=600, step=2)
    x += d
p.text(13.6, 7.6, "13,4 ms → 45 Hz", size=11, fill=RED, weight=600, step=2)

p.text(-0.4, 3.4, "Scène optimisée", size=11.5, anchor="end", fill=INK, weight=600, step=3)
x = 0.0
for d, col in [(1.8, STEEL), (1.6, NAVY), (4.4, GREEN)]:
    p.rect(x, 2.2, d, 2.4, col, opacity=0.85, step=3)
    p.text(x + d / 2, 3.4, num(d, 1), size=11, anchor="middle", fill="#FFFFFF", weight=600, step=3)
    x += d
p.text(8.1, 3.4, "7,8 ms (marge 3,3 ms)", size=11, fill=GREEN, weight=600, step=3)

S.section(
    "Budget de trame, pipelining et Late Latching",
    stack(
        p.svg(clip=False),
        legend([
            (STEEL, "Scripts & physique", "s"),
            (AMBER, "Draw calls CPU (Multi-Pass)", "s"),
            (RED, "GPU Fragment / Overdraw", "s"),
            (NAVY, "Single-Pass + Batching", "s"),
            (GREEN, "GPU + Lightmaps + VRS", "s"),
        ]),
        co("def", "Late Latching (verrouillage tardif de la pose)", "Au lieu de lire la pose de la tête au tout début "
           "du travail CPU (10 ms trop tôt), le moteur écrit la pose prédite dans le tampon uniforme <b>juste avant "
           "l’exécution GPU</b>, réduisant directement la latence motion-to-photon de 3 à 5 ms !", tight=True),
    ),
    tag="Animé",
)

glsl_src = """// Fragment shader PBR-lite / Blinn-Phong + Lightmap pour XR autonome
uniform sampler2D uAlbedoMap;
uniform sampler2D uLightMap;     // éclairage global précalculé (0 lumière dyn. !)
uniform vec3 uSunDir;
in vec2 vUV, vLightUV;
in vec3 vNormal, vViewDir;
out vec4 fragColor;

void main() {
    vec3 albedo = texture(uAlbedoMap, vUV).rgb;
    vec3 bakedGI = texture(uLightMap, vLightUV).rgb;
    vec3 N = normalize(vNormal);
    vec3 H = normalize(normalize(uSunDir) + normalize(vViewDir));
    float spec = pow(max(dot(N, H), 0.0), 32.0) * 0.22;
    fragColor = vec4(albedo * bakedGI + vec3(spec), 1.0);
}"""

S.section(
    "Shader sobre : lumière précalculée (Lightmaps) + spéculaire",
    traced_code(
        glsl_src,
        "xr_baked_lit.frag",
        [
            (2, "Les ombres douces et rebonds indirects sont cuits hors-ligne dans une Lightmap : coût fixe d’un seul sample !"),
            (11, "On renormalise la normale interpolée pour préserver la netteté des reflets sur les maillages légers."),
            (13, "Un seul reflet spéculaire directionnel (Blinn-Phong) conserve la lecture de matière en mouvement de tête."),
        ],
        lang="glsl",
    ),
    tag="Animé",
)

S.section(
    "Diagnostiquer les 4 goulots d’étranglement XR",
    tbl(["Goulot", "Signature au profileur", "Cibles recommandées (autonome)", "Actions prioritaires"], [
        ["CPU-bound", "Thread principal > 11 ms, GPU oisif", "< 150–250 draw calls, 0 octet GC", "Single-Pass Multiview, Static Batching, GPU Instancing, pooling C#"],
        ["GPU Vertex", "Temps binning/vertex élevé", "< 300k–750k triangles visibles", "LOD (3 niveaux), Frustum & Occlusion Culling, maillages simplifiés"],
        ["GPU Fragment", "Fill-rate saturé", "Overdraw < 2×", "Lightmaps, éviter alpha-blend plein écran, activer VRS / rendu fovéal"],
        ["Bande passante", "LPDDR saturée en post-traitement", "Textures ASTC, 0 GrabPass", "ASTC 4×4/6×6, mipmaps, supprimer bloom/SSAO plein écran"],
    ], cls="dense", steps=[1, 2, 3, 4]),
    tag="Animé",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Rendu fovéal (VRS), couches compositeur et reprojection", "Les accélérateurs exclusifs à la XR")

# Foveated rendering VRS tile SVG
p = Plot(-1.1, 1.1, -1.1, 1.1, w=440, h=320, pad=(18, 18, 18, 18), label="Variable Rate Shading (VRS) pour le rendu fovéal")
p.rect(-1, -1, 2, 2, STEEL, opacity=0.14, stroke=STEEL, step=1)
p.text(0, 0.88, "Périphérie : VRS 4×4 (1/16 fragments)", size=11, anchor="middle", fill=INK2, weight=600, step=1)
pts_mid = [(0.62 * math.cos(2 * math.pi * i / 64), 0.62 * math.sin(2 * math.pi * i / 64)) for i in range(65)]
p.line(pts_mid, AMBER, 2.4, step=2)
p.text(0, 0.47, "Anneau moyen : VRS 2×2 (1/4)", size=11, anchor="middle", fill=AMBER, weight=600, step=2)
pts_fov = [(0.30 * math.cos(2 * math.pi * i / 64), 0.30 * math.sin(2 * math.pi * i / 64)) for i in range(65)]
p.line(pts_fov, GREEN, 2.8, step=3)
p.text(0, 0.0, "Fovéa : 1×1 (100 %)", size=11.5, anchor="middle", fill=GREEN, weight=600, step=3)

S.section(
    "Rendu fovéal matériel (Variable Rate Shading — VRS)",
    cols(
        stack(p.svg(clip=False), caption("Le VRS exécute 1 seul fragment shader pour 4 ou 16 pixels en périphérie tout en gardant le MSAA géométrique sur les arêtes.")),
        stack(
            co("def", "FFR vs ETFR", ul([
                "<b>FFR (Fixed Foveated Rendering)</b> : centré sur l’axe de la lentille (sans eye-tracking), gain ~25–35 % GPU.",
                "<b>ETFR (Eye-Tracked Foveated Rendering)</b> : la zone 1×1 suit la pupille en < 10 ms → gain <b>60 à 75 %</b> sur le fragment shader !",
            ])),
            co("tip", "Couches compositeur (XrCompositionLayerQuad)", "Ne rendez pas vos textes fins dans l’eye-buffer 3D "
               "(double ré-échantillonnage flou !). Soumettez-les comme <b>couche Quad/Cylindre</b> au compositeur OpenXR : "
               "ils sont échantillonnés une seule fois directement pendant la passe de barillet → netteté maximale.", tight=True),
        ),
        c="0.95fr 1.2fr",
    ),
    tag="Animé",
)

S.section(
    "Reprojection asynchrone : ATW (homographie) et ASW",
    cols(
        cards([
            ("ATW (Asynchronous Timewarp)", "Juste avant le V-Sync, le compositeur lit la rotation IMU la plus "
             "récente R_Δ et déforme 2D l’image rendue par l’homographie exacte <b>H = K · R_Δ · K⁻¹</b>. Corrige "
             "les rotations en 0 ms de latence supplémentaire, mais pas la parallaxe de translation.", NAVY,
             "Toujours actif sur tous les casques"),
            ("ASW / AppSW (Spacewarp)", "Si l’application tombe à 45 Hz, le runtime synthétise une trame "
             "intermédiaire à 90 Hz grâce aux <b>vecteurs de mouvement</b> et au <b>depth buffer</b>. Filet de "
             "sécurité : crée des halos de désocclusion autour des mains rapides si utilisé en continu.", AMBER,
             "45 Hz rendus → 90 Hz affichés"),
        ], n=2),
        co("warn", "Jamais une béquille permanente", "Visez toujours la cadence native (72 ou 90 Hz) : l’ASW "
           "ne doit absorber que les pics imprévus (chargement, explosion ponctuelle). Les boutiques XR (Meta, Steam) "
           "rejettent les titres qui s’appuient en permanence sur la reprojection.", tight=True),
        c="1.45fr 1fr",
    ),
    tag="Cours",
)

S.exercise(
    2, "Calculer l’économie du rendu fovéal VRS",
    qbox("Un œil est rendu en <b>2 400 × 2 400 = 5 760 000 pixels</b>. Avec le rendu fovéal dynamique (ETFR), "
         "<b>12 %</b> de la surface est en VRS 1×1, <b>33 %</b> en VRS 2×2 (1/4) et <b>55 %</b> en VRS 4×4 (1/16).")
    + ul([
        "Calculez le nombre total d’invocations de fragment shader par œil avec ETFR.",
        "Calculez le pourcentage de fragments économisés et le facteur d’accélération théorique sur l’étage fragment.",
    ]),
    corr([
        "Fovéa (1×1) : 0,12 × 5 760 000 × 1 = <b>691 200</b>.",
        "Zone moyenne (2×2) : 0,33 × 5 760 000 / 4 = <b>475 200</b>.",
        "Périphérie (4×4) : 0,55 × 5 760 000 / 16 = <b>198 000</b>.",
        "Total ETFR : 691 200 + 475 200 + 198 000 = <b>1 364 400 fragments</b> au lieu de 5 760 000.",
        f"Économie : <b>{num((1 - 1364400/5760000)*100, 1)} %</b> → facteur d’accélération fragment de <b>×{num(5760000/1364400, 2)}</b> !",
    ], "1 364 400 fragments (−76,3 %, accélération ×4,22 sur le fragment shader)."),
    minutes=8,
)

S.exercise(
    3, "Diagnostiquer et sauver une scène VR autonome à 45 Hz",
    qbox("Une scène de formation autonome (90 Hz cible) tourne à <b>45 Hz</b>. Le profileur affiche : "
         "<b>CPU = 13,8 ms</b> (1 200 draw calls en Multi-Pass, 14 allocations GC/trame), "
         "<b>GPU = 10,4 ms</b> (rendu Deferred + Bloom plein écran + 8 couches de vapeur transparente).")
    + ul([
        "Identifiez tous les goulots (CPU et GPU) et expliquez pourquoi la fréquence tombe exactement à 45 Hz.",
        "Proposez un plan d’optimisation chiffré en 4 actions pour passer sous 8,5 ms CPU et GPU.",
    ]),
    corr([
        "Les deux côtés dépassent ou frôlent 11,1 ms (CPU 13,8 ms > 11,1 ms force le V-Sync à 22,2 ms = 45 Hz ; GPU 10,4 ms n’a aucune marge).",
        "<b>1. CPU (draw calls)</b> : activer <b>Single-Pass Multiview</b> + Static Batching/Instancing (~1 200 → < 200 draw calls, gain ~5 ms CPU).",
        "<b>2. CPU (GC)</b> : éliminer les 14 allocations/trame (buffers pré-alloués, pooling) → supprime les pics de pause.",
        "<b>3. GPU (TBDR)</b> : basculer de Deferred + Bloom vers <b>Forward + MSAA 4× + Lightmaps</b> (évite les flushes LPDDR5, gain ~3–4 ms GPU).",
        "<b>4. GPU (Overdraw)</b> : réduire les 8 couches transparentes à 2 particules max + activer FFR niveau moyen.",
    ], "1. Multiview + Batching · 2. Zéro GC · 3. Forward + MSAA 4× + Lightmaps (sans Bloom) · 4. Réduire overdraw + FFR."),
    minutes=10,
)

S.vote(
    "Pourquoi Forward + MSAA 4× sur casque autonome ?",
    "Sur un GPU mobile Tile-Based (Adreno / Mali), pourquoi le MSAA 4× en rendu Forward est-il recommandé face au rendu Deferred ?",
    [
        "Parce que le rendu Forward n’utilise pas de shaders",
        "Parce que le MSAA 4× se résout dans la mémoire SRAM sur puce (on-tile) presque gratuitement, alors que les G-Buffers du Deferred saturent la RAM externe LPDDR",
        "Parce que le Deferred ne fonctionne pas en stéréo",
        "Parce que le MSAA divise la résolution par 4",
    ],
    "B",
    "Limiter les transferts vers la RAM externe économise à la fois des millisecondes de GPU et des watts thermiques.",
)

S.vote(
    "Netteté des textes en VR",
    "Pourquoi un menu affiché via une couche compositeur (XrCompositionLayerQuad) paraît-il nettement plus lisible que le même menu rendu sur un maillage 3D dans la scène ?",
    [
        "Parce qu’il évite le double ré-échantillonnage (rendu 3D dans l’eye-buffer puis déformation en barillet) : le compositeur l’échantillonne une seule fois directement dans le warp final",
        "Parce qu’il est rendu en noir et blanc",
        "Parce qu’il double le nombre de pixels physiques de la dalle",
        "Parce qu’il désactive le suivi de la tête",
    ],
    "A",
    "Chaque passe de filtrage bilinéaire floute les traits fins des glyphes ; les couches compositeur court-circuitent la passe intermédiaire.",
)

S.vote(
    "Homographie d’Asynchronous Timewarp",
    "Pourquoi l’homographie planaire H = K · R_Δ · K⁻¹ d’ATW corrige-t-elle exactement une rotation de tête sans connaître la profondeur de la scène, mais échoue-t-elle sur une translation ?",
    [
        "Parce que lors d’une rotation pure autour du centre optique, aucun objet ne change de parallaxe ni ne découvre de zones cachées ; une translation crée au contraire de la parallaxe dépendante de la profondeur Z",
        "Parce que les matrices 3×3 ne peuvent pas contenir de nombres négatifs",
        "Parce que le GPU ne lit pas les quaternions",
        "Parce que K dépend de la translation",
    ],
    "A",
    "En rotation pure, les rayons lumineux changent uniquement de direction (transformation projective exacte). En translation, il faut la carte de profondeur (Positional Timewarp / ASW).",
)

S.exercise(
    4, "Comparer Multi-Pass et Single-Pass Multiview sur un budget CPU",
    qbox("Une scène compte <b>450 objets</b> soumis par le CPU à raison de <b>8 µs par draw call</b> (en comptant "
         "culling et préparation de commande). La logique et la physique consomment <b>3,2 ms</b>.")
    + ul([
        "Calculez le temps CPU total en <b>Multi-Pass</b> (2 × 450 draw calls) puis en <b>Single-Pass Multiview</b> (450 draw calls).",
        "À 90 Hz (budget 11,1 ms) et à 120 Hz (budget 8,3 ms), quels modes passent le budget CPU ?",
    ]),
    corr([
        "<b>Multi-Pass</b> : 900 × 8 µs = 7,2 ms de soumission + 3,2 ms logique = <b>10,4 ms</b> (très juste à 90 Hz, échoue à 120 Hz !).",
        "<b>Single-Pass Multiview</b> : 450 × 8 µs = 3,6 ms + 3,2 ms = <b>6,8 ms</b> (passe largement à 90 Hz ET à 120 Hz avec 1,5 ms de marge !).",
    ], "Multi-Pass : 10,4 ms (échoue à 120 Hz) ; Single-Pass : 6,8 ms (passe à 90 Hz et 120 Hz)."),
    minutes=8,
)

S.section(
    "Synthèse de la séance",
    co("key", "À retenir", ul([
        "Stéréoscopie propre = <b>caméras parallèles + frustum asymétrique OpenXR</b> + <b>Reverse-Z</b> + <b>Single-Pass Multiview</b>.",
        "Sur GPU mobile <b>tile-based</b> : privilégier <b>Forward + MSAA 4× + Lightmaps</b> et bannir overdraw et post-process lourds.",
        "Le <b>VRS fovéal</b> divise jusqu’à 4× le coût fragment ; les <b>couches compositeur</b> gardent le texte rasoir.",
        "<b>Late Latching</b> réduit la latence native ; <b>ATW/ASW</b> servent uniquement de filet de sécurité.",
    ])),
)

S.write()
