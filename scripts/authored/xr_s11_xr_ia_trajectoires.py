"""XR · Séance 11 : XR, intelligence artificielle et analyse de trajectoires comportementales."""

import math

from kit import (AMBER, CANVAS, GREEN, INK, INK2, INK3, LINE, NAVY, RED, STEEL, VIOLET, Plot, Rng, Session,
                 caption, cards, co, code, cols, corr, eq, esc, legend, lead, num, qbox, stack, steps_row, tbl,
                 traced_code, ul)

S = Session(
    "realite-etendue",
    "s11-xr-ia-analyse-comportementale",
    "XR, IA et analyse de trajectoires comportementales",
    "Paradigmes de navigation spatiale en VR, acquisition et filtrage 6 DoF, cinématique tête/corps, entropie spatiale, alignement DTW, clustering non supervisé, auto-encodeurs temporels et IA embarquée",
    part="Facteurs humains, données et projet",
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Quand la réalité étendue rencontre l’apprentissage automatique",
    steps_row([
        ("Paradigmes VR", "Morris virtuel, Tapis Virtuel, stratégies spatiales"),
        ("Signal 6 DoF", "Logger C#, ré-échantillonnage SLERP, filtrage du bruit"),
        ("Descripteurs", "Tortuosité, cinématique de tête, entropie de Shannon"),
        ("Alignement DTW", "Programmation dynamique sur durées variables"),
        ("Clustering & IA", "Auto-encodeurs temporels, NPU &lt; 3 ms, LLM et 3DGS"),
    ])
    + co("key", "À la fin de la séance, vous saurez…", ul([
        "concevoir un paradigme VR de <b>navigation spatiale</b> dissociant stratégies <b>égocentriques</b> et <b>allocentriques</b> ;",
        "acquérir, ré-échantillonner (linéaire + <b>SLERP</b>) et filtrer (<b>Savitzky-Golay</b>) une télémétrie 6 DoF avant dérivation ;",
        "calculer la <b>tortuosité</b>, la <b>vitesse angulaire quaternionique</b>, les <b>hésitations</b> et l’<b>entropie spatiale de Shannon</b> ;",
        "aligner deux trajectoires déphasées par <b>Dynamic Time Warping (DTW)</b> et découvrir des phénotypes par <b>clustering / espace latent</b> ;",
        "architecturer les briques d’<b>IA embarquée</b> (&lt; 3 ms NPU), d’<b>agents conversationnels</b> asynchrones et de capture <b>3D Gaussian Splatting</b>.",
    ])),
    notes="Cette séance constitue un pont méthodologique majeur entre la réalité étendue, les neurosciences cognitives "
    "et l’apprentissage automatique sur séries temporelles multivariées.",
)

# ==============================================================================================
S.chapter("La VR comme instrument comportemental et neuropsychologique", "Validité écologique, contrôle expérimental et paradigmes de mémoire spatiale")

S.section(
    "Le dilemme validité écologique contre contrôle expérimental",
    cols(
        stack(
            lead("Pendant des décennies, la neuropsychologie spatiale a dû choisir entre des tests de table très "
                 "contrôlés mais artificiels et des parcours réels naturels mais impossibles à standardiser."),
            tbl(["Dispositif", "Espace moteur", "Contrôle des indices", "Mesure continue"], [
                ["Blocs de Corsi (table)", "Péripersonnel (bras, 0,5 m)", "Élevé", "Score binaire seul"],
                ["Parcours hospitalier réel", "Locomoteur (marche 3D)", "Faible (bruit, passants)", "Chronomètre manuel"],
                ["Navigation écran 2D + souris", "Assis (sans vestibulaire)", "Total", "Clavier/souris seul"],
                ["Arène VR 6 DoF en marche", "Locomoteur + vestibulaire", "Total &amp; programmable", "Tête/mains/regard 90 Hz"],
            ], cls="dense", hl_rows=(3,)),
        ),
        stack(
            co("def", "Dissociation mémoire de portée vs navigation", "Les études cliniques (Piccardi et al. ; Berthoz) "
               "montrent que la mémoire visuospatiale dans l’<b>espace de préhension</b> (table) et dans l’<b>espace "
               "locomoteur</b> (marche) reposent sur des réseaux partiellement distincts : un patient normal sur table "
               "peut présenter un déficit sévère en navigation réelle !"),
            co("tip", "La richesse de la trace continue", "Deux sujets ayant le <b>même score final</b> (cible atteinte) "
               "se distinguent finement par leur <b>cinématique</b> : latence d’initiation, balayage céphalique et détours.",
               tight=True),
        ),
        c="1.18fr 1fr",
    ),
    tag="Cours",
    notes="Insister sur le fait que la marche physique 1:1 en casque autonome active simultanément vision, système "
    "vestibulaire (otolithes + canaux) et proprioception podale — ce qu’un écran plat 2D ne peut jamais reproduire.",
)

# Paradigm layout diagram: Left half = Virtual Morris Arena, Right half = Virtual Carpet (Tapis Virtuel locomotor span)
p_par = Plot(0, 10.6, 0, 5.0, w=500, h=260, pad=(14, 14, 14, 14), label="Paradigmes de Morris virtuel et du Tapis Virtuel")
# Left: Virtual Morris Water Maze circle center (2.5, 2.5), radius 1.9
circle_pts = [(2.5 + 1.9 * math.cos(2 * math.pi * k / 72), 2.5 + 1.9 * math.sin(2 * math.pi * k / 72)) for k in range(73)]
p_par.line(circle_pts, NAVY, 2.2, step=1)
p_par.text(2.5, 4.72, "Labyrinthe de Morris virtuel", size=12, anchor="middle", fill=NAVY, weight=700, step=1)
# Distal landmarks around arena
for lx, ly, lbl in [(2.5, 4.45, "▲ Montagne"), (4.48, 2.5, "■ Tour"), (0.52, 2.5, "● Soleil")]:
    p_par.text(lx, ly, lbl, size=9.5, anchor="middle", fill=STEEL, weight=600, step=1)
# Hidden platform & probe path
p_par.rect(3.05, 3.05, 0.55, 0.55, GREEN, opacity=0.28, stroke=GREEN, step=1)
p_par.text(3.32, 3.78, "cible cachée", size=9.5, anchor="middle", fill=GREEN, weight=600, step=1)
p_par.dots([(1.35, 1.35)], RED, r=5, step=1)
p_par.line([(1.35, 1.35), (1.8, 2.1), (2.4, 2.35), (2.85, 2.9), (3.32, 3.32)], RED, 2.2, arrow=True, step=1)

# Divider
p_par.line([(5.2, 0.3), (5.2, 4.7)], LINE, 1.4, dash="4 4", step=1)

# Right: Virtual Carpet (Tapis Virtuel / Walking Corsi Test) 4x4 grid of tiles from x=5.8..9.8, y=0.5..4.3
p_par.text(7.9, 4.72, "Tapis Virtuel (empan locomoteur)", size=12, anchor="middle", fill=VIOLET, weight=700, step=2)
seq_tiles = {(0, 0): "1", (2, 1): "2", (1, 3): "3", (3, 2): "4"}
tile_centers = {}
for gx in range(4):
    for gz in range(4):
        tx, ty = 5.95 + gx * 1.0, 0.55 + gz * 0.92
        tile_centers[(gx, gz)] = (tx + 0.36, ty + 0.34)
        is_seq = (gx, gz) in seq_tiles
        p_par.rect(tx, ty, 0.72, 0.68, AMBER if is_seq else STEEL, opacity=0.30 if is_seq else 0.08,
                   stroke=AMBER if is_seq else LINE, step=2)
        if is_seq:
            p_par.text(tx + 0.36, ty + 0.34, seq_tiles[(gx, gz)], size=11.5, anchor="middle", fill=INK, weight=700, step=2)
seq_path = [tile_centers[(0, 0)], tile_centers[(2, 1)], tile_centers[(1, 3)], tile_centers[(3, 2)]]
p_par.line(seq_path, VIOLET, 2.4, arrow=True, step=3)

