"""XR · Séance 8 : Architecture applicative avec Unity et le standard OpenXR."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Session, caption, cards,
                 co, code, cols, corr, eq, esc, lead, legend, num, qbox, rv, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s08-developpement-unity-openxr",
    "Architecture applicative : Unity et OpenXR",
    "Architecture OpenXR (loader, machine à états de session, boucle C++), espaces de référence, système d’actions, algèbre du XR Origin, XR Interaction Toolkit 3 et patrons C# sans GC",
    part="Interaction, moteurs et standards",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Écrire une seule architecture, cibler tous les casques",
    steps_row([
        ("Noyau OpenXR", "Loader, objets natifs, machine à états et boucle C++"),
        ("Espaces & Actions", "VIEW / LOCAL / STAGE et profils d’interaction"),
        ("Algèbre XR Origin", "Double pose, téléportation exacte et Snap Turn"),
        ("XRI 3 & C# 90 Hz", "Interactors, filtres, synchronisation physique et zéro-GC"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "piloter le cycle de vie complet d’une <b>session OpenXR</b> (de <code class=\"i\">IDLE</code> à <code class=\"i\">FOCUSED</code>) et sa boucle de trame ;",
        "choisir l’<b>espace de référence</b> adéquat et lier des <b>Actions abstraites</b> aux profils matériels ;",
        "démontrer et coder les équations vectorielles exactes de <b>téléportation</b> et de <b>rotation autour de la tête</b> ;",
        "architecturer une scène modulaire avec <b>XR Interaction Toolkit 3.x</b> (masques binaires et filtres C#) ;",
        "éliminer le jitter physique et les pauses du <b>Garbage Collector</b> pour tenir 90 Hz constants.",
    ])),
    notes="Cette séance ouvre la boîte noire entre le moteur 3D et le compositeur du casque. Comprendre OpenXR au "
    "niveau système permet de diagnostiquer immédiatement 90 % des bogues de suivi, de pause système ou de saccades.",
)

# ==============================================================================================
S.chapter("1. Architecture OpenXR et cycle de vie d’une session", "Du problème M × N à la machine à états standardisée de Khronos")

# Architecture SVG: M Engines -> OpenXR Loader + API Layers -> Runtime Interface -> N Runtimes
p_arch = Plot(0, 100, 0, 58, w=740, h=255, pad=(12, 12, 10, 10), label="Architecture du Loader OpenXR (M + N)")
for x, name in [(14, "Unity"), (38, "Unreal"), (62, "Godot"), (86, "Moteur C++")]:
    p_arch.rect(x - 10, 46, 20, 9, NAVY, opacity=0.14, stroke=NAVY, step=1)
    p_arch.text(x, 50.5, name, size=11.5, anchor="middle", fill=NAVY, weight=600, step=1)
    p_arch.line([(x, 46), (x, 38)], NAVY, 1.7, arrow=True, step=2)

p_arch.rect(6, 25, 88, 13, GREEN, opacity=0.16, stroke=GREEN, step=2)
p_arch.text(50, 33.8, "OpenXR Loader (openxr_loader) + API Layers (validation, hand-tracking, capture)", size=12,
            anchor="middle", fill=GREEN, weight=600, step=2)
p_arch.text(50, 28.4, "Découverte JSON du runtime actif et routage des appels xr*", size=10.8, anchor="middle", fill=INK2, step=2)

for x, l1, l2 in [(15, "Meta Horizon", "OpenXR"), (38, "SteamVR", "OpenXR"), (62, "Windows MR /", "HoloLens"), (85, "Monado / Pico /", "Android XR")]:
    p_arch.line([(x, 25), (x, 16)], GREEN, 1.7, arrow=True, step=3)
    p_arch.rect(x - 10.5, 3, 21, 13, STEEL, opacity=0.14, stroke=STEEL, step=3)
    p_arch.text(x, 11.5, l1, size=10.8, anchor="middle", fill=INK, weight=600, step=3)
    p_arch.text(x, 6.8, l2, size=10.3, anchor="middle", fill=INK2, step=3)

S.section(
    "De la fragmentation M × N à l’architecture M + N d’OpenXR",
    stack(
        p_arch.svg(clip=False),
        cols(
            co("def", "Avant 2019 : l’impasse M × N", "M moteurs devaient intégrer N SDK propriétaires incompatibles "
               "(OVRPlugin, OpenVR, WinMR, WaveVR…). Khronos standardise en <b>OpenXR 1.0 / 1.1</b> le contrat frontal "
               "<b>application ↔ runtime</b> (tandis qu’OpenVR/Monado gèrent les pilotes matériels côté casque)."),
            co("key", "Rôle du Loader et des API Layers", "L’application embarque le <b>Loader</b>, qui interroge le "
               "registre système (ou Android Manifest) pour charger dynamiquement le runtime actif et permet d’insérer "
               "des <b>API Layers</b> (traçage, débogage) sans recompiler.", tight=True),
            c="1.05fr 1fr",
        ),
    ),
    tag="Animé",
    notes="Préciser l’analogie directe avec Vulkan (également conçu par Khronos) : même philosophie de Loader, de "
    "couches de validation et d’extensions typées KHR / EXT / Vendor (FB, META, HTC, MSFT).",
)

S.section(
    "Hiérarchie des objets natifs OpenXR",
    cols(
        cards([
            ("XrInstance", "Contexte racine : négocie la version d’API, charge les extensions (ex. hand_tracking) et connecte le Loader.", NAVY, "xrCreateInstance"),
            ("XrSystemId", "Identifiant logique d’un facteur de forme matériel présent (ex. HEAD_MOUNTED_DISPLAY).", STEEL, "xrGetSystem"),
            ("XrSession", "Session d’exécution liée à l’API graphique (Vulkan, D3D12, OpenGL ES) : porte l’état du cycle de vie.", GREEN, "xrCreateSession"),
            ("XrSwapchain", "Anneau de textures GPU allouées par le compositeur du casque dans lesquelles le moteur dessine.", AMBER, "xrCreateSwapchain"),
        ], n=2, small=True),
        stack(
            co("warn", "Qui possède les textures d’affichage ?", "Contrairement à un jeu écran classique, <b>ce n’est "
               "pas l’application qui alloue le framebuffer final</b> : c’est le compositeur OpenXR via "
               "<code class=\"i\">XrSwapchain</code>, afin de pouvoir relire la texture à 90 Hz pour l’ATW / ASW même "
               "si l’application bloque !"),
            co("tip", "Extension tout-terrain", "Toute fonctionnalité optionnelle (passthrough, eye-tracking, ancrages) "
               "s’active explicitement à la création de <code class=\"i\">XrInstance</code>.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Cette propriété du Swapchain explique pourquoi le compositeur peut continuer à reprojeter la dernière "
    "image valide en rotation (ATW) quand le thread principal d’Unity subit un gel.",
)

# OpenXR Session State Machine SVG
p_sm = Plot(0, 104, 0, 38, w=750, h=210, pad=(8, 8, 8, 8), label="Machine à états d'une XrSession OpenXR")
states = [
    (2, "IDLE", INK3, 1),
    (16, "READY", STEEL, 1),
    (31, "SYNCHRO-\nNIZED", NAVY, 2),
    (48, "VISIBLE", AMBER, 3),
    (64, "FOCUSED", GREEN, 3),
    (80, "STOPPING", RED, 4),
    (93, "EXITING", INK3, 4),
]
for i, (x, lbl, col, st) in enumerate(states):
    w_b = 13 if "\n" in lbl else 11
    p_sm.rect(x, 14, w_b, 14, col, opacity=0.16, stroke=col, step=st)
    if "\n" in lbl:
        a, b = lbl.split("\n")
        p_sm.text(x + w_b / 2, 23, a, size=9.8, anchor="middle", fill=col, weight=600, step=st)
        p_sm.text(x + w_b / 2, 18.5, b, size=9.8, anchor="middle", fill=col, weight=600, step=st)
    else:
        p_sm.text(x + w_b / 2, 21, lbl, size=10.2, anchor="middle", fill=col, weight=600, step=st)
    if i < len(states) - 1:
        nx = states[i + 1][0]
        p_sm.line([(x + w_b, 21), (nx, 21)], INK2, 1.7, arrow=True, step=states[i + 1][3])

# Bidirectional arrows VISIBLE <-> FOCUSED and SYNCHRONIZED <-> VISIBLE
p_sm.line([(70, 28), (70, 33), (54, 33), (54, 28)], AMBER, 1.5, dash="3,3", arrow=True, step=3)
p_sm.text(62, 35.5, "Menu système ouvert", size=9.8, anchor="middle", fill=AMBER, weight=600, step=3)
p_sm.line([(53, 14), (53, 8), (38, 8), (38, 14)], NAVY, 1.4, dash="3,3", arrow=True, step=4)
p_sm.text(45.5, 4.8, "Casque retiré", size=9.8, anchor="middle", fill=NAVY, weight=600, step=4)

S.section(
    "La machine à états d’une session OpenXR",
    stack(
        p_sm.svg(clip=False),
        cols(
            co("def", "Pilotage par événements", "Le runtime notifie chaque transition via "
               "<code class=\"i\">XrEventDataSessionStateChanged</code> dépouillé dans <code class=\"i\">xrPollEvent</code>. "
               "L’application appelle <code class=\"i\">xrBeginSession</code> dès l’entrée en <b>READY</b> et "
               "<code class=\"i\">xrEndSession</code> dès <b>STOPPING</b>."),
            co("warn", "Certification store stricte", "Meta Horizon Store et SteamVR rejettent toute application qui "
               "ignore les transitions <code class=\"i\">VISIBLE ↔ FOCUSED</code> ou qui bloque à la fermeture.", tight=True),
        ),
    ),
    tag="Animé",
    notes="Bien faire suivre la boucle retour en haut du schéma : appuyer sur le bouton Meta/Oculus pendant une "
    "partie ne met PAS l’application en STOPPING, mais la rétrograde simplement de FOCUSED à VISIBLE !",
)

S.section(
    "SYNCHRONIZED, VISIBLE et FOCUSED : que doit faire le moteur ?",
    cols(
        tbl(
            ["État OpenXR", "Boucle Frame", "Dessiner la scène 3D ?", "Lire les Actions ?"],
            [
                ["READY", "Démarrer", "Non (appeler xrBeginSession)", "Non"],
                ["SYNCHRONIZED", "Oui (xrWait/Begin/End)", "Non (0 couche soumise)", "Non (casque hors tête)"],
                ["VISIBLE", "Oui (cadencé 90 Hz)", "OUI (fond visible sous menu OS)", "NON (le menu OS a le focus)"],
                ["FOCUSED", "Oui (cadencé 90 Hz)", "OUI (rendu stéréo complet)", "OUI (contrôle total joueur)"],
                ["STOPPING", "Arrêter", "Non (appeler xrEndSession)", "Non"],
            ],
            cls="dense",
            steps=[1, 2, 3, 4, 5],
        ),
        co("key", "Le piège classique de l’état VISIBLE", "Quand l’utilisateur ouvre le tableau de bord système en "
           "surimpression translucide, la session passe en <b>VISIBLE</b> : vous <b>devez continuer à dessiner</b> le "
           "monde 3D (sinon le fond gèle et donne la nausée !), mais vous ne recevez plus les clics manettes (sinon "
           "cliquer dans le menu système tirerait une flèche dans votre jeu !)."),
        c="1.25fr 0.95fr",
    ),
    tag="Animé",
    notes="En SYNCHRONIZED, on appelle quand même xrWaitFrame / xrBeginFrame / xrEndFrame avec layerCount = 0 pour "
    "garder la synchronisation d’horloge avec le compositeur sans dépenser de GPU.",
)

cpp_loop = """XrFrameState fs{XR_TYPE_FRAME_STATE};
xrWaitFrame(session, nullptr, &fs);        // Bloque pour cadencer + prédit t_display !
xrBeginFrame(session, nullptr);
std::vector<XrCompositionLayerBaseHeader*> layers;
if (fs.shouldRender) {
    xrLocateViews(session, &locateInfo, &viewState, 2, &viewCount, views);
    for (uint32_t eye = 0; eye < 2; ++eye) {
        xrAcquireSwapchainImage(swapchains[eye], nullptr, &imgIdx);
        xrWaitSwapchainImage(swapchains[eye], &waitInfo);
        RenderEye(eye, views[eye].pose, views[eye].fov, swapchainImgs[eye][imgIdx]);
        xrReleaseSwapchainImage(swapchains[eye], nullptr);
    }
    layers.push_back(reinterpret_cast<XrCompositionLayerBaseHeader*>(&projLayer));
}
XrFrameEndInfo endInfo{XR_TYPE_FRAME_END_INFO, nullptr, fs.predictedDisplayTime,
                       XR_ENVIRONMENT_BLEND_MODE_OPAQUE, (uint32_t)layers.size(), layers.data()};
