import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 09 — Analyse historique et analyse de sensibilité

Ce notebook distingue strictement quatre registres, signalés en tête de chaque section :

| Étiquette | Signification |
|---|---|
| 🟫 **Histoire observée** | ce que les sources documentent (avec citation) |
| 🟦 **Interprétation** | lecture raisonnée des observations, discutable |
| 🟩 **Résultat expérimental** | calcul sur graphes **synthétiques** |
| 🟨 **Hypothèse** | supposition de modélisation |

Il ne produit **ni** itinéraire alternatif, **ni** recommandation, **ni** classement de cibles réelles.
"""),
("code", SETUP + r"""
from src.optimization.instance import generate
from src.optimization.exact import exact_front_enumeration, solve_milp
from src.optimization.scalar import Scalarization
from src.optimization.pareto import to_min, nondominated_mask
from src.optimization import heuristics as H
from src.preprocessing.pipeline import haversine_km
P_ = ROOT / "Data" / "processed"
ev = pd.read_csv(P_ / "historical_events.csv"); places = pd.read_csv(P_ / "places.csv").set_index("place_id")
obs = pd.read_csv(P_ / "historical_observations.csv"); conn = pd.read_csv(P_ / "historical_connections.csv")
"""),
("md", r"""
## 1. 🟫 Histoire observée : ce que le registre permet d'affirmer

* 25 épisodes sont référencés chez Arrien (livre.chapitre), toponyme retrouvé dans le passage cité pour 25/25.
* 24 épisodes sont rattachés à un lieu Pleiades ; le Rocher sogdien reste non localisé.
* Observations chiffrées vérifiées : deux durées de siège (Tyr, 7 mois : Plutarque, Diodore ; Gaza, 2 mois : Diodore), trois datations par
  mois attiques (Issos, Tyr, Gaugamèles), durée du règne et âge au décès (Arrien 7.28, d'après Aristobule).
"""),
("code", r"""
display(ev[["event_id", "year_bce", "label_fr", "event_type", "citation", "match_method"]])
display(obs[["event_id", "observation_type", "value", "citation"]])
"""),
("md", r"""
## 2. 🟫/🟦 Contradictions et incertitudes des sources

| Point | Ce que disent les sources | Conséquence |
|---|---|---|
| Durée du siège de Tyr | 7 mois (Plutarque 24 ; Diodore XVII.46) ; Arrien ne donne que le mois de la prise | les durées chiffrées viennent d'autres auteurs qu'Arrien |
| Durée du siège de Gaza | 2 mois (Diodore XVII.48) ; aucune durée chez Arrien | idem |
| Lieu de la bataille de 331 | Arrien insiste : Gaugamèles, non Arbèles (Arr. 3.8, 6.11) | les noms populaires ne suffisent pas pour localiser |
| Localisation d'Aornos, du Rocher sogdien | débattue | incertitude spatiale élevée, ou lieu inconnu |
| Années | Arrien date par archontes et mois attiques | la conversion en « av. J.-C. » est une interprétation moderne |
"""),
("md", r"""
## 3. 🟦 Sensibilité des indicateurs historiques aux choix de rapprochement

Les distances entre épisodes dépendent du choix du lieu Pleiades pour les noms ambigus. On recalcule la somme des
distances orthodromiques entre épisodes consécutifs en remplaçant **chaque** choix documenté par chacun des
autres candidats.
"""),
("code", r"""
seq = ev.dropna(subset=["place_id"]).sort_values("event_id").reset_index(drop=True)
def total_km(pids):
    pts = [places.loc[p, ["lat", "lon"]].values for p in pids]
    return sum(haversine_km(a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:]) if not np.allclose(a, b))
base = total_km(list(seq.place_id))
rows = []
for i, r in seq.iterrows():
    if r.match_method != "résolution manuelle documentée":
        continue
    for alt in str(r.candidates).split(";"):
        if alt == r.place_id or alt not in places.index or pd.isna(places.loc[alt, "lat"]):
            continue
        pids = list(seq.place_id); pids[i] = alt
        rows.append(dict(épisode=r.label_fr, choix_documenté=places.loc[r.place_id, "title"], alternative=places.loc[alt, "title"],
                         total_km=round(total_km(pids)), variation_pct=round(100 * (total_km(pids) - base) / base, 1)))
