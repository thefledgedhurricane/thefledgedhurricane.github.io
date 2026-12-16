"""XR · Séance 7 : Interaction 3D, locomotion, interfaces spatiales et ergonomie."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session, caption,
                 cards, co, code, cols, corr, eq, esc, lead, legend, num, qbox, rv, stack, steps_row, tbl, traced_code,
                 ul)

S = Session(
    "realite-etendue",
    "s07-interaction-locomotion-ergonomie",
    "Interaction 3D, locomotion et ergonomie",
    "Taxonomie de Bowman, physique de préhension, raycast et filtre 1€, technique Go-Go, loi de Fitts angulaire, téléportation, marche redirigée, UI en dmm et pseudo-haptique",
    part="Interaction, moteurs et standards",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Agir dans un espace 3D sans souris ni clavier",
    steps_row([
        ("Taxonomie & saisie", "Bowman, préhension physique PD et bimanuelle"),
        ("Visée distante", "Tremblement, filtre 1€, cône et technique Go-Go"),
        ("Fitts & biomécanique", "Loi de Fitts angulaire, bras de gorille, Gaze + Pinch"),
        ("Locomotion & UI", "Téléportation, marche redirigée, dmm et pseudo-haptique"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "évaluer une technique d’interaction 3D selon la <b>taxonomie de Bowman</b> et ses métriques ergonomiques ;",
        "implémenter une <b>préhension physique par correcteur PD</b> évitant la traversée des murs ;",
        "stabiliser un rayon de pointage avec le <b>filtre 1€</b> (Casiez et al.) et modéliser la portée <b>Go-Go</b> ;",
        "dimensionner des cibles spatiales par la <b>loi de Fitts angulaire</b> et en <b>dmm</b> sans fatigue d’épaule ;",
        "calculer une parabole de <b>téléportation</b> et les gains perceptifs de la <b>marche redirigée</b>.",
    ])),
    notes="Cette septième séance fait le pont entre la perception humaine (vue en première partie) et l’ingénierie "
    "logicielle des moteurs XR. En 2D, la souris repose sur une table et offre une précision sous-millimétrique sans "
    "fatigue ; en 3D, la main flotte dans le vide à 6 degrés de liberté, tremble et se fatigue vite.",
)

# ==============================================================================================
S.chapter("1. Taxonomie de Bowman et préhension physique", "Structurer l’interaction 3D et manipuler sans traverser les murs")

S.section(
    "Taxonomie de Bowman et critères d’évaluation",
    cols(
        cards([
            ("1. Sélection", "Désigner un objet cible proche ou distant parmi un ensemble.", NAVY, "Main, rayon, regard"),
            ("2. Manipulation", "Modifier la pose 6 DoF (position, rotation) ou l’échelle.", GREEN, "Ressort PD, 2 mains"),
            ("3. Navigation", "Se déplacer (travel) et construire une carte mentale (wayfinding).", AMBER, "Téléportation, RDW"),
            ("4. Contrôle système", "Émettre une commande discrète ou changer d’outil actif.", VIOLET, "Palette poignet, voix"),
        ], n=2, small=True),
        stack(
            tbl(
                ["Critère d’évaluation", "Métrique expérimentale"],
                [
                    ["Vitesse", "Temps de mouvement MT (s), débit (bits/s)"],
                    ["Précision", "Erreur spatiale (mm) ou angulaire (°), taux d’échec"],
                    ["Fatigue physique", "Couple d’épaule (N·m), score Borg / RULA"],
                    ["Charge cognitive", "Questionnaire NASA-TLX, double tâche"],
                    ["Présence & agence", "Cohérence proprioceptive, score IPQ"],
                ],
                cls="dense",
            ),
            co("def", "Décomposition canonique (Bowman et al.)", "Toute tâche complexe en XR se factorise en ces "
               "quatre briques élémentaires, ce qui permet de comparer objectivement deux prototypes.", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Cours",
    notes="Insister sur la distinction dans la navigation entre la composante motrice (travel / locomotion) et la "
    "composante cognitive (wayfinding : savoir où l’on est et vers où aller).",
)

S.section(
    "Préhension directe : le piège du parentage naïf",
    cols(
        stack(
            lead("Attacher un objet saisi par simple hiérarchie <code class=\"i\">obj.parent = hand</code> détruit "
                 "toute cohérence physique dès qu’un obstacle est rencontré."),
            co("warn", "Pourquoi l’objet traverse les murs ?", "La main réelle de l’utilisateur n’est bloquée par "
               "aucun mur physique. Si l’objet virtuel copie rigidement la pose de la main (mode cinématique pur), le "
               "moteur physique est court-circuité : l’objet pénètre la table ou éjecte les obstacles à vitesse infinie."),
        ),
        tbl(
            ["Mode de suivi", "Principe", "Collisions", "Latence perçue"],
            [
                ["Instantané", "Copie directe Transform", "Aucune (traverse tout)", "Nulle (0 trame)"],
                ["Cinématique", "Rigidbody.MovePosition", "Pousse tout avec force ∞", "1 pas physique"],
                ["Suivi vitesse / PD", "Forces / vitesses bornées", "Respecte murs et masses", "Souple (réglable)"],
            ],
            cls="dense",
            steps=[1, 2, 3],
        ),
        c="1.05fr 1.1fr",
    ),
    tag="Animé",
    notes="Illustrer par un exemple concret : dans Half-Life: Alyx, soulever un pied-de-biche sous une étagère "
    "bloque l’outil sous la planche tandis que la main virtuelle s’étire légèrement en fantôme translucide.",
)

# Computed SVG plot: PD spring-damper step response (underdamped vs critically damped)
def pd_sim(kp, kd, dt=0.005, steps=180):
    x, v = 0.0, 0.0
    pts = [(0.0, 0.0)]
    for i in range(1, steps + 1):
        f = kp * (1.0 - x) - kd * v
        v += f * dt
        x += v * dt
        pts.append((i * dt, x))
    return pts

p_pd = Plot(0, 0.9, 0, 1.35, w=460, h=260, pad=(46, 18, 18, 38), label="Réponse indicielle du suivi PD")
p_pd.axes(xticks=[0, 0.2, 0.4, 0.6, 0.8], yticks=[0, 0.5, 1.0], xlabel="temps (s)", ylabel="position x(t)")
p_pd.line([(0, 1.0), (0.9, 1.0)], INK3, 1.4, dash="4,4")
p_pd.line(pd_sim(160.0, 8.0), RED, 2.2, step=1)
p_pd.line(pd_sim(160.0, 25.3), GREEN, 2.6, step=2)
p_pd.text(0.42, 1.24, "Sous-amorti (oscille)", size=11.5, fill=RED, weight=600, step=1)
p_pd.text(0.45, 0.86, "Amortissement critique (kd = 2√(m·kp))", size=11.5, fill=GREEN, weight=600, step=2)

S.section(
    "Saisie physique par ressort-amortisseur (correcteur PD)",
    cols(
        stack(
            eq("F = k<sub>p</sub> (x<sub>main</sub> − x<sub>obj</sub>) − k<sub>d</sub> v<sub>obj</sub>"),
            eq("k<sub>d,crit</sub> = 2 √(m · k<sub>p</sub>)"),
            co("key", "Réglage d’amortissement critique", "Avec <b>k<sub>d</sub> = 2√(m·k<sub>p</sub>)</b>, l’objet "
               "rejoint la main au plus vite <b>sans dépassement ni oscillation</b>, tout en s’arrêtant proprement "
               "contre un mur si la force maximale <code class=\"i\">F<sub>max</sub></code> est bornée.", tight=True),
        ),
        stack(
            p_pd.svg(),
            caption("Réponse à un déplacement brusque de la main (m = 1 kg, kp = 160 N/m)."),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="En rotation, on applique exactement la même loi sur l’erreur angulaire issue du quaternion relatif "
    "q_err = q_main * Inverse(q_obj), convertie en axe-angle.",
)

bimanual_cs = """Vector3 axis = hand2.position - hand1.position;
float dist = axis.magnitude;
if (dist > 0.05f) {
    transform.position = 0.5f * (hand1.position + hand2.position);
    transform.rotation = Quaternion.LookRotation(axis.normalized, hand1.up) * rotOffset;
    if (allowScale)
        transform.localScale = initialScale * (dist / initialDist);
}"""

S.section(
    "Manipulation bimanuelle : pivot, visée et mise à l’échelle",
    cols(
        stack(
            lead("Saisir un objet long ou une maquette à deux mains offre un contrôle angulaire naturel bien plus "
                 "stable que la torsion d’un seul poignet."),
            eq("d⃗ = p<sub>2</sub> − p<sub>1</sub> &nbsp;&nbsp;|&nbsp;&nbsp; s = <sup>‖p<sub>2</sub> − p<sub>1</sub>‖</sup>⁄<sub>‖p<sub>2,0</sub> − p<sub>1,0</sub>‖</sub>"),
            co("tip", "Vecteur « up » de référence", "L’axe <code class=\"i\">p₂ − p₁</code> fixe deux degrés de "
               "rotation (lacet et tangage). Le troisième (roulis autour de l’axe) est donné par l’orientation "
               "<code class=\"i\">hand1.up</code> de la main directrice.", tight=True),
        ),
        code(bimanual_cs, "TwoHandedGrab.cs", lang="csharp", size="xs"),
        c="1fr 1.15fr",
    ),
    tag="Cours",
    notes="Cette formule est utilisée à la fois pour épauler un outil à deux mains (sans mise à l’échelle) et pour "
    "zoomer/tourner une maquette architecturale (avec allowScale = true, dite technique Spindle + Scale).",
)

# ==============================================================================================
S.chapter("2. Sélection distante : tremblement, filtre 1€ et Go-Go", "Stabiliser la visée laser et étendre l’espace péri-personnel")

# SVG diagram showing angular jitter amplification dx = d * tan(dtheta)
p_ray = Plot(0, 8.5, -0.45, 0.45, w=460, h=230, pad=(44, 18, 16, 36), label="Amplification du tremblement avec la distance")
p_ray.axes(xticks=[0, 2, 4, 6, 8], yticks=[-0.3, 0, 0.3], xlabel="distance d (m)", ylabel="écart Δx (m)")
dth = math.radians(0.8)  # ±0.8° physiological tremor
p_ray.fn(lambda d: d * math.tan(dth), RED, 2.0, lo=0, hi=8.2)
p_ray.fn(lambda d: -d * math.tan(dth), RED, 2.0, lo=0, hi=8.2)
p_ray.line([(0, 0), (8.2, 0)], NAVY, 1.5, dash="5,4")
for d_m, st in [(1.0, 1), (3.0, 2), (8.0, 3)]:
    dx = d_m * math.tan(dth)
    p_ray.line([(d_m, -dx), (d_m, dx)], AMBER, 3.0, step=st)
    p_ray.text(d_m, dx + 0.07, f"±{num(dx * 100, 1)} cm", size=11, anchor="middle", fill=INK, weight=600, step=st)

S.section(
    "Pointage par rayon : l’amplification angulaire du tremblement",
    cols(
        stack(
            eq("Δx = d · tan(Δθ) ≈ d · Δθ<sub>rad</sub>"),
            co("warn", "Le bras de levier optique", "Le tremblement physiologique humain au repos vaut environ "
               "<b>±0,5° à ±0,8°</b> (bande 8–12 Hz), amplifié lors de l’appui sur la gâchette (<em>Heisenberg effect</em> "
               "du clic). À 8 m, ±0,8° déplace l’impact de <b>±11,2 cm</b> !"),
            co("def", "Le dilemme gigue vs latence", "Un filtre passe-bas à fréquence de coupure fixe basse supprime "
               "le tremblement mais introduit un <b>retard insupportable</b> lors des mouvements rapides.", tight=True),
        ),
        stack(
            p_ray.svg(),
            caption("Cône de dispersion pour un tremblement angulaire Δθ = ±0,8° entre 1 m et 8 m."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Mentionner l’effet Heisenberg spatial (Bowman) : le simple geste mécanique de presser l’index sur la "
    "gâchette fait pivoter le contrôleur vers le bas au moment exact où l’utilisateur valide son clic !",
)

S.section(
    "Le filtre 1€ (Casiez, Roussel & Vogel, 2012)",
    cols(
        stack(
            lead("Idée clé : adapter dynamiquement la fréquence de coupure <b>f<sub>c</sub></b> à la vitesse "
                 "instantanée du signal."),
            eq("f<sub>c</sub> = f<sub>c,min</sub> + β · |ẋ<sub>filtré</sub>|"),
            eq("τ = <sup>1</sup>⁄<sub>2π f<sub>c</sub></sub> &nbsp;&nbsp;|&nbsp;&nbsp; α = <sup>1</sup>⁄<sub>1 + τ / Δt</sub>"),
            eq("x̂<sub>n</sub> = α x<sub>n</sub> + (1 − α) x̂<sub>n−1</sub>"),
        ),
        stack(
            cards([
                ("Main immobile (|ẋ| ≈ 0)", "fc ≈ fc,min (ex. 1 Hz) → τ grand → α petit : lissage fort, gigue éliminée.", GREEN, "Précision maximale sur cible"),
                ("Mouvement rapide (|ẋ| grand)", "fc croît avec β·|ẋ| → τ minuscule → α → 1 : le rayon colle à la main sans latence !", NAVY, "Réactivité immédiate"),
            ], n=1, small=True),
            co("tip", "Protocole de réglage en 2 étapes", "1) Poser β = 0 et baisser <b>f<sub>c,min</sub></b> jusqu’à "
               "supprimer le tremblement à l’arrêt. 2) Bouger vite et monter <b>β</b> jusqu’à éliminer le retard.", tight=True),
        ),
        c="1.1fr 1fr",
    ),
    tag="Cours",
    notes="Son nom « 1€ » vient de sa simplicité algorithmique : quelques lignes d’arithmétique flottante sans "
    "matrice de covariance (contrairement au filtre de Kalman), adopté en standard dans OpenXR, Unity XRI et Quest.",
)

# Simulate noisy step signal + fixed low-pass + 1€ filter
rng_1e = Rng(42)
dt_1e = 1.0 / 90.0
ts_1e, raw_1e, fixed_1e, euro_1e = [], [], [], []
xf, xe, dxe = 0.0, 0.0, 0.0
fc_min, beta_1e, d_cut = 1.0, 0.8, 1.0

def alpha_lp(fc, dt):
    tau = 1.0 / (2.0 * math.pi * fc)
    return 1.0 / (1.0 + tau / dt)

for i in range(95):
    t = i * dt_1e
    # Smooth fast ramp between 0.25s and 0.42s, steady before and after
    true_x = 0.0 if t < 0.25 else (1.0 if t > 0.42 else (t - 0.25) / 0.17)
    x = true_x + rng_1e.gauss(0.0, 0.055)
    if i == 0:
        xf = xe = x
    else:
        # Fixed low-pass at 1.2 Hz
        af = alpha_lp(1.2, dt_1e)
        xf = af * x + (1.0 - af) * xf
        # 1€ filter
        dx = (x - xe) / dt_1e
        ad = alpha_lp(d_cut, dt_1e)
        dxe = ad * dx + (1.0 - ad) * dxe
        fc = fc_min + beta_1e * abs(dxe)
        ae = alpha_lp(fc, dt_1e)
        xe = ae * x + (1.0 - ae) * xe
    ts_1e.append(t)
    raw_1e.append((t, x))
    fixed_1e.append((t, xf))
    euro_1e.append((t, xe))

p_1e = Plot(0, 1.05, -0.2, 1.25, w=720, h=255, pad=(48, 20, 16, 38), label="Comparaison signal brut, passe-bas fixe et filtre 1€")
p_1e.axes(xticks=[0, 0.25, 0.5, 0.75, 1.0], yticks=[0, 0.5, 1.0], xlabel="temps (s) à 90 Hz", ylabel="position visée (m)")
p_1e.line(raw_1e, STEEL, 1.2, opacity=0.55, step=1)
p_1e.line(fixed_1e, RED, 2.3, dash="6,4", step=2)
p_1e.line(euro_1e, GREEN, 2.7, step=3)
p_1e.text(0.55, 0.52, "Passe-bas fixe 1,2 Hz (traîne ~180 ms !)", size=11.5, fill=RED, weight=600, step=2)
p_1e.text(0.50, 1.12, "Filtre 1€ : rapide pendant le saut, stable à l’arrêt", size=11.5, fill=GREEN, weight=600, step=3)

S.section(
    "Simulation à 90 Hz : passe-bas fixe contre filtre 1€",
    stack(
        p_1e.svg(),
        legend([
            (STEEL, "Rayon brut bruité (σ = 5,5 cm)", "line"),
            (RED, "Passe-bas fixe (fc = 1,2 Hz)", "line"),
            (GREEN, "Filtre 1€ (fc,min = 1,0 Hz, β = 0,8)", "line"),
        ]),
    ),
    tag="Animé",
    notes="Faire observer les deux phases sur la courbe verte : entre 0,25 s et 0,42 s (mouvement balistique), elle "
    "suit presque instantanément la rampe ; dès 0,45 s (visée fine sur le bouton), sa dérivée retombe et le lissage "
    "fort se réactive sans délai perceptible.",
)

euro_py = """import math

