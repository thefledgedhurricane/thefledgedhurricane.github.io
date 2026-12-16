"""XR · Séance 4 : Géométrie 3D, repères, matrices homogènes et quaternions."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Session, caption, cards,
                 co, code, cols, corr, eq, esc, lead, legend, num, qbox, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s04-geometrie-3d-transformations-quaternions",
    "Géométrie 3D, repères et quaternions",
    "Algèbre vectorielle, conversion main droite / main gauche, matrices homogènes 4×4, graphe de scène, blocage de cardan, quaternions unitaires et SLERP",
    part="Mathématiques 3D, suivi et rendu",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "La grammaire géométrique des mondes immersifs",
    steps_row([
        ("Vecteurs & repères", "Produits scalaire/vectoriel, main droite vs main gauche"),
        ("Matrices 4×4", "Coordonnées homogènes, T·R·S, inverse rigide et graphe de scène"),
        ("Euler & cardan", "Preuve algébrique de la perte d’un degré de liberté à ±90°"),
        ("Quaternions & S³", "Algèbre de Hamilton, Rodrigues, SLERP et Swing-Twist"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "utiliser le <b>produit scalaire</b> (cône de regard) et le <b>produit vectoriel</b> (base locale <code class=\"i\">LookRotation</code>) ;",
        "convertir points, matrices et quaternions entre <b>OpenXR (main droite)</b> et <b>Unity (main gauche)</b> par réflexion ;",
        "composer une chaîne cinématique <b>4×4 homogène</b> et inverser analytiquement une pose rigide 6 DoF ;",
        "démontrer algébriquement le <b>blocage de cardan (gimbal lock)</b> sur un produit de matrices d’Euler ;",
        "appliquer un <b>quaternion unitaire</b>, éviter le piège antipodal <b>q ≡ −q</b> et choisir entre <b>NLERP</b> et <b>SLERP</b>.",
    ])),
    notes="Cette quatrième séance ouvre le deuxième volet du cours : les fondations mathématiques et algorithmiques "
    "d’un moteur XR. Chaque trame à 90 Hz exécute des milliers de changements de repères entre capteurs, mains, tête "
    "et yeux : une seule erreur de signe ou d’ordre matriciel suffit à briser l’illusion spatiale.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Algèbre vectorielle pour l’interaction 3D", "Tester un regard, orienter une surface et bâtir un repère")


def fov_cone_svg():
    p = Plot(-1.2, 3.4, -1.7, 1.7, w=450, h=280, pad=(24, 18, 18, 24), label="Test de cône de regard par produit scalaire")
    # Origin = head H at (0, 0), gaze g along +x in 2D top-down schematic
    alpha = math.radians(32)
    r = 2.9
    cone_pts = [(0, 0)] + [(r * math.cos(alpha * (1 - 2 * i / 30)), r * math.sin(alpha * (1 - 2 * i / 30))) for i in range(31)] + [(0, 0)]
    d_poly = "M" + "L".join(f"{p.sx(x):.1f},{p.sy(y):.1f}" for x, y in cone_pts) + "Z"
    p.raw(f'<path d="{d_poly}" fill="{GREEN}" opacity="0.11"/>', step=1)
    p.line([(0, 0), (r * math.cos(alpha), r * math.sin(alpha))], GREEN, 1.6, dash="5 4", step=1)
    p.line([(0, 0), (r * math.cos(-alpha), r * math.sin(-alpha))], GREEN, 1.6, dash="5 4", step=1)
    p.line([(0, 0), (2.6, 0)], NAVY, 2.8, arrow=True, step=1)
    p.dots([(0, 0)], INK, r=6)
    p.text(-0.15, -0.25, "Casque H", size=12, anchor="end", fill=INK, weight=600)
    p.text(2.65, 0.14, "regard ĝ", size=12, fill=NAVY, weight=600, step=1)
    p.text(1.75, 0.92, "α = 32°", size=11.5, fill=GREEN, weight=600, step=1)
    # Target A inside cone
    ax, ay = 2.2, 0.72
    p.line([(0, 0), (ax, ay)], GREEN, 2.0, arrow=True, step=2)
    p.dots([(ax, ay)], GREEN, r=5.5, step=2)
    ca = ax / math.hypot(ax, ay)
    p.text(ax + 0.1, ay + 0.15, f"Cible A (cos θ = {num(ca, 2)} ≥ 0,85)", size=11.5, fill=GREEN, weight=600, step=2)
    # Target B outside cone
    bx, by = 1.1, -1.32
    p.line([(0, 0), (bx, by)], RED, 2.0, arrow=True, step=3)
    p.dots([(bx, by)], RED, r=5.5, step=3)
    cb = bx / math.hypot(bx, by)
    p.text(bx + 0.12, by - 0.1, f"Cible B (cos θ = {num(cb, 2)} < 0,85)", size=11.5, fill=RED, weight=600, step=3)
    return p.svg(clip=False)


S.section(
    "Produit scalaire : cône de regard et test de pente",
    cols(
        stack(
            fov_cone_svg(),
            caption("Vue de dessus : tester l’appartenance au cône d’ouverture 2α se réduit à une comparaison de cosinus, "
                    "sans aucun appel coûteux à <code class=\"i\">arccos</code>."),
        ),
        stack(
            eq("a · b = a<sub>x</sub>b<sub>x</sub> + a<sub>y</sub>b<sub>y</sub> + a<sub>z</sub>b<sub>z</sub> = ‖a‖ ‖b‖ cos θ"),
            co("def", "Deux tests omniprésents en XR", ul([
                "<b>Sélection au regard (gaze cone)</b> : avec <b>ĝ</b> unitaire et <b>d̂ = (P − H) / ‖P − H‖</b>, "
                "la cible P est dans le demi-cône α ssi <b>ĝ · d̂ ≥ cos α</b>.",
                "<b>Téléportation VR sur sol praticable</b> : un point d’impact de normale unitaire <b>n̂</b> est un sol "
                "(pente ≤ 30°) ssi <b>n̂ · ŷ ≥ cos 30° ≈ 0,866</b>.",
            ])),
            co("tip", "Signe géométrique immédiat", "Pour deux vecteurs unitaires : <b>+1</b> = colinéaires même sens, "
               "<b>0</b> = orthogonaux (90°), <b>&lt; 0</b> = derrière l’observateur (demi-espace arrière).", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Insister sur l’économie CPU/GPU : on précalcule cos(alpha) une seule fois. Éviter acos() évite à la fois "
    "une fonction transcendante coûteuse et un NaN si l’arrondi flottant produit 1,0000001.",
)


def basis_svg():
    p = Plot(-1.6, 2.2, -1.1, 2.1, w=430, h=270, pad=(18, 18, 18, 18), label="Construction d'une base orthonormée locale")
    # Pseudo-3D isometric projection from origin (0, 0)
    p.line([(0, 0), (0.0, 1.75)], INK3, 1.6, dash="4 4", arrow=True, step=1)
    p.text(0.08, 1.82, "up monde ŷ", size=11.5, fill=INK3, step=1)
    # Forward fhat tilted up-right
    fx, fy = 1.45, 0.72
    p.line([(0, 0), (fx, fy)], NAVY, 2.8, arrow=True, step=1)
    p.text(fx + 0.08, fy + 0.05, "1. avant f̂", size=12, fill=NAVY, weight=600, step=1)
    # Right rhat = normalize(up x f) or (f x up)
    rx, ry = 1.15, -0.68
    p.line([(0, 0), (rx, ry)], RED, 2.6, arrow=True, step=2)
    p.text(rx + 0.08, ry - 0.05, "2. droite r̂", size=12, fill=RED, weight=600, step=2)
    # True up uhat = f x r (orthogonal to f)
    ux, uy = -0.62, 1.38
    p.line([(0, 0), (ux, uy)], GREEN, 2.6, arrow=True, step=3)
    p.text(ux - 0.08, uy + 0.14, "3. haut local û", size=12, anchor="end", fill=GREEN, weight=600, step=3)
    p.dots([(0, 0)], INK, r=5)
    return p.svg(clip=False)


S.section(
    "Produit vectoriel : normales et base locale (LookRotation)",
    cols(
        stack(
            eq("a × b = (a<sub>y</sub>b<sub>z</sub> − a<sub>z</sub>b<sub>y</sub>, "
               "a<sub>z</sub>b<sub>x</sub> − a<sub>x</sub>b<sub>z</sub>, "
               "a<sub>x</sub>b<sub>y</sub> − a<sub>y</sub>b<sub>x</sub>)"),
            co("def", "Algorithme LookRotation (repère main droite, −Z avant)", ul([
                "<b>1. Axe arrière</b> : <b>ẑ = −normalize(cible − origine)</b> (car l’avant OpenXR est −Z).",
                "<b>2. Axe droit</b> : <b>x̂ = normalize(up<sub>monde</sub> × ẑ)</b>, perpendiculaire au plan vertical.",
                "<b>3. Axe haut vrai</b> : <b>ŷ<sub>local</sub> = ẑ × x̂</b> (déjà unitaire car ẑ ⊥ x̂).",
            ])),
            co("warn", "Singularité colinéaire", "Si l’utilisateur regarde exactement au zénith (<b>ẑ ∥ up<sub>monde</sub></b>), "
               "le produit vectoriel s’annule (‖up × ẑ‖ = 0) : il faut basculer sur un vecteur de secours.", tight=True),
        ),
        stack(
            basis_svg(),
            caption("Procédé de Gram-Schmidt par double produit vectoriel : les colonnes [x̂ | ŷ<sub>local</sub> | ẑ] "
                    "forment directement la matrice de rotation 3×3."),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Faire mimer la règle de la main droite aux étudiants : pouce sur x̂ (droite), index sur ŷ (haut), majeur sur "
    "ẑ (arrière, donc vers soi quand on regarde l’écran : −Z pointe dans l’écran).",
)

S.section(
    "Construire un repère de visée pas à pas",
    cols(
        stack(
            qbox("<b>Données (OpenXR) :</b> la main en <b>H = (0 ; 1,2 ; 0)</b> pointe un rayon vers la cible "
                 "<b>P = (0,6 ; 1,2 ; −0,8)</b>, avec <b>up<sub>monde</sub> = (0 ; 1 ; 0)</b>."),
            tbl(["Étape", "Formule", "Résultat numérique"], [
                ["Direction visée d", "P − H", "(0,6 ; 0 ; −0,8), norme = √(0,36 + 0,64) = 1,0"],
                ["Axe +Z local (ẑ)", "−d / ‖d‖", "(−0,6 ; 0 ; 0,8)"],
                ["Axe +X local (x̂)", "normalize((0,1,0) × ẑ)", "(0,8 ; 0 ; 0,6)"],
                ["Axe +Y local (ŷ)", "ẑ × x̂", "(0 ; 1 ; 0)"],
                ["Vérification", "x̂ · ẑ et det[x̂, ŷ, ẑ]", "0,8(−0,6) + 0,6(0,8) = 0 ; det = +1"],
            ], cls="dense", steps=[1, 2, 3, 4, 5]),
        ),
        stack(
            eq("R<sub>outil</sub> = <span style=\"font-family:monospace\">"
               "[[0,8, 0, −0,6], [0, 1, 0], [0,6, 0, 0,8]]</span>", step=5),
            co("ex", "Lecture directe des colonnes", "Dans toute matrice de rotation 3×3 (convention vecteurs-colonnes), "
               "les <b>trois colonnes</b> sont exactement les coordonnées monde des axes locaux <b>x̂, ŷ, ẑ</b>."),
            co("tip", "Équivalent Unity (main gauche, +Z avant)", "En Unity, l’avant est <b>+Z</b> : on pose directement "
               "<b>ẑ = +normalize(P − H)</b>, puis <b>x̂ = normalize(up × ẑ)</b> en produit main gauche.", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Cet exemple numérique simple (triangle pythagoricien 3-4-5 → 0,6 et 0,8) permet de vérifier à main levée "
    "que la matrice construite est orthogonale (RᵀR = I) et directe (det R = +1).",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Repères 3D et conversion main droite / main gauche", "Passer sans erreur entre OpenXR, Blender, Unity et Unreal")


def handedness_svg():
    parts = [
        '<defs>'
        f'<marker id="ax-r" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="{RED}"/></marker>'
        f'<marker id="ax-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="{GREEN}"/></marker>'
        f'<marker id="ax-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0L10,5L0,10z" fill="{NAVY}"/></marker>'
        '</defs>'
    ]
    # Left panel: OpenXR (Right-handed: +X right, +Y up, -Z forward into screen, +Z towards viewer)
    ox, oy = 105, 165
    parts.append(f'<rect x="12" y="12" width="215" height="226" rx="6" fill="{CANVAS}" stroke="{LINE}"/>')
    parts.append(f'<text x="119" y="34" font-size="13" text-anchor="middle" fill="{INK}" font-weight="700">OpenXR / WebXR (Main droite)</text>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+78}" y2="{oy}" stroke="{RED}" stroke-width="2.6" marker-end="url(#ax-r)"/>')
    parts.append(f'<text x="{ox+84}" y="{oy+4}" font-size="12" fill="{RED}" font-weight="600">+X (droite)</text>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy-82}" stroke="{GREEN}" stroke-width="2.6" marker-end="url(#ax-g)"/>')
    parts.append(f'<text x="{ox}" y="{oy-90}" font-size="12" text-anchor="middle" fill="{GREEN}" font-weight="600">+Y (haut)</text>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox-52}" y2="{oy+44}" stroke="{NAVY}" stroke-width="2.6" marker-end="url(#ax-b)"/>')
    parts.append(f'<text x="{ox-58}" y="{oy+58}" font-size="11.5" fill="{NAVY}" font-weight="600">+Z (arrière)</text>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+48}" y2="{oy-40}" stroke="{NAVY}" stroke-width="1.8" stroke-dasharray="4 3" marker-end="url(#ax-b)"/>')
    parts.append(f'<text x="{ox+53}" y="{oy-44}" font-size="11.5" fill="{NAVY}">−Z (avant)</text>')
    # Right panel: Unity (Left-handed: +X right, +Y up, +Z forward into screen)
    ux, uy = 335, 165
    parts.append(f'<rect x="243" y="12" width="215" height="226" rx="6" fill="{CANVAS}" stroke="{LINE}"/>')
    parts.append(f'<text x="350" y="34" font-size="13" text-anchor="middle" fill="{INK}" font-weight="700">Unity C# (Main gauche)</text>')
    parts.append(f'<line x1="{ux}" y1="{uy}" x2="{ux+78}" y2="{uy}" stroke="{RED}" stroke-width="2.6" marker-end="url(#ax-r)"/>')
    parts.append(f'<text x="{ux+84}" y="{uy+4}" font-size="12" fill="{RED}" font-weight="600">+X</text>')
    parts.append(f'<line x1="{ux}" y1="{uy}" x2="{ux}" y2="{uy-82}" stroke="{GREEN}" stroke-width="2.6" marker-end="url(#ax-g)"/>')
    parts.append(f'<text x="{ux}" y="{uy-90}" font-size="12" text-anchor="middle" fill="{GREEN}" font-weight="600">+Y (haut)</text>')
    parts.append(f'<line x1="{ux}" y1="{uy}" x2="{ux+54}" y2="{uy-46}" stroke="{NAVY}" stroke-width="2.6" marker-end="url(#ax-b)"/>')
    parts.append(f'<text x="{ux+58}" y="{uy-50}" font-size="12" fill="{NAVY}" font-weight="600">+Z (avant)</text>')
    return f'<svg class="fig" viewBox="0 0 470 250" role="img" aria-label="Comparaison repère main droite OpenXR et main gauche Unity">{"".join(parts)}</svg>'


S.section(
    "Conventions de repères dans l’écosystème XR",
    cols(
        stack(
            tbl(["Écosystème / API", "Chiralité", "Haut (Up)", "Avant (Fwd)", "Droite"], [
                ["OpenXR / WebXR / OpenGL / glTF", "Main droite", "+Y", "−Z", "+X"],
                ["Unity (C#)", "Main gauche", "+Y", "+Z", "+X"],
                ["Unreal Engine (C++, cm)", "Main gauche", "+Z", "+X", "+Y"],
                ["Blender / ROS", "Main droite", "+Z", "+Y / +X", "+X / −Y"],
            ], cls="dense", steps=[1, 2, 3, 4]),
            co("warn", "Symptôme d’une chiralité oubliée", "Inverser un seul axe sans adapter les rotations transforme "
               "une rotation en <b>réflexion miroir</b> : le texte sur un panneau virtuel apparaît à l’envers et "
               "la main gauche pilote l’avatar droit !", tight=True),
        ),
        stack(
            handedness_svg(),
            caption("Entre OpenXR et Unity, X (droite) et Y (haut) coïncident ; seul l’axe Z change de signe."),
        ),
        c="1.18fr 1fr",
    ),
    tag="Animé",
    notes="Rappeler aussi les unités : OpenXR, WebXR, glTF et Unity comptent en mètres (1 unité = 1 m), alors "
    "qu’Unreal Engine compte en centimètres (1 UU = 1 cm).",
)

S.section(
    "Matrice de réflexion C et changement de chiralité",
    cols(
        stack(
            lead("Pour passer d’OpenXR (main droite, −Z avant) à Unity (main gauche, +Z avant), on applique la "
                 "<b>matrice de réflexion</b> sur l’axe Z :"),
            eq("C = diag(1, 1, −1) &nbsp;&nbsp;avec&nbsp;&nbsp; C<sup>−1</sup> = C &nbsp;et&nbsp; det(C) = −1"),
            eq("p<sub>LH</sub> = C · p<sub>RH</sub> = (x, y, −z)ᵀ", step=1),
            eq("R<sub>LH</sub> = C · R<sub>RH</sub> · C<sup>−1</sup> = C · R<sub>RH</sub> · C", step=2),
        ),
        stack(
            co("def", "Effet exact de la similarité C · R · C", "<p>Multiplier la 3ᵉ ligne ET la 3ᵉ colonne de R par −1 "
               "inverse le signe des quatre termes croisés avec Z, et conserve tous les autres :</p>"
               "<p style=\"font-family:monospace;font-size:0.9em\">"
               "[[ r₀₀,  r₀₁, −r₀₂ ],<br>&nbsp;[ r₁₀,  r₁₁, −r₁₂ ],<br>&nbsp;[−r₂₀, −r₂₁,  r₂₂ ]]</p>"),
            co("key", "Pourquoi C des deux côtés ?", "Une matrice d’opérateur prend un vecteur en entrée (à droite : "
               "<b>p<sub>RH</sub> = C·p<sub>LH</sub></b>) et rend un vecteur en sortie (à gauche : <b>C·(…)</b>). "
               "On a toujours <b>det(C·R·C) = (−1)·(+1)·(−1) = +1</b> : R<sub>LH</sub> reste une vraie rotation !", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Démonstration en une ligne au tableau : p'_LH = C p'_RH = C (R_RH p_RH) = C R_RH (C p_LH) = (C R_RH C) p_LH. "
    "Cette formule de changement de base s’applique à n’importe quelle permutation/réflexion d’axes (y compris Blender → Unreal).",
)

S.section(
    "Convertir un quaternion entre OpenXR et Unity",
    cols(
        stack(
            co("def", "Règle de conversion du quaternion", "Une réflexion inverse l’axe Z <b>et</b> inverse le sens "
               "d’enroulement des angles (vis main droite → vis main gauche, θ<sub>LH</sub> = −θ<sub>RH</sub>) :"),
            eq("u<sub>LH</sub> = C u<sub>RH</sub> = (u<sub>x</sub>, u<sub>y</sub>, −u<sub>z</sub>) &nbsp;;&nbsp; θ<sub>LH</sub> = −θ<sub>RH</sub>", step=1),
            eq("sin(θ<sub>LH</sub>/2) · u<sub>LH</sub> = −sin(θ/2) · (u<sub>x</sub>, u<sub>y</sub>, −u<sub>z</sub>) = (−x, −y, +z)", step=2),
            eq("q<sub>RH</sub> = (w, x, y, z) &nbsp;⟶&nbsp; q<sub>LH</sub> = (w, −x, −y, z) &nbsp;≡&nbsp; (−w, x, y, −z)", step=3),
        ),
        stack(
            co("ex", "Vérification sur un lacet de +90° (tourner la tête à gauche)", ul([
                "<b>OpenXR</b> : +90° autour de +Y envoie l’avant (0, 0, −1) vers (−1, 0, 0) [gauche] ; "
                "<b>q<sub>RH</sub> = (√2/2, 0, +√2/2, 0)</b>.",
                "<b>Formule</b> : q<sub>LH</sub> = <b>(√2/2, 0, −√2/2, 0)</b>, soit <b>−90°</b> autour de +Y.",
                "<b>Unity</b> : −90° main gauche autour de +Y envoie bien l’avant (0, 0, +1) vers (−1, 0, 0) [gauche] !",
            ])),
            code("""// Plugin natif OpenXR -> Transform Unity (C#)