xrEndFrame(session, &endInfo);             // Soumet au compositeur (ATW + distorsion)"""

S.section(
    "La boucle de trame native OpenXR en C++",
    traced_code(
        cpp_loop,
        "openxr_frame_loop.cpp",
        [
            (1, "xrWaitFrame régule le rythme CPU (throttling) et renvoie predictedDisplayTime, l’instant exact où les photons s’allumeront !"),
            (4, "En état SYNCHRONIZED (casque posé), fs.shouldRender vaut false : on saute tout le rendu GPU."),
            (5, "xrLocateViews prédit la pose 6 DoF et le FOV asymétrique des 2 yeux à l’instant futur predictedDisplayTime."),
            (7, "Protocole triple Acquire → Wait → Release garantissant qu’on n’écrit pas dans une texture relue par l’ATW."),
            (16, "xrEndFrame remet la couche de projection (et d’éventuelles couches Quad UI nettes) au compositeur."),
        ],
        size="xs",
        lang="cpp",
    ),
    tag="Animé",
    notes="Faire le lien avec la séance 5 sur la prédiction inertielle : toute la magie de latence d’OpenXR réside "
    "dans predictedDisplayTime passé à la fois à xrLocateViews, à xrLocateSpace (mains) et à xrEndFrame.",
)

S.vote(
    "Cycle de vie OpenXR",
    "Un joueur appuie sur le bouton système de sa manette : une fenêtre système semi-transparente s’ouvre devant votre application. Dans quel état OpenXR passe votre session et que doit-elle faire ?",
    [
        "État STOPPING : libérer immédiatement les swapchains et fermer la scène",
        "État VISIBLE : continuer à dessiner la scène 3D à chaque trame, mais ignorer/mettre en pause les entrées de jeu",
        "État IDLE : bloquer le thread de rendu avec Thread.Sleep(1000)",
        "État FOCUSED : continuer à faire tirer l’arme du joueur à chaque clic dans le menu système",
    ],
    "B",
    "En état VISIBLE, l’application reste visible derrière l’interface système : arrêter le rendu figerait le monde "
    "autour de la tête de l’utilisateur et provoquerait une cybermaladie instantanée.",
)

# ==============================================================================================
S.chapter("2. Espaces de référence et système d’actions OpenXR", "Coordonnées physiques cohérentes et entrées découplées du matériel")

# SVG side-view diagram of the 4 OpenXR Reference Spaces
p_sp = Plot(-2.4, 2.6, -0.35, 2.2, w=450, h=245, pad=(20, 16, 14, 18), label="Origines des quatre espaces de référence OpenXR")
# Physical room floor and play boundary
p_sp.line([(-2.2, 0), (2.4, 0)], INK2, 2.2)
p_sp.line([(-1.8, 0), (-1.8, 1.9)], AMBER, 1.4, dash="4,3")
p_sp.line([(1.8, 0), (1.8, 1.9)], AMBER, 1.4, dash="4,3")
# Stick figure player standing at x = 0.85
px = 0.85
p_sp.line([(px, 0), (px - 0.15, 0.75), (px, 1.45)], INK, 2.0)
p_sp.line([(px, 0), (px + 0.15, 0.75)], INK, 2.0)
p_sp.dots([(px, 1.62)], INK, r=8, stroke=INK)
# Origins
p_sp.dots([(0.0, 0.0)], GREEN, r=6, step=1)
p_sp.text(0.0, -0.20, "STAGE (centre pièce, y=0)", size=10.5, anchor="middle", fill=GREEN, weight=600, step=1)
p_sp.dots([(px, 0.0)], NAVY, r=6, step=2)
p_sp.text(px + 0.12, 0.18, "LOCAL_FLOOR (pieds initiaux)", size=10.5, fill=NAVY, weight=600, step=2)
p_sp.dots([(-0.6, 1.25)], STEEL, r=5.5, step=3)
p_sp.text(-0.6, 1.45, "LOCAL (tête t=0)", size=10.5, anchor="middle", fill=STEEL, weight=600, step=3)
p_sp.dots([(px + 0.08, 1.62)], RED, r=5, step=4)
p_sp.text(px + 0.22, 1.68, "VIEW (yeux)", size=10.5, fill=RED, weight=600, step=4)