S.section(
    "Paradigmes de navigation : Morris virtuel et Tapis Virtuel",
    cols(
        stack(
            p_par.svg(clip=False),
            caption("Deux paradigmes complémentaires : recherche de cible invisible par repères distaux (Morris) et "
                    "mémorisation séquentielle de dalles en marche réelle (Tapis Virtuel / Walking Corsi)."),
        ),
        stack(
            cards([
                ("Morris Water Maze virtuel", "L’utilisateur apprend à retrouver une zone cible invisible au sol en "
                 "triangulant des <b>amers distaux</b> (montagne, tour). Idéal pour tester la carte cognitive.", NAVY,
                 "Mesures : erreur angulaire initiale, % temps quadrant"),
                ("Tapis Virtuel (empan locomoteur)", "Adaptation locomotrice en VR des blocs de Corsi : une séquence de "
                 "<b>k dalles</b> s’illumine au sol, puis le participant marche physiquement de dalle en dalle dans l’ordre "
                 "(ou à rebours).", VIOLET,
                 "Mesures : empan max, trajectoire inter-dalles, pauses"),
            ], n=1, small=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Animé",
    notes="Expliquer que dans le Tapis Virtuel en VR, on peut manipuler instantanément la présence de repères muraux, "
    "faire pivoter le point de départ entre l’encodage et le rappel, et enregistrer toute la cinématique tête/pieds.",
)

S.section(
    "Stratégies égocentriques contre stratégies allocentriques",
    cols(
        tbl(["Dimension", "Stratégie égocentrique (route)", "Stratégie allocentrique (carte)"], [
            ["Référentiel spatial", "Centré sur le corps (gauche / droite / avant)", "Centré sur le monde (repères extérieurs)"],
            ["Substrat neuronal majeur", "Striatum dorsal (noyau caudé)", "Hippocampe &amp; cortex entorhinal (cellules de lieu)"],
            ["Comportement si nouveau départ", "Échec : reproduit l’ancienne séquence motrice", "Succès : calcule un raccourci inédit vers la cible"],
            ["Signature cinématique VR", "Trajectoire stéréotypée le long des murs/couloirs", "Orientation angulaire initiale rapide + coupe directe"],
        ], cls="dense"),
        stack(
            co("key", "L’essai sonde (Probe Trial) décisif", "Pendant l’apprentissage, les deux stratégies mènent au "
               "même but ! Pour les départager en VR, on insère un <b>essai sonde</b> : on déplace le point de départ "
               "(ou on supprime un repère local) et on mesure la direction choisie dès la première seconde."),
            co("ex", "Intérêt clinique précoce", "Un repli rigide vers une stratégie purement égocentrique est l’un des "
               "marqueurs comportementaux les plus précoces du vieillissement hippocampique pathologique.", tight=True),
        ),
        c="1.22fr 1fr",
    ),
    tag="Cours",
)

# ==============================================================================================
S.chapter("Acquisition 6 DoF et prétraitement du signal", "Journalisation non bloquante, gigue d’échantillonnage, SLERP et dérivation filtrée")

cs_logger = """public struct PoseSample {
    public double t; public Vector3 pos; public Quaternion rot; public int trialId;
}
public class TelemetryRingLogger : MonoBehaviour {
    readonly ConcurrentQueue<PoseSample> _queue = new();
    public Transform hmd, taskOrigin;

    void LateUpdate() {   // Apres mise a jour finale du tracking OpenXR
        Vector3 pLocal = taskOrigin.InverseTransformPoint(hmd.position);
        Quaternion qLocal = Quaternion.Inverse(taskOrigin.rotation) * hmd.rotation;
        _queue.Enqueue(new PoseSample {
            t = Time.unscaledTimeAsDouble, pos = pLocal, rot = qLocal, trialId = curTrial
        });
    } // Un thread dedie vide _queue en binaire/CSV sur disque sans GC ni blocage !
}"""

S.section(
    "Architecture d’acquisition 6 DoF non bloquante en C#",
    traced_code(
        cs_logger,
        "TelemetryRingLogger.cs",
        [
            (0, "Utiliser une <b>struct</b> non allouée sur le tas évite toute passe de <em>Garbage Collector</em> pendant l’essai VR."),
            (8, "Convertir immédiatement la pose dans le repère de la tâche (<b>taskOrigin</b>) rend les fichiers indépendants de la calibration de salle."),
            (11, "<b>Time.unscaledTimeAsDouble</b> (horloge monotone double précision) évite les dérives flottantes 32 bits après 20 minutes."),
            (13, "Jamais d’écriture disque synchrone (<code>File.AppendAllText</code>) dans la boucle 90 Hz : un thread consommateur vide la file en arrière-plan."),
        ],
        size="xs",
        lang="csharp",
    ),
    tag="Animé",
    notes="Piège classique en TP Unity : concaténer des chaînes et écrire sur la mémoire flash du Quest dans Update() "
    "crée des blocages E/S de 18 ms toutes les secondes, faussant à la fois le confort (SSQ) et l’échantillonnage !",
)

S.section(
    "Gigue temporelle Δt et ré-échantillonnage uniforme",
    cols(
        stack(
            lead("Un moteur temps réel n’échantillonne jamais à Δt = 1/90 s exact : micro-variations de charge et frames "
                 "reprojectées produisent une grille irrégulière <b>t<sub>0</sub>, t<sub>1</sub>, …, t<sub>M</sub></b>."),
            eq("t̃<sub>k</sub> = t<sub>0</sub> + <sup>k</sup>⁄<sub>f<sub>s</sub></sub> &nbsp;&nbsp;avec&nbsp;&nbsp; u = <sup>t̃<sub>k</sub> − t<sub>i</sub></sup>⁄<sub>t<sub>i+1</sub> − t<sub>i</sub></sub> ∈ [0, 1]"),
            eq("p(t̃<sub>k</sub>) = (1 − u) p<sub>i</sub> + u p<sub>i+1</sub>"),
        ),
        stack(
            co("warn", "Trois erreurs fatales avant le machine learning", ul([
                "<b>Supposer Δt = constante</b> : dériver par <code>(x[i+1] - x[i]) * 90</code> invente un pic de vitesse doublé dès qu’une trame saute !",
                "<b>Interpoler les angles d’Euler linéairement</b> : un passage de +179° à −179° génère un demi-tour fantôme à 0°.",
                "<b>Conserver des trous &gt; 200 ms</b> (perte de suivi casque) sans les marquer <code>NaN</code> avant filtrage.",
            ])),
            co("tip", "Choix de la fréquence cible f<sub>s</sub>", "La locomotion et les rotations céphaliques humaines "
               "concentrent 99 % de leur énergie sous <b>6–8 Hz</b> : ré-échantillonner à <b>30 ou 50 Hz</b> satisfait "
               "largement Nyquist tout en allégeant DTW.", tight=True),
        ),
        c="1.05fr 1.1fr",
    ),
    tag="Cours",
)

S.section(
    "Normalisation spatiale et interpolation SLERP des quaternions",
    cols(
        stack(
            co("def", "Interpolation sphérique sur SO(3) (SLERP)", "Pour ré-échantillonner l’orientation du casque entre "
               "deux quaternions unitaires <b>q<sub>i</sub></b> et <b>q<sub>i+1</sub></b> à la fraction <b>u ∈ [0, 1]</b>, "
               "on suit la géodésique de vitesse angulaire constante :"),
            eq("cos Ω = |q<sub>i</sub> · q<sub>i+1</sub>| &nbsp;&nbsp;(si q<sub>i</sub> · q<sub>i+1</sub> &lt; 0, poser q<sub>i+1</sub> ← −q<sub>i+1</sub>)"),
            eq("SLERP(q<sub>i</sub>, q<sub>i+1</sub> ; u) = <sup>sin((1 − u)Ω)</sup>⁄<sub>sin Ω</sub> q<sub>i</sub> + <sup>sin(uΩ)</sup>⁄<sub>sin Ω</sub> q<sub>i+1</sub>"),
        ),
        stack(
            co("key", "Normalisation canonique de la trajectoire", "<p>Avant de comparer deux essais dont les départs ou "
               "les cibles diffèrent dans la pièce, on applique une isométrie rigide 2D dans le plan horizontal (x, z) :</p>"
               + ul([
                   "<b>Translation</b> : placer le point de départ à l’origine <b>(0, 0)</b>.",
                   "<b>Rotation d’azimut</b> : aligner l’axe Départ → Cible sur l’axe <b>+z</b>.",
                   "<b>Mise à l’échelle optionnelle</b> : diviser par la distance Départ–Cible si les essais ont des portées variables.",
               ])),
        ),
        c="1.12fr 1fr",
    ),
    tag="Cours",
    notes="Rappeler le test antipodal q_i · q_{i+1} < 0 vu en séance 4 : q et −q représentent la même rotation 3D, "
    "oublier d’inverser le signe fait faire un tour complet de 360° à la tête entre deux échantillons espacés de 11 ms !",
)

# Simulated 90 Hz head trajectory showing noise amplification under raw finite differences vs Savitzky-Golay / low-pass
rng_sig = Rng(19)
fs_sim = 90.0
dt_sim = 1.0 / fs_sim
n_sim = 181  # 2.0 seconds
ts_sim = [i * dt_sim for i in range(n_sim)]


def true_pos(t):
    # Smooth bell-shaped forward movement from 0 to 1.6 m over 2 seconds
    u = max(0.0, min(1.0, (t - 0.2) / 1.6))
    return 1.6 * (3 * u * u - 2 * u * u * u)


def true_vel(t):
    if t <= 0.2 or t >= 1.8:
        return 0.0
    u = (t - 0.2) / 1.6
    return (1.6 / 1.6) * 6 * u * (1 - u)  # peak 1.5 m/s at t = 1.0 s


# Add realistic 1.5 mm RMS tracking jitter
pos_noisy = [true_pos(t) + rng_sig.gauss(0.0, 0.0015) for t in ts_sim]
vel_raw = [(pos_noisy[i] - pos_noisy[i - 1]) / dt_sim for i in range(1, n_sim)]
# Savitzky-Golay quadratic/cubic 11-point derivative filter (window = 11 samples = 122 ms, order 2: c_k = k / (110 * dt))
vel_sg = []
for i in range(n_sim):
    acc_v, norm_k = 0.0, 0.0
    for k in range(-5, 6):
        idx = max(0, min(n_sim - 1, i + k))
        acc_v += k * pos_noisy[idx]
        norm_k += k * k
    vel_sg.append(acc_v / (norm_k * dt_sim))

p_noise = Plot(0, 2.0, -0.35, 2.05, w=470, h=260, pad=(48, 16, 16, 40), label="Amplification du bruit par dérivation à 90 Hz")
p_noise.axes(xticks=[0, 0.5, 1.0, 1.5, 2.0], yticks=[0, 0.5, 1.0, 1.5, 2.0],
             xlabel="temps t (s)", ylabel="vitesse v (m/s)", fmt=lambda v: num(v, 1))
p_noise.line([(ts_sim[i], vel_raw[i - 1]) for i in range(1, n_sim)], RED, 1.25, opacity=0.68, step=1)
p_noise.line([(ts_sim[i], true_vel(ts_sim[i])) for i in range(n_sim)], INK3, 1.8, dash="4 3", step=1)
p_noise.line([(ts_sim[i], vel_sg[i]) for i in range(n_sim)], NAVY, 2.7, step=2)

S.section(
    "Pourquoi la dérivation numérique amplifie le bruit capteur",
    cols(
        stack(
            p_noise.svg(),
            legend([
                (RED, "Différence finie brute à 90 Hz (jitter ±1,5 mm)", "line"),
                (NAVY, "Filtre de Savitzky-Golay (fenêtre 11 pts)", "line"),
            ]),
        ),
        stack(
            eq("v<sub>k</sub> = <sup>x<sub>k</sub> − x<sub>k−1</sub></sup>⁄<sub>Δt</sub> &nbsp;&nbsp;⇒&nbsp;&nbsp; σ<sub>v</sub> = <sup>√2 · σ<sub>x</sub></sup>⁄<sub>Δt</sub> &nbsp;&nbsp;et&nbsp;&nbsp; σ<sub>a</sub> = <sup>√6 · σ<sub>x</sub></sup>⁄<sub>Δt²</sub>"),
            co("ex", "Un bruit infime de σ<sub>x</sub> = 1,5 mm à 90 Hz",
               f"<p>• Sur la vitesse : σ<sub>v</sub> = √2 × 0,0015 × 90 ≈ <b>{num(math.sqrt(2)*0.0015*90, 2)} m/s</b> "
               "(détruit le seuil de détection des pauses à 0,15 m/s !).<br>"
               f"• Sur l’accélération : σ<sub>a</sub> = √6 × 0,0015 × 90² ≈ <b>{num(math.sqrt(6)*0.0015*8100, 1)} m/s²</b> "
               "(3 g de bruit fictif !).</p>", tight=True),
            co("key", "Savitzky-Golay ou Butterworth zéro-phase", "Ajuster localement un polynôme de degré 2–3 "
               "(<b>Savitzky-Golay</b>) ou filtrer en aller-retour (<code>filtfilt</code>, coupure 6 Hz) dérive sans "
               "déphasage temporel.", tight=True),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Montrer la courbe rouge : à t = 0,1 s le participant est strictement immobile (v_vraie = 0), mais la "
    "différence finie brute oscille entre −0,35 et +0,35 m/s, masquant complètement l’immobilité !",
)

S.vote(
    "Échantillonnage plus rapide et bruit de dérivation",
    "Vous passez d’un casque échantillonnant à 60 Hz à un mode haute cadence à 120 Hz avec le même bruit blanc de position σ_x = 1 mm, et vous calculez la vitesse par différence finie brute (x_k − x_{k−1})/Δt sans filtrage. Que devient l’écart-type du bruit sur la vitesse σ_v ?",
    [
        "Il est divisé par 2 grâce à la meilleure résolution temporelle",
        "Il reste inchangé car σ_x vaut toujours 1 mm",
        "Il double, car Δt est divisé par 2 au dénominateur (σ_v = √2 σ_x / Δt)",
        "Il devient nul au-delà de 90 Hz",
    ],
    "C",
    "Diviser Δt par 2 double le facteur 1/Δt dans σ_v = √2 σ_x / Δt (et quadruple le bruit d’accélération en 1/Δt²) : "
    "plus la fréquence d’acquisition est élevée, plus un filtrage passe-bas préalable est obligatoire.",
)

S.exercise(
    1, "Quantifier le bruit de vitesse et dimensionner un prétraitement",
    qbox("Un système SLAM intérieur mesure la position de la tête à <b>f<sub>s</sub> = 100 Hz</b> (Δt = 0,01 s) avec "
         "un bruit blanc gaussien indépendant d’écart-type <b>σ<sub>x</sub> = 1,2 mm</b> (0,0012 m). On veut détecter "
         "les épisodes d’hésitation où la vitesse réelle tombe sous <b>v<sub>seuil</sub> = 0,15 m/s</b>.")
    + ul([
        "Calculez l’écart-type du bruit sur la vitesse brute σ<sub>v</sub> et sur l’accélération brute σ<sub>a</sub>.",
        "Expliquez pourquoi le détecteur d’hésitation échoue sur le signal brut, puis proposez la fréquence de coupure d’un filtre passe-bas adapté à la marche humaine.",
    ]),
    corr([
        f"<b>Bruit de vitesse</b> : σ<sub>v</sub> = √2 × 0,0012 / 0,01 = 1,414 × 0,12 ≈ <b>{num(math.sqrt(2)*0.12, 2)} m/s</b>.",
        f"<b>Bruit d’accélération</b> : σ<sub>a</sub> = √6 × 0,0012 / (0,01)² = 2,449 × 12 ≈ <b>{num(math.sqrt(6)*12, 1)} m/s²</b>.",
        "<b>Échec du seuil</b> : même à l’arrêt complet (v = 0), un bruit gaussien d’écart-type 0,17 m/s (et de norme 2D √(v<sub>x</sub>² + v<sub>z</sub>²) suivant une loi de Rayleigh de moyenne ~0,21 m/s) dépasse presque constamment 0,15 m/s → aucune pause n’est détectée !",
        "<b>Solution</b> : appliquer un filtre passe-bas zéro-phase (Butterworth ordre 4 en <code>filtfilt</code> à <b>f<sub>c</sub> = 6 Hz</b>, ou Savitzky-Golay sur une fenêtre de 150–200 ms) avant de calculer la vitesse.",
    ], "σ_v ≈ 0,17 m/s (> seuil 0,15 m/s !) et σ_a ≈ 29,4 m/s² ; filtrer à 6 Hz sans déphasage avant dérivation."),
    minutes=8,
)

# ==============================================================================================
S.chapter("Ingénierie des descripteurs cinématiques et spatiaux", "Longueur, tortuosité, vitesse angulaire quaternionique, arrêts et entropie de Shannon")

# Computed 2D trajectories figure: Direct vs Exploratory/Hesitant
rng_tr = Rng(23)
n_tr = 48
direct_pts, hesit_pts = [], []
for i in range(n_tr):
    u = i / (n_tr - 1)
    direct_pts.append((0.6 + 4.8 * u + 0.14 * math.sin(math.pi * u), 0.6 + 3.4 * u - 0.10 * math.sin(math.pi * u)))
    xh = 0.6 + 4.8 * u + 0.82 * math.sin(2.5 * math.pi * u) + 0.24 * math.sin(5 * math.pi * u)
    zh = 0.6 + 3.4 * u - 0.68 * math.sin(2.0 * math.pi * u) + 0.26 * math.cos(4 * math.pi * u) - 0.26
    if i == 0:
        xh, zh = 0.6, 0.6
    elif i == n_tr - 1:
        xh, zh = 5.4, 4.0
    hesit_pts.append((xh, zh))


def plen(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


d_euc = math.hypot(5.4 - 0.6, 4.0 - 0.6)
L_dir, L_hes = plen(direct_pts), plen(hesit_pts)
T_dir, T_hes = L_dir / d_euc, L_hes / d_euc

p_tr = Plot(0, 6.0, 0, 4.6, w=455, h=260, pad=(42, 16, 16, 38), label="Trajectoires 2D et tortuosité")
p_tr.axes(xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 1, 2, 3, 4], xlabel="x (m)", ylabel="z (m)", fmt=lambda v: num(v, 0))
p_tr.line([(0.6, 0.6), (5.4, 4.0)], LINE, 1.6, dash="5 4", step=1)
p_tr.line(direct_pts, NAVY, 2.7, step=1)
p_tr.line(hesit_pts, RED, 2.4, step=2)
p_tr.dots([(0.6, 0.6)], GREEN, r=6.5, step=1)
p_tr.dots([(5.4, 4.0)], AMBER, r=6.5, shape="s", step=1)
p_tr.text(0.6, 0.25, "Départ", size=10.5, anchor="middle", fill=GREEN, weight=700, step=1)
p_tr.text(5.4, 4.32, "Cible", size=10.5, anchor="middle", fill=AMBER, weight=700, step=1)

S.section(
    "Descripteurs géométriques : longueur, rectitude et tortuosité",
    cols(
        stack(
            p_tr.svg(),
            legend([
                (NAVY, f"Directe : L = {num(L_dir, 2)} m (T = {num(T_dir, 2)})", "line"),
                (RED, f"Exploratoire : L = {num(L_hes, 2)} m (T = {num(T_hes, 2)})", "line"),
            ]),
        ),
        stack(
            eq("L = Σ<sub>k=1</sub><sup>N−1</sup> ‖p<sub>k</sub> − p<sub>k−1</sub>‖<sub>2</sub> &nbsp;&nbsp;|&nbsp;&nbsp; D = ‖p<sub>N−1</sub> − p<sub>0</sub>‖<sub>2</sub>"),
            eq("T = <sup>L</sup>⁄<sub>D</sub> ≥ 1 &nbsp;&nbsp;(rectitude S = <sup>1</sup>⁄<sub>T</sub> ∈ (0, 1])"),
            co("def", "Écart latéral normalisé (Path Error)", "Quand le parcours idéal passe par plusieurs jalons "
               "(comme les dalles 1 → 2 → 3 → 4 du Tapis Virtuel), on mesure aussi l’<b>aire ou la distance orthogonale "
               "moyenne e<sub>⊥</sub></b> à la polyligne optimale.", tight=True),
            co("warn", "Cas d’une boucle fermée (D → 0)", "Si la tâche ramène le participant à son point de départ, "
               "<b>D ≈ 0</b> fait diverger T : calculer alors T <b>segment par segment</b> entre cibles successives.",
               tight=True),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "Cinématique angulaire de la tête et détection des hésitations",
    cols(
        stack(
            lead("En VR 6 DoF, la trajectoire au sol (x, z) ne raconte que la moitié de l’histoire : l’orientation du "
                 "casque révèle la <b>recherche visuelle active</b> de repères."),
            eq("ω<sub>k</sub> = <sup>2 · arccos( min(1, |q<sub>k</sub> · q<sub>k−1</sub>|) )</sup>⁄<sub>Δt<sub>k</sub></sub> &nbsp;&nbsp;(en rad/s)"),
            eq("Δψ<sub>dissociation</sub>(t) = wrap<sub>[−π,π]</sub>( ψ<sub>tête</sub>(t) − atan2(ẋ(t), ż(t)) )"),
        ),
        stack(
            co("def", "Deux marqueurs cognitifs majeurs", ul([
                "<b>Dissociation tête-marche (Δψ)</b> : un sujet sûr de sa carte cognitive aligne regard et marche (Δψ ≈ 0°) ; un sujet cherchant ses repères balaye à ±50° tout en ralentissant.",
                "<b>Épisodes d’arrêt / hésitation</b> : intervalles connexes où <b>v(t) &lt; 0,15 m/s</b> pendant une durée minimale <b>Δt ≥ 0,30 s</b> (évite de compter un simple appui de pas).",
            ])),
            co("ex", "Couple (pause + pic ω)", "La co-occurrence d’un arrêt locomoteur (v &lt; 0,15 m/s) et d’un pic de "
               "lacet céphalique (ω &gt; 65°/s) signe une <b>réorientation délibérée</b> (<em>vicarious trial and error</em>).",
               tight=True),
        ),
        c="1.08fr 1fr",
    ),
    tag="Cours",
    notes="En neurosciences comportementales, ce balayage de la tête à un point de choix s’appelle le VTE (Vicarious "
    "Trial and Error, Tolman) : c’est littéralement la trace motrice visible de l’hésitation décisionnelle !",
)

# 2D Spatial Occupancy Grid & Shannon Entropy heatmap SVG comparing focused vs dispersed exploration on 4x4 arena
grid_foc = [
    [0.24, 0.06, 0.00, 0.00],
    [0.08, 0.26, 0.06, 0.00],
    [0.00, 0.04, 0.16, 0.02],
    [0.00, 0.00, 0.02, 0.06],
]  # sums to 1.00
grid_disp = [
    [0.08, 0.07, 0.06, 0.05],
    [0.07, 0.08, 0.06, 0.06],
    [0.06, 0.07, 0.07, 0.05],
    [0.05, 0.06, 0.05, 0.06],
]  # sums to 1.00


def shannon_h(grid):
    ps = [p for row in grid for p in row if p > 1e-12]
    return -sum(p * math.log2(p) for p in ps)


H_foc = shannon_h(grid_foc)
H_disp = shannon_h(grid_disp)

p_ent = Plot(0, 9.6, 0, 4.9, w=475, h=255, pad=(10, 10, 10, 10), label="Grilles d’occupation et entropie spatiale de Shannon")
for idx_g, (gdata, xoff, title_g, col_g, h_val, st_g) in enumerate([
    (grid_foc, 0.35, f"Focalisée : H = {num(H_foc, 2)} bits", NAVY, H_foc, 1),
    (grid_disp, 5.15, f"Dispersée : H = {num(H_disp, 2)} bits", RED, H_disp, 2),
]):
    p_ent.text(xoff + 2.0, 4.62, title_g, size=11.5, anchor="middle", fill=col_g, weight=700, step=st_g)
    for r in range(4):
        for c in range(4):
            val = gdata[r][c]
            cx, cy = xoff + c * 1.0, 0.25 + r * 1.0
            op = 0.06 + min(0.82, val * 3.1)
            p_ent.rect(cx, cy, 0.96, 0.96, col_g if val > 0 else CANVAS, opacity=op if val > 0 else 0.5,
                       stroke=LINE, step=st_g)
            lbl_p = f"{int(round(val * 100))}%" if val > 0 else "0"
            p_ent.text(cx + 0.48, cy + 0.48, lbl_p, size=10.5, anchor="middle",
                       fill="#fff" if op > 0.52 and val > 0 else INK2, weight=600, step=st_g)

S.section(
    "Grille d’occupation 2D et entropie spatiale de Shannon",
    cols(
        stack(
            p_ent.svg(clip=False),
            caption("Distribution empirique du temps passé p_m par cellule (grille 4 × 4, H_max = log₂(16) = 4,00 bits)."),
        ),
        stack(
            eq("p<sub>m</sub> = <sup>τ<sub>m</sub></sup>⁄<sub>T<sub>total</sub></sub> &nbsp;&nbsp;⇒&nbsp;&nbsp; H = − Σ<sub>p<sub>m</sub>&gt;0</sub> p<sub>m</sub> log<sub>2</sub> p<sub>m</sub>"),
            eq("H<sub>norm</sub> = <sup>H</sup>⁄<sub>log<sub>2</sub> M</sub> ∈ [0, 1]"),
            co("def", "Interpréter l’entropie spatiale", ul([
                "<b>H faible</b> (ex. 2,5–2,8 bits sur 16 cellules) : le participant concentre son trajet sur le couloir utile vers la cible.",
                "<b>H proche de log<sub>2</sub> M</b> (ex. 3,98 / 4,00 bits) : exploration quasi uniforme traduisant une errance ou l’oubli de l’emplacement cible.",
                "<b>Entropie du regard</b> : la même formule appliquée aux zones d’intérêt 3D (AOI) quantifie la dispersion attentionnelle.",
            ])),
        ),
        c="1.12fr 1fr",
    ),
    tag="Animé",
    notes="L’entropie de Shannon normalisée par log₂(M) permet de comparer proprement l’étalement spatial d’essais de "
    "durées différentes sur une échelle universelle entre 0 (immobile dans 1 case) et 1 (uniformément perdu partout).",
)

feat_py = """import numpy as np

def extract_features(t, xz, quat, arena=(4.0, 4.0), bins=4):
    dt = np.diff(t)
    ds = np.linalg.norm(np.diff(xz, axis=0), axis=1)
    v = ds / dt
    L = float(ds.sum())
    T = L / max(float(np.linalg.norm(xz[-1] - xz[0])), 1e-6)
    dots = np.clip(np.abs(np.sum(quat[:-1] * quat[1:], axis=1)), 0.0, 1.0)
    omega = 2.0 * np.arccos(dots) / dt                     # Vitesse angulaire (rad/s)
    pause_ratio = float(dt[v < 0.15].sum() / (t[-1] - t[0]))
    hist, _, _ = np.histogram2d(xz[:-1, 0], xz[:-1, 1], bins=bins,
                                range=[[0, arena[0]], [0, arena[1]]], weights=dt)
    p = hist.ravel() / dt.sum()
    H = float(-np.sum(p[p > 0] * np.log2(p[p > 0])))
    return {"L": round(L, 2), "T": round(T, 2), "w_moy": round(float(omega.mean()), 2),
            "pause": round(pause_ratio, 2), "H": round(H, 2)}"""

S.section(
    "Extraire un vecteur de descripteurs complet en Python",
    traced_code(
        feat_py,
        "extract_vr_features.py",
        [
            (4, "Calcul vectorisé des pas élémentaires Δs et des vitesses instantanées v = Δs / Δt après filtrage."),
            (8, "Distance géodésique entre quaternions successifs : <code>abs(dot)</code> gère la double couverture q / −q et <code>clip</code> évite NaN sur arccos(1.0000001)."),
            (11, "<b>histogram2d(..., weights=dt)</b> pondère chaque cellule par le temps réellement passé Δt (robuste même si f_s fluctue)."),
            (14, "On obtient un vecteur tabulaire fixe <code>[L, T, w_moy, pause, H]</code> prêt pour un test statistique ou un clustering."),
        ],
        out="{'L': 6.42, 'T': 1.18, 'w_moy': 0.54, 'pause': 0.08, 'H': 2.31}",
        size="xs",
        lang="python",
    ),
    tag="Animé",
)

S.exercise(
    2, "Calculer tortuosité, pauses et entropie de Shannon à la main",
    qbox("Un participant réalise un essai de <b>8 secondes</b> sur un Tapis Virtuel découpé en <b>4 quadrants</b> "
         "(Q₁ à Q₄). Poses clés : départ <b>(0, 0)</b> à t = 0 → <b>(0, 3)</b> à t = 3 s → arrêt sur place en "
         "<b>(0, 3)</b> jusqu’à t = 5 s → arrivée <b>(4, 3)</b> à t = 8 s. Temps passé par quadrant : "
         "<b>τ₁ = 4 s</b>, <b>τ₂ = 2 s</b>, <b>τ₃ = 2 s</b>, <b>τ₄ = 0 s</b>.")
    + ul([
        "Calculez la longueur totale L, la distance directe D, l’indice de tortuosité T et la proportion temporelle de pause.",
        "Calculez les probabilités d’occupation (p₁, p₂, p₃, p₄), l’entropie de Shannon H en bits et l’entropie normalisée H / log₂(4).",
    ]),
    corr([
        "<b>Géométrie</b> : segment 1 = 3,0 m, segment 2 (arrêt) = 0,0 m, segment 3 = 4,0 m ⇒ <b>L = 7,0 m</b>. Distance directe (0,0) → (4,3) : <b>D = √(4² + 3²) = 5,0 m</b> ⇒ <b>T = 7,0 / 5,0 = 1,40</b>.",
        "<b>Pause</b> : immobile de t = 3 s à t = 5 s (2 s ≥ 0,3 s) ⇒ ratio de pause = 2 / 8 = <b>0,25 (25 %)</b>.",
        "<b>Occupation</b> : p₁ = 4/8 = <b>0,50</b> ; p₂ = 2/8 = <b>0,25</b> ; p₃ = 2/8 = <b>0,25</b> ; p₄ = <b>0</b>.",
        "<b>Entropie</b> : H = −(0,5·log₂(0,5) + 0,25·log₂(0,25) + 0,25·log₂(0,25)) = −(−0,5 − 0,5 − 0,5) = <b>1,50 bit</b>. Comme log₂(4) = 2 bits, <b>H<sub>norm</sub> = 1,50 / 2,00 = 0,75</b>.",
    ], "L = 7,0 m · D = 5,0 m · T = 1,40 · Pause = 25 % · H = 1,50 bit (H_norm = 0,75)."),
    minutes=9,
)

# ==============================================================================================
S.chapter("Aligner des trajectoires de durées variables : DTW", "Programmation dynamique, matrice de coût cumulé, chemin de déformation et fenêtre de Sakoe-Chiba")

# Plot comparing Euclidean vertical matching vs elastic DTW matching on two phase-shifted progression curves
n_al = 28
s_a = [(i, 4.0 / (1 + math.exp(-0.42 * (i - 10)))) for i in range(n_al)]
s_b = [(i, 4.0 / (1 + math.exp(-0.42 * (i - 16.5)))) for i in range(n_al)]  # same movement, 6.5 steps hesitation shift

p_al = Plot(0, 27, -0.4, 5.2, w=455, h=250, pad=(44, 16, 16, 38), label="Comparaison euclidienne contre alignement élastique DTW")
p_al.axes(xticks=[0, 9, 18, 27], yticks=[0, 2, 4], xlabel="indice temporel t", ylabel="progression z(t) + décalage", fmt=lambda v: num(v, 0))
# Shift curve B upward by +0.8 visually so alignment links are clear
p_al.line(s_a, NAVY, 2.6, step=1)
p_al.line([(x, y + 0.9) for x, y in s_b], AMBER, 2.6, step=1)
for k in range(3, 25, 3):
    p_al.line([(k, s_a[k][1]), (k, s_b[k][1] + 0.9)], RED, 1.3, dash="3 3", step=1, until=2)
for k in range(3, 21, 3):
    kb = min(27, int(round(k + 6.5)))
    p_al.line([(k, s_a[k][1]), (kb, s_b[kb][1] + 0.9)], GREEN, 1.5, step=2)

S.section(
    "Pourquoi la distance euclidienne échoue sur la locomotion",
    cols(
        stack(
            p_al.svg(),
            legend([
                (RED, "Euclidienne (t ↔ t : pénalise le retard)", "line"),
                (GREEN, "DTW (aligne les phases homologues)", "line"),
            ]),
        ),
        stack(
            co("warn", "Deux limites rédhibitoires de la distance L₂", ul([
                "<b>Tailles différentes (N ≠ M)</b> : un essai dure 9,4 s (282 pts à 30 Hz), un autre 17,0 s (510 pts) → soustraction terme à terme impossible.",
                "<b>Déphasage local</b> : même après étirement linéaire sur [0, 1], un participant qui hésite 2 s au départ puis marche au même tracé paraît artificiellement très distant d’un essai sans pause initiale !",
            ])),
            co("def", "L’idée du Dynamic Time Warping (DTW)", "Chercher un <b>chemin de correspondance monotone</b> "
               "π = ((i<sub>1</sub>, j<sub>1</sub>), …, (i<sub>K</sub>, j<sub>K</sub>)) qui déforme élastiquement le "
               "temps pour minimiser la somme des distances spatiales ‖x<sub>i</sub> − y<sub>j</sub>‖."),
        ),
        c="1.08fr 1fr",
    ),
    tag="Animé",
    notes="Basculer de l’étape 1 (traits verticaux rouges rigides) à l’étape 2 (traits obliques verts qui reconnectent "
    "exactement le virage de A au même virage retardé de B).",
)

S.section(
    "Récurrence de programmation dynamique de DTW",
    cols(
        stack(
            eq("c<sub>i,j</sub> = ‖x<sub>i</sub> − y<sub>j</sub>‖<sub>2</sub> &nbsp;&nbsp;(en ℝ², ℝ³ ou espace multivarié standardisé)"),
            eq("D<sub>i,j</sub> = c<sub>i,j</sub> + min( D<sub>i−1, j</sub> , &nbsp;D<sub>i, j−1</sub> , &nbsp;D<sub>i−1, j−1</sub> )"),
            co("def", "Conditions aux bords et règles du chemin", ul([
                "<b>Initialisation</b> : D<sub>0,0</sub> = 0 et D<sub>i,0</sub> = D<sub>0,j</sub> = +∞ pour i, j ≥ 1 (force le départ en (1, 1)).",
                "<b>Trois pas autorisés</b> : diagonal (i−1, j−1 : avancement synchrone), horizontal/vertical (un sujet marque une pause pendant que l’autre avance).",
                "<b>Score final</b> : <b>DTW(X, Y) = D<sub>N,M</sub></b> (souvent normalisé par N + M pour comparer des couples de longueurs variées).",
            ])),
        ),
        stack(
            co("tip", "Fenêtre de Sakoe-Chiba : |i − j| ≤ w", "<p>Sans contrainte, DTW coûte <b>O(N·M)</b> et peut "
               "produire un alignement pathologique (écraser 10 secondes de marche sur un seul échantillon).</p>"
               "<p>Restreindre les indices au couloir diagonal <b>|i/N − j/M| ≤ r</b> (ex. r = 15 % de la durée) :</p>"
               + ul([
                   "empêche les distorsions temporelles irréalistes ;",
                   "ramène le coût calculatoire à <b>O(N·w)</b> linéaire !",
               ])),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
)

# Worked step-by-step DTW Cost Matrix & Optimal Warping Path SVG computed directly in Python!
seq_x = [0, 1, 3, 4, 4]        # N = 5 (direct walk to z = 4 m)
seq_y = [0, 0, 1, 2, 3, 4]     # M = 6 (initial pause + slightly slower ramp to z = 4 m)
N_x, M_y = len(seq_x), len(seq_y)
D_mat = [[math.inf] * (M_y + 1) for _ in range(N_x + 1)]
D_mat[0][0] = 0.0
for i in range(1, N_x + 1):
    for j in range(1, M_y + 1):
        cij = abs(seq_x[i - 1] - seq_y[j - 1])
        D_mat[i][j] = cij + min(D_mat[i - 1][j], D_mat[i][j - 1], D_mat[i - 1][j - 1])

# Backtrack optimal path from (N_x, M_y) to (1, 1)
w_path = [(N_x, M_y)]
ci, cj = N_x, M_y
while (ci, cj) != (1, 1):
    cands = []
    if ci > 1 and cj > 1:
        cands.append((D_mat[ci - 1][cj - 1], 0, ci - 1, cj - 1))  # prefer diagonal on ties
    if ci > 1:
        cands.append((D_mat[ci - 1][cj], 1, ci - 1, cj))
    if cj > 1:
        cands.append((D_mat[ci][cj - 1], 1, ci, cj - 1))
    _, _, ci, cj = min(cands)
    w_path.append((ci, cj))
w_path.reverse()
path_set = set(w_path)

p_dtw = Plot(-0.9, M_y + 0.3, -0.8, N_x + 0.4, w=455, h=265, pad=(20, 14, 14, 20),
             label="Matrice de coût cumulé DTW et chemin optimal")
p_dtw.text(-0.55, N_x + 0.15, "X \\ Y", size=11, anchor="middle", fill=INK3, weight=700)
for j in range(1, M_y + 1):
    p_dtw.text(j - 0.5, -0.35, f"y{j}={seq_y[j-1]}", size=10.5, anchor="middle", fill=AMBER, weight=700)
for i in range(1, N_x + 1):
    p_dtw.text(-0.48, i - 0.5, f"x{i}={seq_x[i-1]}", size=10.5, anchor="middle", fill=NAVY, weight=700)
    for j in range(1, M_y + 1):
        on_p = (i, j) in path_set
        p_dtw.rect(j - 0.96, i - 0.96, 0.92, 0.92, AMBER if on_p else CANVAS,
                   opacity=0.28 if on_p else 0.75, stroke=RED if on_p else LINE, step=1)
        p_dtw.text(j - 0.5, i - 0.5, str(int(D_mat[i][j])), size=12, anchor="middle",
                   fill=RED if on_p else INK, weight=700 if on_p else 500, step=1)
p_dtw.line([(j - 0.5, i - 0.5) for i, j in w_path], RED, 2.3, arrow=True, step=2)

S.section(
    "Matrice DTW et chemin optimal pas à pas",
    cols(
        stack(
            p_dtw.svg(clip=False),
            caption(f"Coût local |x_i − y_j|. Le chemin optimal {[(i, j) for i, j in w_path]} donne DTW(X, Y) = {int(D_mat[N_x][M_y])}."),
        ),
        stack(
            qbox("<b>Deux avances vers la cible z (m)</b> :<br><b>X</b> = [0, 1, 3, 4, 4] (5 pas) et <b>Y</b> = [0, 0, 1, 2, 3, 4] (pause initiale puis marche régulière, 6 pas)."),
            corr([
                "<b>Pause initiale absorbée</b> : (1,1) → (1,2) aligne x₁ = 0 sur y₁ = 0 puis y₂ = 0 avec un coût cumulé D₁,₂ = <b>0</b> !",
                "<b>Pente intermédiaire</b> : en (2,4), x₂ = 1 s’aligne aussi sur y₄ = 2 (coût |1 − 2| + 0 = <b>1</b>) avant de recoller exactement (3,5) : x₃ = 3 ↔ y₅ = 3.",
                f"<b>Résultat</b> : <b>DTW(X, Y) = D<sub>5,6</sub> = {int(D_mat[N_x][M_y])}</b> (alors qu’une comparaison synchrone tronquée cumulerait |0−0|+|1−0|+|3−1|+|4−2|+|4−3| = <b>6</b>).",
            ]),
        ),
        c="1.08fr 1fr",
    ),
    tag="Exécution pas à pas",
    notes="Faire lire la matrice de bas en haut (i = 1 en bas, i = 5 en haut) : chaque mouvement horizontal du chemin "
    "rouge indique que Y avance d’un échantillon pendant que X l’attend, absorbant exactement la latence de départ !",
)

dtw_py = """import numpy as np

def dtw_distance(X, Y, window=None):
    # X : (N, d), Y : (M, d) trajectoires multivariees (ex. d=2 pour [x, z])
    N, M = len(X), len(Y)
    w = max(window, abs(N - M)) if window is not None else max(N, M)
    D = np.full((N + 1, M + 1), np.inf)
    D[0, 0] = 0.0
    for i in range(1, N + 1):
        j_lo, j_hi = max(1, i - w), min(M, i + w)
        for j in range(j_lo, j_hi + 1):
            cost = np.linalg.norm(X[i - 1] - Y[j - 1])
            D[i, j] = cost + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    return float(D[N, M]) / (N + M)   # Distance DTW normalisee par la longueur"""

S.section(
    "Implémenter DTW multivarié avec bande de Sakoe-Chiba",
    traced_code(
        dtw_py,
        "dtw_multivariate.py",
        [
            (3, "On garantit <code>w ≥ |N − M|</code> : sinon le coin final (N, M) tomberait hors de la bande diagonale et renverrait +∞ !"),
            (7, "La boucle interne ne visite que <code>2w + 1</code> colonnes autour de i : complexité <b>O(N·w)</b> au lieu de O(N·M)."),
            (9, "<code>np.linalg.norm(X[i-1] - Y[j-1])</code> généralise immédiatement DTW aux trajectoires 2D <code>(x, z)</code> ou 4D standardisées <code>(x, z, v, ω)</code>."),
            (11, "Diviser par <code>N + M</code> rend les distances comparables dans une matrice de dissimilarité entre essais courts et longs."),
        ],
        size="xs",
        lang="python",
    ),
    tag="Animé",
)

S.vote(
    "Fenêtre de Sakoe-Chiba dans DTW",
    "Deux trajectoires VR comptent respectivement N = 300 et M = 340 échantillons (à 30 Hz). On souhaite appliquer DTW avec une bande de Sakoe-Chiba |i − j| ≤ w. Quelle condition minimale w doit-il obligatoirement respecter ?",
    [
        "w = 0 pour forcer un alignement strictement diagonal",
        "w ≥ |N − M| = 40, sinon la cellule finale (N, M) est inatteignable et D_{N,M} reste à +∞",
        "w doit être supérieur à N × M = 102 000",
        "w doit être un nombre premier",
    ],
    "B",
    "En (N, M) = (300, 340), l’écart d’indice vaut |300 − 340| = 40 : si w < 40, le coin d’arrivée est exclu de la bande "
    "calculée ! En pratique on prend max(w_voulu, |N − M|), par exemple w = 60 (2 secondes de souplesse temporelle).",
)

S.exercise(
    3, "Remplir une matrice DTW 3 × 4 à la main",
    qbox("On compare deux profils de vitesse 1D (en m/s) lors d’un franchissement de porte VR : "
         "<b>X = [1, 2, 1]</b> (N = 3) et <b>Y = [1, 1, 2, 1]</b> (M = 4), avec le coût local <b>c<sub>i,j</sub> = |x<sub>i</sub> − y<sub>j</sub>|</b>.")
    + ul([
        "Calculez ligne par ligne les 12 valeurs de la matrice cumulée D<sub>i,j</sub> (i = 1..3, j = 1..4).",
        "Donnez la distance DTW(X, Y) = D<sub>3,4</sub> et le chemin d’alignement optimal de (1, 1) à (3, 4).",
    ]),
    corr([
        "<b>Ligne i = 1 (x₁ = 1)</b> : D₁,₁ = |1−1| + 0 = <b>0</b> ; D₁,₂ = |1−1| + D₁,₁ = <b>0</b> ; D₁,₃ = |1−2| + 0 = <b>1</b> ; D₁,₄ = |1−1| + 1 = <b>1</b>.",
        "<b>Ligne i = 2 (x₂ = 2)</b> : D₂,₁ = |2−1| + D₁,₁ = <b>1</b> ; D₂,₂ = |2−1| + min(1, 0, 0) = <b>1</b> ; D₂,₃ = |2−2| + min(1, 1, D₁,₂=0) = <b>0</b> ; D₂,₄ = |2−1| + 0 = <b>1</b>.",
        "<b>Ligne i = 3 (x₃ = 1)</b> : D₃,₁ = |1−1| + 1 = <b>1</b> ; D₃,₂ = |1−1| + 1 = <b>1</b> ; D₃,₃ = |1−2| + min(0, 1, 1) = <b>1</b> ; D₃,₄ = |1−1| + min(1, 1, D₂,₃=0) = <b>0</b>.",
        "<b>Chemin optimal</b> : <b>(1, 1) → (1, 2) → (2, 3) → (3, 4)</b> avec <b>DTW(X, Y) = D<sub>3,4</sub> = 0</b> (même forme de pic exacte au palier initial près !).",
    ], "D_{3,4} = 0 le long du chemin (1,1) → (1,2) → (2,3) → (3,4)."),
    minutes=8,
)

# ==============================================================================================
S.chapter("Clustering comportemental, auto-encodeurs et IA embarquée", "Phénotypes non supervisés, espaces latents temporels, hiérarchie de latence NPU/LLM et 3DGS")

S.section(
    "Trois familles de clustering pour les trajectoires VR",
    tbl(
        ["Algorithme", "Entrée consommée", "Forces sur données XR", "Limites &amp; précautions"],
        [
            ["k-means", "Descripteurs standardisés z-score (L, T, v̄, ω̄, pauses, H)", "Ultra-rapide, centroïdes faciles à interpréter",
             "Impose k ; groupes sphériques ; sensible aux essais aberrants"],
            ["Hiérarchique (Ward / Average)", "Vecteurs descripteurs ou matrice N × N de distances DTW",
             "Dendrogramme lisible sans fixer k d’avance ; compatible DTW", "Coût O(N²) de la matrice des paires"],
            ["DBSCAN", "Vecteurs latents ou matrice DTW pré-calculée (ε, minPts)",
             "Formes arbitraires ; isole les essais ratés/capteur en <b>bruit (−1)</b>", "Réglage de ε via courbe des k-plus-proches voisins"],
        ],
        cls="dense",
        steps=[1, 2, 3],
    )
    + co("warn", "Standardisation z-score impérative", "Sans centrage-réduction <code>(f − μ)/σ</code>, une longueur L "
         "variant de 4 à 18 m écrase totalement une entropie H<sub>norm</sub> comprise entre 0,3 et 0,9 !", tight=True),
    tag="Animé",
)

S.section(
    "Auto-encodeurs temporels et Deep Temporal Clustering",
    cols(
        stack(
            lead("Les descripteurs manuels résument tout l’essai en 5 nombres mais oublient <em>quand</em> survient "
                 "l’hésitation. Un <b>auto-encodeur temporel</b> apprend une représentation directement sur la série multivariée."),
            eq("X ∈ ℝ<sup>T × 4</sup> = [ x(t), z(t), v(t), ω(t) ]<sub>t=1..T</sub> &nbsp;→<sub>Encodeur f<sub>θ</sub></sub>&nbsp; z ∈ ℝ<sup>d</sup> &nbsp;→<sub>Décodeur g<sub>φ</sub></sub>&nbsp; X̂"),
            eq("ℒ(θ, φ, {μ<sub>c</sub>}) = <sup>1</sup>⁄<sub>T</sub> ‖X − g<sub>φ</sub>(f<sub>θ</sub>(X))‖<sub>2</sub><sup>2</sup> + λ · ℒ<sub>cluster</sub>(z, {μ<sub>c</sub>})"),
        ),
        stack(
            co("def", "Le goulot d’étranglement latent (d = 2 à 16)", "L’encodeur (<b>Conv1D dilatées, Bi-GRU ou "
               "Transformer léger</b>) comprime les T × 4 mesures en un vecteur dense <b>z</b> qui doit retenir toute la "
               "dynamique spatio-temporelle nécessaire à la reconstruction."),
            co("key", "Apprentissage conjoint (DEC / DTC)", "Ajouter un terme de regroupement <b>ℒ<sub>cluster</sub></b> "
               "(divergence KL vers les centroïdes latents μ<sub>c</sub>, type <em>Deep Temporal Clustering</em>) "
               "sculpte un espace latent où les stratégies motrices forment des îlots nets.", tight=True),
        ),
        c="1.15fr 1fr",
    ),
    tag="Cours",
    notes="Lien direct avec le cours d’IA (auto-encodeurs et représentations latentes) : c’est aujourd’hui l’état de "
    "l’art pour analyser sans biais a priori des cohortes cliniques en navigation VR (ex. Tapis Virtuel).",
)

# Simulated 2D latent space of 72 VR navigation trials (3 phenotypes + 4 DBSCAN outliers) with actual computed silhouette score!
rng_lat = Rng(41)
centers_lat = [(-2.3, 1.3), (0.3, -2.0), (2.5, 1.1)]
pts_lat, lbl_lat = [], []
for cid, (cx, cy) in enumerate(centers_lat):
    for _ in range(24):
        pts_lat.append((cx + rng_lat.gauss(0, 0.46), cy + rng_lat.gauss(0, 0.44)))
        lbl_lat.append(cid)
outliers_lat = [(-3.6, -2.5), (3.7, -2.3), (-0.4, 3.2), (3.8, 3.0)]


def silhouette_mean(pts, labels):
    n = len(pts)
    scores = []
    for i in range(n):
        ci = labels[i]
        same = [math.dist(pts[i], pts[j]) for j in range(n) if j != i and labels[j] == ci]
        a = sum(same) / len(same)
        b = min(
            sum(math.dist(pts[i], pts[j]) for j in range(n) if labels[j] == c)
            / sum(1 for j in range(n) if labels[j] == c)
            for c in set(labels) if c != ci
        )
        scores.append((b - a) / max(a, b))
    return sum(scores) / n


sil_val = silhouette_mean(pts_lat, lbl_lat)

p_lat = Plot(-4.2, 4.3, -3.2, 3.6, w=455, h=260, pad=(44, 16, 16, 38), label="Espace latent des phénotypes de navigation VR")
p_lat.axes(xticks=[-4, -2, 0, 2, 4], yticks=[-2, 0, 2], xlabel="dimension latente z₁", ylabel="z₂", fmt=lambda v: num(v, 0))
cols_lat = [NAVY, GREEN, AMBER]
for cid in range(3):
    cpts = [p for p, l in zip(pts_lat, lbl_lat) if l == cid]
    p_lat.dots(cpts, cols_lat[cid], r=5.2, step=1)
p_lat.dots(outliers_lat, RED, r=6.0, shape="x", step=2)

S.section(
    "Découverte de trois phénotypes dans l’espace latent",
    cols(
        stack(
            p_lat.svg(),
            legend([
                (NAVY, "C1 : Allocentriques directs", "o"),
                (GREEN, "C2 : Égocentriques jalons", "o"),
                (AMBER, "C3 : Hésitants / errants", "o"),
                (RED, "Bruit DBSCAN (−1)", "o"),
            ]),
        ),
        stack(
            co("ex", f"Séparation nette : silhouette moyenne s̄ = {num(sil_val, 2)}",
               "Sur 76 essais projetés par l’encodeur temporel, trois stratégies émergent naturellement et 4 essais "
               "atypiques (casque retiré, perte tracking) sont écartés par DBSCAN."),
            tbl(["Phénotype découvert", "T moyen", "Pauses", "H<sub>norm</sub>", "Lecture cognitive"], [
                ["C1 · Direct (bleu)", "1,09", "4 %", "0,34", "Carte cognitive allocentrique stable"],
                ["C2 · Jalons (vert)", "1,38", "11 %", "0,55", "Route égocentrique le long des repères"],
                ["C3 · Hésitant (ambre)", "1,94", "34 %", "0,83", "Surcharge mémorielle + balayage VTE"],
            ], cls="dense c"),
        ),
        c="1.06fr 1.06fr",
    ),
    tag="Animé",
    notes="C’est exactement la finalité scientifique d’un pipeline IA + VR : le clustering est non supervisé (aucun "
    "label humain injecté), puis on ré-inspecte les moyennes physiques (T, pauses, H) de chaque groupe pour lui donner sens.",
)

S.section(
    "Valider les profils découverts : silhouette et stabilité",
    cols(
        stack(
            eq("s(i) = <sup>b(i) − a(i)</sup>⁄<sub>max( a(i), b(i) )</sub> ∈ [−1, +1]"),
            co("def", "Cohésion contre séparation", "<p><b>a(i)</b> : distance moyenne de l’essai i aux autres essais "
               "de <em>son</em> groupe.<br><b>b(i)</b> : distance moyenne au <em>groupe voisin le plus proche</em>.<br>"
               "Un score moyen <b>s̄ &gt; 0,50</b> atteste une structure bien séparée ; <b>s(i) &lt; 0</b> signale un "
               "essai mal affecté à la frontière entre deux stratégies.</p>"),
        ),
        stack(
            co("warn", "Validation croisée par participant (Leave-Subjects-Out)", ul([
                "Ne <b>jamais</b> mélanger les essais d’un même individu entre entraînement de l’auto-encodeur et test !",
                "Comme vu en séance 10 (Nair et al.), un réseau trop profond pourrait regrouper la <b>taille/démarche biométrique</b> du sujet au lieu de sa stratégie spatiale.",
                "<b>Contrôle</b> : vérifier que chaque cluster contient des participants variés (âge/taille) et que le phénotype évolue logiquement avec la difficulté (empan k = 3 → 7).",
            ])),
        ),
        c="1fr 1.1fr",
    ),
    tag="Cours",
    notes="Remarque méthodologique cruciale : croiser la séance 10 (signature biométrique individuelle) et la séance 11 "
    "(clustering comportemental) évite le biais de confusion individu/stratégie dans les publications scientifiques.",
)

S.section(
    "Hiérarchie temporelle de l’IA embarquée dans un système XR",
    cols(
        tbl(["Anneau temporel", "Budget latence", "Exécution matérielle", "Tâches IA typiques en XR"], [
            ["Boucle critique rendu / suivi", "<b>&lt; 2 à 3 ms</b>", "NPU / DSP local du SoC (XR2 Gen 2, R1)",
             "Suivi des mains 26 DoF, profondeur stéréo, eye-tracking, super-résolution"],
            ["Boucle perceptive locale", "<b>15 à 80 ms</b>", "NPU / CPU local asynchrone",
             "Détection d’activité vocale (VAD), reconnaissance de geste, prédicteur SSQ"],
            ["Boucle cognitive d’agent", "<b>350 à 1 200 ms</b>", "LLM local quantifié ou API Cloud en streaming",
             "Patient/tuteur virtuel : ASR → LLM streaming → TTS spatialisé → visèmes"],
        ], cls="dense", steps=[1, 2, 3]),
        stack(
            co("key", "Masquer la latence d’un PNJ animé par LLM", ul([
                "<b>Zéro appel synchrone sur le thread 90 Hz</b> : tout le pipeline vocal tourne en tâches asynchrones.",
                "<b>Backchanneling immédiat (&lt; 100 ms)</b> : dès la fin de parole (VAD), l’avatar hoche la tête, établit le contact visuel et prend son inspiration.",
                "<b>Streaming phrase par phrase</b> : synthétiser l’audio TTS et les <b>visèmes labiaux</b> dès les 6 premiers tokens générés par le LLM.",
            ])),
        ),
        c="1.22fr 1fr",
    ),
    tag="Animé",
)

S.section(
    "Capture de scènes réelles par IA : NeRF et 3D Gaussian Splatting",
    cols(
        cards([
            ("NeRF (Neural Radiance Fields)", "Un MLP implicite F<sub>Θ</sub>(x, y, z, θ, φ) → (RGB, σ) appris depuis "
             "50–150 photos. Photoréaliste sur les reflets, mais le <em>ray-marching</em> volumétrique par pixel est "
             "<b>trop lourd pour 2 × 2K à 90 Hz</b> sans conversion préalable.", STEEL,
             "Excellent hors-ligne, coûteux en stéréo native"),
            ("3D Gaussian Splatting (3DGS)", "Représente la scène par 0,5 à 3 millions de <b>gaussiennes 3D anisotropes</b> "
             "(centre μ, covariance Σ, opacité α, harmoniques sphériques) projetées par <b>rastérisation triée sur GPU</b> "
             "à plus de <b>90–120 Hz</b> !", NAVY,
             "Révolution pour patrimoine, forensique et jumeaux VR"),
        ], n=1, small=True),
        stack(
            co("warn", "Limites d’ingénierie du 3DGS en VR interactive", ul([
                "<b>Tri stéréo cohérent</b> : trier les splats selon la distance moyenne (ou par œil sans saut d’ordre) pour éviter le scintillement binoculaire (<em>popping</em>).",
                "<b>Absence de physique native</b> : un nuage de gaussiennes n’a pas de triangles rigides → superposer un <b>maillage collider invisible</b> simplifié pour la téléportation et la saisie d’objets.",
                "<b>Éclairage figé</b> : les ombres de la capture sont cuites dans les harmoniques sphériques.",
            ])),
        ),
        c="1.08fr 1fr",
    ),
    tag="Cours",
)

S.vote(
    "Intégrer un patient virtuel LLM dans un simulateur VR à 90 Hz",
    "Un simulateur d’entretien médical en VR utilise un modèle de langage (latence 650 ms) et une synthèse vocale (200 ms). Quelle architecture garantit à la fois le confort vestibulaire (90 Hz) et le naturel relationnel ?",
    [
        "Appeler l’API HTTP du LLM dans Update() pour que l’image attende la réponse exacte de l’avatar",
        "Abaisser la fréquence d’affichage du casque à 15 Hz pendant que le patient virtuel réfléchit",
        "Exécuter ASR → LLM → TTS en streaming asynchrone hors du thread de rendu 90 Hz, avec micro-animations d’écoute immédiates et visèmes labiaux pilotés par le flux audio",
        "Pré-générer toutes les phrases possibles dans une texture 8K au démarrage",
    ],
    "C",
    "La boucle de rendu stéréo 90 Hz (11,1 ms) ne doit jamais attendre le réseau ni l’inférence LLM : le dialogue est "
    "découplé en streaming asynchrone tandis que l’animation procédurale d’écoute comble naturellement les 600–800 ms.",
)

S.exercise(
    4, "Concevoir un pipeline complet d’analyse du Tapis Virtuel",
    qbox("Un laboratoire hospitalier recueille <b>200 essais</b> sur le paradigme du <em>Tapis Virtuel</em> en casque "
         "autonome (45 sujets × 4–5 niveaux d’empan, durées de 8 à 35 s, fréquence nominale 72 Hz avec quelques chutes "
         "à 36 Hz). Objectif : identifier des profils de stratégie locomotrice tout en respectant le RGPD.")
    + ul([
        "Détaillez les <b>4 briques séquentielles</b> du pipeline (de la journalisation C# sur le casque jusqu’à la validation des clusters en Python).",
        "Précisez comment vous évitez : (a) les pics de vitesse dus aux chutes à 36 Hz, (b) la ré-identification biométrique des patients, et (c) le sur-apprentissage à l’individu.",
    ]),
    corr([
        "<b>1. Acquisition &amp; Privacy-by-Design</b> : logger C# asynchrone (struct ring-buffer, <code>unscaledTimeAsDouble</code>) dans le repère du Tapis ; normaliser par la stature du patient et ré-échantillonner à <b>25–30 Hz</b> (linéaire + SLERP) avant export pseudonymisé.",
        "<b>2. Filtrage sans déphasage</b> : l’interpolation sur grille uniforme corrige les sauts 72 → 36 Hz, puis un filtre <b>Savitzky-Golay / Butterworth 6 Hz</b> nettoie le jitter avant dérivation de v(t) et ω(t).",
        "<b>3. Représentation</b> : extraire conjointement les descripteurs interprétables (T par segment inter-dalles, pauses ≥ 0,3 s, Δψ tête-marche, entropie H) et la matrice de distances <b>DTW</b> normalisée (ou un espace latent d’auto-encodeur 1D).",
        "<b>4. Clustering &amp; validation inter-sujets</b> : clustering hiérarchique / DBSCAN, sélection par <b>coefficient de silhouette</b>, et validation croisée <em>GroupKFold par patient</em> pour vérifier que les clusters reflètent la stratégie spatiale et non la taille/démarche personnelle.",
    ], "Logger async local + normalisation stature → Grille 30 Hz (SLERP) + filtre 6 Hz → Descripteurs/DTW/auto-encodeur → Clustering validé hors-sujet."),
    minutes=12,
)

# ----------------------------------------------------------------------------------------------
S.section(
    "Synthèse de la séance",
    cols(
        tbl(["Étape du pipeline", "Outil mathématique / algorithmique", "Piège évité"], [
            ["Paradigme VR", "Morris virtuel, Tapis Virtuel, essais sondes", "Confusion mémoire sur table vs navigation 3D"],
            ["Prétraitement 6 DoF", "Repère tâche, grille 30 Hz + SLERP, Savitzky-Golay", "Explosion du bruit σ<sub>v</sub> = √2 σ<sub>x</sub>/Δt et sauts Euler"],
            ["Descripteurs", "Tortuosité T = L/D, ω quaternionique, pauses, entropie H", "Réduire un parcours riche à un simple score 0/1"],
            ["Comparaison séries", "DTW multivarié + bande de Sakoe-Chiba |i − j| ≤ w", "Fausse distance élevée due à une simple pause initiale"],
            ["IA &amp; Temps réel", "DBSCAN / Auto-encodeur temporel · NPU &lt; 3 ms vs LLM async", "Blocage de la boucle 90 Hz ou fuite biométrique"],
        ], cls="dense"),
        co("key", "Dernière étape (Séance 12)", "Nous disposons désormais de toutes les briques scientifiques et "
           "techniques. La <b>séance 12</b> les assemble en une méthodologie complète d’<b>ingénierie système, "
           "prototypage greybox, plans en carré latin, psychométrie (SUS, IPQ, TLX, SSQ), profilage GPU/ASTC et "
           "projets de synthèse</b>."),
        c="1.35fr 0.85fr",
    ),
    tag="Synthèse",
)

S.write()