class OneEuroFilter:
    def __init__(self, fc_min=1.0, beta=0.5, d_cutoff=1.0):
        self.fc_min, self.beta, self.d_cutoff = fc_min, beta, d_cutoff
        self.x_prev, self.dx_prev = None, 0.0

    def _alpha(self, fc, dt):
        tau = 1.0 / (2.0 * math.pi * fc)
        return 1.0 / (1.0 + tau / dt)

    def filter(self, x, dt):
        if self.x_prev is None:
            self.x_prev = x; return x
        dx = (x - self.x_prev) / dt
        dx_hat = self._alpha(self.d_cutoff, dt) * dx + (1 - self._alpha(self.d_cutoff, dt)) * self.dx_prev
        fc = self.fc_min + self.beta * abs(dx_hat)
        x_hat = self._alpha(fc, dt) * x + (1 - self._alpha(fc, dt)) * self.x_prev
        self.x_prev, self.dx_prev = x_hat, dx_hat
        return x_hat"""

S.section(
    "Implémentation complète du filtre 1€",
    traced_code(
        euro_py,
        "one_euro_filter.py",
        [
            (7, "Calcul du facteur d’oubli α ∈ ]0, 1[ à partir de la constante de temps τ = 1 / (2π·fc) et du pas Δt."),
            (14, "La vitesse brute dx est elle-même lissée (d_cutoff ≈ 1 Hz) pour éviter que le bruit n’ouvre fc par erreur."),
            (16, "Adaptation linéaire de la coupure : immobile → fc_min ; geste rapide → fc élevé."),
            (17, "Filtrage exponentiel du signal avec le coefficient α adapté à l’instant courant."),
        ],
        size="xs",
        lang="python",
    ),
    tag="Animé",
    notes="Pour filtrer une position 3D, on instancie un filtre par axe (x, y, z) ou, mieux, on calcule la norme de la "
    "vitesse 3D ‖v̂‖ pour partager la même fréquence de coupure fc isotrope sur les trois axes.",
)

# Go-Go non-linear mapping plot: Rv = Rr if Rr < D else Rr + k*(Rr - D)^2 (in meters, with k in m^-1)
D_gogo, k_gogo = 0.45, 28.0  # D = 0.45 m, k = 28 m^-1 -> at Rr = 0.75 m, Rv = 0.75 + 28*(0.09) = 3.27 m
p_gogo = Plot(0, 0.8, 0, 3.6, w=440, h=250, pad=(46, 18, 16, 38), label="Courbe de portée non linéaire Go-Go")
p_gogo.axes(xticks=[0, 0.2, 0.45, 0.6, 0.75], yticks=[0, 1, 2, 3], xlabel="extension main réelle Rr (m)", ylabel="main virtuelle Rv (m)")
p_gogo.fn(lambda r: r, INK3, 1.5, dash="4,4", lo=0, hi=0.8)
p_gogo.fn(lambda r: r if r < D_gogo else r + k_gogo * (r - D_gogo) ** 2, NAVY, 2.8, lo=0, hi=0.77, step=1)
p_gogo.line([(D_gogo, 0), (D_gogo, 3.6)], AMBER, 1.5, dash="3,3", step=2)
p_gogo.dots([(D_gogo, D_gogo), (0.75, 0.75 + k_gogo * (0.75 - D_gogo) ** 2)], GREEN, r=5, step=2)
p_gogo.text(0.47, 0.35, "Seuil D = 0,45 m (zone 1:1)", size=11, fill=AMBER, weight=600, step=2)

S.section(
    "Cône de sélection et technique Go-Go (Poupyrev et al.)",
    cols(
        stack(
            co("def", "Cone-Casting (sélection assistée)", "Plutôt qu’un rayon d’épaisseur nulle, on projette un cône "
               "de demi-angle 2°–4° et on élève au meilleur score les cibles : "
               "<b>score = w<sub>θ</sub> θ + w<sub>d</sub> d</b> (angle au rayon + distance)."),
            eq("R<sub>v</sub> = R<sub>r</sub> &nbsp;(si R<sub>r</sub> &lt; D) &nbsp;&nbsp;|&nbsp;&nbsp; R<sub>v</sub> = R<sub>r</sub> + k(R<sub>r</sub> − D)<sup>2</sup> &nbsp;(si R<sub>r</sub> ≥ D)"),
            co("key", "Continuité C¹ de Go-Go", "En R<sub>r</sub> = D, la valeur et la dérivée valent toutes deux 1 : "
               "l’allongement du bras virtuel démarre <b>sans rupture brusque</b>.", tight=True),
        ),
        stack(
            p_gogo.svg(),
            caption("Sous 45 cm, manipulation isomorphe 1:1 ; à bras tendu (75 cm), portée étendue à 3,27 m."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Attention aux unités de k dans les publications originales de Poupyrev (1996) : exprimée en centimètres, "
    "k ≈ 1/6 cm⁻¹ à 1/3 cm⁻¹, ce qui équivaut en mètres à k ≈ 16 à 33 m⁻¹.",
)

S.exercise(
    1,
    "Calibrer un filtre 1€ et une extension Go-Go",
    qbox("Un casque tourne à <b>90 Hz</b> (Δt = 1/90 s ≈ 11,11 ms). Le filtre 1€ du rayon est réglé avec "
         "<b>f<sub>c,min</sub> = 1,0 Hz</b> et <b>β = 0,6 m⁻¹·s·Hz</b>.")
    + ul([
        "Calculez la constante de temps τ et le facteur de lissage α lorsque la main est <b>quasi immobile</b> (|ẋ| = 0).",
        "Calculez f<sub>c</sub>, τ et α lors d’un <b>balayage rapide</b> à |ẋ| = 2,5 m/s. Comparez la réactivité.",
        "Avec la technique Go-Go (D = 0,45 m, k = 25 m⁻¹), quelle distance virtuelle R<sub>v</sub> atteint une main étendue à R<sub>r</sub> = 0,73 m ?",
    ]),
    corr([
        f"<b>À l’arrêt (|ẋ| = 0)</b> : f<sub>c</sub> = 1,0 Hz → τ = 1 / (2π × 1,0) ≈ <b>{num(1/(2*math.pi), 3)} s</b> (159 ms). "
        f"D’où α = 1 / (1 + 0,15915 / 0,01111) ≈ <b>{num(1/(1 + (1/(2*math.pi))/(1/90)), 3)}</b> : le filtre ne prend que 6,5 % de la mesure brute, lissant fortement le bruit.",
        f"<b>En mouvement (|ẋ| = 2,5 m/s)</b> : f<sub>c</sub> = 1,0 + 0,6 × 2,5 = <b>2,5 Hz</b> → τ ≈ <b>{num(1/(2*math.pi*2.5), 3)} s</b> et "
        f"α ≈ <b>{num(1/(1 + (1/(2*math.pi*2.5))/(1/90)), 3)}</b> (2,3× plus réactif ; avec β = 4,0 pour un angle en rad/s, α dépasse 0,45).",
        f"<b>Portée Go-Go</b> : R<sub>r</sub> = 0,73 m ≥ 0,45 m → R<sub>v</sub> = 0,73 + 25 × (0,73 − 0,45)² = 0,73 + 25 × 0,0784 = <b>{num(0.73 + 25*0.28**2, 2)} m</b>.",
    ], "Immobile : α = 0,065 (lissage fort) ; à 2,5 m/s : fc = 2,5 Hz, α = 0,149 ; Go-Go à 0,73 m : Rv = 2,69 m."),
    minutes=10,
    notes="Faire remarquer que la valeur optimale de β dépend de l’unité du signal filtré (mètres vs radians d’angle).",
)

S.vote(
    "Réglage du filtre 1€",
    "Lors d’un test utilisateur, le pointeur laser est parfaitement stable sur les petits boutons, mais accuse un retard désagréable lors des grands déplacements rapides du bras. Quel paramètre devez-vous modifier ?",
    [
        "Diminuer fc,min vers 0,05 Hz",
        "Augmenter le gain de vitesse β",
        "Augmenter le pas de temps Δt de la boucle de rendu",
        "Remplacer le filtre 1€ par une moyenne glissante sur 30 trames",
    ],
    "B",
    "Augmenter β relève la fréquence de coupure proportionnellement à la vitesse |ẋ| sans dégrader la stabilité à "
    "vitesse nulle, qui reste gouvernée par fc,min.",
    notes="Question de diagnostic classique en TP Unity XRI.",
)

# ==============================================================================================
S.chapter("3. Loi de Fitts 3D, biomécanique et regard + pincement", "Modéliser le temps de pointage et prévenir la fatigue musculaire")

# Computed SVG plot: Angular Fitts's Law
a_f, b_f = 0.22, 0.15
p_fitts = Plot(0.5, 24, 0, 1.05, w=450, h=250, pad=(46, 18, 16, 38), label="Loi de Fitts angulaire (Shannon)")
p_fitts.axes(xticks=[1, 5, 10, 15, 20], yticks=[0, 0.25, 0.5, 0.75, 1.0], xlabel="rapport angulaire Θ / ω", ylabel="temps MT (s)")
p_fitts.fn(lambda r: a_f + b_f * math.log2(r + 1), NAVY, 2.6, lo=0.5, hi=24, step=1)
for st, (r, lbl, col) in enumerate([(3.0, "ω = 4° (ID = 2 bits)", GREEN), (15.0, "ω = 0,8° (ID = 4 bits)", RED)], 2):
    mt = a_f + b_f * math.log2(r + 1)
    p_fitts.dots([(r, mt)], col, r=5.5, step=st)
    p_fitts.text(r + 0.6 if r < 10 else r - 0.6, mt + 0.07, f"{lbl} → {num(mt, 2)} s", size=11,
                 anchor="start" if r < 10 else "end", fill=col, weight=600, step=st)

S.section(
    "Loi de Fitts angulaire en 3D (formulation de Shannon)",
    cols(
        stack(
            eq("MT = a + b · log<sub>2</sub>( <sup>Θ</sup>⁄<sub>ω</sub> + 1 ) &nbsp;&nbsp;|&nbsp;&nbsp; TP = <sup>ID</sup>⁄<sub>MT</sub>"),
            eq("ω = 2 · arctan( <sup>W</sup>⁄<sub>2d</sub> ) ≈ <sup>W</sup>⁄<sub>d</sub> &nbsp;(rad)"),
            co("key", "Invariance par homothétie", "En pointage par rayon, doubler la distance <b>d</b> et doubler "
               "la largeur métrique <b>W</b> conserve le même angle visuel <b>ω</b>, donc exactement le même temps "
               "de pointage <b>MT</b> ! Visez <b>ω ≥ 2,5°</b>.", tight=True),
        ),
        stack(
            p_fitts.svg(),
            caption("Modèle MT = 0,22 + 0,15·log₂(Θ/ω + 1) pour un déplacement angulaire Θ = 12°."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Le débit d’information (Throughput TP = ID / MT, en bits/s) vaut typiquement 4,5–6 bits/s à la souris sur "
    "bureau, contre 2,5–3,8 bits/s pour un contrôleur VR pointé à bras levé.",
)

S.section(
    "Calcul pas à pas : dimensionner une palette d’outils à 2,5 m",
    cols(
        stack(
            qbox("Un menu flottant est placé à <b>d = 2,5 m</b>. L’utilisateur parcourt une amplitude angulaire "
                 "<b>Θ = 18°</b> entre le centre et un bouton. Loi calibrée : <b>MT = 0,20 + 0,16 · ID</b>."),
            tbl(
                ["Grandeur", "Bouton étroit (W = 4 cm)", "Bouton ergonomique (W = 13 cm)"],
                [
                    ["Angle ω = 2·arctan(W/2d)", f"{num(2*math.degrees(math.atan(0.04/5.0)), 2)}°", f"{num(2*math.degrees(math.atan(0.13/5.0)), 2)}°"],
                    ["Rapport Θ / ω", f"{num(18 / (2*math.degrees(math.atan(0.04/5.0))), 2)}", f"{num(18 / (2*math.degrees(math.atan(0.13/5.0))), 2)}"],
                    ["Difficulté ID (bits)", f"{num(math.log2(18 / (2*math.degrees(math.atan(0.04/5.0))) + 1), 2)}", f"{num(math.log2(18 / (2*math.degrees(math.atan(0.13/5.0))) + 1), 2)}"],
                    ["Temps MT (s)", f"{num(0.20 + 0.16*math.log2(18 / (2*math.degrees(math.atan(0.04/5.0))) + 1), 2)} s", f"{num(0.20 + 0.16*math.log2(18 / (2*math.degrees(math.atan(0.13/5.0))) + 1), 2)} s"],
                ],
                cls="dense c",
                steps=[1, 2, 3, 4],
            ),
        ),
        stack(
            co("ex", "Lecture du gain", "Passer de 4 cm (0,92°, proche du bruit de tremblement !) à 13 cm (2,98°) "
               "réduit l’indice de difficulté de 4,36 à 2,82 bits et fait gagner <b>250 ms par clic</b> tout en "
               "divisant par quatre le taux de clics ratés."),
            co("tip", "Largeur effective Wₑ et magnétisme", "Ajouter un <em>sticky snap</em> angulaire de ±0,8° autour "
               "du bouton augmente sa largeur effective Wₑ dans Fitts sans alourdir visuellement l’interface.", tight=True),
        ),
        c="1.18fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Faire remarquer qu’en dessous de 1° d’angle visuel, la loi de Fitts se dégrade plus vite que le logarithme "
    "à cause du plancher de tremblement moteur étudié à la section précédente.",
)

# Biomechanics Gorilla Arm endurance curve (Rohmert's law approximation: T_endurance vs %MVC shoulder torque)
p_arm = Plot(5, 55, 0, 16, w=440, h=245, pad=(46, 18, 16, 38), label="Temps d'endurance musculaire selon le couple d'épaule")
p_arm.axes(xticks=[10, 20, 30, 40, 50], yticks=[0, 4, 8, 12, 16], xlabel="charge relative d'épaule (% couple max)", ylabel="endurance avant fatigue (min)")
# Rohmert-like hyperbola: T_min = 0.65 / ((f - 0.08)^1.35) clipped
p_arm.fn(lambda pct: min(15.8, 0.55 / max(0.02, (pct / 100.0 - 0.07)) ** 1.3), RED, 2.6, lo=11, hi=53, step=1)
p_arm.rect(5, 0, 10, 16, GREEN, opacity=0.14, step=2)
p_arm.dots([(13, 14.5), (38, 2.2)], NAVY, r=5.5, step=2)
p_arm.text(15.5, 13.8, "Coude bas (~13 % MVC) : > 15 min", size=11, fill=GREEN, weight=600, step=2)
p_arm.text(37, 3.8, "Bras tendu à 90° (~38 % MVC) : ~2 min !", size=11, anchor="end", fill=RED, weight=600, step=2)

S.section(
    "Biomécanique de l’épaule et syndrome du « bras de gorille »",
    cols(
        stack(
            eq("τ<sub>épaule</sub> = m<sub>bras</sub> · g · L<sub>cdm</sub> · sin(φ)"),
            co("warn", "Calcul du couple gravitationnel", "Un bras humain (~3,8 kg, centre de masse à L ≈ 0,32 m, "
               "plus manette de 150 g à 0,62 m) tendu à l’horizontale (φ = 90°) exerce un couple continu d’environ "
               "<b>13 N·m</b> (~35–40 % de la contraction volontaire maximale du deltoïde) : brûlure en <b>2 minutes</b> !"),
            co("key", "Règle ergonomique", "Concevez toutes les interactions continues pour un <b>coude fléchi le long "
               "du buste</b> (φ ≈ 15°, couple divisé par 3,5).", tight=True),
        ),
        stack(
            p_arm.svg(),
            caption("Courbe d’endurance statique de Rohmert : au-delà de 15 % de charge relative, l’endurance s’effondre."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Historiquement, le terme « Gorilla Arm » est apparu dès les premiers écrans tactiles verticaux dans les "
    "années 1980 (Hincapié-Ramos et al. ont formalisé la métrique Consumed Endurance en IHM 3D en 2014).",
)

S.section(
    "Le paradigme Regard + Pincement (Gaze + Pinch)",
    cols(
        stack(
            lead("Comment obtenir une portée infinie, une vitesse maximale et <b>zéro fatigue d’épaule</b> ? En "
                 "séparant l’organe qui vise de l’organe qui valide."),
            steps_row([
                ("1. Saccade oculaire", "Les yeux visent la cible en 30–60 ms (organe le plus rapide du corps)"),
                ("2. Survol discret", "L’eye-tracker surligne subtilement l’élément regardé"),
                ("3. Micro-pincement", "Pouce + index se touchent, main posée sur les genoux"),
            ]),
        ),
        stack(
            co("warn", "Éviter le « toucher de Midas » (Jacob, 1990)", "Si le simple fait de regarder déclenchait le "
               "clic (<em>dwell time</em>), l’utilisateur activerait tout ce qu’il observe ! Le pincement manuel fournit "
               "la <b>confirmation motrice volontaire</b> indispensable."),
            co("tip", "Confidentialité & architecture", "Sur visionOS / WebXR, l’application ne reçoit souvent les "
               "coordonnées regardées <b>qu’au moment exact du pinch</b> pour protéger l’attention privée de l’utilisateur.",
               tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Pfeuffer et al. (UIST 2017) ont démontré que Gaze + Pinch bat le pointage par rayon classique tant en "
    "vitesse sur grandes amplitudes angulaires qu’en endurance sur sessions de plus de 30 minutes.",
)

S.exercise(
    2,
    "Loi de Fitts angulaire et débit d’information",
    qbox("Un utilisateur sélectionne des icônes séparées de <b>Θ = 24°</b> avec un contrôleur (<b>a = 0,18 s</b>, "
         "<b>b = 0,15 s/bit</b>) puis en <em>Gaze + Pinch</em> (<b>a = 0,12 s</b>, <b>b = 0,09 s/bit</b>). Les icônes "
         "mesurent <b>W = 8 cm</b> et sont placées à <b>d = 1,6 m</b>.")
    + ul([
        "Calculez la largeur angulaire ω des icônes en degrés, puis l’indice de difficulté ID.",
        "Calculez le temps MT et le débit d’information TP = ID / MT (en bits/s) pour chacune des deux techniques.",
    ]),
    corr([
        f"Largeur angulaire : ω = 2·arctan(0,04 / 1,6) ≈ <b>{num(2*math.degrees(math.atan(0.04/1.6)), 2)}°</b>.",
        f"Indice de difficulté : ID = log₂(24 / 2,864 + 1) = log₂(9,38) ≈ <b>{num(math.log2(24/(2*math.degrees(math.atan(0.04/1.6))) + 1), 2)} bits</b>.",
        f"<b>Rayon contrôleur</b> : MT₁ = 0,18 + 0,15 × 3,23 ≈ <b>{num(0.18 + 0.15*3.23, 2)} s</b> → TP₁ = 3,23 / 0,665 ≈ <b>{num(3.23/0.665, 2)} bits/s</b>.",
        f"<b>Gaze + Pinch</b> : MT₂ = 0,12 + 0,09 × 3,23 ≈ <b>{num(0.12 + 0.09*3.23, 2)} s</b> → TP₂ = 3,23 / 0,411 ≈ <b>{num(3.23/0.411, 2)} bits/s</b> (+62 % de débit !).",
    ], "ω = 2,86° ; ID = 3,23 bits ; Rayon : MT = 0,66 s (4,86 bits/s) ; Gaze + Pinch : MT = 0,41 s (7,86 bits/s)."),
    minutes=8,
    notes="Souligner que Gaze + Pinch nécessite toutefois un eye-tracker bien calibré (erreur < 1°), ce qui impose "
    "des cibles d’au moins 2° à 2,5°.",
)

# ==============================================================================================
S.chapter("4. Ingénierie de la locomotion et marche redirigée", "Explorer un monde virtuel infini depuis une pièce bornée")

S.section(
    "Matrice d’ingénierie des techniques de locomotion",
    tbl(
        ["Technique", "Confort (vection)", "Carte spatiale", "Espace requis", "Usage recommandé"],
        [
            ["Marche physique 1:1", "Optimal (0 conflit)", "Excellente", "Borné (2×2 à 6×6 m)", "Inspection locale, puzzle room-scale"],
            ["Téléportation parabolique", "Très élevé", "Moyenne (sauts)", "Assis ou debout", "Standard universel / option confort"],
            ["Joystick continu + vignettage", "Modéré à risqué", "Bonne", "Assis ou debout", "Joueurs habitués + snap turn 30°–45°"],
            ["Tirage du monde (Grab-Air)", "Bon (proprioceptif)", "Bonne", "Assis ou debout", "Escalade, apesanteur (Echo VR, Gorilla Tag)"],
            ["Marche redirigée (RDW)", "Élevé sous seuil", "Maximale", "Grand (≥ 6×6 m, R≥22 m)", "Musées, arènes LBE (Location-Based VR)"],
        ],
        cls="dense",
        steps=[1, 2, 3, 4, 5],
    )
    + co("key", "Principe d’accessibilité", "Ne verrouillez jamais un seul mode : offrez toujours le couple "
         "<b>Téléportation + Snap Turn</b> par défaut, et la translation continue avec <b>vignettage dynamique</b> en option.",
         tight=True),
    tag="Animé",
    notes="Le tirage du monde (world-pulling / arm-swinging) réduit la cybermaladie par rapport au joystick car le "
    "cerveau anticipe le flux optique via la copie d’efférence motrice des bras.",
)

# Ballistic teleportation SVG plot showing accepted gentle slope vs rejected steep wall
p_tel = Plot(0, 6.2, -0.2, 2.4, w=450, h=235, pad=(44, 16, 14, 34), label="Arc balistique de téléportation et test de normale")
p_tel.axes(xticks=[0, 2, 4, 6], yticks=[0, 1, 2], xlabel="portée x (m)", ylabel="hauteur y (m)")
# Ground + ramp + wall
p_tel.line([(0, 0), (3.6, 0), (5.2, 0.35), (5.2, 2.1)], INK2, 2.4)
# Valid arc v0 = (4.2, 2.6)
g_val = 9.81
pts_ok = [(4.2 * t, 1.1 + 2.6 * t - 0.5 * g_val * t * t) for t in [i * 0.025 for i in range(28)] if 1.1 + 2.6 * t - 0.5 * g_val * t * t >= 0.18]
p_tel.line(pts_ok, GREEN, 2.4, step=1)
p_tel.dots([pts_ok[-1]], GREEN, r=5.5, step=1)
p_tel.text(2.3, 1.75, "n̂·ŷ ≥ cos 30° → valide", size=11, fill=GREEN, weight=600, step=1)
# Invalid arc hitting vertical wall at x = 5.2
pts_bad = [(5.6 * t, 1.1 + 3.6 * t - 0.5 * g_val * t * t) for t in [i * 0.025 for i in range(38)] if 5.6 * t <= 5.2]
p_tel.line(pts_bad, RED, 2.0, dash="5,4", step=2)
p_tel.dots([pts_bad[-1]], RED, r=5.5, shape="x", step=2)
p_tel.text(5.05, 1.4, "Mur rejeté (n̂·ŷ = 0)", size=11, anchor="end", fill=RED, weight=600, step=2)

S.section(
    "Physique de la téléportation balistique et critère de pente",
    cols(
        stack(
            eq("p(t) = p<sub>0</sub> + v<sub>0</sub> t + <sup>1</sup>⁄<sub>2</sub> g⃗ t<sup>2</sup>"),
            eq("n̂ · ŷ ≥ cos(θ<sub>max</sub>)"),
            co("def", "Pourquoi une parabole plutôt qu’un rayon droit ?", "Un rayon droit rasant le sol envoie "
               "l’utilisateur à 50 m pour 1° d’inclinaison et ne permet pas d’atteindre un balcon en hauteur. La "
               "gravité borne naturellement la portée maximale (<b>R<sub>max</sub> ≈ v<sub>0</sub>²/g</b>) et franchit "
               "les marches."),
        ),
        stack(
            p_tel.svg(),
            caption("Seules les surfaces dont la normale fait un angle θ ≤ θmax (ex. 30°, cos 30° ≈ 0,866) sont retenues."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Un fondu au noir ultra-bref (blink de 80 à 120 ms) encadrant la translation instantanée évite le saut "
    "visuel brutal tout en préservant l’orientation spatiale.",
)

tele_cs = """public bool SampleTeleportArc(Vector3 p0, Vector3 v0, float maxSlopeDeg, out Vector3 target) {
    float cosMax = Mathf.Cos(maxSlopeDeg * Mathf.Deg2Rad), dt = 0.04f;
    Vector3 p = p0, v = v0;
    for (int i = 0; i < 35; i++) {
        Vector3 next = p + v * dt + 0.5f * Physics.gravity * (dt * dt);
        v += Physics.gravity * dt;
        if (Physics.Linecast(p, next, out RaycastHit hit, walkableMask)) {
            target = hit.point;
            return Vector3.Dot(hit.normal, Vector3.up) >= cosMax;
        }
        p = next;
    }
    target = Vector3.zero; return false;
}"""

S.section(
    "Échantillonnage C# d’un arc de téléportation",
    traced_code(
        tele_cs,
        "BallisticTeleport.cs",
        [
            (1, "Précalcul du cosinus de pente maximale (ex. cos 30° ≈ 0,866) pour éviter un Acos coûteux par segment."),
            (4, "Intégration cinématique exacte sur 35 segments de Δt = 40 ms (couvre 1,4 s de vol balistique)."),
            (6, "Linecast segment par segment contre le masque physique dédié aux surfaces praticables."),
            (8, "Validation instantanée par produit scalaire entre la normale d’impact et la verticale monde."),
        ],
        size="xs",
        lang="csharp",
    ),
    tag="Animé",
    notes="En production, on stocke aussi les sommets p dans un tableau pré-alloué pour alimenter le LineRenderer "
    "courbe sans générer d’allocation mémoire à chaque trame.",
)

# Redirected Walking top-down SVG: straight virtual corridor vs curved physical path inside room
p_rdw = Plot(-4, 18, -3.5, 5.5, w=450, h=235, pad=(20, 16, 16, 20), label="Marche redirigée : couloir virtuel droit vs arc physique")
# Virtual straight path
p_rdw.rect(-1, 2.2, 17.5, 2.0, NAVY, opacity=0.10, stroke=NAVY, step=1)
p_rdw.line([(0, 3.2), (15.5, 3.2)], NAVY, 2.5, arrow=True, step=1)
p_rdw.text(7.8, 4.7, "Trajectoire virtuelle perçue : couloir rectiligne (15,5 m)", size=11, anchor="middle", fill=NAVY, weight=600, step=1)
# Physical room + curved arc of radius R = 22 m
p_rdw.rect(-1.2, -3.1, 17.8, 4.4, GREEN, opacity=0.08, stroke=GREEN, step=2)
arc_pts = [(22.0 * math.sin(s / 22.0), 0.7 - 22.0 * (1.0 - math.cos(s / 22.0))) for s in [i * 0.5 for i in range(32)]]
p_rdw.line(arc_pts, GREEN, 2.6, arrow=True, step=2)
p_rdw.dots([(0, 0.7)], INK, r=4.5, step=2)
p_rdw.text(7.5, -2.5, "Trajectoire physique réelle : arc de rayon R ≈ 22 m dans la salle", size=11, anchor="middle", fill=GREEN, weight=600, step=2)

S.section(
    "Marche redirigée (Redirected Walking, Steinicke et al.)",
    cols(
        stack(
            lead("Le système visuel domine la proprioception : en injectant un léger gain imperceptible à la caméra, "
                 "l’utilisateur corrige sa trajectoire physique sans s’en rendre compte."),
            tbl(
                ["Gain perceptif", "Définition", "Plage indétectable (Steinicke 2010)"],
                [
                    ["Translation gT", "Δx_virt / Δx_réel", "[0,86 ; 1,26] (−14 % à +26 %)"],
                    ["Rotation gR", "Δθ_virt / Δθ_réel", "[0,67 ; 1,24] (−33 % à +24 %)"],
                    ["Courbure gC", "1 / R (rad/m)", "R ≥ 22 m (≈ 2,6° de rotation / m)"],
                ],
                cls="dense c",
            ),
        ),
        stack(
            p_rdw.svg(clip=False),
            caption("En faisant pivoter lentement le monde de ~2,6° par mètre parcouru, l’utilisateur marche en cercle tout en croyant filer droit."),
        ),
        c="1.12fr 1fr",
    ),
    tag="Animé",
    notes="Souligner la limite pratique majeure : un cercle complet de rayon 22 m exige un gymnase de 44 m × 44 m ! "
    "Des recherches récentes combinent saccades oculaires (change blindness pendant les clignements d’yeux) pour "
    "abaisser R_min vers 10–12 m.",
)

S.exercise(
    3,
    "Dimensionner des gains de marche redirigée",
    qbox("Un visiteur parcourt un musée virtuel en marchant physiquement dans un hall libre. On applique les seuils "
         "indétectables de Steinicke : <b>g<sub>T</sub> ∈ [0,86 ; 1,26]</b>, <b>g<sub>R</sub> ∈ [0,67 ; 1,24]</b> et "
         "<b>R<sub>min</sub> = 22 m</b>.")
    + ul([
        "Quelle distance physique minimale suffit pour faire parcourir une galerie virtuelle droite de <b>12,6 m</b> sans détection ?",
        "Le visiteur arrive face au mur physique et l’application déclenche un événement qui l’incite à faire un demi-tour virtuel de <b>180°</b>. De quel angle physique réel peut-on le faire tourner au minimum (ou au maximum) sans qu’il ne le remarque ?",
        "Sur 10 m de marche en ligne droite virtuelle avec courbure R = 22 m, de combien de degrés sa direction physique a-t-elle tourné ?",
    ]),
    corr([
        f"<b>Gain de translation maximal g<sub>T</sub> = 1,26</b> : d<sub>réel</sub> = 12,6 / 1,26 = <b>10,0 m</b> physiques.",
        f"<b>Rotation</b> : Δθ<sub>réel</sub> = Δθ<sub>virt</sub> / g<sub>R</sub>. Avec g<sub>R</sub> = 1,24 → 180° / 1,24 ≈ <b>{num(180/1.24, 1)}°</b> ; "
        f"avec g<sub>R</sub> = 0,67 → 180° / 0,67 ≈ <b>{num(180/0.67, 1)}°</b> (utile pour réorienter l’utilisateur vers le centre de la salle !).",
        f"<b>Courbure R = 22 m sur s = 10 m</b> : Δα = s / R = 10 / 22 ≈ 0,4545 rad ≈ <b>{num(math.degrees(10/22), 1)}°</b> déviés imperceptiblement.",
    ], "10,0 m physiques ; rotation réelle entre 145,2° et 268,7° ; déviation de 26,0° sur 10 m."),
    minutes=10,
    notes="Expliquer la technique du « Reset » (2:1 turn) quand on touche le bord du Guardian si la salle fait seulement 4×4 m.",
)

S.vote(
    "Faisabilité de la marche redirigée",
    "Pourquoi la marche redirigée continue pure (sans interruption ni remise à zéro) ne permet-elle pas de marcher indéfiniment dans un salon domestique de 3 m × 3 m ?",
    [
        "Parce que les casques autonomes n’ont pas de gyroscope",
        "Parce que le rayon de courbure indétectable (~22 m) exigerait une pièce de plus de 44 m de diamètre ; courber sur R = 1,5 m donne immédiatement la nausée",
        "Parce qu’OpenXR interdit de tourner le XR Origin",
        "Parce que le gain de translation maximal est limité à 1,01",
    ],
    "B",
    "Sur un rayon de 1,5 m, le monde devrait tourner de 38° par mètre marché, provoquant une discordance "
    "visuo-vestibulaire violente et une perte d’équilibre.",
)

# ==============================================================================================
S.chapter("5. Typographie spatiale (dmm), ergonomie visuelle et pseudo-haptique", "Concevoir des interfaces confortables et des retours crédibles")

# Ergonomic angular zones SVG (Horizontal vs Vertical comfort cones)
p_erg = Plot(-70, 70, -42, 32, w=450, h=245, pad=(44, 18, 16, 36), label="Zones angulaires de confort visuel et cervical")
p_erg.axes(xticks=[-60, -30, 0, 30, 60], yticks=[-30, -15, 0, 15], xlabel="azimut horizontal (°)", ylabel="élévation (°)")
p_erg.rect(-60, -35, 120, 55, AMBER, opacity=0.12, stroke=AMBER, step=1)
p_erg.rect(-30, -25, 60, 35, GREEN, opacity=0.20, stroke=GREEN, step=2)
p_erg.dots([(0, -8)], NAVY, r=5.5, step=2)
p_erg.text(0, 16, "Limite maximale cou + yeux (±60°, +20° / −35°)", size=10.5, anchor="middle", fill=AMBER, weight=600, step=1)
p_erg.text(0, -18, "Zone optimale : ±30° horiz., +10° / −25° vert.", size=11, anchor="middle", fill=GREEN, weight=600, step=2)
p_erg.text(4, -7, "Repos (−8°)", size=10.5, fill=NAVY, weight=600, step=2)

S.section(
    "Zones ergonomiques du regard et de la nuque",
    cols(
        stack(
            co("key", "Asymétrie verticale fondamentale", "Lever le regard et la nuque au-dessus de <b>+10°</b> fatigue "
               "très vite les extenseurs cervicaux, tandis qu’abaisser le regard jusqu’à <b>−25°</b> est la posture "
               "naturelle de lecture (ligne de repos à <b>−6° à −10°</b> sous l’horizon)."),
            ul([
                "<b>Distance focale</b> : placer les panneaux entre <b>1,2 m et 3,0 m</b> (évite le conflit vergence-accommodation).",
                "<b>Champ horizontal</b> : regrouper le contenu principal dans <b>±30°</b> ; au-delà, l’utilisateur doit tourner le buste.",
            ]),
        ),
        stack(
            p_erg.svg(),
            caption("Carte angulaire centrée sur l’horizon oculaire (0°, 0°)."),
        ),
        c="1.05fr 1fr",
    ),
    tag="Animé",
    notes="Rappeler le lien direct avec la séance 3 sur l’optique : la plupart des casques ont un plan focal optique "
    "fixe entre 1,3 m et 2,0 m.",
)

S.section(
    "Typographie spatiale en millimètres indépendants de la distance (dmm)",
    cols(
        stack(
            co("def", "Définition du dmm (Distance-Independent Millimeter)", "<b>1 dmm</b> correspond à une hauteur "
               "physique de <b>1 mm vue à 1 m de distance</b>, soit un angle visuel constant de "
               "<b>arctan(0,001) ≈ 0,0573°</b> (~3,44 minutes d’arc)."),
            eq("h<sub>mètres</sub> = d<sub>mètres</sub> × s<sub>dmm</sub> × 10<sup>−3</sup>"),
            co("tip", "Règle pratique de mise à l’échelle", "Un panneau conçu pour être lisible à 1 m garde "
               "exactement la même lisibilité rétinienne à 3,5 m s’il est agrandi d’un facteur <b>× 3,5</b>.", tight=True),
        ),
        tbl(
            ["Élément d’interface", "Taille (dmm)", "Angle visuel", "Hauteur réelle à 2,0 m"],
            [
                ["Texte secondaire min.", "16 dmm", "0,92°", "3,2 cm"],
                ["Corps de lecture confortable", "24 dmm", "1,38°", "4,8 cm"],
                ["Titre de section", "40 dmm", "2,29°", "8,0 cm"],
                ["Cible cliquable au rayon", "60 dmm", "3,44°", "12,0 cm"],
            ],
            cls="dense c",
            steps=[1, 2, 3, 4],
        ),
        c="1.05fr 1.08fr",
    ),
    tag="Animé",
    notes="L’unité dmm a été introduite par Google Daydream / Android XR (et reprise sous forme d’échelle angulaire pt "
    "dynamique dans Apple visionOS) pour remplacer le pixel qui n’a aucun sens intrinsèque en espace 3D.",
)

tagalong_cs = """Vector3 idealPos = head.position + head.forward * distance + Vector3.down * 0.18f;
float angle = Vector3.Angle(head.forward, transform.position - head.position);
if (angle > deadZoneDeg) // ex. ne bouge que si l'utilisateur tourne de > 18°
    targetPos = idealPos;