Vector3 posUnity = new Vector3(p.x, p.y, -p.z);
Quaternion rotUnity = new Quaternion(-q.x, -q.y, q.z, q.w);""", "openxr_to_unity.cs", size="xs", lang="csharp"),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Attention à l’ordre du constructeur C# dans Unity : new Quaternion(x, y, z, w) place w en quatrième argument, "
    "alors qu’en notation mathématique Hamilton écrit (w, x, y, z).",
)

S.vote(
    "Conversion d’une pose OpenXR vers Unity",
    "Un runtime OpenXR renvoie pour la manette droite la position p = (0,3 ; 1,1 ; −0,5) et le quaternion "
    "q = (w, x, y, z) = (0,8 ; 0,6 ; 0 ; 0) (tangage vers le haut). Quelle pose (p_U, q_U) transmettez-vous à Unity ?",
    [
        "p_U = (0,3 ; 1,1 ; −0,5) et q_U = (0,8 ; 0,6 ; 0 ; 0)",
        "p_U = (0,3 ; 1,1 ; +0,5) et q_U = (0,8 ; 0,6 ; 0 ; −0)",
        "p_U = (0,3 ; 1,1 ; +0,5) et q_U = (0,8 ; −0,6 ; 0 ; 0)",
        "p_U = (−0,3 ; 1,1 ; +0,5) et q_U = (−0,8 ; −0,6 ; 0 ; 0)",
    ],
    "C",
    "La coordonnée z change de signe (−0,5 m devant en OpenXR devient +0,5 m devant en Unity), et la transformation "
    "q_LH = (w, −x, −y, z) change le signe de x et y : en Unity, lever le nez autour de +X correspond à un angle négatif.",
    notes="Question piège très fréquente lors de l’écriture d’un pont WebSockets / OSC entre un traqueur Python/ROS et Unity.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Matrices homogènes 4×4 et graphe de scène XR", "Composer, inverser et propager les poses dans l’arbre 3D")


def homo_matrix_svg():
    c, g = 42, 3
    parts = []

    def cell(x, y, txt, fill="#fff", stroke=LINE, col=INK, w=c):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{c - 6}" rx="3" fill="{fill}" stroke="{stroke}"/>'
                f'<text x="{x + w / 2}" y="{y + (c - 6) / 2}" font-size="13.5" text-anchor="middle" '
                f'dominant-baseline="central" style="fill:{col}" font-weight="600">{txt}</text>')

    X0, Y0 = 14, 34
    rows_m = [
        [("r₀₀", CANVAS, NAVY), ("r₀₁", CANVAS, NAVY), ("r₀₂", CANVAS, NAVY), ("tₓ", "#FEF6E7", AMBER)],
        [("r₁₀", CANVAS, NAVY), ("r₁₁", CANVAS, NAVY), ("r₁₂", CANVAS, NAVY), ("tᵧ", "#FEF6E7", AMBER)],
        [("r₂₀", CANVAS, NAVY), ("r₂₁", CANVAS, NAVY), ("r₂₂", CANVAS, NAVY), ("t₂", "#FEF6E7", AMBER)],
        [("0", "#fff", INK3), ("0", "#fff", INK3), ("0", "#fff", INK3), ("1", "#EEF6F1", GREEN)],
    ]
    parts.append(f'<text x="{X0 + 1.5*c}" y="18" font-size="12.5" text-anchor="middle" fill="{NAVY}" font-weight="600">Rotation/Échelle 3×3</text>')
    parts.append(f'<text x="{X0 + 3.5*c + 6}" y="18" font-size="12.5" text-anchor="middle" fill="{AMBER}" font-weight="600">Transl.</text>')
    for r, row in enumerate(rows_m):
        for k, (txt, fl, cl) in enumerate(row):
            parts.append(cell(X0 + k * (c + g), Y0 + r * c, txt, fl, LINE, cl))
    VX = X0 + 4 * (c + g) + 22
    parts.append(f'<text x="{VX - 12}" y="{Y0 + 2*c - 4}" font-size="20" text-anchor="middle" fill="{INK3}">×</text>')
    for r, v in enumerate(["x", "y", "z", "w"]):
        parts.append(cell(VX, Y0 + r * c, v, "#fff", LINE, GREEN if r == 3 else INK, w=36))
    OX = VX + 58
    parts.append(f'<text x="{OX - 12}" y="{Y0 + 2*c - 4}" font-size="20" text-anchor="middle" fill="{INK3}">=</text>')
    outs = ["r₀₀x + r₀₁y + r₀₂z + w·tₓ", "r₁₀x + r₁₁y + r₁₂z + w·tᵧ", "r₂₀x + r₂₁y + r₂₂z + w·t₂", "w"]
    anim = []
    for r, txt in enumerate(outs):
        st = r + 1
        y = Y0 + r * c
        hl = (f'<rect x="{X0 - 3}" y="{y - 3}" width="{4*(c+g) + 3}" height="{c}" rx="4" fill="none" stroke="{AMBER}" stroke-width="2.2"/>'
              f'<rect x="{VX - 3}" y="{Y0 - 3}" width="42" height="{4*c}" rx="4" fill="none" stroke="{AMBER}" stroke-width="2.2"/>')
        anim.append(f'<g class="rv" data-step="{st}" data-until="{st + 1}">{hl}</g>')
        anim.append(f'<g class="rv" data-step="{st}">{cell(OX, y, txt, "#fff", NAVY, NAVY, w=185)}</g>')
    return f'<svg class="fig" viewBox="0 0 492 215" role="img" aria-label="Produit matrice homogène 4x4 par vecteur">{"".join(parts)}{"".join(anim)}</svg>'


S.section(
    "Coordonnées homogènes : unifier R et t en 4×4",
    cols(
        stack(
            homo_matrix_svg(),
            caption("La 4ᵉ coordonnée <b>w</b> agit comme un interrupteur algébrique sur la colonne de translation <b>t</b>."),
        ),
        stack(
            co("def", "Points (w = 1) contre directions (w = 0)", ul([
                "<b>Point 3D : p = (x, y, z, 1)ᵀ</b> → reçoit la rotation <b>et</b> la translation : <b>p′ = R p + t</b>.",
                "<b>Direction : v = (x, y, z, 0)ᵀ</b> (rayon laser, normale, vitesse) → <b>w·t = 0</b>, la translation "
                "s’annule automatiquement : <b>v′ = R v</b>.",
            ])),
            co("tip", "Soustraction cohérente", "La différence de deux points donne <b>(p₂, 1) − (p₁, 1) = (p₂ − p₁, 0)</b> : "
               "un vecteur direction ! Ajouter un vecteur à un point redonne <b>(p, 1) + (v, 0) = (p + v, 1)</b> : un point.",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Faire défiler les 4 étapes du produit ligne × colonne : montrer visuellement comment le 'w' multiplie "
    "exclusivement tx, ty, tz.",
)


def trs_order_svg():
    p = Plot(-5.8, 4.8, -5.8, 2.2, w=430, h=265, pad=(36, 16, 16, 32), label="Ordre T·R·S contre R·T·S en vue de dessus XZ")
    p.axes(xticks=[-4, -2, 0, 2, 4], yticks=[-4, -2, 0, 2], xlabel="X", ylabel="Z", fmt=lambda v: num(v, 0))
    # Initial point p = (1, 0) -> after S=2 -> (2, 0)
    p.dots([(1, 0)], INK, r=5, step=1)
    p.text(1.1, 0.45, "p = (1, 0)", size=11, fill=INK, step=1)
    p.dots([(2, 0)], STEEL, r=5, step=1)
    p.text(2.1, -0.45, "S·p = (2, 0)", size=11, fill=STEEL, step=1)
    # Path 1: T * R * S -> R_y(+90): (2,0) -> (0, -2), then T+(3, -2) -> (3, -4)
    p.line([(2, 0), (0, -2)], GREEN, 2.0, dash="4 3", arrow=True, step=2)
    p.line([(0, -2), (3, -4)], GREEN, 2.5, arrow=True, step=2)
    p.dots([(3, -4)], GREEN, r=6, step=2)
    p.text(3.15, -4.45, "T·R·S·p = (3, −4)", size=11.5, anchor="end", fill=GREEN, weight=600, step=2)
    # Path 2: R * T * S -> T+(3,-2): (2,0) -> (5, -2), then R_y(+90): x'=z=-2, z'=-x=-5 -> (-2, -5)
    p.line([(2, 0), (5, -2)], RED, 1.8, dash="4 3", arrow=True, step=3)
    p.line([(5, -2), (-2, -5)], RED, 2.5, arrow=True, step=3)
    p.dots([(-2, -5)], RED, r=6, step=3)
    p.text(-1.8, -5.0, "R·T·S·p = (−2, −5) : orbite !", size=11.5, fill=RED, weight=600, step=3)
    return p.svg(clip=False)


S.section(
    "Non-commutativité : T · R · S contre R · T · S",
    cols(
        stack(
            qbox("<b>Point local :</b> p = (1, 0, 0, 1)ᵀ, échelle <b>S = 2</b>, rotation <b>R<sub>y</sub>(+90°)</b> "
                 "(x′ = z, z′ = −x), translation <b>t = (3, 0, −2)</b>."),
            tbl(["Ordre (lu de droite à gauche)", "Étapes intermédiaires (X, Z)", "Position finale"], [
                ["M₁ = T · R · S (standard)", "(1, 0) →<sub>S</sub> (2, 0) →<sub>R</sub> (0, −2) →<sub>T</sub> +(3, −2)", "(3, 0, −4)"],
                ["M₂ = R · T · S (inversé)", "(1, 0) →<sub>S</sub> (2, 0) →<sub>T</sub> (5, −2) →<sub>R</sub> orbite 90°", "(−2, 0, −5)"],
            ], cls="dense", steps=[2, 3]),
            co("warn", "Piège de lecture", "En convention <b>vecteurs-colonnes</b> (GLSL, OpenGL, maths), "
               "<b>M = T · R · S</b> applique d’abord <b>S</b> (à droite), puis <b>R</b>, puis <b>T</b> (en dernier, à gauche).",
               tight=True),
        ),
        stack(
            trs_order_svg(),
            caption("Placer R à gauche de T fait orbiter le vecteur de translation autour de l’origine du monde."),
        ),
        c="1.15fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Rappeler que si l’on veut faire tourner une lune autour d’une planète, R_orbite · T_rayon · R_propre est "
    "justement la combinaison voulue ! Tout dépend de l’intention cinématique.",
)

S.section(
    "Inversion analytique d’une pose rigide et matrice View",
    cols(
        stack(
            lead("La caméra d’un œil XR est décrite par sa pose monde <b>M<sub>œil</sub></b>, mais le pipeline "
                 "graphique a besoin de la transformation inverse <b>V = M<sub>œil</sub><sup>−1</sup></b> (monde → vue)."),
            eq("M = [[R, t], [0ᵀ, 1]] &nbsp;&nbsp;⟹&nbsp;&nbsp; M<sup>−1</sup> = [[Rᵀ, −Rᵀ t], [0ᵀ, 1]]"),
            co("key", "Zéro inversion générique O(n³)", "Comme <b>R</b> est orthogonale (<b>R<sup>−1</sup> = Rᵀ</b>), "
               "inverser une pose 6 DoF ne demande qu’une <b>transposition 3×3</b> et un produit <b>−Rᵀ t</b> "
               "(9 multiplications, stable au bit près)."),
        ),
        stack(
            co("ex", "Sens physique de −Rᵀ t", "Pour passer un point monde <b>p</b> dans le repère de l’œil : on soustrait "
               "d’abord la position de l’œil (<b>p − t</b>), puis on aligne les axes par la rotation inverse "
               "<b>Rᵀ(p − t) = Rᵀ p − Rᵀ t</b>."),
            co("warn", "Exception des normales sous échelle non uniforme", "Si un maillage subit une échelle anisotrope "
               "(ex. S = diag(2, 1, 1)), <b>M · n</b> cesse d’être perpendiculaire à la surface ! Les normales se "
               "transforment par la <b>transposée de l’inverse</b> : <b>n′ = normalize((M<sub>3×3</sub><sup>−1</sup>)ᵀ n)</b>.",
               tight=True),
        ),
        c="1.08fr 1fr",
    ),
    tag="Cours",
    notes="Vérifier le produit par blocs au tableau : [[R, t],[0, 1]] × [[Rᵀ, −Rᵀt],[0, 1]] = [[RRᵀ, −RRᵀt + t],[0, 1]] = I₄. "
    "C’est un classique d’examen.",
)

S.section(
    "Graphe de scène XR : du rig au bout de l’outil",
    cols(
        stack(
            steps_row([
                ("XR Rig", "M_rig : téléportation / locomotion dans le monde"),
                ("Manette", "M_hand : pose 6 DoF locale dans l’espace de jeu"),
                ("Outil", "M_tool : décalage local de la pointe du scalpel / pinceau"),
            ]),
            eq("M<sub>monde←outil</sub> = M<sub>rig</sub> · M<sub>hand</sub> · M<sub>tool</sub>"),
            eq("p<sub>monde</sub> = M<sub>rig</sub> · M<sub>hand</sub> · M<sub>tool</sub> · p<sub>local</sub>"),
        ),
        stack(
            code("""# Chaîne parent -> enfant (tableaux 4x4 NumPy)
