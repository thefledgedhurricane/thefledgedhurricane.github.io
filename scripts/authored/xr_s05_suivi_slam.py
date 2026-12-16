"""XR · Séance 5 : Suivi spatial, 6 DoF, centrale inertielle, SLAM et filtre de Kalman."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session, caption,
                 cards, co, code, cols, corr, eq, legend, lead, num, qbox, reveal, stack, steps_row, tbl, traced_code, ul)

S = Session(
    "realite-etendue",
    "s05-suivi-spatial-6dof-slam",
    "Suivi spatial, 6 DoF et SLAM",
    "Cinématique 3/6 DoF, physique MEMS IMU, dérive quadratique et cubique, caméra sténopé/fisheye, odométrie visuelle-inertielle (VIO), filtre de Kalman et prédiction de pose",
    part="Mathématiques 3D, suivi et rendu",
)

S.section(
    "Localiser la tête au millimètre, 1 000 fois par seconde",
    steps_row([
        ("3 vs 6 DoF", "Degrés de liberté, précision et fréquences d’échantillonnage"),
        ("MEMS IMU", "Modèle physique, gravité et dérives en t² et t³"),
        ("Vision & SLAM", "Caméra sténopé/fisheye, triangulation, VIO, fermeture de boucle"),
        ("Fusion & prédiction", "Filtre complémentaire, filtre de Kalman 1D et suivi mains/regard"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "quantifier la <b>dérive inertielle</b> due aux biais d’accéléromètre (<b>t²</b>) et de gyroscope couplé à la gravité (<b>t³</b>) ;",
        "projeter un point 3D dans une caméra sténopé (matrice intrinsèque <b>K</b>) et expliquer PnP et la triangulation ;",
        "décrire chaque bloc d’un <b>SLAM visuel-inertiel (VIO)</b> : FAST/ORB, KLT, RANSAC, fermeture de boucle et ancrages ;",
        "dérouler à la main une itération complète de <b>filtre de Kalman</b> (prédiction, gain K, mise à jour) ;",
        "expliquer la <b>prédiction de pose</b> (+15 ms) et le suivi des manettes, des mains et du regard.",
    ])),
    notes="Le suivi 6 DoF est le système nerveux de la XR. Cette séance montre pourquoi aucun capteur isolé ne suffit "
    "et comment la fusion vision + inertie résout simultanément latence, bruit et dérive.",
)

# ----------------------------------------------------------------------------------------------
S.chapter("Degrés de liberté et physique de la centrale inertielle (IMU)", "Pourquoi l’inertie seule dérive en t² et en t³")

S.section(
    "3 DoF contre 6 DoF : exigences métrologiques",
    cols(
        cards([
            ("3 DoF (rotation seule)", "Lacet, tangage, roulis. Sans translation, se pencher en avant ne change pas "
             "la parallaxe : le monde « colle » au visage et provoque vite la cybermaladie.", AMBER, "Vidéo 360°, casques anciens"),
            ("6 DoF (pose SE(3))", "3 rotations + 3 translations (x, y, z). Exige une précision sub-millimétrique "
             "en bruit (< 0,3 mm RMS) et une mise à jour rapide (> 90 Hz rendu, 1 000 Hz IMU).", GREEN, "Tous les casques XR modernes"),
        ], n=2),
        co("def", "Modèle de mesure d’une IMU MEMS", ul([
            "<b>Gyroscope (1 kHz)</b> : ω̃(t) = ω(t) + b_g + η_g (vitesse angulaire + biais lent + bruit blanc).",
            "<b>Accéléromètre (1 kHz)</b> : ã(t) = Rᵀ(a − g) + b_a + η_a : mesure la <b>force spécifique</b> (accélération propre <i>moins</i> la gravité !).",
            "<b>Conséquence</b> : posé immobile sur une table, l’accéléromètre lit <b>+9,81 m/s² vers le haut</b> !",
        ])),
        c="1.2fr 1fr",
    ),
    tag="Cours",
)

# Computed SVG plot: quadratic accel bias drift vs CUBIC gyro tilt-gravity drift!
p = Plot(0, 30, 0, 28, w=760, h=300, label="Dérives inertielles : biais accéléromètre (t²) contre biais gyroscope couplé à g (t³)")
p.axes(xticks=[0, 5, 10, 15, 20, 25, 30], yticks=[0, 5, 10, 15, 20, 25], xlabel="temps t (s)",
       ylabel="erreur de position Δp (m)", fmt=lambda v: num(v, 0))
b_a = 0.02  # m/s^2
b_g = math.radians(0.05)  # 0.05 deg/s gyro bias
g_val = 9.81
p.fn(lambda t: 0.5 * b_a * t * t, NAVY, 2.8, lo=0, hi=30, step=1)
p.text(29, 0.5 * b_a * 900 + 1.1, "biais accel. 0,02 m/s² → ½ bₐ t² (9 m à 30 s)", size=11.5, anchor="end", fill=NAVY, weight=600, step=1)
p.fn(lambda t: (1 / 6.0) * g_val * b_g * (t ** 3), RED, 2.8, lo=0, hi=26.5, step=2)
p.text(25.2, 24.5, "biais gyro 0,05°/s → ⅙ g b_g t³ (25 m à 26 s !)", size=11.5, anchor="end", fill=RED, weight=600, step=2)
p.dots([(10, 0.5 * b_a * 100), (10, (1 / 6.0) * g_val * b_g * 1000)], AMBER, r=5, step=2)

S.section(
    "Double intégration : dérive en t² et piège cubique en t³",
    stack(
        p.svg(),
        cols(
            eq("Δp(t) ≈ <sup>1</sup>⁄<sub>2</sub> b<sub>a</sub> t² + <sup>1</sup>⁄<sub>6</sub> g · b<sub>g</sub> t³"),
            co("warn", "Le couplage gravitaire est le plus violent", "Un minuscule biais de gyroscope <b>b_g = 0,05°/s</b> "
               "crée une erreur d’inclinaison θ(t) = b_g·t. La soustraction de la gravité laisse une fausse accélération "
               "horizontale <b>g·sin(θ) ≈ g·b_g·t</b>, dont la double intégration explose en <b>⅙·g·b_g·t³</b> !"),
            c="1.05fr 1.3fr",
        ),
    ),
    tag="Animé",
    notes="Insister sur cette double cause : même avec un accéléromètre parfait (b_a = 0), un infime biais de "
    "gyroscope suffit à faire dériver la position horizontale de dizaines de mètres en moins d’une minute.",
)

S.exercise(
    1, "Comparer dérive quadratique et dérive cubique",
    qbox("Un casque perd sa référence visuelle dans le noir. Son IMU a un biais accélérométrique <b>b_a = 0,02 m/s²</b> "
         "et un biais gyroscopique <b>b_g = 0,05°/s</b> (≈ 8,73 × 10⁻⁴ rad/s). On prend g = 9,81 m/s².")
    + ul([
        "Calculez séparément les deux termes de dérive (½ b_a t² et ⅙ g b_g t³) à <b>t = 1 s</b>, <b>10 s</b> et <b>30 s</b>.",
        "À partir de quel instant t* la dérive cubique liée à la gravité dépasse-t-elle la dérive accélérométrique ?",
    ]),
    corr([
        f"Coefficient cubique : c₃ = ⅙ × 9,81 × 8,727×10⁻⁴ ≈ <b>{num(g_val*b_g/6, 5)} m/s³</b> ; coefficient quadratique : c₂ = <b>0,01 m/s²</b>.",
        f"<b>t = 1 s</b> : terme t² = 0,010 m (1 cm) ; terme t³ = {num(g_val*b_g/6, 4)} m (1,4 mm).",
        f"<b>t = 10 s</b> : terme t² = <b>1,00 m</b> ; terme t³ = <b>{num(g_val*b_g/6*1000, 2)} m</b> (déjà supérieur !).",
        f"<b>t = 30 s</b> : terme t² = <b>9,00 m</b> ; terme t³ = <b>{num(g_val*b_g/6*27000, 1)} m</b>.",
        f"Croisement : c₃ t³ = c₂ t² ⇒ t* = c₂ / c₃ = 0,01 / 0,001427 ≈ <b>{num(0.01/(g_val*b_g/6), 1)} s</b>.",
    ], "À 10 s : 1,0 m (t²) vs 1,43 m (t³) ; à 30 s : 9 m vs 38,5 m ; croisement dès t* ≈ 7,0 s."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Caméras, suivi optique et pipeline VIO / SLAM", "Observer la pièce pour annuler toute dérive")

S.section(
    "Outside-In contre Inside-Out",
    tbl(
        ["Architecture", "Principe physique", "Précision", "Atouts & limites"],
        [
            ["Optique externe IR (OptiTrack, Vicon)", "Caméras IR murales triangulent des marqueurs rétro-réfléchissants", "< 0,2 mm", "Référence laboratoire et mocap ; coût élevé, salle dédiée"],
            ["Balises laser (SteamVR Lighthouse)", "Balayage laser horizontal/vertical → le temps d’impact donne l’angle (θ, φ) sur les photodiodes", "< 0,5 mm", "Faible latence CPU, suivi 360° manettes ; exige balises fixes"],
            ["Inside-Out VIO (Quest, Vision Pro)", "2 à 4 caméras monochrome grand-angle (~160°) sur le casque observent les coins de la pièce", "~1 – 2 mm", "Zéro installation, nomade ; sensible au noir complet et murs unis"],
        ],
        cls="dense",
        steps=[1, 2, 3],
    ),
    tag="Animé",
)

S.section(
    "Modèle de caméra sténopé (matrice K) et fisheye",
    cols(
        stack(
            eq("u = f<sub>x</sub> · <sup>X</sup>⁄<sub>Z</sub> + c<sub>x</sub> &nbsp;&nbsp;|&nbsp;&nbsp; v = f<sub>y</sub> · <sup>Y</sup>⁄<sub>Z</sub> + c<sub>y</sub>"),
            co("def", "Paramètres intrinsèques (K) et extrinsèques [R | t]", "La matrice <b>K</b> encode la focale en "
               "pixels (f_x, f_y) et le centre optique (c_x, c_y). Les caméras de suivi inside-out ayant un champ très "
               "large (~150–170°), on complète K par un modèle <b>fisheye (Kannala-Brandt)</b> : r(θ) = θ + k₁θ³ + k₂θ⁵."),
        ),
        stack(
            co("key", "Deux opérations géométriques inverses", ul([
                "<b>Triangulation</b> : connaître deux poses de caméra + les pixels (u₁, v₁) et (u₂, v₂) d’un même coin → calcule sa position 3D (X, Y, Z).",
                "<b>PnP (Perspective-n-Point)</b> : connaître ≥ 4 points 3D de la carte + leurs pixels dans l’image courante → résout la pose 6 DoF [R | t] de la caméra !",
            ])),
        ),
    ),
    tag="Cours",
)

# SLAM / VIO Pipeline architecture SVG
p = Plot(0, 100, 0, 48, w=760, h=250, pad=(12, 12, 12, 12), label="Pipeline complet d'un SLAM visuel-inertiel (VIO)")
boxes = [
    (2, 18, "Caméras 60 Hz\nFAST / ORB + KLT", NAVY, 1),
    (2, 18, "IMU 1 000 Hz\nPré-intégration", AMBER, 1),
    (26, 22, "RANSAC + PnP\nRejet outliers", STEEL, 2),
    (54, 21, "Optimisation locale\n(MSCKF / Fenêtre)", GREEN, 3),
    (80, 18, "Loop Closure\n& Spatial Anchors", VIOLET, 4),
]
# Custom y placement for parallel inputs
p.rect(2, 28, 18, 15, NAVY, opacity=0.14, stroke=NAVY, step=1)
p.text(11, 38, "Caméras 60 Hz", size=10.5, anchor="middle", fill=NAVY, weight=600, step=1)
p.text(11, 32.5, "FAST + flux KLT", size=9.5, anchor="middle", fill=INK2, step=1)

p.rect(2, 6, 18, 15, AMBER, opacity=0.14, stroke=AMBER, step=1)
p.text(11, 16, "IMU 1 000 Hz", size=10.5, anchor="middle", fill=AMBER, weight=600, step=1)
p.text(11, 10.5, "Pré-intégration", size=9.5, anchor="middle", fill=INK2, step=1)

p.line([(20, 35), (26, 27)], NAVY, 1.8, arrow=True, step=2)
p.line([(20, 13), (26, 22)], AMBER, 1.8, arrow=True, step=2)

p.rect(26, 15, 22, 19, STEEL, opacity=0.14, stroke=STEEL, step=2)
p.text(37, 27.5, "RANSAC + PnP", size=11, anchor="middle", fill=STEEL, weight=600, step=2)
p.text(37, 21.0, "Rejet objets mobiles", size=9.5, anchor="middle", fill=INK2, step=2)

p.line([(48, 24.5), (54, 24.5)], INK2, 1.8, arrow=True, step=3)
p.rect(54, 15, 21, 19, GREEN, opacity=0.14, stroke=GREEN, step=3)
p.text(64.5, 27.5, "VIO (MSCKF / BA)", size=11, anchor="middle", fill=GREEN, weight=600, step=3)
p.text(64.5, 21.0, "Pose 6 DoF + biais", size=9.5, anchor="middle", fill=INK2, step=3)

p.line([(75, 24.5), (80, 24.5)], INK2, 1.8, arrow=True, step=4)
p.rect(80, 15, 18, 19, VIOLET, opacity=0.14, stroke=VIOLET, step=4)
p.text(89, 27.5, "Loop Closure", size=11, anchor="middle", fill=VIOLET, weight=600, step=4)
p.text(89, 21.0, "Carte & Anchors", size=9.5, anchor="middle", fill=INK2, step=4)
# Feedback arrow
p.line([(89, 15), (89, 5), (64.5, 5), (64.5, 15)], VIOLET, 1.5, dash="4 3", arrow=True, step=4)
p.text(77, 7.5, "correction globale", size=9.5, anchor="middle", fill=VIOLET, weight=600, step=4)

S.section(
    "Anatomie d’un SLAM visuel-inertiel (VIO)",
    stack(
        p.svg(clip=False),
        cols(
            co("def", "Front-end (temps réel 60 Hz)", "Extrait des coins rapides (<b>FAST</b>), les suit d’une image "
               "à l’autre par flux optique pyramidal (<b>KLT</b>) et élimine les personnes/objets mobiles par <b>RANSAC</b>."),
            co("key", "Back-end (optimisation & persistance)", "Estime conjointement la pose, les biais IMU (b_a, b_g) "
               "et les points 3D. Quand un lieu connu réapparaît (<b>Loop Closure</b> via sac de mots visuels), le "
               "graphe de poses corrige toute la dérive résiduelle.", tight=True),
        ),
    ),
    tag="Animé",
)

S.exercise(
    2, "Projection sténopé et triangulation stéréo",
    qbox("Un casque inside-out possède deux caméras de suivi parallèles séparées d’une base <b>B = 12 cm</b> (0,12 m), "
         "de focale <b>f = 400 px</b> et de centre <b>c_x = 320 px</b>.")
    + ul([
        "Un coin d’étagère est situé à (X, Y, Z) = (0,60 m ; 0 ; 2,00 m) dans le repère de la caméra gauche. Calculez son abscisse pixel u_G.",
        "Dans la caméra droite (décalée de +0,12 m en X, donc X_D = X − B = 0,48 m), calculez u_D et la disparité d = u_G − u_D.",
        "Inversement, si la disparité mesurée d’un autre point vaut d = 16 px, à quelle profondeur Z = f·B / d se trouve-t-il ?",
    ]),
    corr([
        "<b>u_G</b> = 400 × (0,60 / 2,00) + 320 = 120 + 320 = <b>440 px</b>.",
        "<b>u_D</b> = 400 × (0,48 / 2,00) + 320 = 96 + 320 = <b>416 px</b> → disparité <b>d = 24 px</b>.",
        "Pour d = 16 px : <b>Z = (400 × 0,12) / 16 = 48 / 16 = 3,00 m</b>.",
    ], "u_G = 440 px ; u_D = 416 px (d = 24 px) ; d = 16 px → Z = 3,00 m."),
    minutes=8,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Fusion de capteurs : filtre complémentaire et filtre de Kalman", "Combiner haute fréquence et référence absolue")

# Computed SVG plot: complementary filter vs gyro vs camera
rng = Rng(17)
N = 120
dt = 0.05
ts = [i * dt for i in range(N)]
true_ang = [25.0 * math.sin(0.9 * t) + 10.0 * math.sin(2.1 * t) for t in ts]
gyro_bias = 3.5
gyro_est = [true_ang[0]]
cam_meas = [true_ang[0] + rng.gauss(0, 3.2)]
fused = [true_ang[0]]
alpha_f = 0.92
for i in range(1, N):
    omega = (true_ang[i] - true_ang[i - 1]) / dt + gyro_bias + rng.gauss(0, 0.4)
    gyro_est.append(gyro_est[-1] + omega * dt)
    cm = true_ang[i] + rng.gauss(0, 3.2)
    cam_meas.append(cm)
    fused.append(alpha_f * (fused[-1] + omega * dt) + (1 - alpha_f) * cm)

rmse_gyro = math.sqrt(sum((a - b) ** 2 for a, b in zip(gyro_est, true_ang)) / N)
rmse_cam = math.sqrt(sum((a - b) ** 2 for a, b in zip(cam_meas, true_ang)) / N)
rmse_fused = math.sqrt(sum((a - b) ** 2 for a, b in zip(fused, true_ang)) / N)

p = Plot(0, 6.0, -45, 58, w=760, h=300, label="Fusion par filtre complémentaire")
p.axes(xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[-40, -20, 0, 20, 40], xlabel="temps (s)", ylabel="angle (°)", fmt=lambda v: num(v, 0))
p.line(list(zip(ts, true_ang)), INK, 1.8, dash="5 4", step=1)
p.line(list(zip(ts, gyro_est)), RED, 2.0, step=2)
p.dots([(ts[i], cam_meas[i]) for i in range(0, N, 2)], STEEL, r=3.5, step=3)
p.line(list(zip(ts, fused)), GREEN, 2.8, step=4)

S.section(
    "Filtre complémentaire : passe-haut IMU + passe-bas caméra",
    stack(
        p.svg(),
        legend([
            (INK, "vrai angle", "line"),
            (RED, f"gyro seul (RMSE {num(rmse_gyro, 1)}°)", "line"),
            (STEEL, f"caméra seule (RMSE {num(rmse_cam, 1)}°)", "o"),
            (GREEN, f"fusion α = 0,92 (RMSE {num(rmse_fused, 1)}°)", "line"),
        ]),
        eq("θ̂<sub>k</sub> = α · (θ̂<sub>k−1</sub> + ω<sub>k</sub>·Δt) + (1 − α) · θ<sub>cam,k</sub>"),
    ),
    tag="Animé",
)

S.section(
    "Le filtre de Kalman (1D) : pondération optimale par la variance",
    cols(
        stack(
            co("def", "1. Prédiction (modèle inertiel)",
               eq("x̂<sub>k|k−1</sub> = x̂<sub>k−1</sub> + u<sub>k</sub> &nbsp;&nbsp;|&nbsp;&nbsp; P<sub>k|k−1</sub> = P<sub>k−1</sub> + Q")),
            co("key", "2. Gain de Kalman et mise à jour (mesure caméra z_k)",
               eq("K<sub>k</sub> = <sup>P<sub>k|k−1</sub></sup>⁄<sub>P<sub>k|k−1</sub> + R</sub>")
               + eq("x̂<sub>k</sub> = x̂<sub>k|k−1</sub> + K<sub>k</sub>(z<sub>k</sub> − x̂<sub>k|k−1</sub>) &nbsp;|&nbsp; P<sub>k</sub> = (1 − K<sub>k</sub>) P<sub>k|k−1</sub>")),
        ),
        stack(
            co("tip", "Interpréter Q, R et K", ul([
                "<b>Q</b> : incertitude ajoutée par la prédiction IMU (bruit de processus).",
                "<b>R</b> : variance du bruit de la mesure optique.",
                "Si la caméra est très précise (R ≪ P⁻), <b>K → 1</b> : on suit la mesure.",
                "Si la caméra est très bruitée (R ≫ P⁻), <b>K → 0</b> : on fait confiance à la prédiction.",
            ])),
            co("warn", "En 3D (6 DoF)", "Comme les rotations sont non linéaires (SO(3)), les casques utilisent un "
               "<b>filtre de Kalman étendu (EKF / Error-State EKF)</b> qui linéarise l’erreur autour du quaternion courant.", tight=True),
        ),
    ),
    tag="Cours",
)

# Hand-executed Kalman 1D steps
x_k, P_k = 0.0, 1.0
Q_k, R_k = 0.25, 1.0
kf_steps = [(1.0, 1.2), (1.0, 1.9), (1.0, 3.1)]
kf_rows = []
for idx, (u_k, z_k) in enumerate(kf_steps, 1):
    xp = x_k + u_k
    Pp = P_k + Q_k
    K = Pp / (Pp + R_k)
    x_k = xp + K * (z_k - xp)
    P_k = (1 - K) * Pp
    kf_rows.append([str(idx), num(xp, 2), num(Pp, 2), num(z_k, 2), num(K, 3), num(x_k, 2), num(P_k, 3)])

S.section(
    "Exécuter un filtre de Kalman 1D pas à pas",
    stack(
        qbox("<b>Paramètres :</b> départ x̂₀ = 0,0 m, P₀ = 1,0 m², bruit prédiction Q = 0,25, bruit caméra R = 1,0. "
             "À chaque pas, l’IMU prédit un déplacement u = +1,0 m et la caméra mesure z_k = 1,2 ; 1,9 ; 3,1 m."),
        tbl(["Pas k", "x̂⁻", "P⁻", "Mesure z_k", "Gain K", "x̂_k mis à jour", "P_k"], kf_rows, cls="c", steps=[1, 2, 3]),
        co("ex", "Convergence de l’incertitude", f"En 3 étapes seulement, la variance P tombe de 1,000 à "
           f"<b>{kf_rows[-1][6]}</b> (écart-type ≈ 0,62 m) et le gain K se stabilise autour de <b>{kf_rows[-1][4]}</b>.", tight=True),
    ),
    tag="Exécution pas à pas",
)

kf_code = """# Filtre de Kalman 1D : fusion IMU (u) + mesure optique (z)
def kalman_step(x, P, u, z, Q=0.25, R=1.0):
    x_pred = x + u                # 1. Prédiction inertielle
    P_pred = P + Q
    K = P_pred / (P_pred + R)     # 2. Gain optimal de Kalman
    x_new = x_pred + K * (z - x_pred)
    P_new = (1.0 - K) * P_pred    # 3. Réduction de l'incertitude
    return x_new, P_new, K