sens = pd.DataFrame(rows)
print(f"Somme de référence : {base:,.0f} km (vol d'oiseau, bornes inférieures)")
display(sens.sort_values("variation_pct", key=abs, ascending=False))
v = sens.variation_pct.abs()
print(f"Variation absolue sur {len(v)} alternatives : médiane {v.median():.1f} %, de {v.min():.1f} à {v.max():.1f} %")
"""),
("md", r"""
**Lecture** : on lit la médiane et l'étendue des variations (ligne ci-dessus), pas le cas extrême. La plus
grande variation correspond à une confusion invraisemblable pour un historien (la Gaza de Sogdiane au lieu de
celle de Palestine) ; elle ne sert pas d'exemple (correction P2-17). Même les alternatives plausibles modifient
sensiblement l'indicateur de « coût de déplacement » : c'est un argument pour ne **pas** résoudre les ambiguïtés
automatiquement, et pour considérer les coûts historiques comme incertains.

## 4. 🟩 Sensibilité des solutions optimales à l'incertitude des paramètres (instances synthétiques)

🟨 *Hypothèse* : les paramètres réels seraient connus avec une erreur relative de ±ε. On simule cette incertitude :
pour 10 instances synthétiques ($n=12$), on perturbe chaque $P_i$, $D_i$, $C_{ij}$ d'un facteur aléatoire
uniforme dans $[1-\varepsilon, 1+\varepsilon]$ (30 tirages par niveau), on re-résout, et on mesure :
* **stabilité** de la solution : indice de Jaccard entre les ensembles de sommets visités (1 = même ensemble) ;
* **survie Pareto** : part des points du front d'origine qui restent non dominés après perturbation.
"""),
("code", r"""
import copy
rng = np.random.default_rng(2026)
def perturb(inst, eps):
    J = copy.deepcopy(inst)
    J.profit = [p * rng.uniform(1 - eps, 1 + eps) for p in inst.profit]
    J.difficulty = [d * rng.uniform(1 - eps, 1 + eps) for d in inst.difficulty]
    J.arcs = {a: c * rng.uniform(1 - eps, 1 + eps) for a, c in inst.arcs.items()}
    return J
rows = []
for seed in range(10):
    inst = generate(12, 0.35, seed, correlation=0.5)
    sc = Scalarization(1, 1, 1, sum(inst.profit), sum(inst.difficulty), inst.n * np.mean(list(inst.arcs.values())))
    p0 = set(solve_milp(inst, sc)[0])
    front0, _ = exact_front_enumeration(inst)
    paths0 = [p for p, _ in front0]
    for eps in (0.05, 0.1, 0.2, 0.3, 0.5):
        for k in range(30):
            J = perturb(inst, eps)
            p1 = set(solve_milp(J, sc)[0])
            vals = np.array([J.evaluate(p) for p in paths0])
            # survie : un point d'origine reste non dominé parmi TOUS les chemins de l'instance perturbée
            frontJ = {tuple(v) for _, v in exact_front_enumeration(J)[0]}
            surv = np.mean([tuple(v) in frontJ for v in vals])
            rows.append(dict(seed=seed, eps=eps, jaccard=len(p0 & p1) / len(p0 | p1), meme_solution=p0 == p1, survie_pareto=surv))
S = pd.DataFrame(rows)
tab = S.groupby("eps").agg(jaccard_moyen=("jaccard", "mean"), même_solution_pct=("meme_solution", lambda s: 100 * s.mean()),
                           survie_pareto_moy_pct=("survie_pareto", lambda s: 100 * s.mean()), survie_q10_pct=("survie_pareto", lambda s: 100 * s.quantile(0.1)))