M_world_hand = M_rig @ M_hand
M_world_tool = M_world_hand @ M_tool
tip_world = (M_world_tool @ [0.0, 0.0, -0.15, 1.0])[:3]

# Saisir un objet libre sans saut visuel (reparenting) :
M_local_grabbed = inv_rigid(M_world_hand) @ M_world_obj""", "scene_graph_xr.py", size="xs"),
            co("tip", "Saisie d’objet (reparenting)", "Quand la main saisit un objet de matrice monde <b>M<sub>obj</sub></b>, "
               "sa nouvelle matrice locale sous la main vaut <b>M<sub>hand,monde</sub><sup>−1</sup> · M<sub>obj</sub></b> : "
               "l’objet ne saute pas d’un millimètre à l’écran.", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Méthode",
    notes="Cette équation de reparenting M_local = M_parent⁻¹ · M_world est ce que fait Unity en interne lors d’un "
    "transform.SetParent(hand, worldPositionStays: true).",
)

S.exercise(
    1, "Chaîne cinématique d’un outil chirurgical VR",
    qbox("Le <b>XR Rig</b> est traduit en <b>t<sub>rig</sub> = (2, 0, 1)</b> sans rotation. La <b>manette</b> est en "
         "<b>t<sub>hand</sub> = (0, 1, −0,5)</b> avec une rotation <b>R<sub>y</sub>(+90°)</b> (repère main droite : "
         "x′ = z, y′ = y, z′ = −x). Un scalpel virtuel a sa pointe à <b>p<sub>outil</sub> = (0 ; 0 ; −0,2 ; 1)ᵀ</b> "
         "dans le repère de la manette.")
    + ul([
        "Calculez la position de la pointe du scalpel dans le repère du Rig, puis dans le repère Monde.",
        "Écrivez l’inverse analytique <b>M<sub>hand</sub><sup>−1</sup></b> (sous la forme Rᵀ et −Rᵀ t<sub>hand</sub>).",
    ]),
    corr([
        "<b>Dans le repère du Rig</b> : on applique M<sub>hand</sub> à p<sub>outil</sub>. D’abord R<sub>y</sub>(+90°) sur "
        "(0, 0, −0,2) donne (x′ = −0,2 ; y′ = 0 ; z′ = 0). Puis +t<sub>hand</sub> = (0, 1, −0,5) → <b>p<sub>rig</sub> = (−0,2 ; 1,0 ; −0,5)</b>.",
        "<b>Dans le repère Monde</b> : M<sub>rig</sub> ajoute simplement t<sub>rig</sub> = (2, 0, 1) → "
        "<b>p<sub>monde</sub> = (1,8 ; 1,0 ; 0,5)</b>.",
        "<b>Inverse rigide M<sub>hand</sub><sup>−1</sup></b> : Rᵀ = R<sub>y</sub>(−90°) (x′ = −z, z′ = x). "
        "Calculons −Rᵀ t<sub>hand</sub> : Rᵀ(0, 1, −0,5) = (+0,5 ; 1 ; 0), donc <b>−Rᵀ t<sub>hand</sub> = (−0,5 ; −1 ; 0)</b>.",
        "Vérification : appliquer M<sub>hand</sub><sup>−1</sup> à p<sub>rig</sub> = (−0,2 ; 1 ; −0,5) donne "
        "Rᵀ(−0,2 ; 1 ; −0,5) + (−0,5 ; −1 ; 0) = (0,5 ; 1 ; −0,2) + (−0,5 ; −1 ; 0) = <b>(0 ; 0 ; −0,2)</b> = p<sub>outil</sub> !",
    ], "p_monde = (1,8 ; 1,0 ; 0,5) m ; translation de M_hand⁻¹ = (−0,5 ; −1,0 ; 0)."),
    minutes=10,
    notes="Insister sur l’étape de vérification M⁻¹ · (M · p) = p : en examen comme en débogage shader, elle détecte "
    "immédiatement toute erreur de signe sur Rᵀ.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Angles d’Euler et preuve du blocage de cardan", "Pourquoi trois angles intuitifs perdent soudain un degré de liberté")

S.section(
    "Rotations élémentaires et conventions d’Euler",
    cols(
        stack(
            lead("Les angles d’Euler décomposent une orientation 3D en trois rotations successives : "
                 "<b>lacet ψ</b> (Y, yaw), <b>tangage θ</b> (X, pitch) et <b>roulis φ</b> (Z, roll)."),
            eq("R<sub>y</sub>(ψ) = [[c<sub>ψ</sub>, 0, s<sub>ψ</sub>], [0, 1, 0], [−s<sub>ψ</sub>, 0, c<sub>ψ</sub>]]"),
            eq("R<sub>x</sub>(θ) = [[1, 0, 0], [0, c<sub>θ</sub>, −s<sub>θ</sub>], [0, s<sub>θ</sub>, c<sub>θ</sub>]] &nbsp;;&nbsp; "
               "R<sub>z</sub>(φ) = [[c<sub>φ</sub>, −s<sub>φ</sub>, 0], [s<sub>φ</sub>, c<sub>φ</sub>, 0], [0, 0, 1]]"),
            co("warn", "12 conventions incompatibles", "L’ordre <b>YXZ</b> (typique d’une caméra FPS/VR) ne donne pas la "
               "même matrice que <b>XYZ</b> ou <b>ZYX</b>, et il faut distinguer axes <b>intrinsèques</b> (mobiles) "
               "et <b>extrinsèques</b> (fixes).", tight=True),
        ),
        cards([
            ("Euler (3 réels)", "Lisibles dans un inspecteur UI, mais ordre arbitraire, interpolation courbe et "
             "singularité à θ = ±90°.", RED, "Saisie humaine / UI uniquement"),
            ("Matrice 3×3 (9 réels)", "Sans singularité, produit vecteur direct sur GPU, mais 6 contraintes "
             "d’orthonormalité à maintenir.", AMBER, "Uniforms de shaders GPU"),
            ("Quaternion (4 réels)", "Compact, sans singularité, renormalisation en 1 racine carrée et géodésique SLERP.",
             GREEN, "Stockage poses 6 DoF & physique"),
        ], n=1, small=True),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Rappel utile : une suite de rotations intrinsèques Y puis X' puis Z'' s’écrit algébriquement par le produit "
    "de gauche à droite R = R_y(ψ) · R_x(θ) · R_z(φ).",
)

S.section(
    "Preuve algébrique du blocage de cardan (Gimbal Lock)",
    cols(
        stack(
            lead("Formons le produit complet <b>R(ψ, θ, φ) = R<sub>y</sub>(ψ) · R<sub>x</sub>(θ) · R<sub>z</sub>(φ)</b>, "
                 "puis évaluons-le lorsque la tête regarde au zénith : <b>θ = +90°</b> (cos θ = 0, sin θ = 1)."),
            eq("R(ψ, 90°, φ) = [[c<sub>ψ</sub>, 0, s<sub>ψ</sub>], [0, 1, 0], [−s<sub>ψ</sub>, 0, c<sub>ψ</sub>]] · "
               "[[1, 0, 0], [0, 0, −1], [0, 1, 0]] · [[c<sub>φ</sub>, −s<sub>φ</sub>, 0], [s<sub>φ</sub>, c<sub>φ</sub>, 0], [0, 0, 1]]", step=1),
            eq("= [[c<sub>ψ</sub>c<sub>φ</sub> + s<sub>ψ</sub>s<sub>φ</sub>, −c<sub>ψ</sub>s<sub>φ</sub> + s<sub>ψ</sub>c<sub>φ</sub>, 0], "
               "[0, 0, −1], "
               "[−s<sub>ψ</sub>c<sub>φ</sub> + c<sub>ψ</sub>s<sub>φ</sub>, s<sub>ψ</sub>s<sub>φ</sub> + c<sub>ψ</sub>c<sub>φ</sub>, 0]]", step=2),
            eq("R(ψ, 90°, φ) = [[cos(ψ − φ), sin(ψ − φ), 0], [0, 0, −1], [−sin(ψ − φ), cos(ψ − φ), 0]]", step=3),
        ),
        stack(
            co("key", "Effondrement du rang : 2 angles → 1 seul", "Par les identités trigonométriques de soustraction, "
               "<b>ψ et φ ne figurent plus séparément</b> : seule leur différence <b>α = ψ − φ</b> apparaît dans R !"),
            co("warn", "Perte d’un degré de liberté", "Ajouter +15° à ψ et +15° à φ laisse <b>ψ − φ invariant</b> : "
               "la matrice R ne bouge pas d’un iota. Géométriquement, le 1ᵉʳ axe (Y monde) et le 3ᵉ axe (Z local "
               "redressé à la verticale) sont devenus <b>colinéaires</b> ; impossible de pencher l’oreille sur le côté "
               "sans quitter θ = 90° !", tight=True),
        ),
        c="1.25fr 1fr",
    ),
    tag="Animé",
    notes="C’est le moment clé du chapitre : ne pas se contenter de l’image mécanique des anneaux d’un gyroscope. "
    "Avec cos(ψ − φ) et sin(ψ − φ), les étudiants voient noir sur blanc que le jacobien de l’application (ψ, θ, φ) → SO(3) "
    "tombe au rang 2 en θ = ±90°.",
)


def euler_vs_quat_path_svg():
    # Project unit forward vector onto horizontal XZ disk (top-down view on sphere) when interpolating
    # from Pose A: yaw=-75°, pitch=+80° to Pose B: yaw=+75°, pitch=+80°
    p = Plot(-0.42, 0.42, -0.42, 0.42, w=420, h=265, pad=(34, 18, 18, 30), label="Trajectoire du regard près du pôle : Euler contre SLERP")
    p.axes(xticks=[-0.3, 0, 0.3], yticks=[-0.3, 0, 0.3], xlabel="composante X du regard", ylabel="composante Z", fmt=lambda v: num(v, 1))
    # Concentric elevation circles (pitch = 70°, 80°, 90°=zenith at (0,0))
    for deg in (70, 80):
        rad = math.cos(math.radians(deg))
        circ = [(rad * math.cos(2 * math.pi * i / 64), rad * math.sin(2 * math.pi * i / 64)) for i in range(65)]
        p.line(circ, LINE, 1.1, dash="3 3")
    p.dots([(0, 0)], INK, r=4)
    p.text(0.02, 0.03, "Zénith (θ = 90°)", size=10.5, fill=INK2)

    def fwd_from_yp(yaw_deg, pitch_deg):
        ps, th = math.radians(yaw_deg), math.radians(pitch_deg)
        # R_y(ps) * R_x(th) * (0, 0, -1) = (-sin(ps)*cos(th), sin(th), -cos(ps)*cos(th))
        return (-math.sin(ps) * math.cos(th), math.sin(th), -math.cos(ps) * math.cos(th))

    va, vb = fwd_from_yp(-75, 80), fwd_from_yp(75, 80)
    euler_pts = []
    slerp_pts = []
    dot_ab = sum(a * b for a, b in zip(va, vb))
    om = math.acos(max(-1.0, min(1.0, dot_ab)))
    for i in range(51):
        t = i / 50
        fe = fwd_from_yp(-75 + 150 * t, 80)
        euler_pts.append((fe[0], fe[2]))
        w1, w2 = math.sin((1 - t) * om) / math.sin(om), math.sin(t * om) / math.sin(om)
        fs = [w1 * a + w2 * b for a, b in zip(va, vb)]
        slerp_pts.append((fs[0], fs[2]))
    p.line(euler_pts, RED, 2.5, step=1)
    p.text(-0.36, -0.25, "Interpolation d’Euler (arc parasite)", size=11, fill=RED, weight=600, step=1)
    p.line(slerp_pts, GREEN, 2.7, step=2)
    p.text(-0.22, -0.05, "Géodésique SLERP (plus court chemin)", size=11, fill=GREEN, weight=600, step=2)
    p.dots([euler_pts[0], euler_pts[-1]], NAVY, r=5.5)
    return p.svg()


S.section(
    "Impact visuel du voisinage de la singularité en VR",
    cols(
        stack(
            euler_vs_quat_path_svg(),
            caption("Vue polaire autour du zénith (0, 0) entre deux poses levées à θ = 80° (ψ = −75° → +75°)."),
        ),
        stack(
            co("warn", "Emballement angulaire près du zénith", "Même sans toucher exactement 90°, interpoler linéairement "
               "(ψ, θ, φ) oblige la caméra à décrire un <b>grand détour horizontal de 150°</b> à élévation constante au lieu "
               "de couper tout droit par-dessus la tête (arc de ~20° seulement !)."),
            co("ex", "Symptôme concret sur un avatar XR", "Lorsqu’un joueur regarde un objet au plafond, un solveur de cou "
               "basé sur les angles d’Euler fait soudainement <b>vriller la tête de l’avatar de 180°</b> autour de Y pour "
               "suivre un déplacement de 2 cm."),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="La figure est calculée exactement par projection orthographique du vecteur avant sur le plan XZ : l’arc rouge "
    "(Euler) suit le parallèle θ = 80° tandis que l’arc vert (SLERP) coupe le grand cercle géodésique près du pôle.",
)

S.vote(
    "Degrés de liberté en situation de blocage de cardan",
    "Avec la convention R(ψ, θ, φ) = R_y(ψ) · R_x(θ) · R_z(φ) bloquée à θ = +90°, on augmente simultanément ψ de +20° "
    "et φ de +20°. Que subit l’objet 3D ?",
    [
        "Il tourne de +40° autour de l’axe vertical Y",
        "Il ne bouge absolument pas : sa matrice de rotation 3×3 reste strictement identique",
        "Il bascule de +20° autour de l’axe X",
        "Sa matrice cesse d’être orthogonale et écrase le maillage",
    ],
    "B",
    "À θ = +90°, R ne dépend que de (ψ − φ). Comme (ψ + 20°) − (φ + 20°) = ψ − φ, les deux rotations autour d’axes "
    "alignés mais opposés se compensent exactement : la pose finale est inchangée.",
    notes="Vote de vérification directe de la preuve algébrique précédente.",
)

S.exercise(
    2, "Vérifier le second pôle de blocage (θ = −90°)",
    qbox("Reprenons <b>R(ψ, θ, φ) = R<sub>y</sub>(ψ) · R<sub>x</sub>(θ) · R<sub>z</sub>(φ)</b> lorsque l’utilisateur "
         "regarde verticalement ses pieds : <b>θ = −90°</b> (cos θ = 0, sin θ = −1).")
    + ul([
        "Écrivez la matrice intermédiaire R<sub>x</sub>(−90°), puis calculez le produit des trois matrices.",
        "Simplifiez à l’aide des formules de cos(ψ + φ) et sin(ψ + φ). Quelle combinaison d’angles gouverne la pose ?",
    ]),
    corr([
        "<b>Matrice centrale</b> : avec cos(−90°) = 0 et sin(−90°) = −1, R<sub>x</sub>(−90°) = [[1, 0, 0], [0, 0, 1], [0, −1, 0]].",
        "<b>Produit R<sub>y</sub>(ψ) · R<sub>x</sub>(−90°)</b> : [[c<sub>ψ</sub>, −s<sub>ψ</sub>, 0], [0, 0, 1], [−s<sub>ψ</sub>, −c<sub>ψ</sub>, 0]].",
        "<b>Multiplication à droite par R<sub>z</sub>(φ)</b> : la première ligne vaut "
        "[c<sub>ψ</sub>c<sub>φ</sub> − s<sub>ψ</sub>s<sub>φ</sub>, −c<sub>ψ</sub>s<sub>φ</sub> − s<sub>ψ</sub>c<sub>φ</sub>, 0] "
        "= <b>[cos(ψ + φ), −sin(ψ + φ), 0]</b>.",
        "La troisième ligne vaut [−s<sub>ψ</sub>c<sub>φ</sub> − c<sub>ψ</sub>s<sub>φ</sub>, s<sub>ψ</sub>s<sub>φ</sub> − c<sub>ψ</sub>c<sub>φ</sub>, 0] "
        "= <b>[−sin(ψ + φ), −cos(ψ + φ), 0]</b>, et la deuxième ligne est [0, 0, 1].",
    ], "À θ = −90°, R ne dépend plus que de la somme (ψ + φ) : même perte d’un degré de liberté qu’au zénith."),
    minutes=10,
    notes="Souligner la symétrie : au zénith (+90°) les axes Y et Z sont antiparallèles (ψ − φ), au nadir (−90°) ils "
    "sont parallèles de même sens (ψ + φ).",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Quaternions unitaires sur S³ et interpolation", "Tourner sans singularité, optimiser sur GPU et interpoler le long des géodésiques")

S.section(
    "L’algèbre de Hamilton et l’hypersphère unité S³",
    cols(
        stack(
            co("def", "Quaternion de rotation d’axe unitaire û et d’angle θ",
               "Découverts par W. R. Hamilton (1843), les quaternions étendent les complexes à trois unités imaginaires "
               "anticommutatives <b>i² = j² = k² = ijk = −1</b> (<b>ij = k, ji = −k</b>) :"),
            eq("q = (w, u) = (cos <sup>θ</sup>⁄<sub>2</sub>, &nbsp;û · sin <sup>θ</sup>⁄<sub>2</sub>) "
               "&nbsp;&nbsp;avec&nbsp;&nbsp; ‖q‖² = w² + x² + y² + z² = 1"),
            eq("q<sup>−1</sup> = q* = (w, −x, −y, −z) &nbsp;&nbsp;(inverse trivial sur S³ !)", step=1),
            eq("q<sub>1</sub> q<sub>2</sub> = (w<sub>1</sub>w<sub>2</sub> − u<sub>1</sub>·u<sub>2</sub>, &nbsp;"
               "w<sub>1</sub>u<sub>2</sub> + w<sub>2</sub>u<sub>1</sub> + u<sub>1</sub> × u<sub>2</sub>)", step=2),
        ),
        stack(
            tbl(["Rotation 3D", "Axe û", "Angle θ", "Quaternion q = (w, x, y, z)"], [
                ["Identité (aucune)", "quelconque", "0°", "(1, 0, 0, 0)"],
                ["Quart de tour autour de Y", "(0, 1, 0)", "+90°", "(√2/2, 0, √2/2, 0)"],
                ["Demi-tour autour de X", "(1, 0, 0)", "180°", "(0, 1, 0, 0)"],
                ["Tour complet", "quelconque", "360°", "(−1, 0, 0, 0) ≡ identité !"],
            ], cls="dense"),
            co("tip", "Renormalisation contre la dérive flottante", "Après des centaines de compositions <b>q ← δq · q</b>, "
               "on corrige l’arrondi par une simple division : <b>q ← q / √(w²+x²+y²+z²)</b> (bien moins cher que "
               "ré-orthonormaliser une matrice 3×3 par SVD ou Gram-Schmidt).", tight=True),
        ),
        c="1.12fr 1fr",
    ),
    tag="Animé",
    notes="Faire remarquer la dernière ligne du tableau : θ = 360° donne cos(180°) = −1, soit q = (−1, 0, 0, 0). "
    "Il faut θ = 720° pour revenir à (+1, 0, 0, 0) (expérience de la ceinture ou de l’assiette de Dirac).",
)

S.section(
    "Produit sandwich et formule rapide de Rodrigues sur GPU",
    cols(
        stack(
            lead("Plongeons un vecteur 3D <b>v</b> dans un quaternion pur <b>(0, v)</b>. La rotation d’axe <b>û</b> et "
                 "d’angle <b>θ</b> s’obtient par le <b>produit sandwich</b> :"),
            eq("(0, v′) = q · (0, v) · q* &nbsp;&nbsp;avec&nbsp;&nbsp; q = (w, u)"),
            co("key", "Formule vectorielle optimisée (shaders GLSL / HLSL)",
               "En développant algébriquement <b>q (0, v) q*</b> avec <b>w² + ‖u‖² = 1</b>, tout se réduit à "
               "<b>deux produits vectoriels</b> sans construire de matrice 3×3 :"),
            eq("t = 2 · (u × v) &nbsp;&nbsp;;&nbsp;&nbsp; v′ = v + w · t + (u × t)"),
        ),
        stack(
            tbl(["Méthode pour tourner un seul vecteur v", "Mult.", "Add."], [
                ["Double produit de Hamilton q · (0, v) · q*", "28", "21"],
                ["Conversion q → matrice 3×3 puis R · v", "24", "17"],
                ["Formule rapide t = 2(u × v), v + wt + u × t", "15", "15"],
            ], cls="c dense"),
            code("""// Rotation ultra-rapide en Vertex Shader GLSL (q.xyz = u, q.w = w)