x, P = 0.0, 1.0
for u, z in [(1.0, 1.2), (1.0, 1.9), (1.0, 3.1)]:
    x, P, K = kalman_step(x, P, u, z)
    print(f"K={K:.3f}  x={x:.2f}  P={P:.3f}")"""

S.section(
    "Implémenter le filtre de Kalman en Python",
    traced_code(
        kf_code,
        "kalman_1d.py",
        [
            (2, "On propage l’état avec la commande inertielle u et on augmente la variance P de Q."),
            (4, "Le gain K arbitre automatiquement entre prédiction (P_pred) et mesure optique (R)."),
            (5, "Le terme (z − x_pred) s’appelle l’innovation : c’est la surprise apportée par la caméra."),
            (6, "Après fusion, la variance P_new est toujours strictement inférieure à P_pred et à R !"),
        ],
        out="K=0.556  x=1.11  P=0.444\nK=0.410  x=2.02  P=0.410\nK=0.397  x=3.05  P=0.397",
        lang="python",
    ),
    tag="Animé",
)

S.exercise(
    3, "Calculer deux itérations de filtre de Kalman",
    qbox("Un casque estime sa position x avec <b>Q = 0,04 m²</b> et <b>R = 0,16 m²</b>. "
         "À k = 0 : x̂₀ = 2,00 m et P₀ = 0,12 m².")
    + ul([
        "À k = 1 : l’IMU prédit u₁ = +0,50 m et la caméra mesure z₁ = 2,70 m. Calculez x̂⁻, P⁻, K₁, x̂₁ et P₁.",
        "Si la caméra est temporairement occultée à k = 2 (pas de mesure z₂), comment met-on à jour x̂₂ et P₂ ?",
    ]),
    corr([
        "<b>Prédiction k = 1</b> : x̂⁻ = 2,00 + 0,50 = <b>2,50 m</b> ; P⁻ = 0,12 + 0,04 = <b>0,16 m²</b>.",
        "<b>Gain K₁</b> = 0,16 / (0,16 + 0,16) = <b>0,50</b>.",
        "<b>Mise à jour</b> : x̂₁ = 2,50 + 0,50 × (2,70 − 2,50) = <b>2,60 m</b> ; P₁ = (1 − 0,50) × 0,16 = <b>0,08 m²</b>.",
        "<b>En cas d’occultation (k = 2)</b> : on exécute uniquement l’étape de prédiction (équivalent à R → ∞, K₂ = 0) : x̂₂ = x̂₁ + u₂ et P₂ = P₁ + Q (l’incertitude croît jusqu’au retour de la caméra).",
    ], "K₁ = 0,50 ; x̂₁ = 2,60 m ; P₁ = 0,08 m² ; sans caméra, prédiction seule (P augmente de Q)."),
    minutes=10,
)

# ----------------------------------------------------------------------------------------------
S.chapter("Prédiction de pose, manettes, mains et regard", "Anticiper le futur et suivre l’utilisateur complet")

# Pose prediction overshoot plot
t_pred = [i * 0.005 for i in range(61)]  # 0 to 0.30 s
def true_head(t):
    return 15.0 * (1 - math.cos(math.pi * min(t / 0.18, 1.0))) if t < 0.18 else 30.0
def true_vel(t):
    return (15.0 * math.pi / 0.18) * math.sin(math.pi * t / 0.18) if t < 0.18 else 0.0

tau_p = 0.018  # 18 ms prediction
pred_curve = [true_head(max(0, t - tau_p)) + true_vel(max(0, t - tau_p)) * tau_p for t in t_pred]
delayed_curve = [true_head(max(0, t - tau_p)) for t in t_pred]

p = Plot(0, 0.28, -2, 36, w=760, h=280, label="Prédiction de pose à +18 ms et léger dépassement en fin d'arrêt")
p.axes(xticks=[0, 0.05, 0.10, 0.15, 0.20, 0.25], yticks=[0, 10, 20, 30], xlabel="temps (s)", ylabel="angle (°)", fmt=lambda v: num(v, 2))
p.line(list(zip(t_pred, [true_head(t) for t in t_pred])), INK, 2.2, step=1)
p.line(list(zip(t_pred, delayed_curve)), RED, 2.0, dash="5 4", step=2)
p.line(list(zip(t_pred, pred_curve)), GREEN, 2.6, step=3)
p.text(0.195, 33.2, "léger overshoot à l’arrêt", size=11.5, fill=GREEN, weight=600, step=3)

S.section(
    "Prédiction de pose vers l’avant (Pose Prediction)",
    stack(
        p.svg(),
        legend([
            (INK, "pose réelle de la tête", "line"),
            (RED, "pose retardée de 18 ms (sans prédiction)", "line"),
            (GREEN, "extrapolation linéaire +18 ms", "line"),
        ]),
        cols(
            eq("p̂(t + τ) = p(t) + v(t)·τ + <sup>1</sup>⁄<sub>2</sub> a(t)·τ²"),
            co("tip", "Un compromis d’horizon τ", "Pour τ ≈ 12–18 ms, l’extrapolation supprime presque toute la "
               "latence apparente en mouvement fluide. Au-delà de ~25 ms, le dépassement (<em>overshoot</em>) aux "
               "arrêts brusques devient visible et gênant.", tight=True),
            c="1.1fr 1.2fr",
        ),
    ),
    tag="Animé",
)

S.section(
    "Suivi des manettes, des mains et du regard",
    cards([
        ("Manettes (Constellation IR + IMU)", "Anneau de LED infrarouges clignotant en code binaire identifié par "
         "les caméras (PnP) + IMU interne à 500–1 000 Hz. En cas d’occlusion brève dans le dos, l’IMU assure la continuité.", NAVY,
         "Précision ~1 mm, haptique LRA"),
        ("Hand Tracking (26 articulations)", "Réseau neuronal temps réel sur le NPU local à partir des caméras "
         "stéréo du casque, contraint par un modèle cinématique de main. Limité hors champ et sans retour tactile.", GREEN,
         "OpenXR XR_EXT_hand_tracking"),
        ("Eye Tracking (reflets cornéens)", "LED IR internes + caméras 90–120 Hz : le vecteur entre le reflet "
         "cornéen (glint de Purkinje) et le centre pupillaire donne l’axe du regard à ~0,5–1° près.", VIOLET,
         "Rendu fovéal + Gaze & Pinch"),
    ], n=3),
    tag="Cours",
)

S.vote(
    "Couplage gravitaire de l’IMU",
    "Pourquoi un petit biais de gyroscope fait-il dériver la position horizontale beaucoup plus vite qu’un biais accélérométrique au bout de 30 secondes ?",
    [
        "Parce que le gyroscope tourne à 10 Hz seulement",
        "Parce que l’erreur d’inclinaison (b_g·t) fausse la soustraction de la gravité g, injectant une fausse accélération croissante dont la double intégration croît en t³",
        "Parce que les quaternions ne sont pas inversibles",
        "Parce que la gravité varie de 50 % dans une pièce",
    ],
    "B",
    "L’erreur angulaire grandit linéairement avec le temps, donc la gravité mal soustraite croît en g·b_g·t, et sa "
    "double intégration en position explose en ⅙·g·b_g·t³.",
)

S.vote(
    "Gain de Kalman",
    "Dans un filtre de Kalman, si la caméra de suivi entre dans une pièce très sombre (bruit de mesure R qui devient très grand devant P⁻), vers quelle valeur tend le gain de Kalman K ?",
    [
        "K → 1 (on suit aveuglément la caméra bruitée)",
        "K → 0 (le filtre ignore la mesure bruitée et s’appuie temporairement sur la prédiction inertielle)",
        "K → ∞",
        "K devient négatif",
    ],
    "B",
    "K = P⁻ / (P⁻ + R). Quand R ≫ P⁻, K → 0 : le filtre protège l’estimation contre le bruit caméra en attendant "
    "de retrouver des mesures fiables.",
)

S.vote(
    "Fermeture de boucle (Loop Closure)",
    "Quel rôle précis joue la fermeture de boucle dans le back-end d’un SLAM visuel-inertiel ?",
    [
        "Elle réduit la fréquence du gyroscope",
        "Elle détecte le retour dans un lieu déjà cartographié pour supprimer la dérive globale accumulée sur la carte et les ancrages",
        "Elle désactive la prédiction de pose",
        "Elle remplace la calibration intrinsèque K",
    ],
    "B",
    "En ajoutant une contrainte de boucle au graphe de poses, l’optimisation répartit et annule l’erreur accumulée.",
)

S.exercise(
    4, "Diagnostiquer des défaillances de suivi sur le terrain",
    qbox("Lors d’une démonstration en salon professionnel, votre casque autonome inside-out présente trois anomalies : "
         "(1) le monde saute quand la foule passe devant le stand ; (2) les manettes perdent la position dès que "
         "l’utilisateur met les mains dans son dos ; (3) l’affichage vibre dans une zone face à un grand miroir.")
    + ul([
        "Expliquez la cause technique exacte (RANSAC, champ caméra, triangulation miroir) de chaque anomalie.",
        "Proposez une mesure pratique ou logicielle pour chacune.",
    ]),
    corr([
        "<b>1. Foule devant le stand</b> : trop de points mobiles dépassent le taux d’inliers de RANSAC, faussant l’odométrie visuelle. <i>Remède</i> : orienter l’utilisateur face à un décor statique texturé (panneau de stand).",
        "<b>2. Mains dans le dos</b> : les LED IR sortent du champ des caméras du casque → repli sur IMU seule (dead-reckoning limité à ~0,5 s). <i>Remède</i> : concevoir les interactions devant le torse (ou utiliser des manettes à caméras embarquées).",
        "<b>3. Grand miroir</b> : le SLAM triangule des points virtuels derrière le miroir qui se déplacent en sens inverse du mouvement réel. <i>Remède</i> : couvrir ou éviter les grandes surfaces réfléchissantes/vitrées.",
    ], "1: RANSAC saturé → fond statique · 2: Occlusion LED IR → ergonomie frontale · 3: Faux points miroir → masquer surface."),
    minutes=8,
)

S.section(
    "Synthèse de la séance",
    co("key", "À retenir", ul([
        "Une IMU seule dérive en <b>½ b_a t²</b> et <b>⅙ g b_g t³</b> : la référence visuelle est indispensable au 6 DoF.",
        "Le <b>SLAM visuel-inertiel (VIO)</b> associe FAST/KLT/RANSAC/PnP, pré-intégration IMU et fermeture de boucle.",
        "Le <b>filtre de Kalman</b> pondère optimalement prédiction inertielle (Q) et mesure optique (R) via le gain K.",
        "La <b>prédiction de pose (+15 ms)</b> et le suivi mains/regard ferment la boucle temps réel à faible latence.",
    ])),
)

S.write()