S.section(
    "Les quatre espaces de référence OpenXR (XrReferenceSpaceType)",
    cols(
        stack(
            p_sp.svg(clip=False),
            caption("OpenXR utilise un repère orthonormé main droite : +X à droite, +Y vers le haut, −Z vers l’avant (1 unité = 1 m)."),
        ),
        tbl(
            ["Espace", "Origine (0,0,0)", "Usage recommandé"],
            [
                ["STAGE", "Centre du sol Guardian + rectangle borné", "Jeux room-scale debout, arènes"],
                ["LOCAL_FLOOR", "Sol vertical sous la tête au lancement", "Debout/assis universel (recommandé)"],
                ["LOCAL", "Pose initiale de la tête (recentrable)", "Cockpit assis (auto, avion, bureau)"],
                ["VIEW", "Attaché au casque en continu", "Calculs optiques (éviter pour l’UI !)"],
            ],
            cls="dense",
            steps=[1, 2, 3, 4],
        ),
        c="1.05fr 1.05fr",
    ),
    tag="Animé",
    notes="Attirer l’attention sur la différence de chiralité : OpenXR (et WebXR / glTF) est en repère main droite "
    "(−Z devant), alors qu’Unity est en repère main gauche (+Z devant). Le plugin OpenXR d’Unity convertit les poses automatiquement.",
)

S.section(
    "Système d’actions abstraites et ensembles d’actions (Action Sets)",
    cols(
        stack(
            lead("En OpenXR, le code applicatif n’interroge jamais un bouton matériel : il déclare des <b>verbes "
                 "métier typés</b> regroupés en <b>Action Sets</b> contextuels."),
            tbl(
                ["Type d’action OpenXR", "Valeur lue / écrite", "Exemple concret"],
                [
                    ["XR_ACTION_TYPE_BOOLEAN_INPUT", "bool (seuil + hystérésis)", "Jump, MenuToggle"],
                    ["XR_ACTION_TYPE_FLOAT_INPUT", "float ∈ [0, 1]", "GrabPressure, TriggerDose"],
                    ["XR_ACTION_TYPE_VECTOR2F_INPUT", "(x, y) ∈ [−1, 1]²", "MoveStick, SnapTurn"],
                    ["XR_ACTION_TYPE_POSE_INPUT", "XrSpace (6 DoF)", "GripPose, AimPose"],
                    ["XR_ACTION_TYPE_VIBRATION_OUTPUT", "fréquence, amplitude, durée", "HapticPulse"],
                ],
                cls="dense",
            ),
        ),
        stack(
            co("key", "Grip Pose vs Aim Pose", "OpenXR distingue deux poses standard sur chaque main : "
               "<b><code class=\"i\">grip/pose</code></b> (paume, pour aligner une épée ou une main virtuelle) et "
               "<b><code class=\"i\">aim/pose</code></b> (canon naturel de pointage pour lancer un rayon UI)."),
            co("tip", "Activation contextuelle", "Lorsqu’un menu pause s’ouvre, désactiver l’Action Set "
               "<code class=\"i\">gameplay</code> au profit de <code class=\"i\">ui_menu</code> coupe proprement tous "
               "les outils en un seul appel <code class=\"i\">xrSyncActions</code>.", tight=True),
        ),
        c="1.15fr 0.95fr",
    ),
    tag="Cours",
    notes="Confondre grip/pose et aim/pose est une erreur fréquente : un rayon tiré depuis grip/pose pointe ~35° trop "
    "haut et oblige l’utilisateur à casser douloureusement le poignet vers le bas !",
)

S.section(
    "Profils d’interaction et résolution par le runtime",
    cols(
        stack(
            code("""// Chemins sémantiques normalisés par Khronos :
/user/hand/left/input/select/click
/user/hand/right/input/squeeze/value
/user/hand/right/input/aim/pose
/user/hand/right/output/haptic""", "semantic_paths.txt", lang="cpp", size="xs"),
            co("def", "Suggested Bindings", "Au démarrage, l’application <em>suggère</em> ses liaisons pour les "
               "contrôleurs connus via <code class=\"i\">xrSuggestInteractionProfileBindings</code>. Le runtime reste "
               "libre de les remapper sur un nouveau casque ou un périphérique d’accessibilité.", tight=True),
        ),
        tbl(
            ["Profil d’interaction OpenXR", "Matériel couvert"],
            [
                [".../khr/simple_controller", "Profil minimal universel (select, menu, grip, aim, haptic)"],
                [".../oculus/touch_controller", "Meta Quest 2 / Pro / 3 / 3S (sticks, A/B/X/Y, capteurs capacitifs)"],
                [".../valve/index_controller", "Valve Index (gâchette, trackpad, force de préhension)"],
                [".../ext/hand_interaction_ext", "Suivi des mains nu (pincement = select, poing = squeeze)"],
            ],
            cls="dense",
        ),
        c="1fr 1.12fr",
    ),
    tag="Cours",
    notes="Grâce à XR_EXT_hand_interaction, une application conçue avec des actions abstraites (select / aim_pose) "
    "devient utilisable à mains nues presque sans écrire de code spécifique !",
)

S.exercise(
    1,
    "Architecturer la configuration OpenXR d’un simulateur chirurgical",
    qbox("Vous développez un simulateur de suture chirurgicale utilisé debout autour d’une table opératoire virtuelle "
         "(sans limites de pièce tracées au sol). L’utilisateur tient une pince de la main gauche, un porte-aiguille "
         "à dosage analogique de la main droite, et peut ouvrir un panneau de constantes vitales.")
    + ul([
        "Quel <code class=\"i\">XrReferenceSpaceType</code> choisissez-vous pour aligner automatiquement la hauteur réelle du praticien et du sol ?",
        "Listez les <b>Actions OpenXR</b> (nom, type, sous-chemin main) et leur répartition en <b>Action Sets</b>.",
        "Quelle pose (<code class=\"i\">grip</code> ou <code class=\"i\">aim</code>) liez-vous aux instruments chirurgicaux, et laquelle au pointeur du panneau de constantes ?",
    ]),
    corr([
        "<b>Espace de référence : <code class=\"i\">LOCAL_FLOOR</code></b> — place y = 0 exactement au sol physique sous le praticien sans exiger de calibrage room-scale <code class=\"i\">STAGE</code> complet.",
        "<b>Action Set <code class=\"i\">surgery</code></b> : <code class=\"i\">ToolPose</code> (<code class=\"i\">POSE</code>, left/right), <code class=\"i\">ClampClose</code> (<code class=\"i\">FLOAT</code>, squeeze/trigger analogique ∈ [0,1]), <code class=\"i\">SutureHaptic</code> (<code class=\"i\">VIBRATION</code>). "
        "<b>Action Set <code class=\"i\">vitals_ui</code></b> : <code class=\"i\">PointerPose</code> (<code class=\"i\">POSE</code>), <code class=\"i\">UIClick</code> (<code class=\"i\">BOOLEAN</code>).",
        "Les instruments tenus en main utilisent <b><code class=\"i\">grip/pose</code></b> (isomorphe à la paume), tandis que le rayon pointant le panneau utilise <b><code class=\"i\">aim/pose</code></b>.",
    ], "LOCAL_FLOOR ; 2 Action Sets (surgery / vitals_ui) ; grip/pose pour les outils, aim/pose pour le rayon UI."),
    minutes=10,
    notes="Vérifier que les étudiants pensent bien à utiliser un FLOAT (et non un BOOLEAN) pour le serrage progressif du porte-aiguille.",
)

# ==============================================================================================
S.chapter("3. Pile XR Unity et algèbre exacte du XR Origin", "Double échantillonnage de pose, téléportation sans décalage et rotation autour de la tête")