display(tab.round(2))
tab.to_csv(ROOT / "results" / "sensitivity_summary.csv")
S.to_csv(ROOT / "results" / "sensitivity_raw.csv", index=False)   # résultats bruts conservés
fig, ax = plt.subplots(figsize=(6.5, 3.8))
for col, lab, c in (("même_solution_pct", "même solution optimale (somme pondérée)", figs.PALETTE["nuit"]),
                    ("survie_pareto_moy_pct", "points du front restant Pareto-optimaux", figs.PALETTE["brique"])):
    ax.plot(100 * tab.index, tab[col], "o-", label=lab, color=c)
ax.set(xlabel="incertitude relative ε sur P, D, C (%)", ylabel="% (moyenne sur 300 tirages)", ylim=(0, 105),
       title="Robustesse des conclusions d'optimalité à l'incertitude des paramètres")
ax.legend(fontsize=8); figs.save(fig, "09_sensitivity", "robustness_vs_uncertainty", "expérimental (synthétique)",
                                 "Stabilité de l'optimum et survie du front de Pareto sous perturbation des paramètres"); plt.show()
"""),
("md", r"""
**Lecture (🟩 résultat expérimental, conditionnel)** : **si** les paramètres n'étaient connus qu'à quelques
dizaines de pour cent près, la solution « optimale » changerait fréquemment et une part importante du front
cesserait d'être Pareto-optimale (valeurs exactes dans le tableau). C'est une étude de robustesse du **modèle** :
l'incertitude réelle des données antiques n'est pas mesurée, et P et D n'ont aucune valeur mesurée (correction
P1-04). L'expérience E2 (notebook 12) reprend la question avec des scénarios déclarés (ε, m, κ).

## 5. 🟦 Ce que les concepts de RO éclairent dans les récits

* **Dominance** : affirmer qu'une décision historique était « sous-optimale » revient à exhiber une alternative
  meilleure sur **tous** les critères pertinents. Sans mesure fiable des critères, cette affirmation est
  invérifiable.
* **Compromis et pondérations** : les épisodes du registre combinent des sièges longs (Tyr) et des redditions
  (Sardes, Babylone) ; en langage multicritère, il s'agit de points différents de l'espace des objectifs, que
  seules des préférences (politiques, symboliques, logistiques) départagent. Les sources ne quantifient pas ces
  préférences.
* **Sensibilité** : la section 4 montre que, si l'incertitude atteignait quelques dizaines de pour cent, la notion
  même d'« itinéraire optimal » deviendrait instable.

## 6. 🟦 Reformulation de la problématique

La question initiale — « dans quelle mesure les choix d'Alexandre s'expliquent-ils par un compromis entre valeur,
difficulté et déplacement ? » — **ne peut pas être tranchée** avec les données disponibles : P et D ne sont pas
mesurables de façon homogène pour les villes réelles (notebook 03), et nos expériences montrent que les
conclusions d'optimalité deviennent fragiles dès que l'incertitude des paramètres atteint quelques dizaines de pour
cent (un ordre de grandeur qui n'est pas mesuré pour les données antiques).

**Formulation plus défendable** :
> *Quelles conditions de données une analyse multicritère d'une campagne antique devrait-elle satisfaire pour
> qu'une conclusion d'optimalité ou de non-optimalité soit justifiée, et dans quelle mesure les sources sur
> Alexandre (334–323 av. J.-C.) satisfont-elles ces conditions ?*

Réponse apportée par le projet :
1. Le modèle (chemin s–t tri-objectif, généralisation de l'Orienteering Problem) et ses méthodes de résolution
   sont validés sur instances synthétiques.
2. Les conditions nécessaires sont identifiées : paramètres mesurés, alternatives réellement disponibles,
   incertitude bornée.
3. Les sources réelles satisfont partiellement la condition sur C (distances), pas celles sur P et D.
4. Conclusion défendable : **on ne peut ni affirmer ni infirmer l'optimalité des choix d'Alexandre** ; on peut
   en revanche montrer pourquoi, de façon quantifiée.

**À l'oral** : « Notre résultat principal est négatif mais rigoureux : la RO fournit un langage précis pour la
question, et ce langage montre que les données antiques ne suffisent pas à y répondre. Nous avons mesuré à partir
de quel niveau d'incertitude les conclusions d'optimalité s'effondrent. »
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "09_Historical_Analysis_and_Sensitivity.ipynb"), cells)
print("ok")
