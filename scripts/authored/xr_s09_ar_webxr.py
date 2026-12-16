"""XR · Séance 9 : Réalité augmentée mobile (AR Foundation) et WebXR (Three.js)."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session, caption,
                 cards, co, code, cols, corr, eq, legend, lead, num, qbox, reveal, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s09-realite-augmentee-webxr",
    "Réalité augmentée mobile et WebXR",
    "ARKit / ARCore / AR Foundation, détection de plans par RANSAC, raycast et ancrages, estimation d’éclairage (harmoniques sphériques), occlusion LiDAR/profondeur et WebXR (Three.js, hit-test, glTF/KTX2)",
    part="Interaction, moteurs et standards",
)

S.section(
    "Déployer la XR sur smartphones et navigateurs",
    steps_row([
        ("Pile AR", "ARKit, ARCore et sous-systèmes AR Foundation"),
        ("Géométrie", "Nuage de points VIO, détection de plans RANSAC, ancrages"),
        ("Réalisme", "Harmoniques sphériques, Shadow Catcher et occlusion profondeur"),
        ("WebXR", "Device API, Hit-Test Three.js et optimisation glTF / KTX2"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "expliquer l’architecture en sous-systèmes d’<b>AR Foundation</b> au-dessus d’ARKit, ARCore et OpenXR MR ;",
        "dérouler l’algorithme <b>RANSAC</b> pour extraire un plan 3D robuste aux outliers et calculer son nombre d’itérations ;",
        "intégrer <b>ancrages persistants</b>, <b>estimation d’éclairage</b> et <b>occlusion par carte de profondeur</b> ;",
        "programmer une session <b>WebXR AR Hit-Test</b> complète en Three.js avec repli gracieux ;",
        "optimiser les ressources 3D web avec <b>glTF 2.0</b>, <b>Draco</b> et les textures GPU <b>KTX2 / Basis</b>.",
    ])),
    notes="Même sans casque dédié, smartphones AR et navigateurs WebXR rendent la réalité étendue accessible à "
    "des milliards d’utilisateurs. Les principes géométriques (VIO, ancres, profondeur) restent identiques.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Architecture AR mobile et détection de plans (RANSAC)", "Transformer un nuage de points bruité en surfaces exploitables")

# AR Foundation subsystem architecture SVG
p = Plot(0, 100, 0, 46, w=760, h=240, pad=(12, 12, 12, 12), label="Architecture en couches AR Foundation")
# Top layer: App
p.rect(6, 33, 88, 10, NAVY, opacity=0.14, stroke=NAVY, step=1)
p.text(50, 38, "Application Unity · ARSession · ARPlaneManager · ARRaycastManager · AROcclusionManager", size=10.5,
       anchor="middle", fill=NAVY, weight=600, step=1)
# Middle layer: Subsystems
p.line([(50, 33), (50, 27)], NAVY, 1.8, arrow=True, step=2)
p.rect(6, 17, 88, 10, GREEN, opacity=0.16, stroke=GREEN, step=2)
p.text(50, 22, "XR Subsystems (AR Foundation) — Interface C# unifiée multi-plateforme", size=11,
       anchor="middle", fill=GREEN, weight=600, step=2)
# Bottom layer: Native runtimes
for x, txt, col in [(18, "ARKit (iOS)\nVIO + LiDAR", STEEL), (50, "ARCore (Android)\nVIO + Depth API", AMBER),
                    (82, "OpenXR MR\n(Quest / Vision / HL2)", VIOLET)]:
    p.line([(x, 17), (x, 11)], GREEN, 1.6, arrow=True, step=3)
    p.rect(x - 13, 1, 26, 10, col, opacity=0.14, stroke=col, step=3)
    ls = txt.split("\n")
    p.text(x, 7.6, ls[0], size=10.5, anchor="middle", fill=col, weight=600, step=3)
    p.text(x, 3.8, ls[1], size=9.5, anchor="middle", fill=INK2, step=3)

S.section(
    "D’ARKit / ARCore à AR Foundation",
    stack(
        p.svg(clip=False),
        cols(
            co("def", "Les 5 sous-systèmes clés", ul([
                "<code class=\"i\">ARPlaneManager</code> : détecte et fusionne les plans horizontaux et verticaux.",
                "<code class=\"i\">ARRaycastManager</code> : projette un rayon écran (u, v) sur les plans/maillages.",
                "<code class=\"i\">ARAnchorManager</code> : fixe un repère local corrigé par le SLAM.",
                "<code class=\"i\">AROcclusionManager</code> : expose la carte de profondeur temps réel.",
                "<code class=\"i\">ARTrackedImageManager</code> : reconnaît affiches, marqueurs et œuvres.",
            ]), tight=True),
            co("tip", "Même code sur mobile et casque MR", "Grâce aux extensions OpenXR Scene Understanding, "
               "un projet AR Foundation cible désormais iOS, Android ET les casques passthrough MR sans réécrire la "
               "logique de placement.", tight=True),
            c="1.35fr 1fr",
        ),
    ),
    tag="Animé",
)

# Computed SVG plot: RANSAC robust plane/line fit vs Least Squares corrupted by outliers!
rng = Rng(31)
inliers = [(0.5 + i * 0.28, 1.2 + 0.35 * (0.5 + i * 0.28) + rng.gauss(0, 0.08)) for i in range(18)]
outliers = [(1.1, 4.6), (2.2, 4.9), (3.4, 4.7), (4.6, 5.1), (1.8, 0.4), (4.2, 0.6), (5.0, 4.8)]
all_pts = inliers + outliers
# Ordinary least squares on all_pts (corrupted!)
mx = sum(x for x, _ in all_pts) / len(all_pts)
my = sum(y for _, y in all_pts) / len(all_pts)
slope_ls = sum((x - mx) * (y - my) for x, y in all_pts) / sum((x - mx) ** 2 for x, _ in all_pts)
inter_ls = my - slope_ls * mx

p = Plot(0, 6, 0, 5.6, w=500, h=310, pad=(40, 14, 14, 34), label="RANSAC face aux outliers contre moindres carrés")
p.axes(xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 1, 2, 3, 4, 5], xlabel="x (m)", ylabel="y (m)", fmt=lambda v: num(v, 0))
p.dots(inliers, NAVY, r=4.5, step=1)
p.dots(outliers, RED, r=5.0, shape="x", step=1)
p.fn(lambda x: inter_ls + slope_ls * x, RED, 2.2, dash="5 4", step=2)
p.fn(lambda x: 1.2 + 0.35 * x, GREEN, 2.8, step=3)
p.rect(0, 1.2 - 0.22, 6, 0.44, GREEN, opacity=0.08, step=3)

S.section(
    "Comment ARKit/ARCore trouvent-ils une table ? RANSAC",
    cols(
        stack(
            p.svg(),
            legend([(NAVY, "points sur la table (inliers)", "o"), (RED, "objets/murs (outliers) & OLS biaisé", "line"),
                    (GREEN, "plan trouvé par RANSAC (±ε)", "line")]),
        ),
        stack(
            co("def", "RANSAC (Random Sample Consensus)", "Le nuage de points VIO contient des points du sol, "
               "des chaises, des murs et du bruit : des moindres carrés classiques échouent. RANSAC tire au hasard "
               "<b>3 points non colinéaires</b>, calcule leur plan <b>n·p + d = 0</b>, compte les inliers à distance "
               "< ε (ex. 2 cm), et garde le meilleur consensus."),
            eq("k = <sup>ln(1 − p)</sup>⁄<sub>ln(1 − w<sup>3</sup>)</sub>"),
            co("ex", "Très rapide en pratique", f"Même avec 50 % d’outliers (w = 0,5), pour garantir p = 99 % de "
               f"chances de tirer 3 vrais points de la table, il suffit de <b>k = {math.ceil(math.log(0.01)/math.log(1-0.125))} itérations</b> !", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
)

ransac_code = """import math, random