S.section(
    "Pile Unity XR et double échantillonnage Update / BeforeRender",
    cols(
        stack(
            steps_row([
                ("1. Début de trame (Update)", "Pose prédite lue pour gameplay, collisions et raycasts"),
                ("2. Simulation & Scripts", "Exécution de tous les MonoBehaviour.Update / LateUpdate"),
                ("3. Juste avant GPU (BeforeRender)", "Seconde lecture ultra-fraîche de la pose HMD + mains !"),
            ]),
            co("key", "Pourquoi échantillonner deux fois ?", "Les calculs CPU de la scène peuvent durer 5 à 8 ms. "
               "Ré-interroger OpenXR dans l’événement <b><code class=\"i\">Application.onBeforeRender</code></b> injecte "
               "les matrices de vue les plus récentes dans le pipeline de rendu, gagnant une demi-trame de latence."),
        ),
        tbl(
            ["Sous-système Unity XR", "Responsabilité"],
            [
                ["XRDisplaySubsystem", "Swapchains stéréo, FOV asymétrique, foveated rendering"],
                ["XRInputSubsystem", "Graphe des nœuds suivis, espaces LOCAL_FLOOR / STAGE, haptique"],
                ["Input System + OpenXR", "Résolution des InputActionAssets vers xrSyncActions"],
                ["TrackedPoseDriver", "Applique Update + BeforeRender sur Caméra et Contrôleurs"],
            ],
            cls="dense",
        ),
        c="1.12fr 1fr",
    ),
    tag="Cours",
    notes="Si un objet est attaché à la caméra par script dans Update() au lieu d’être enfant hiérarchique, il aura "
    "1 trame de retard par rapport à la réactualisation BeforeRender de la caméra !",
)

S.section(
    "Hiérarchie du XR Origin et chaîne de transformations",
    cols(
        code("""XR Origin                  [T_origin : déplacé par locomotion]
└── Camera Offset          [T_offset : +Y si mode Device/LOCAL]
    ├── Main Camera        [T_hmd    : piloté par TrackedPoseDriver]
    ├── Left Controller    [T_left   : piloté par TrackedPoseDriver]
    └── Right Controller   [T_right  : piloté par TrackedPoseDriver]""", "XROrigin_Hierarchy.txt", lang="python", size="sm"),
        stack(
            eq("T<sub>monde</sub>(cam) = T<sub>origin</sub> · T<sub>offset</sub> · T<sub>HMD</sub>"),
            co("warn", "Loi d’airain du développement XR", "Écrire <code class=\"i\">Camera.main.transform.position = p</code> "
               "est <b>toujours un bogue</b> : sa pose locale <code class=\"i\">T<sub>HMD</sub></code> est écrasée dès "
               "<code class=\"i\">BeforeRender</code> par le casque. Toute locomotion opère sur <b><code class=\"i\">T<sub>origin</sub></code></b>."),
        ),
        c="1.05fr 1fr",
    ),
    tag="Cours",
    notes="En mode Tracking Origin = Floor (LOCAL_FLOOR ou STAGE), Camera Offset a une translation locale (0, 0, 0) "
    "car T_HMD contient déjà la hauteur réelle des yeux au-dessus du sol.",
)

# Top-down SVG showing teleportation horizontal offset bug vs exact vector compensation
p_tp = Plot(-0.8, 9.2, -1.2, 4.4, w=450, h=235, pad=(18, 16, 14, 18), label="Algèbre de téléportation avec décalage physique dans la pièce")
# Initial playspace centered at O = (1.2, 1.5), head walked to C = (2.3, 2.4)
p_tp.rect(0.0, 0.3, 2.4, 2.4, STEEL, opacity=0.12, stroke=STEEL, step=1)
p_tp.dots([(1.2, 1.5)], STEEL, r=5, shape="s", step=1)
p_tp.dots([(2.3, 2.4)], NAVY, r=6, step=1)
p_tp.line([(1.2, 1.5), (2.3, 2.4)], AMBER, 2.2, arrow=True, step=1)
p_tp.text(1.2, 0.0, "Origin O", size=10.5, anchor="middle", fill=STEEL, weight=600, step=1)
p_tp.text(2.3, 2.8, "Tête C (Δxz)", size=10.5, anchor="middle", fill=NAVY, weight=600, step=1)

# Target T = (7.2, 2.4)
p_tp.dots([(7.2, 2.4)], GREEN, r=7, shape="x", step=2)
p_tp.text(7.2, 3.0, "Cible T", size=11, anchor="middle", fill=GREEN, weight=600, step=2)
# Naive bug: O' = T -> head lands at T + delta = (8.3, 3.3)!
p_tp.dots([(8.3, 3.3)], RED, r=5, step=2)
p_tp.line([(7.2, 2.4), (8.3, 3.3)], RED, 1.6, dash="4,3", arrow=True, step=2)
p_tp.text(8.3, 3.75, "Tête si O'=T (raté !)", size=10, anchor="middle", fill=RED, weight=600, step=2)
# Exact: O' = T - delta = (6.1, 1.5) -> head lands exactly on T!
p_tp.rect(4.9, 0.3, 2.4, 2.4, GREEN, opacity=0.12, stroke=GREEN, step=3)
p_tp.dots([(6.1, 1.5)], GREEN, r=5, shape="s", step=3)
p_tp.line([(6.1, 1.5), (7.2, 2.4)], GREEN, 2.2, arrow=True, step=3)
p_tp.text(6.1, 0.0, "O' = T − Δxz (exact)", size=10.5, anchor="middle", fill=GREEN, weight=600, step=3)

S.section(
    "Algèbre de la téléportation : compenser le décalage dans le salon",
    cols(
        stack(
            lead("Si l’utilisateur a fait deux pas de côté dans son salon, sa tête <b>P<sub>cam</sub></b> n’est plus "
                 "au-dessus de <b>P<sub>origin</sub></b> !"),
            eq("Δ<sub>xz</sub> = (P<sub>cam,x</sub> − P<sub>origin,x</sub> , 0 , P<sub>cam,z</sub> − P<sub>origin,z</sub>)"),
            eq("P′<sub>origin</sub> = P<sub>cible</sub> − Δ<sub>xz</sub>"),
            co("key", "Conservation de la hauteur réelle", "La composante verticale de Δ<sub>xz</sub> est forcée à "
               "<b>0</b> : ainsi le sol virtuel arrive sur <code class=\"i\">P<sub>cible,y</sub></code> tandis que "
               "les yeux conservent leur hauteur physique au-dessus du sol.", tight=True),
        ),
        stack(
            p_tp.svg(clip=False),
            caption("Soustraire Δxz place exactement la projection au sol de la tête sur la cible T."),
        ),
        c="1.05fr 1.05fr",
    ),
    tag="Animé",
    notes="C’est exactement ce que calcule la méthode MoveCameraToWorldLocation(Vector3) de la classe XROrigin d’Unity.",
)

# Top-down SVG showing Snap Turn bug (origin.Rotate swings player in an arc) vs RotateAround head
p_rot = Plot(-2.6, 3.0, -0.8, 3.2, w=440, h=235, pad=(18, 16, 14, 18), label="Rotation naïve autour de l'origine vs rotation autour de la tête")
p_rot.dots([(0, 0)], STEEL, r=5, shape="s")
p_rot.text(0, -0.35, "Origin O (0,0)", size=10.5, anchor="middle", fill=STEEL, weight=600)
# Player at C = (1.8, 0.8), R = sqrt(3.24 + 0.64) = 1.97
cx, cz = 1.8, 0.8
p_rot.dots([(cx, cz)], GREEN, r=6.5)
p_rot.line([(cx, cz), (cx, cz + 0.7)], GREEN, 2.2, arrow=True)
p_rot.text(cx + 0.18, cz - 0.15, "Tête C (pivote sur place)", size=10.5, fill=GREEN, weight=600)
# Arc swept by naive origin.Rotate(+90 deg around Y -> in 2D top-down (-z, x) or (z, -x))
arc_r = math.hypot(cx, cz)
th0 = math.atan2(cz, cx)
sw_pts = [(arc_r * math.cos(th0 + a), arc_r * math.sin(th0 + a)) for a in [i * math.pi / 36 for i in range(19)]]
p_rot.line(sw_pts, RED, 2.0, dash="5,3", arrow=True, step=1)
p_rot.dots([sw_pts[-1]], RED, r=5.5, step=1)
p_rot.text(-1.1, 2.35, "origin.Rotate(90°) : éjecté de 2,8 m !", size=10.5, anchor="middle", fill=RED, weight=600, step=1)
# Correct new origin position when rotating around C by +90 deg
ox_new, oz_new = cx - (-cz), cz - cx  # C + R_90(O - C)
p_rot.dots([(ox_new, oz_new)], GREEN, r=5, shape="s", step=2)
p_rot.line([(0, 0), (ox_new, oz_new)], GREEN, 1.6, dash="3,3", arrow=True, step=2)
p_rot.text(ox_new, oz_new - 0.35, "O' (RotateAround C)", size=10.5, anchor="middle", fill=GREEN, weight=600, step=2)