vec3 quatRotate(vec4 q, vec3 v) {
    vec3 t = 2.0 * cross(q.xyz, v);
    return v + q.w * t + cross(q.xyz, t);
}""", "quat_rotate.glsl", size="xs", lang="glsl"),
        ),
        c="1.12fr 1fr",
    ),
    tag="Cours",
    notes="Si l’on doit tourner un seul vecteur (ex. direction du rayon laser d’une manette), la formule t = 2(u × v) "
    "est la plus rapide. Si l’on doit tourner les 50 000 sommets d’un même maillage rigide, on convertit q en matrice 4×4 "
    "une seule fois sur CPU et chaque sommet ne coûte que 9 mult + 9 add.",
)

S.section(
    "Calcul pas à pas d’une rotation par quaternion",
    cols(
        stack(
            qbox("<b>Objectif :</b> tourner le vecteur avant OpenXR <b>v = (0, 0, −1)</b> de <b>θ = +90°</b> autour de "
                 "l’axe vertical <b>û = (0, 1, 0)</b> par les deux formules."),
            tbl(["Étape", "Formule rapide (u × v)", "Résultat"], [
                ["1. Quaternion q", "θ/2 = 45° → w = √2/2, u = (0, √2/2, 0)", "‖q‖² = ½ + ½ = 1"],
                ["2. Vecteur t", "2 · (u × v) = 2 · ((0, √2/2, 0) × (0, 0, −1))", "(−√2, 0, 0)"],
                ["3. Terme w · t", "(√2/2) · (−√2, 0, 0)", "(−1, 0, 0)"],
                ["4. Terme u × t", "(0, √2/2, 0) × (−√2, 0, 0) = +k", "(0, 0, +1)"],
                ["5. Somme v′", "(0, 0, −1) + (−1, 0, 0) + (0, 0, +1)", "(−1, 0, 0)"],
            ], cls="dense", steps=[1, 2, 3, 4, 5]),
        ),
        stack(
            co("ex", "Comparaison avec le sandwich de Hamilton", ul([
                "<b>q · (0, 0, 0, −1)</b> : avec j · (−k) = −i → <b>(0, −√2/2, 0, −√2/2)</b>.",
                "<b>× q* = (√2/2, 0, −√2/2, 0)</b> : (−½)i + (½)(k · j = −i) = <b>(0, −1, 0, 0)</b>.",
                "Les deux chemins donnent <b>v′ = (−1, 0, 0)</b> : le regard pointe vers −X (gauche).",
            ])),
            co("key", "Composition de deux rotations", "Pour appliquer <b>q₁</b> puis <b>q₂</b> (axes monde), le quaternion "
               "composé est <b>q<sub>total</sub> = q₂ · q₁</b> (même ordre droite → gauche que les matrices !).", tight=True),
        ),
        c="1.2fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Rappeler la règle mnémotechnique des produits vectoriels canoniques : y × z = +x (j × k = i), mais "
    "y × x = −z (j × i = −k), d’où (0, √2/2, 0) × (−√2, 0, 0) = (0, 0, +1).",
)

quat_py = """import math