transform.position = Vector3.SmoothDamp(transform.position, targetPos, ref vel, 0.28f);
transform.rotation = Quaternion.LookRotation(transform.position - head.position);"""

S.section(
    "Ancrages d’interfaces et solveur « Lazy Tag-Along »",
    cols(
        cards([
            ("Diégétique", "Intégrée à un objet du monde (montre au poignet, écran sur outil) : présence maximale.", GREEN, None),
            ("World-Space", "Ancrée dans la pièce comme un écran réel : zéro nausée, parallaxe naturelle.", NAVY, None),
            ("Head-Locked (HUD)", "Collée à la caméra : interdit hors urgence (oppressant, impossible de balayer des yeux).", RED, None),
        ], n=1, small=True),
        stack(
            co("key", "Le compromis Lazy Tag-Along", "Le panneau flotte en <em>world-space</em> tant que le regard "
               "reste dans une <b>zone morte (±18°)</b>, puis glisse doucement avec amortissement critique pour "
               "revenir dans le champ quand l’utilisateur se détourne."),
            code(tagalong_cs, "LazyTagAlong.cs", lang="csharp", size="xs"),
        ),
        c="0.92fr 1.2fr",
    ),
    tag="Cours",
    notes="Insister sur la zone morte angulaire (deadZoneDeg) : sans elle, le panneau flotte perpétuellement à chaque "
    "micro-mouvement respiratoire de la tête, ce qui gêne la lecture.",
)

S.section(
    "Retours multimodaux (< 30 ms) et illusion pseudo-haptique",
    cols(
        stack(
            co("key", "Triade multimodale synchrone", ul([
                "<b>Visuel (0 ms)</b> : surbrillance de survol, enfoncement mécanique du bouton, ombre de proximité du doigt.",
                "<b>Audio spatialisé (< 20 ms)</b> : transitoire sec (clic d’entrée grave/aigu distinct au relâchement) placé à la position 3D du contact.",
                "<b>Haptique (< 30 ms)</b> : impulsion vibrotactile courte (15–25 ms, amplitude 0,3–0,6) — jamais un bourdonnement long !",
            ])),
        ),
        stack(
            co("def", "Le pseudo-haptique (Lécuyer, 2000)", "Sans gant motorisé, moduler le <b>rapport Contrôle / "
               "Affichage (C/D)</b> entre la main réelle et l’objet virtuel trompe le cerveau visuo-moteur :"),
            eq("Δx<sub>virtuel</sub> = (C/D) · Δx<sub>main réelle</sub>"),
            co("ex", "Simuler la masse et la raideur", "Avec <b>C/D = 0,4</b> lors du soulèvement d’une enclume "
               "(accompagné d’un léger retard PD et d’un son sourd), l’utilisateur soulève instinctivement la main "
               "plus haut et <b>ressent subjectivement un poids</b> !", tight=True),
        ),
        c="1fr 1.08fr",
    ),
    tag="Cours",
    notes="Les travaux d’Anatole Lécuyer (Inria) sur le retour pseudo-haptique montrent que la domination visuelle "
    "permet de simuler masse, frottement visqueux, relief de texture et raideur de ressort avec une simple manette.",
)

S.exercise(
    4,
    "Audit ergonomique complet et dimensionnement en dmm",
    qbox("Une application de maintenance aéronautique affiche une checklist collée à la caméra (<em>head-locked</em>) "
         "à <b>0,40 m</b> des yeux, perchée à <b>+22°</b> vers le haut, avec une police de <b>4 mm</b> de haut.")
    + ul([
        "Relevez <b>quatre défauts ergonomiques</b> précis (optique, cervical, référentiel, taille typographique en dmm).",
        "Vous replacez la checklist en panneau <em>world-space / lazy tag-along</em> à <b>d = 1,8 m</b>. Calculez la hauteur "
        "métrique minimale du texte de corps (<b>24 dmm</b>) et des boutons de validation (<b>60 dmm</b>).",
    ]),
    corr([
        "<b>Quatre défauts</b> : (1) distance 0,40 m → fort <b>conflit vergence-accommodation</b> (< 1,2 m) ; "
        "(2) élévation +22° → hors zone cervicale (+10° max) ; (3) <em>head-locked</em> → gêne oculaire et cybermaladie ; "
        "(4) 4 mm à 0,40 m équivaut à 4 / 0,40 = <b>10 dmm</b> (0,57°), illisible en casque !",
        f"<b>À d = 1,8 m</b> : texte de corps (24 dmm) → h = 1,8 × 24 × 10⁻³ = <b>{num(1.8*24/10, 2)} cm</b> (43,2 mm).",
        f"Boutons cliquables au rayon (60 dmm) → H = 1,8 × 60 × 10⁻³ = <b>{num(1.8*60/10, 1)} cm</b> (108 mm, soit 3,44° d’angle visuel), placés vers −10° d’élévation.",
    ], "4 défauts corrigés ; à 1,8 m : police de corps = 4,32 cm (24 dmm) et boutons = 10,8 cm (60 dmm)."),
    minutes=10,
    notes="Excellent exercice de synthèse combinant optique (VAC), biomécanique cervicale, dmm et Fitts.",
)

S.vote(
    "Illusion pseudo-haptique",
    "Sans exosquelette à retour d’effort, comment donner l’impression qu’un tiroir virtuel rouillé résiste fortement lorsque l’utilisateur le tire vers lui ?",
    [
        "Augmenter le ratio C/D à 3,0 pour que le tiroir sorte trois fois plus vite que la main",
        "Abaisser temporairement le ratio C/D (ex. 0,25) en affichant un fantôme discret de la main réelle + micro-grains haptiques et grincement spatialisé",
        "Bloquer complètement le rafraîchissement de l’écran à 15 Hz",
        "Désactiver le suivi 6 DoF de la tête pendant la traction",
    ],
    "B",
    "Un gain C/D < 1 oblige l’utilisateur à fournir une amplitude motrice réelle plus grande pour un petit "
    "déplacement visuel ; combiné aux grains vibrotactiles et au son de friction, le cerveau interprète cet écart "
    "comme une résistance mécanique.",
)

S.section(
    "Synthèse de la séance 7",
    cols(
        co("key", "Ce qu’il faut retenir", ul([
            "<b>Préhension</b> : remplacez le parentage rigide par un suivi physique <b>PD à amortissement critique</b>.",
            "<b>Visée distante</b> : le tremblement croît en <b>d·tan Δθ</b> ; stabilisez-le avec le <b>filtre 1€</b> et un cône de score.",
            "<b>Fitts & biomécanique</b> : ciblez <b>≥ 2,5°</b> (≈ 45–60 dmm), gardez les coudes bas ou adoptez <b>Gaze + Pinch</b>.",
            "<b>Locomotion</b> : téléportation balistique (<b>n̂·ŷ ≥ cos θ<sub>max</sub></b>) en standard ; marche redirigée dès R ≥ 22 m.",
            "<b>UI & retours</b> : placez entre 1,2 et 3 m (−10° vertical), dimensionnez en <b>dmm</b> et couplez audio + haptique < 30 ms.",
        ])),
        cards([
            ("Prochaine séance (S08)", "Nous passons sous le capot logiciel : standard OpenXR, machine à états de session, algèbre exacte du XR Origin, XR Interaction Toolkit 3 et C# zéro-GC à 90 Hz.", NAVY, "Unity & OpenXR"),
        ], n=1),
        c="1.35fr 0.85fr",
    ),
    notes="Clore la séance en annonçant que tous les concepts mathématiques vus aujourd’hui (PD, filtre 1€, parabole, "
    "dmm) seront directement câblés dans l’architecture OpenXR / Unity XRI à la séance 8.",
)

S.write()