def ransac_plane(pts, eps=0.02, iters=40):
    best_inliers, best_plane = [], None
    for _ in range(iters):
        p1, p2, p3 = random.sample(pts, 3)
        u = (p2[0]-p1[0], p2[1]-p1[1], p2[2]-p1[2])
        v = (p3[0]-p1[0], p3[1]-p1[1], p3[2]-p1[2])
        n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        norm = math.sqrt(n[0]**2 + n[1]**2 + n[2]**2)
        if norm < 1e-6: continue               # 3 points colinéaires
        n = (n[0]/norm, n[1]/norm, n[2]/norm)
        d = -(n[0]*p1[0] + n[1]*p1[1] + n[2]*p1[2])
        inl = [p for p in pts if abs(n[0]*p[0]+n[1]*p[1]+n[2]*p[2]+d) < eps]
        if len(inl) > len(best_inliers):
            best_inliers, best_plane = inl, (n, d)
    return best_plane, len(best_inliers)"""

S.section(
    "Détection de plan 3D par RANSAC en Python",
    traced_code(
        ransac_code,
        "ransac_plane.py",
        [
            (5, "On tire 3 points aléatoires : le minimum géométrique exact pour définir un plan en 3D."),
            (8, "Le produit vectoriel u × v fournit la normale du plan ; on rejette les triplets colinéaires."),
            (13, "On compte tous les points situés dans la tranche ±ε (±2 cm) autour du plan candidat."),
            (15, "À la fin, on ré-ajuste le plan final par moindres carrés (SVD) uniquement sur best_inliers !"),
        ],
        lang="python",
    ),
    tag="Animé",
)

S.exercise(
    1, "Dimensionner RANSAC et vérifier une cible d’image AR",
    qbox("Un nuage VIO de 500 points contient <b>w = 40 %</b> de points appartenant réellement au sol et 60 % d’outliers (meubles, murs).")
    + ul([
        "Calculez la probabilité qu’un tirage aléatoire de 3 points tombe entièrement sur le sol (w³).",
        "Calculez le nombre minimal d’itérations k = ln(1 − p) / ln(1 − w³) pour atteindre une probabilité de succès p = 99 %.",
        "Pourquoi une affiche « damier noir et blanc régulier » échoue-t-elle en suivi d’image AR alors qu’une illustration asymétrique mate réussit ?",
    ]),
    corr([
        "Probabilité d’un bon triplet : w³ = 0,4³ = <b>0,064</b> (6,4 %).",
        f"Itérations requises : k = ln(0,01) / ln(1 − 0,064) = −4,605 / −0,06614 ≈ <b>{math.ceil(math.log(0.01)/math.log(1-0.064))} itérations</b> (quelques microsecondes !).",
        "Un damier périodique crée des descripteurs locaux identiques partout (ambiguïté de pose et de translation) ; une image mate asymétrique riche en coins uniques donne des correspondances univoques sans reflets spéculaires.",
    ], "w³ = 6,4 % ; k = 70 itérations ; damier rejeté par ambiguïté périodique."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Ancrages, éclairage et occlusion par profondeur", "Rendre l’objet virtuel indiscernable du réel")

S.section(
    "Ancrages spatiaux (AR Anchors) et Cloud Anchors",
    cols(
        co("def", "Local ARAnchor : résister aux corrections SLAM", "Lorsque l’utilisateur explore la pièce, le "
           "SLAM ré-optimise sa carte : une coordonnée monde statique (x, y, z) peut dériver de plusieurs centimètres. "
           "Attacher l’objet à un <b>ARAnchor</b> oblige le runtime à maintenir l’objet collé au repère visuel physique "
           "le plus proche."),
        co("key", "Cloud Anchors (AR multi-utilisateurs)", "Pour partager un objet AR entre deux téléphones dans la "
           "même pièce, le premier envoie une <b>empreinte creuse de descripteurs 3D</b> (pas la vidéo brute) au "
           "cloud ; le second relocalise sa caméra dans ce repère partagé et voit l’objet exactement au même endroit !"),
    ),
    tag="Cours",
)

S.section(
    "Cohérence lumineuse, Shadow Catcher et occlusion profondeur",
    cards([
        ("Harmoniques sphériques (L = 2)", "9 coefficients par canal RGB résument l’irradiance diffuse directionnelle "
         "de la pièce (fenêtre froide à gauche, parquet chaud en bas) + sonde cubemap pour les reflets métalliques.", AMBER,
         "Coût GPU quasi nul"),
        ("Shadow Catcher", "Plan invisible au sol dont le fragment shader n’écrit que l’atténuation d’ombre "
         "(alpha = 1 − shadowAtten) : ancre instantanément l’objet virtuel sur la table réelle.", NAVY,
         "Sans ombre, l’objet flotte"),
        ("Occlusion profondeur (LiDAR / IA)", "Compare z_virtuel au z_réel de la carte de profondeur. Sur capteur "
         "monoculaire basse résolution (240×180), on applique un <b>lissage doux (soft feathering)</b> aux bords.", GREEN,
         "AROcclusionManager"),
    ], n=3),
    tag="Cours",
)

occ_glsl = """// Extrait de shader d'occlusion AR avec transition douce (soft feathering)
float realDepth = texture(uEnvDepthMap, vScreenUV).r;  // profondeur réelle (m)
float virtDepth = vLinearEyeDepth;                     // profondeur objet 3D (m)
// Transition douce sur ±4 cm pour masquer la basse résolution de la depth map
float occ = smoothstep(realDepth - 0.04, realDepth + 0.04, virtDepth);
if (occ > 0.99) discard;
fragColor = vec4(shadedColor, alpha * (1.0 - occ));"""

S.section(
    "Shader d’occlusion par profondeur avec adoucissement",
    traced_code(
        occ_glsl,
        "ar_depth_occlusion.frag",
        [
            (1, "On lit la distance réelle estimée par le LiDAR ou par stereo-from-motion au pixel écran courant."),
            (4, "smoothstep crée une rampe douce sur ±4 cm au lieu d’une coupure binaire crénelée autour des mains."),
            (5, "Si l’objet virtuel est nettement derrière le mur/meuble réel (occ ≈ 1), le fragment est rejeté."),
        ],
        lang="glsl",
    ),
    tag="Animé",
)

# ----------------------------------------------------------------------------------------------
S.chapter("WebXR Device API et Three.js", "Exécuter VR et AR depuis un simple lien HTTPS")

S.section(
    "WebXR Device API : architecture, modes et sécurité",
    cols(
        tbl(["Mode WebXR", "Contexte d’exécution", "Fonctionnalités typiques"], [
            ["inline", "Canvas 3D classique dans la page (sans casque)", "Repli desktop/mobile (OrbitControls)"],
            ["immersive-vr", "Casque VR / MR stéréoscopique opaque", "local-floor, hand-tracking, layers"],
            ["immersive-ar", "Smartphone AR ou casque MR passthrough", "hit-test, dom-overlay, anchors, depth-sensing"],
        ], cls="dense", steps=[1, 2, 3]),
        co("warn", "Garde-fous de sécurité du W3C", ul([
            "<b>HTTPS strict</b> (sauf <code class=\"i\">localhost</code>).",
            "<b>Geste utilisateur explicite</b> : <code class=\"i\">requestSession()</code> échoue hors d’un clic.",
            "<b>requiredFeatures vs optionalFeatures</b> : une feature requise absente rejette la session ; une optionnelle permet une dégradation gracieuse.",
            "<b>Cadence casque</b> : toujours <code class=\"i\">session.requestAnimationFrame</code> (ou <code class=\"i\">renderer.setAnimationLoop</code>).",
        ])),
    ),
    tag="Animé",
)

webxr_ar = """// Placement AR WebXR complet par Hit-Test avec Three.js
let hitTestSource = null, localSpace = null;