def quat_axis_angle(ux, uy, uz, deg):
    half = math.radians(deg) * 0.5
    s = math.sin(half)
    return (math.cos(half), ux * s, uy * s, uz * s)

def quat_mul(a, b):
    aw, ax, ay, az = a; bw, bx, by, bz = b
    return (aw*bw - ax*bx - ay*by - az*bz, aw*bx + ax*bw + ay*bz - az*by,
            aw*by - ax*bz + ay*bw + az*bx, aw*bz + ax*by - ay*bx + az*bw)

def quat_rotate(q, v):
    w, ux, uy, uz = q; vx, vy, vz = v
    tx, ty, tz = 2*(uy*vz - uz*vy), 2*(uz*vx - ux*vz), 2*(ux*vy - uy*vx)
    return (vx + w*tx + uy*tz - uz*ty, vy + w*ty + uz*tx - ux*tz, vz + w*tz + ux*ty - uy*tx)

q = quat_mul(quat_axis_angle(1, 0, 0, 90), quat_axis_angle(0, 1, 0, 90))
print(tuple(round(c, 3) for c in quat_rotate(q, (0, 0, -1))))"""

S.section(
    "Implémentation complète des quaternions en Python",
    traced_code(
        quat_py,
        "quaternions_xr.py",
        [
            (2, "Construction depuis un axe unitaire (ux, uy, uz) et l’angle en degrés : division immédiate par 2."),
            (7, "Produit de Hamilton q₂ · q₁ : combine deux rotations en 16 multiplications et 12 additions."),
            (12, "Formule vectorielle rapide t = 2(u × v) puis v + w·t + u × t : aucune conversion matricielle."),
            (17, "Composition d’un lacet +90° (Y) suivi d’un tangage +90° (X monde) : (0,0,−1) → (−1,0,0) → (−1,0,0)."),
        ],
        out="(-1.0, 0.0, 0.0)",
        size="xs",
        lang="python",
    ),
    tag="Animé",
    notes="Faire réfléchir les étudiants sur la sortie (-1, 0, 0) : une fois le vecteur tourné sur l’axe −X par le lacet, "
    "une rotation autour de l’axe X monde tourne un vecteur qui est DÉJÀ colinéaire à X — il reste donc invariant !",
)


def double_cover_svg():
    p = Plot(-1.35, 1.35, -1.25, 1.25, w=410, h=265, pad=(16, 16, 16, 16), label="Double couverture sur une coupe de S³")
    circ = [(math.cos(2 * math.pi * i / 80), math.sin(2 * math.pi * i / 80)) for i in range(81)]
    p.line(circ, LINE, 1.8)
    a1 = math.radians(25)
    a2_short = math.radians(75)      # -q2 (dot > 0, arc = 50° on S3 -> 100° in 3D)
    a2_long = a2_short + math.pi     # q2 antipodal (dot < 0, arc = 230° on S3 -> 460° in 3D!)
    # Long arc from a1 counterclockwise through pi to a2_long
    arc_long = [(math.cos(a1 + (a2_long - a1) * i / 50), math.sin(a1 + (a2_long - a1) * i / 50)) for i in range(51)]
    p.line(arc_long, RED, 2.5, dash="5 4", step=1)
    # Short arc from a1 to a2_short
    arc_short = [(math.cos(a1 + (a2_short - a1) * i / 30), math.sin(a1 + (a2_short - a1) * i / 30)) for i in range(31)]
    p.line(arc_short, GREEN, 3.2, step=2)
    # Chord for NLERP
    p.line([arc_short[0], arc_short[-1]], AMBER, 1.8, dash="3 3", step=2)
    p.dots([arc_short[0]], NAVY, r=6)
    p.text(math.cos(a1) + 0.08, math.sin(a1), "q₁", size=12.5, fill=NAVY, weight=700)
    p.dots([(math.cos(a2_long), math.sin(a2_long))], RED, r=6, step=1)
    p.text(math.cos(a2_long) - 0.08, math.sin(a2_long) - 0.08, "q₂ (q₁·q₂ < 0)", size=11.5, anchor="end", fill=RED, weight=600, step=1)
    p.text(-0.98, 0.72, "Arc long (> 180° en 3D : vrille !)", size=11, fill=RED, weight=600, step=1)
    p.dots([arc_short[-1]], GREEN, r=6, step=2)
    p.text(math.cos(a2_short) + 0.06, math.sin(a2_short) + 0.08, "−q₂ (q₁·(−q₂) > 0)", size=11.5, fill=GREEN, weight=600, step=2)
    p.text(0.45, 0.98, "Arc court SLERP", size=11, fill=GREEN, weight=600, step=2)
    return p.svg(clip=False)


S.section(
    "Double couverture S³ → SO(3) et test du plus court chemin",
    cols(
        stack(
            double_cover_svg(),
            caption("Coupe équatoriale de S³ : <b>q₂</b> et <b>−q₂</b> codent la même pose 3D, mais l’un est proche "
                    "de q₁ et l’autre aux antipodes."),
        ),
        stack(
            eq("(−q) · (0, v) · (−q)* = (−1)(−1) · q (0, v) q* = q (0, v) q*"),
            co("warn", "Le bogue de la vrille à 360°", "Si le produit scalaire 4D <b>d = w₁w₂ + x₁x₂ + y₁y₂ + z₁z₂ &lt; 0</b>, "
               "les deux quaternions sont séparés par plus de 90° sur S³ (soit <b>plus de 180° en 3D</b>) : interpoler "
               "tel quel fait faire un tour complet parasite à l’objet ou à la caméra !"),
            co("key", "Garde-fou obligatoire avant toute interpolation",
               "<p>Toujours commencer par :</p>"
               "<p style=\"font-family:monospace\">if dot(q1, q2) &lt; 0: q2 = −q2</p>", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Rappeler la relation d’angle : si cos Ω = |q₁ · q₂| sur l’hypersphère S³, l’angle physique de rotation 3D entre "
    "les deux orientations vaut θ = 2 Ω. Garantir d ≥ 0 borne Ω ≤ 90°, donc θ ≤ 180°.",
)

# Computed SVG plot: SLERP vs NLERP angular velocity for a 150° 3D rotation (Omega = 75° on S3)
theta_3d = math.radians(150)
q0_2d = (1.0, 0.0)
q1_2d = (math.cos(theta_3d / 2), math.sin(theta_3d / 2))


def nlerp_ang(t):
    w = (1 - t) * q0_2d[0] + t * q1_2d[0]
    x = (1 - t) * q0_2d[1] + t * q1_2d[1]
    return 2 * math.degrees(math.acos(max(-1.0, min(1.0, w / math.hypot(w, x)))))


def nlerp_vel(t):
    h = 1e-4
    a, b = max(0.0, t - h), min(1.0, t + h)
    return (nlerp_ang(b) - nlerp_ang(a)) / (b - a)


p_slerp = Plot(0, 1, 0, 290, w=450, h=270, pad=(46, 18, 18, 38), label="Vitesse angulaire SLERP vs NLERP sur 150°")
p_slerp.axes(xticks=[0, 0.25, 0.5, 0.75, 1], yticks=[0, 75, 150, 225], xlabel="paramètre t", ylabel="ω(t) en ° / unité de t",
             fmt=lambda v: num(v, 2))
p_slerp.line([(0, 150), (1, 150)], NAVY, 2.8, step=1)
p_slerp.text(0.04, 166, "SLERP : ω constante (150°/u)", size=11.5, fill=NAVY, weight=600, step=1)
p_slerp.fn(nlerp_vel, AMBER, 2.8, lo=0.005, hi=0.995, step=2)
pk = nlerp_vel(0.5)
p_slerp.dots([(0.5, pk)], RED, r=5.5, step=2)
p_slerp.text(0.5, pk + 14, f"NLERP : pic {num(pk, 0)}°/u (+78 %)", size=11.5, anchor="middle", fill=RED, weight=600, step=2)

S.section(
    "Interpoler sur S³ : LERP, NLERP et SLERP",
    cols(
        stack(
            p_slerp.svg(),
            caption("En projetant une corde rectiligne sur l’arc de cercle, NLERP ralentit aux bords et accélère au milieu."),
        ),
        stack(
            eq("NLERP(q<sub>1</sub>, q<sub>2</sub>, t) = <sup>(1 − t)q<sub>1</sub> + t q<sub>2</sub></sup>"
               "⁄<sub>‖(1 − t)q<sub>1</sub> + t q<sub>2</sub>‖</sub>"),
            eq("SLERP(q<sub>1</sub>, q<sub>2</sub>, t) = <sup>sin((1 − t)Ω)</sup>⁄<sub>sin Ω</sub> q<sub>1</sub> + "
               "<sup>sin(tΩ)</sup>⁄<sub>sin Ω</sub> q<sub>2</sub> &nbsp;(cos Ω = q<sub>1</sub>·q<sub>2</sub>)"),
            co("tip", "Sécurité numérique (sin Ω → 0)", "Lorsque <b>q₁ · q₂ &gt; 0,9995</b> (écart &lt; 3,6°), "
               "<b>sin Ω ≈ 0</b> provoque une division instable : on bascule automatiquement sur <b>NLERP</b>, "
               "qui coïncide alors à 10⁻⁶ près et ne coûte aucune fonction trigonométrique !", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Mentionner aussi que NLERP est commutatif pour moyenner N quaternions proches (barycentre normalisé), "
    "alors que SLERP ne s’applique nativement qu’à une paire.",
)

S.section(
    "Décomposition Swing-Twist pour les articulations VR",
    cols(
        stack(
            lead("Comment limiter la torsion (pronation) d’un poignet d’avatar à ±80° sans brider sa flexion libre, "
                 "sans retomber dans les angles d’Euler ? Avec la décomposition <b>Swing-Twist</b> !"),
            eq("q = q<sub>swing</sub> · q<sub>twist</sub> &nbsp;&nbsp;autour d’un axe osseux unitaire <b>â</b>"),
            co("def", "Extraction directe par projection orthogonale", ul([
                "<b>1. Twist</b> (torsion pure autour de â) : on projette la partie vectorielle <b>u</b> de q sur <b>â</b> "
                "et on renormalise : <b>q<sub>twist</sub> = normalize(w, (u · â) â)</b>.",
                "<b>2. Swing</b> (basculement pur d’axe ⊥ â) : <b>q<sub>swing</sub> = q · q<sub>twist</sub>*</b>.",
            ])),
        ),
        stack(
            code("""// Borner la torsion d'un avant-bras VR autour de son axe local +Z