S.section(
    "Algèbre du Snap Turn : tourner autour de la tête, pas du XR Origin !",
    cols(
        stack(
            co("warn", "Le bogue de la fronde circulaire", "Si le joueur s’est éloigné de R = 1,8 m du centre de son "
               "salon, appeler <code class=\"i\">xrOrigin.Rotate(0, θ, 0)</code> le fait tournoyer au bout d’un bras "
               "de levier R : il est projeté latéralement de <b>2R·sin(θ/2)</b> (soit 2,55 m pour 90° !), parfois à "
               "travers un mur !"),
            eq("P′<sub>origin</sub> = P<sub>cam</sub> + R<sub>y</sub>(θ) · (P<sub>origin</sub> − P<sub>cam</sub>)"),
            eq("Q′<sub>origin</sub> = R<sub>y</sub>(θ) · Q<sub>origin</sub>"),
        ),
        stack(
            p_rot.svg(clip=False),
            code("xrOrigin.transform.RotateAround(cam.position, Vector3.up, snapAngle);", "SnapTurnExact.cs", lang="csharp", size="xs"),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Démontrer géométriquement que P'_cam = P'_origin + R_y(θ)·(P_cam − P_origin) = P_cam : la position monde "
    "des yeux reste strictement invariante pendant la rotation par crans !",
)

S.section(
    "Calcul pas à pas : Snap Turn + Téléportation en coordonnées monde",
    cols(
        stack(
            qbox("État initial : <code class=\"i\">P<sub>origin</sub> = (4, 0, 2)</code> (rotation 0°). Le joueur a "
                 "marché dans sa pièce jusqu’à <code class=\"i\">P<sub>cam,local</sub> = (1, 1.7, −2)</code>. On applique "
                 "un <b>Snap Turn de +90°</b> (autour de +Y, sens main gauche Unity : (x, z) ↦ (z, −x)), puis une "
                 "<b>téléportation vers T = (10, 0, 5)</b>."),
            tbl(
                ["Étape", "Formule appliquée", "Résultat numérique"],
                [
                    ["1. P_cam monde initial", "P_origin + P_cam,local", "(5 ; 1,7 ; 0)"],
                    ["2. Vecteur O − C", "(4, 0, 2) − (5, 1,7, 0) (en XZ)", "(−1 ; 0 ; +2)"],
                    ["3. Rotation +90° autour de C", "P'_origin = C_xz + R₉₀(−1, 0, 2) = (5,0,0) + (2,0,1)", "(7 ; 0 ; 1)"],
                    ["4. Vérif. P'_cam après rotation", "P'_origin + R₉₀(1, 1.7, −2) = (7,0,1) + (−2, 1.7, −1)", "(5 ; 1,7 ; 0) ✔ invariant !"],
                    ["5. Téléportation vers (10,0,5)", "P''_origin = T − (P'_cam,xz − P'_origin,xz) = (10,0,5) − (−2,0,−1)", "(12 ; 0 ; 6)"],
                ],
                cls="dense",
                steps=[1, 2, 3, 4, 5],
            ),
        ),
        co("ex", "Double vérification finale", "<p>Après l’étape 5, où se trouve la caméra en coordonnées monde ?</p>"
           "<p><b>P′′<sub>cam</sub> = (12, 0, 6) + (−2, 1,7, −1) = (10 ; 1,7 ; 5)</b>.</p>"
           "<p>Les pieds sont exactement en <b>(10, 0, 5)</b>, la hauteur de tête <b>1,7 m</b> est préservée et le "
           "regard a bien tourné de +90° sans aucun saut parasite !</p>"),
        c="1.35fr 0.85fr",
    ),
    tag="Exécution pas à pas",
    notes="Prendre 2 minutes au tableau sur l’étape 3 : dans le repère main gauche d’Unity (+X droite, +Y haut, +Z avant), "
    "une rotation de +90° autour de +Y envoie +Z sur +X et +X sur −Z, donc (x, z) -> (z, −x).",
)

S.exercise(
    2,
    "Algèbre du XR Origin : corriger un script de locomotion",
    qbox("Un stagiaire écrit ces deux lignes pour faire tourner le joueur de 45° puis l’amener sur un point de spawn "
         "<code class=\"i\">spawnPoint = (0, 2, 8)</code> (situé sur une plateforme à 2 m de haut) :<br>"
         "<code class=\"i\">xrOrigin.transform.Rotate(0, 45f, 0);</code><br>"
         "<code class=\"i\">xrOrigin.transform.position = spawnPoint;</code>")
    + ul([
        "Si le joueur se tenait à <b>1,6 m</b> du centre de sa zone Guardian, de quelle distance horizontale est-il involontairement déplacé par la première ligne ?",
        "Réécrivez ces 4 lignes en C# exact (sans utiliser les helpers internes de XRI) pour tourner sur place puis placer les pieds exactement sur <code class=\"i\">spawnPoint</code>.",
    ]),
    corr([
        f"<b>Déplacement parasite</b> : corde d’un arc de rayon R = 1,6 m et d’angle 45° → d = 2 × 1,6 × sin(22,5°) ≈ <b>{num(2*1.6*math.sin(math.radians(22.5)), 2)} m</b> !",
        "<b>Code C# exact</b> :<br><code class=\"i\">xrOrigin.RotateAround(cam.position, Vector3.up, 45f);</code><br>"
        "<code class=\"i\">Vector3 offsetXZ = new Vector3(cam.position.x - xrOrigin.position.x, 0f, cam.position.z - xrOrigin.position.z);</code><br>"
        "<code class=\"i\">xrOrigin.position = spawnPoint - offsetXZ;</code>",
        "Avec <code class=\"i\">offsetXZ.y = 0</code>, <code class=\"i\">xrOrigin.position.y</code> prend la valeur <b>2,0 m</b> de la plateforme et la caméra s’élève naturellement à <code class=\"i\">2,0 + hauteur_yeux</code>.",
    ], "Écart parasite de 1,22 m ; utiliser RotateAround(cam.position, Vector3.up, 45f) puis spawnPoint − offsetXZ."),
    minutes=10,
)

S.vote(
    "Rotation autour du XR Origin",
    "Un joueur a marché de 2,0 m vers l’avant dans son salon par rapport au centre du Guardian. Votre script exécute xrOrigin.transform.Rotate(0, 180, 0) pour lui faire faire demi-tour. Que se passe-t-il dans le monde virtuel ?",
    [
        "Il pivote confortablement sur lui-même sans changer de coordonnées (x, z)",
        "Il est téléporté brutalement de 4,0 m en arrière dans le monde virtuel (risquant de traverser un mur)",
        "OpenXR lève une exception InvalidOperationException",
        "Sa taille virtuelle double",
    ],
    "B",
    "En tournant autour du centre du salon situé 2 m derrière lui, le joueur passe de +2 m à −2 m par rapport à "
    "l’origine, subissant une translation instantanée de 2R = 4,0 m !",
)

# ==============================================================================================
S.chapter("4. XR Interaction Toolkit (XRI 3.x) en profondeur", "Machine à états d’interaction, couches binaires et filtres personnalisés")

# XRI Mediator & State Machine SVG
p_xri = Plot(0, 100, 0, 36, w=740, h=195, pad=(10, 10, 10, 10), label="Architecture médiateur XRI et cycle d'états")
for x, t1, t2, col in [
    (3, "IXRInteractor", "NearFar · Poke · Gaze", NAVY),
    (37, "XRInteractionManager", "Arbitre Hover / Select / Focus", AMBER),
    (71, "IXRInteractable", "Simple · Grab · Stateful", GREEN),
]:
    p_xri.rect(x, 18, 26, 14, col, opacity=0.15, stroke=col, step=1)
    p_xri.text(x + 13, 27, t1, size=11.5, anchor="middle", fill=col, weight=600, step=1)
    p_xri.text(x + 13, 21.5, t2, size=10, anchor="middle", fill=INK2, step=1)
p_xri.line([(29, 25), (37, 25)], INK2, 1.8, arrow=True, step=1)
p_xri.line([(63, 25), (71, 25)], INK2, 1.8, arrow=True, step=1)

# Bottom row: state cycle Idle -> Hover -> Select -> Activate
for i, (x, lbl, col) in enumerate([(14, "Idle", INK3), (36, "Hover (survol)", STEEL), (60, "Select (saisi)", GREEN), (84, "Activate (action)", VIOLET)]):
    p_xri.rect(x - 10, 2, 20, 10, col, opacity=0.14, stroke=col, step=2)
    p_xri.text(x, 7, lbl, size=10.5, anchor="middle", fill=col, weight=600, step=2)
    if i < 3:
        nx = [36, 60, 84][i]
        p_xri.line([(x + 10, 7), (nx - 10, 7)], INK2, 1.6, arrow=True, step=2)

S.section(
    "Architecture médiateur de XRI 3 : Interactor ↔ Manager ↔ Interactable",
    stack(
        p_xri.svg(clip=False),
        cols(
            co("def", "Découplage total par interfaces", "Une tasse (<code class=\"i\">XRGrabInteractable</code>) ignore "
               "totalement si elle est saisie par une manette Quest, un pincement de main nue ou un rayon distant : "
               "c’est le <b><code class=\"i\">XRInteractionManager</code></b> qui croise les candidats à chaque trame."),
            co("key", "Trois niveaux d’engagement", "<b>Hover</b> = cible à portée ; <b>Select</b> = bouton Grip / "
               "pincement maintenu (objet tenu) ; <b>Activate</b> = gâchette index pressée <em>pendant</em> que l’objet est tenu.",
               tight=True),
        ),
    ),
    tag="Animé",
    notes="Noter que XRI 3 découple désormais les interfaces en sous-espaces de noms clairs : Interactors, Interactables, "
    "Filtering, Transformers.",
)

S.section(
    "Les Interactors modernes de XRI 3.x",
    cards([
        ("NearFarInteractor", "Nouveauté phare de XRI 3 : fusionne en un seul composant la saisie directe par sphère proche ET le rayon courbe distant, avec bascule automatique sans conflit.", NAVY, "Remplace Direct + Ray séparés"),
        ("XRPokeInteractor", "Attaché au bout de l’index : détecte la traversée directionnelle d’un plan pour enfoncer physiquement les boutons 3D et faire défiler les Canvas UI.", GREEN, "Menus tactiles proches"),
        ("XRGazeInteractor", "Piloté par l’eye-tracker OpenXR (ou l’axe tête) : publie le survol oculaire et s’associe à un pincement manuel pour le paradigme Gaze + Pinch.", VIOLET, "Assistance & visionOS-like"),
        ("XRSocketInteractor", "Emplacement magnétique dans le monde (étui à la ceinture, serrure, fusible) qui attire et verrouille un Interactable compatible.", AMBER, "Inventaire diégétique"),
        ], n=2, small=True),
    tag="Cours",
    notes="Avant XRI 3, avoir un XRDirectInteractor et un XRRayInteractor sur la même main obligeait à écrire un "
    "gestionnaire d’exclusion mutuelle complexe pour ne pas attraper un objet distant tout en tenant une épée.",
)

S.section(
    "Masques binaires d’InteractionLayerMask",
    cols(
        stack(
            co("warn", "Ne confondez pas Physics Layer et Interaction Layer !", "Les <b>Physics Layers</b> d’Unity "
               "gouvernent les rebonds de <code class=\"i\">Rigidbody</code> et les <code class=\"i\">Physics.Raycast</code>. "
               "Les <b>Interaction Layers</b> (masque 32 bits propre à XRI) filtrent <em>qui a le droit d’interagir avec quoi</em> : "
               "une clé doit rebondir sur le sol physique sans que le rayon de téléportation ne puisse « saisir » la clé !"),
            eq("(Mask<sub>Interactor</sub> &amp; Mask<sub>Interactable</sub>) ≠ 0"),
        ),
        tbl(
            ["Bit / Couche XRI", "Masque hex", "Interactors abonnés", "Interactables marqués"],
            [
                ["0 : Default", "0x01", "NearFarInteractor", "Objets courants"],
                ["1 : Teleport", "0x02", "Teleport Ray (stick avant)", "TeleportationArea / Anchor"],
                ["2 : UI_Poke", "0x04", "XRPokeInteractor (index)", "Boutons 3D & Canvas"],
                ["3 : BatterySlot", "0x08", "XRSocketInteractor (robot)", "Cellule d’énergie uniquement"],
            ],
            cls="dense",
        ),
        c="1fr 1.12fr",
    ),
    tag="Cours",
    notes="L’exemple du BatterySlot est très parlant : grâce au bit dédié 0x08, impossible d’insérer par erreur un "
    "tournevis dans le logement de la batterie, alors que la main du joueur porte le masque 0x01 | 0x08 pour saisir les deux !",
)

filter_cs = """using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Filtering;
using UnityEngine.XR.Interaction.Toolkit.Interactables;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

public class TwoHandHeavyFilter : MonoBehaviour, IXRSelectFilter {
    public bool canProcess => isActiveAndEnabled;
    public float requiredGripStrength = 0.85f;

    public bool Process(IXRSelectInteractor interactor, IXRSelectInteractable interactable) {
        // Autorise un socket d'établi sans condition, mais exige une pression franche à la main
        if (interactor is XRSocketInteractor) return true;
        if (interactor is XRBaseInputInteractor inputCtrl)
            return inputCtrl.selectInput.ReadValue() >= requiredGripStrength;
        return true;
    }
}"""

S.section(
    "Points d’attache, Dynamic Attach et filtres C# (IXRSelectFilter)",
    cols(
        stack(
            co("def", "Attach Transform vs Dynamic Attach", ul([
                "<b>Attach Transform fixe</b> : indispensable pour un outil orienté (perceuse, raquette) afin que la poignée s’aligne toujours dans la paume.",
                "<b>Use Dynamic Attach</b> : conserve le point exact où les doigts ont touché l’objet (idéal pour soulever un grand panneau ou un livre sans qu’il ne saute au centre de la main).",
            ])),
            co("tip", "Injecter des règles métier propres", "Au lieu de modifier le code de XRI, implémentez "
               "<b><code class=\"i\">IXRSelectFilter</code></b> (ou <code class=\"i\">IXRHoverFilter</code>) pour "
               "veto une saisie dynamiquement.", tight=True),
        ),
        code(filter_cs, "TwoHandHeavyFilter.cs", lang="csharp", size="xs"),
        c="1fr 1.15fr",
    ),
    tag="Cours",
    notes="Mentionner aussi IXRGrabTransformer dans XRI 3, qui permet d’injecter une contrainte cinématique (ex. "
    "levier rotatif 1 axe ou tiroir glissière) sans sous-classer XRGrabInteractable.",
)

S.exercise(
    3,
    "Implémenter un filtre de clé codée (IXRSelectFilter)",
    qbox("Un coffre industriel possède une serrure équipée d’un <code class=\"i\">XRSocketInteractor</code>. Trois "
         "badges magnétiques (rouge, bleu, vert), tous sur l’Interaction Layer <code class=\"i\">Keycard</code>, "
         "portent un composant <code class=\"i\">BadgeTag { public int clearanceLevel; }</code>. La serrure ne doit "
         "accepter que les badges de niveau <b>≥ 3</b>.")
    + ul([
        "Pourquoi les <code class=\"i\">InteractionLayerMask</code> seuls deviennent-ils lourds si l’usine comporte 50 niveaux d’accréditation ?",
        "Écrivez la méthode <code class=\"i\">Process(interactor, interactable)</code> d’un <code class=\"i\">ClearanceFilter : MonoBehaviour, IXRSelectFilter</code> attaché au Socket.",
    ]),
    corr([
        "<b>Limite des masques binaires</b> : un <code class=\"i\">InteractionLayerMask</code> est codé sur <b>32 bits</b> maximum (32 couches au total dans tout le projet).",
        "<b>Implémentation du filtre</b> :<br>"
        "<code class=\"i\">public bool Process(IXRSelectInteractor interactor, IXRSelectInteractable interactable) {</code><br>"
        "<code class=\"i\">&nbsp;&nbsp;return interactable.transform.TryGetComponent&lt;BadgeTag&gt;(out var tag) &amp;&amp; tag.clearanceLevel &gt;= 3;</code><br>"
        "<code class=\"i\">}</code>",
        "On enregistre ensuite ce composant dans la liste <code class=\"i\">Select Filters</code> du <code class=\"i\">XRSocketInteractor</code>.",
    ], "32 bits max pour les couches ; TryGetComponent<BadgeTag>(out var tag) && tag.clearanceLevel >= 3 dans IXRSelectFilter."),
    minutes=8,
)

# ==============================================================================================
S.chapter("5. Ingénierie C# temps réel à 90 Hz : physique, zéro-GC et profilage", "Éliminer le jitter physique et les pauses du ramasse-miettes")

S.section(
    "Synchronisation physique à 90 Hz / 120 Hz : vaincre le battement",
    cols(
        stack(
            lead("Par défaut dans Unity, <code class=\"i\">Time.fixedDeltaTime = 0,02 s</code> (<b>50 Hz</b>), alors "
                 "qu’un casque rafraîchit à <b>90 Hz</b> (11,11 ms)."),
            tbl(
                ["Trame casque (90 Hz)", "Temps cumulé (ms)", "Appels FixedUpdate (pas 20 ms)"],
                [
                    ["Trame 1", "11,1 ms", "0 appel → l’objet tenu reste figé !"],
                    ["Trame 2", "22,2 ms", "1 appel (t = 20 ms)"],
                    ["Trame 3", "33,3 ms", "0 appel → l’objet tenu reste figé !"],
                    ["Trame 4", "44,4 ms", "1 appel (t = 40 ms)"],
                    ["Trame 9", "100,0 ms", "1 appel (rattrapage périodique)"],
                ],
                cls="dense c",
            ),
        ),
        stack(
            co("warn", "Conséquence visuelle immédiate", "La main (mise à jour à 90 Hz) avance à chaque image, mais "
               "le <code class=\"i\">Rigidbody</code> tenu n’avance qu’une image sur deux : l’objet <b>vibre violemment "
               "(judder)</b> devant les yeux !"),
            code("""// Au démarrage ou sur changement de fréquence OpenXR :
float hz = XRDevice.refreshRate > 30f ? XRDevice.refreshRate : 90f;
Time.fixedDeltaTime = 1f / hz;
// Et activer rb.interpolation = RigidbodyInterpolation.Interpolate;""", "SyncPhysicsXR.cs", lang="csharp", size="xs"),
        ),
        c="1.12fr 1fr",
    ),
    tag="Cours",
    notes="Sur Meta Quest 3, la fréquence d’affichage peut changer dynamiquement entre 72 Hz, 90 Hz et 120 Hz : "
    "s’abonner à l’événement de changement de refresh rate pour recalculer fixedDeltaTime à la volée.",
)

# Frame budget bar SVG (11.11 ms at 90 Hz) comparing clean frame vs GC spike frame
p_gc = Plot(0, 18, 0, 26, w=450, h=220, pad=(14, 14, 14, 28), label="Budget trame 11,1 ms à 90 Hz et impact d'un pic GC")
p_gc.axes(xticks=[0, 5, 11.11, 15], yticks=[], xlabel="durée de trame (ms)", grid=True)
# Clean frame
p_gc.rect(0, 15, 3.2, 6, NAVY, opacity=0.25, stroke=NAVY, step=1)
p_gc.text(1.6, 18, "Update 3,2", size=9.8, anchor="middle", fill=NAVY, weight=600, step=1)
p_gc.rect(3.2, 15, 2.6, 6, GREEN, opacity=0.25, stroke=GREEN, step=1)
p_gc.text(4.5, 18, "Phys 2,6", size=9.8, anchor="middle", fill=GREEN, weight=600, step=1)
p_gc.rect(5.8, 15, 3.4, 6, STEEL, opacity=0.25, stroke=STEEL, step=1)
p_gc.text(7.5, 18, "Render 3,4", size=9.8, anchor="middle", fill=STEEL, weight=600, step=1)
p_gc.text(9.6, 18, "9,2 ms ✔ (90 Hz)", size=10.5, fill=GREEN, weight=600, step=1)
# GC spike frame
p_gc.rect(0, 4, 3.2, 6, NAVY, opacity=0.25, stroke=NAVY, step=2)
p_gc.rect(3.2, 4, 7.8, 6, RED, opacity=0.30, stroke=RED, step=2)
p_gc.text(7.1, 7, "GC.Collect 7,8 ms !", size=10.2, anchor="middle", fill=RED, weight=600, step=2)
p_gc.rect(11.0, 4, 6.0, 6, AMBER, opacity=0.25, stroke=AMBER, step=2)
p_gc.text(14.0, 7, "17 ms ✘ raté", size=10, anchor="middle", fill=RED, weight=600, step=2)
# 11.11 ms deadline line
p_gc.line([(11.11, 1), (11.11, 24)], RED, 2.0, dash="4,3")
p_gc.text(11.3, 23.5, "V-Sync 11,11 ms", size=10, fill=RED, weight=600)

S.section(
    "Le budget de 11,11 ms et l’ennemi n°1 en C# : le Garbage Collector",
    cols(
        stack(
            co("warn", "Pourquoi le GC d’Unity fait décrocher la VR", "Unity (Mono / IL2CPP) utilise le ramasse-miettes "
               "<b>Boehm-Demers-Weiser</b>, non générationnel et non compactant. Même en mode incrémental, allouer "
               "quelques kilooctets par trame finit par déclencher un balayage du tas de <b>4 à 12 ms</b>."),
            co("key", "Pénalité binaire du V-Sync XR", "Dépasser <b>11,11 ms</b> de seulement 0,3 ms fait rater la "
               "fenêtre du compositeur : la cadence chute brutalement de <b>90 Hz à 45 Hz</b> (synthèse ASW/SpaceWarp), "
               "créant un dédoublement visible sur les mains en mouvement !", tight=True),
        ),
        stack(
            p_gc.svg(),
            caption("Une seule pause GC fait exploser l’échéance stricte de 11,11 ms."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Sur casque mobile (Quest 3, processeur Snapdragon XR2 Gen 2), le cache L2 est plus petit que sur PC : le "
    "balayage mémoire du GC Boehm coûte 3 à 4 fois plus cher qu’en test Éditeur sur station de travail !",
)

S.section(
    "Patrons C# « Zéro-GC » dans les boucles chaudes (Update / FixedUpdate)",
    tbl(
        ["Anti-patron qui alloue sur le tas (GC.Alloc)", "Coût caché à 90 Hz", "Patron Zéro-GC recommandé"],
        [
            ["Physics.RaycastAll / OverlapSphere", "Nouveau tableau RaycastHit[] / trame", "Physics.RaycastNonAlloc(ray, hitBuf) avec buffer fixe"],
            ["using System.Linq (.Where, .OrderBy, .ToList)", "Itérateurs + closures + listes (~1–4 Ko/f)", "Boucle for indexée sur List<T> pré-allouée (.Clear())"],
            ["uiText.text = $\"PV : {hp}\" à chaque trame", "Nouvelle string immuable 90×/s", "Mettre à jour uniquement quand hp != prevHp (dirty flag)"],
            ["Instantiate / Destroy (balles, étincelles)", "Pics d’allocation + fragmentation", "UnityEngine.Pool.ObjectPool<T> préchauffé au chargement"],
            ["foreach sur interface IEnumerable non typée", "Boxing de l’énumérateur struct → heap", "Boucle for (int i = 0; i < list.Count; i++)"],
        ],
        cls="dense",
        steps=[1, 2, 3, 4, 5],
    ),
    tag="Animé",
    notes="Règle d’équipe industrielle en VR : 0 octet dans la colonne GC Alloc du Unity Profiler pendant toute la "
    "boucle de gameplay nominale.",
)

zerogc_cs = """public class ZeroGcProximityScanner : MonoBehaviour {
    private readonly Collider[] _hits = new Collider[16]; // Alloué 1 seule fois !

    public Transform FindClosestTarget(Vector3 center, float radius, LayerMask mask) {
        int count = Physics.OverlapSphereNonAlloc(center, radius, _hits, mask);
        Transform best = null;
        float bestSqr = float.MaxValue;
        for (int i = 0; i < count; i++) {
            float sqr = (_hits[i].transform.position - center).sqrMagnitude;
            if (sqr < bestSqr) { bestSqr = sqr; best = _hits[i].transform; }
        }
        return best; // 0 octet alloué sur le tas, 0 racine carrée inutile !
    }
}"""

S.section(
    "Refactorisation C# vers zéro allocation mémoire",
    traced_code(
        zerogc_cs,
        "ZeroGcProximityScanner.cs",
        [
            (1, "Buffer réutilisable de taille fixe alloué une seule fois à l’instanciation du composant."),
            (4, "OverlapSphereNonAlloc remplit _hits sur place et renvoie le nombre exact count de colliders touchés."),
            (8, "sqrMagnitude compare les distances au carré, économisant count appels à Mathf.Sqrt à chaque trame."),
            (11, "Résultat : 0 octet dans GC.Alloc même exécuté sur les deux mains 90 fois par seconde."),
        ],
        size="xs",
        lang="csharp",
    ),
    tag="Animé",
    notes="Note Unity 6 / 2023+ : Physics.OverlapSphereNonAlloc reste supporté ou s’écrit via OverlapSphereCommands "
    "(Physics Job System) avec NativeArray pré-alloué pour paralléliser sur plusieurs cœurs.",
)

S.section(
    "Méthodologie de profilage XR sur cible autonome",
    cols(
        steps_row([
            ("1. OVR Metrics / HUD", "Observer en casque App FPS, Stale Frames, CPU/GPU Level"),
            ("2. Unity Profiler (Autoconnect)", "Identifier CPU-bound (Main/Render) vs GPU-bound + colonne GC Alloc"),
            ("3. Frame Debugger / RenderDoc", "Auditer Draw Calls, overdraw transparent et MSAA 4× tile-based"),
        ]),
        tbl(
            ["Symptôme mesuré", "Diagnostic probable", "Action corrective prioritaire"],
            [
                ["CPU Main > 11 ms, GPU = 5 ms", "Scripts / Physique / GC", "Zéro-GC, réduire sous-pas physiques, Burst/Jobs"],
                ["Render Thread > 11 ms", "Trop de Draw Calls (> 200)", "SRP Batcher, GPU Instancing, fusionner matériaux"],
                ["GPU > 11 ms sur mobile", "Fill-rate / Shaders lourds", "Fixed Foveated Rendering, Single-Pass Instanced, MSAA 4× sans post-process"],
            ],
            cls="dense",
        ),
        c="0.95fr 1.18fr",
    ),
    tag="Méthode",
    notes="Rappeler qu’il ne faut JAMAIS profiler les performances en mode Play dans l’Éditeur PC pour juger un casque "
    "mobile (architecture GPU Tile-Based Deferred Rendering radicalement différente sur Quest/Pico).",
)

S.exercise(
    4,
    "Chasser les allocations mémoire cachées dans un script VR",
    qbox("Ce script exécuté à 90 Hz sur chaque main provoque 3,8 Ko d’allocations GC par trame et des micro-gels :")
    + code("""void Update() {
    var hits = Physics.OverlapSphere(transform.position, 0.5f);
    var sorted = hits.Where(h => h.CompareTag("Tool"))
                     .OrderBy(h => Vector3.Distance(transform.position, h.transform.position)).ToList();
    statusLabel.text = "Outils proches : " + sorted.Count;
}""", "LeakyHand.cs", lang="csharp", size="xs")
    + ul([
        "Identifiez les <b>cinq sources distinctes d’allocations sur le tas</b> dans ces 5 lignes.",
        "Proposez la stratégie de remplacement zéro-GC pour chacune.",
    ]),
    corr([
        "<b>1. <code class=\"i\">Physics.OverlapSphere</code></b> : alloue un <code class=\"i\">Collider[]</code> neuf → remplacer par <code class=\"i\">OverlapSphereNonAlloc</code>.",
        "<b>2. <code class=\"i\">CompareTag(\"Tool\")</code> dans lambda <code class=\"i\">Where</code> + <code class=\"i\">OrderBy</code></b> : la capture de <code class=\"i\">this</code> dans le second lambda alloue une <b>closure</b> + deux itérateurs LINQ.",
        "<b>3. <code class=\"i\">.ToList()</code></b> : alloue une nouvelle <code class=\"i\">List&lt;Collider&gt;</code> et son tableau interne → boucle <code class=\"i\">for</code> gardant le minimum en O(n).",
        "<b>4 &amp; 5. <code class=\"i\">\"Outils proches : \" + sorted.Count</code></b> : boxing de l’<code class=\"i\">int</code> (selon surcharge) et allocation d’une nouvelle <code class=\"i\">string</code> à 90 Hz même si le compte n’a pas changé → mémoriser <code class=\"i\">_prevCount</code> et pré-allouer un petit tableau de chaînes <code class=\"i\">\"Outils proches : 0\"..\"16\"</code>.",
    ], "5 fuites GC éliminées : OverlapSphereNonAlloc + boucle for sqrMagnitude sans LINQ/closure + cache dirty-flag sur le texte."),
    minutes=10,
)

S.vote(
    "Diagnostic au Profiler VR",
    "Sur un casque réglé à 90 Hz, votre scène tourne fluidement à 7,5 ms/trame, mais toutes les 4 secondes exactement, une trame unique bondit à 16,2 ms sur le thread principal CPU, provoquant un accroc visible. Quelle est la cause la plus probable ?",
    [
        "La résolution des textures KTX2 est trop élevée pour la VRAM",
        "Des allocations mémoire répétées dans Update() remplissent le tas managé et déclenchent périodiquement une passe du Garbage Collector",
        "L’espace de référence STAGE a dérivé de 10 mètres",
        "Le filtre 1€ divise par zéro toutes les 4 secondes",
    ],
    "B",
    "La signature en « peigne périodique » sur le CPU Main Thread est caractéristique de l’accumulation de petites "
    "allocations par trame jusqu’au seuil de déclenchement du GC.",
)

S.section(
    "Synthèse de la séance 8",
    cols(
        co("key", "Ce qu’il faut retenir", ul([
            "<b>OpenXR</b> découple moteurs et casques (M + N) via le Loader, la machine à états (<b>VISIBLE ≠ FOCUSED</b>) et <code class=\"i\">predictedDisplayTime</code>.",
            "Utilisez <b><code class=\"i\">LOCAL_FLOOR</code></b> ou <b><code class=\"i\">STAGE</code></b>, et séparez <b><code class=\"i\">grip/pose</code></b> (outils) de <b><code class=\"i\">aim/pose</code></b> (rayons).",
            "<b>Algèbre XR Origin</b> : téléportez par <code class=\"i\">T − Δ<sub>xz</sub></code> et tournez par <code class=\"i\">RotateAround(cam.position, up, θ)</code>.",
            "<b>XRI 3.x</b> : combinez <code class=\"i\">NearFarInteractor</code>, masques 32 bits <code class=\"i\">InteractionLayerMask</code> et <code class=\"i\">IXRSelectFilter</code>.",
            "<b>90 Hz constants</b> : alignez <code class=\"i\">fixedDeltaTime = 1/Hz</code> et visez <b>0 octet GC.Alloc</b> par trame (<code class=\"i\">NonAlloc</code>, pools).",
        ])),
        cards([
            ("Prochaine séance (S09)", "Nous quittons l’environnement virtuel fermé pour ancrer la 3D dans le monde réel : ARKit/ARCore/AR Foundation, détection de plans RANSAC, éclairage, occlusion LiDAR et WebXR dans le navigateur.", GREEN, "AR Mobile & WebXR"),
        ], n=1),
        c="1.35fr 0.85fr",
    ),
)

S.write()