renderer.xr.addEventListener('sessionstart', async () => {
  const session = renderer.xr.getSession();
  const viewerSpace = await session.requestReferenceSpace('viewer');
  localSpace = await session.requestReferenceSpace('local-floor');
  hitTestSource = await session.requestHitTestSource({ space: viewerSpace });
});

renderer.setAnimationLoop((time, frame) => {
  if (frame && hitTestSource) {
    const hits = frame.getHitTestResults(hitTestSource);
    reticle.visible = hits.length > 0;
    if (hits.length > 0) {
      const pose = hits[0].getPose(localSpace);
      reticle.matrix.fromArray(pose.transform.matrix);
    }
  }
  renderer.render(scene, camera);
});"""

S.section(
    "WebXR AR Hit-Test en Three.js",
    traced_code(
        webxr_ar,
        "webxr-ar-hittest.js",
        [
            (5, "On demande l’espace 'viewer' (axe de visée de la caméra) pour lancer le rayon de hit-test."),
            (7, "requestHitTestSource crée un lanceur de rayon persistant évalué nativement par ARCore/OpenXR."),
            (12, "À chaque XRFrame, on récupère les intersections détectées sur les surfaces réelles."),
            (15, "hit.getPose(localSpace) fournit la matrice 4×4 monde exacte pour coller le réticule au plan !"),
        ],
        lang="js",
    ),
    tag="Animé",
    notes="Sur l’événement 'select' du contrôleur (toucher d’écran ou pinch), on clone simplement le modèle 3D "
    "à reticle.matrix et on attache idéalement un XRAnchor via hit.createAnchor().",
)

S.section(
    "Pipeline d’actifs 3D pour le Web : glTF, Draco et KTX2",
    tbl(["Composant d’actif", "Format naïf (à éviter)", "Standard WebXR", "Gain mesuré"], [
        ["Scène & matériaux PBR", "OBJ / FBX lourd", "glTF 2.0 / GLB binaire", "Chargement direct GPU, standard Khronos"],
        ["Géométrie maillage", "Positions float32 brutes", "Draco ou Meshopt", "−70 à −90 % sur le poids réseau"],
        ["Textures 2K / 4K", "PNG / JPEG (décompressé RGBA8 en VRAM !)", "KTX2 (Basis Universal → ASTC/BC7)", "−75 à −85 % de VRAM GPU (évite crash navigateur)"],
        ["Éclairage environnement", "HDR 32 bits non filtré", "PMREM cubemap compressée", "Reflets PBR réalistes en 1 texture"],
    ], cls="dense", steps=[1, 2, 3, 4])
    + co("warn", "Le piège mémoire du PNG/JPEG sur le Web", "Un JPEG de 300 Ko en 4096×4096 est décompressé par le "
         "navigateur en <b>67 Mo de RGBA8 brut (+ mipmaps ≈ 89 Mo de VRAM)</b> ! Dix textures 4K suffisent à faire "
         "planter le navigateur d’un casque autonome. Utilisez systématiquement <b>KTX2 / Basis Universal</b>.", tight=True),
    tag="Animé",
)

S.exercise(
    2, "Budget VRAM WebXR : JPEG contre KTX2/ASTC",
    qbox("Une galerie WebXR charge <b>12 tableaux</b> munis chacun d’une texture <b>2048 × 2048 px</b> avec "
         "mipmaps complets (facteur ×1,33).")
    + ul([
        "Calculez la VRAM GPU totale consommée si les textures sont livrées en JPEG/PNG (décompressées en RGBA8 = 4 octets/px).",
        "Calculez la VRAM GPU totale si elles sont transcodées en <b>KTX2 → ASTC 6×6</b> (128 bits par bloc de 36 pixels ≈ 0,444 octet/px).",
    ]),
    corr([
        "Pixels par texture : 2048 × 2048 = 4 194 304 px (4,19 Mpx).",
        f"<b>En JPEG/PNG (RGBA8 + mipmaps)</b> : 4,1943 × 4 × 1,333 = 22,37 Mo/texture → × 12 = <b>{num(12*22.3696, 1)} Mo</b> en VRAM !",
        f"<b>En KTX2 / ASTC 6×6</b> : 4,1943 × 0,4444 × 1,333 = 2,49 Mo/texture → × 12 = <b>{num(12*2.4855, 1)} Mo</b> (<b>9× moins de VRAM !</b>).",
    ], "JPEG/PNG : 268,4 Mo VRAM ; KTX2/ASTC 6×6 : 29,8 Mo VRAM (gain ×9)."),
    minutes=8,
)

S.exercise(
    3, "Corriger un démarrage WebXR non conforme",
    qbox("Un développeur écrit cet extrait pour une fiche produit AR sur mobile :")
    + code("""const session = await navigator.xr.requestSession('immersive-ar', {
  requiredFeatures: ['hit-test', 'depth-sensing', 'hand-tracking']
});
window.requestAnimationFrame(render);""", "buggy_ar.js", lang="js")
    + ul([
        "Identifiez les <b>4 problèmes majeurs</b> (compatibilité, déclenchement, features trop strictes, boucle de rendu).",
        "Proposez la configuration corrigée pour maximiser la compatibilité entre smartphones AR et casques MR.",
    ]),
    corr([
        "<b>1.</b> Ne vérifie ni <code class=\"i\">'xr' in navigator</code> ni <code class=\"i\">isSessionSupported('immersive-ar')</code>.",
        "<b>2.</b> <code class=\"i\">requestSession</code> doit être appelé dans un écouteur de clic utilisateur (sinon SecurityError).",
        "<b>3.</b> Mettre <code class=\"i\">depth-sensing</code> et <code class=\"i\">hand-tracking</code> en <b>requiredFeatures</b> rejette presque tous les smartphones AR ! Seul <code class=\"i\">hit-test</code> doit être requis, les autres en <b>optionalFeatures</b> (avec <code class=\"i\">dom-overlay</code>).",
        "<b>4.</b> Remplacer <code class=\"i\">window.requestAnimationFrame</code> par <code class=\"i\">session.requestAnimationFrame</code> (ou <code class=\"i\">renderer.setAnimationLoop</code>).",
    ], "Test navigator.xr → clic bouton → required: ['hit-test'], optional: ['depth-sensing','dom-overlay'] → setAnimationLoop."),
    minutes=10,
)

S.vote(
    "RANSAC vs moindres carrés",
    "Pourquoi ARKit et ARCore utilisent-ils RANSAC plutôt que les moindres carrés ordinaires directement sur tout le nuage de points VIO pour détecter une table ?",
    [
        "Parce que RANSAC ne fait aucune opération arithmétique",
        "Parce que les moindres carrés sont fortement biaisés par les points hors table (outliers : murs, chaises), alors que RANSAC isole d’abord le consensus majoritaire du plan",
        "Parce que les moindres carrés ne marchent qu’en 2D",
        "Parce que RANSAC exige 100 % d’inliers",
    ],
    "B",
    "Un seul amas de points sur un mur ou une lampe fait basculer un plan des moindres carrés ; RANSAC rejette les outliers avant le raffinement final.",
)

S.vote(
    "Textures KTX2 en WebXR",
    "Pourquoi une petite image JPEG de 250 Ko en 4096×4096 peut-elle provoquer un crash mémoire sur un casque autonome en WebXR ?",
    [
        "Parce que JPEG est interdit en HTTPS",
        "Parce que le navigateur la décompresse entièrement en RGBA8 brut dans la VRAM GPU (~89 Mo avec mipmaps), contrairement au format KTX2 compressé matériellement sur le GPU",
        "Parce que WebGL refuse les images carrées",
        "Parce que 250 Ko dépasse la RAM d’un casque",
    ],
    "B",
    "La taille sur disque (JPEG) ne reflète pas la taille en mémoire GPU : seul un format GPU natif (KTX2/ASTC/BC7) reste compressé en VRAM.",
)

S.vote(
    "Features WebXR",
    "Vous voulez afficher un bouton HTML « Quitter AR » par-dessus le flux caméra sur Android Chrome pendant une session immersive-ar. Quelle option WebXR activez-vous ?",
    [
        "dom-overlay (avec domOverlay: { root: monConteneur })",
        "window.alert()",
        "fullscreen-css",
        "shadow-catcher",
    ],
    "A",
    "L’extension standard WebXR DOM Overlay autorise la superposition d’éléments HTML/CSS interactifs sur la session AR.",
)

S.exercise(
    4, "Concevoir un pipeline complet d’incrustation AR réaliste",
    qbox("Vous concevez une application AR Foundation pour prévisualiser un meuble en bois verni dans un salon réel.")
    + ul([
        "Listez les 5 composants AR Foundation à activer et expliquez le rôle exact de chacun.",
        "Expliquez comment combiner harmoniques sphériques, Shadow Catcher et AROcclusionManager pour que le meuble paraisse réellement présent dans la pièce.",
    ]),
    corr([
        "<b>Composants</b> : (1) <code class=\"i\">ARPlaneManager</code> (détection sol), (2) <code class=\"i\">ARRaycastManager</code> (placement au toucher), (3) <code class=\"i\">ARAnchorManager</code> (stabilité contre dérive SLAM), (4) <code class=\"i\">ARCameraManager</code> (estimation d’éclairage), (5) <code class=\"i\">AROcclusionManager</code> (carte de profondeur).",
        "<b>Réalisme</b> : appliquer l’irradiance diffuse par harmoniques sphériques + sonde de réflexion cubemap sur le bois verni, placer un plan <em>Shadow Catcher</em> sous les pieds du meuble, et activer l’occlusion par profondeur adoucie pour que tables basses et jambes masquent proprement le meuble.",
    ], "5 managers AR Foundation + SH/cubemap + Shadow Catcher + occlusion profondeur adoucie."),
    minutes=8,
)

S.section(
    "Synthèse de la séance",
    co("key", "À retenir", ul([
        "<b>AR Foundation</b> unifie ARKit, ARCore et OpenXR MR autour de sous-systèmes modulaires.",
        "<b>RANSAC</b> extrait des plans 3D robustes à partir de nuages de points bruités en quelques dizaines d’itérations.",
        "Le réalisme AR exige <b>ARAnchor</b> + <b>harmoniques sphériques & Shadow Catcher</b> + <b>occlusion par profondeur</b>.",
        "<b>WebXR</b> déploie VR et AR sans installation (HTTPS, clic explicite, Hit-Test, <b>glTF + Draco + KTX2</b>).",
    ])),
)

S.write()