static Quaternion ClampForearmTwist(Quaternion q, float maxDeg) {
    Vector3 proj = new Vector3(0f, 0f, q.z); // projection sur a = (0,0,1)
    Quaternion twist = new Quaternion(0f, 0f, proj.z, q.w).normalized;
    Quaternion swing = q * Quaternion.Inverse(twist);
    float angle = 2f * Mathf.Atan2(twist.z, twist.w) * Mathf.Rad2Deg;
    angle = Mathf.Clamp(angle, -maxDeg, maxDeg);
    twist = Quaternion.AngleAxis(angle, Vector3.forward);
    return swing * twist;
}""", "swing_twist_ik.cs", size="xs", lang="csharp"),
            co("ex", "Usages en XR", "Cinématique inverse (IK) bras/cou, extraction du seul lacet horizontal (yaw) "
               "du casque pour orienter le corps de l’avatar sans qu’il penche quand on regarde ses pieds.", tight=True),
        ),
        c="1.05fr 1fr",
    ),
    tag="Méthode",
    notes="Astuce très prisée en gameplay VR : extraire le twist du casque autour de Y monde donne instantanément la "
    "direction de marche horizontale sans jamais passer par transform.eulerAngles.y (qui saute de 180° au zénith !).",
)

S.vote(
    "Choisir entre NLERP et SLERP à 90 Hz",
    "Vous lissez à chaque trame (90 Hz) le léger tremblement d’une main suivie par caméra : entre deux trames "
    "consécutives, la main tourne de moins de 1,5°. Quel interpolateur choisissez-vous ?",
    [
        "SLERP obligatoire, car NLERP quitte l’hypersphère S³ et déforme l’échelle de la main",
        "NLERP (après test dot ≥ 0) : il reste unitaire, évite acos/sin et son écart de vitesse à 1,5° est inférieur à 0,01 %",
        "LERP sur les angles d’Euler (yaw, pitch, roll)",
        "LERP matriciel élément par élément sur les matrices 4×4 sans ré-orthonormalisation",
    ],
    "B",
    "NLERP renormalise le résultat sur S³ (contrairement à LERP brut) et pour un angle de 1,5° (Ω = 0,75°), la corde "
    "et l’arc se confondent presque parfaitement, pour une fraction du coût CPU/GPU de SLERP.",
    notes="Bien distinguer LERP (non unitaire), NLERP (unitaire, vitesse quasi constante à petit angle) et SLERP.",
)

S.exercise(
    3, "Rotation cyclique d’axes par la formule vectorielle rapide",
    qbox("Une rotation de <b>θ = 120°</b> autour de la grande diagonale unitaire <b>û = (1, 1, 1) / √3</b> permute "
         "cycliquement les axes d’un cube. Vérifions-le sur le point <b>v = (0, 2, 0)</b>.")
    + ul([
        "Calculez les composantes (w, u) du quaternion q (rappel : cos 60° = 1/2, sin 60° = √3 / 2).",
        "Calculez <b>t = 2 · (u × v)</b>, puis <b>v′ = v + w · t + (u × t)</b>.",
    ]),
    corr([
        "<b>Quaternion q</b> : θ/2 = 60° ⇒ w = cos 60° = <b>1/2</b>, et u = û · (√3/2) = ((1, 1, 1)/√3) · (√3/2) = "
        "<b>(1/2, 1/2, 1/2)</b>. (On vérifie ‖q‖² = 4 × ¼ = 1 !)",
        "<b>Calcul de t</b> : u × v = (½, ½, ½) × (0, 2, 0) = (½·0 − ½·2, ½·0 − ½·0, ½·2 − ½·0) = (−1, 0, 1), "
        "donc <b>t = 2(u × v) = (−2, 0, 2)</b>.",
        "<b>Calcul de u × t</b> : (½, ½, ½) × (−2, 0, 2) = (½·2 − 0, ½·(−2) − ½·2, 0 − ½·(−2)) = <b>(1, −2, 1)</b>.",
        "<b>Somme finale</b> : v′ = (0, 2, 0) + ½(−2, 0, 2) + (1, −2, 1) = (0 − 1 + 1, 2 + 0 − 2, 0 + 1 + 1) = <b>(0, 0, 2)</b>.",
    ], "q = (1/2, 1/2, 1/2, 1/2) et v′ = (0, 0, 2) : l’axe +Y a bien été envoyé sur +Z."),
    minutes=10,
    notes="Le quaternion (½, ½, ½, ½) est célèbre en infographie : ses composantes rationnelles très propres en font "
    "le meilleur cas de test unitaire d’une bibliothèque 3D.",
)

S.exercise(
    4, "Point médian SLERP et piège antipodal",
    qbox("On souhaite interpoler à mi-chemin (<b>t = 0,5</b>) entre la pose initiale <b>q₁ = (1, 0, 0, 0)</b> et la pose "
         "cible <b>q₂ = (−1/2, 0, −√3/2, 0)</b>.")
    + ul([
        "Calculez le produit scalaire q₁ · q₂. Quelle correction faut-il appliquer avant d’interpoler, et quel est "
        "l’angle 3D réel séparant les deux orientations ?",
        "Calculez Ω sur S³, puis la valeur exacte de <b>SLERP(q₁, q₂_corrigé, 0,5)</b>.",
    ]),
    corr([
        "<b>Test du chemin court</b> : q₁ · q₂ = 1 × (−1/2) = <b>−0,5 &lt; 0</b> ! Sans correction, SLERP parcourrait "
        "Ω = 120° sur S³, soit <b>240° en 3D</b>. On remplace donc q₂ par <b>q̃₂ = −q₂ = (1/2, 0, √3/2, 0)</b>.",
        "<b>Angle réel</b> : cos Ω = q₁ · q̃₂ = 1/2 ⇒ <b>Ω = 60°</b> sur S³, soit une rotation physique de <b>2Ω = 120°</b> autour de +Y.",
        "<b>Poids SLERP à t = 0,5</b> : sin((1 − 0,5)·60°) / sin 60° = sin 30° / sin 60° = (1/2) / (√3/2) = <b>1 / √3</b> "
        "pour les deux termes.",
        "<b>Combinaison</b> : q(0,5) = (1/√3) · [(1, 0, 0, 0) + (1/2, 0, √3/2, 0)] = (1/√3) · (3/2, 0, √3/2, 0) = "
        "<b>(√3/2, 0, 1/2, 0)</b>, ce qui correspond bien à cos 30° et sin 30° (rotation exacte de 60° = la moitié de 120° !).",
    ], "q̃₂ = (1/2, 0, √3/2, 0), angle 3D = 120°, et SLERP(0,5) = (√3/2, 0, 1/2, 0) (rotation de +60° autour de Y)."),
    minutes=12,
    notes="Faire comparer avec NLERP(0,5) sur cet axe commun : à t = 0,5 exactement, la bissectrice d’une corde coupe "
    "l’arc en son milieu exact, donc NLERP(0,5) donne aussi (√3/2, 0, 1/2, 0) ! L’écart entre NLERP et SLERP apparaît "
    "aux instants intermédiaires comme t = 0,25.",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Panorama : quelle représentation choisir en XR ?",
    tbl(["Représentation", "Mémoire", "Gimbal lock", "Coût composition", "Usage recommandé dans un moteur XR"], [
        ["Angles d’Euler (ψ, θ, φ)", "3 floats", "Oui (θ = ±90°)", "Élevé (trigo)", "Champs de saisie d’éditeur et affichage humain uniquement"],
        ["Axe-Angle (û, θ) / Vecteur rot.", "3–4 floats", "Non", "Conversion req.", "Vitesse angulaire ω·Δt gyroscope IMU et contraintes physiques"],
        ["Quaternion unitaire (w, x, y, z)", "4 floats", "Non", "16 mult (très bas)", "Poses 6 DoF OpenXR, hiérarchie osseuse, SLERP, Swing-Twist"],
        ["Matrice orthogonale 3×3", "9 floats", "Non", "27 mult", "Base locale LookRotation, transformation de normales"],
        ["Matrice homogène 4×4", "16 floats", "Non", "64 mult (SIMD)", "Graphe de scène M, matrice View Rᵀ/−Rᵀt et Projection GPU"],
    ], cls="dense"),
    tag="Synthèse",
    notes="Chaque représentation a sa place légitime dans le pipeline : OpenXR livre (position Vec3 + orientation Quat), "
    "le graphe de scène les assemble en matrices 4×4 juste avant l’envoi au Vertex Shader.",
)

S.section(
    "À retenir de la séance",
    cards([
        ("Vecteurs 3D", "ĝ · d̂ ≥ cos α teste un cône de visée ; double produit vectoriel pour LookRotation.", NAVY, "zéro arccos() en boucle"),
        ("Chiralité", "Réflexion C = diag(1,1,−1) : p_LH = C p_RH, R_LH = C R_RH C et q_LH = (w, −x, −y, z).", STEEL, "OpenXR (−Z) ↔ Unity (+Z)"),
        ("Homogène 4×4", "w = 1 (point) vs w = 0 (direction) ; ordre T · R · S ; inverse rigide [Rᵀ | −Rᵀt].", AMBER, "M_world = M_rig · M_hand · M_tool"),
        ("Gimbal Lock", "À θ = ±90°, R_y(ψ)R_x(±90°)R_z(φ) ne dépend plus que de ψ ∓ φ : 1 DoF perdu.", RED, "jamais d’Euler en suivi libre"),
        ("Quaternions", "q = (cos θ/2, û sin θ/2) sur S³ ; q⁻¹ = q* ; formule GPU v + wt + u × t.", GREEN, "15 mult par vecteur"),
        ("Interpolation", "Toujours tester q₁ · q₂ < 0 ⇒ q₂ ← −q₂ ; NLERP à petit pas, SLERP sur grands arcs.", VIOLET, "Swing-Twist pour l’IK"),
    ], n=3),
    tag="Synthèse",
)

S.write()
