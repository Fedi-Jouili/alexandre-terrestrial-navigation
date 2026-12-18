import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 10 — Résultats finaux et visualisations

Ce notebook **centralise** les résultats produits par les notebooks 01–09 (il ne recalcule aucune analyse) :
1. chiffres clés recalculés depuis les fichiers (`results/key_numbers.json`, source unique du rapport et du poster) ;
2. deux figures de synthèse (diagramme méthodologique, graphe pondéré abstrait) ;
3. catalogue de toutes les figures, avec leur nature (historique / expérimental / illustratif).
"""),
("code", SETUP + r"""
import json, shutil
from src.evaluation import key_numbers
K = key_numbers.write()
display(pd.Series(K, name="valeur").to_frame())
"""),
("md", r"""
## 1. Diagramme méthodologique (illustratif)
"""),
("code", r"""
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(13, 4.6)); ax.axis("off"); ax.set_xlim(0, 13); ax.set_ylim(0, 4.6)
def box(x, y, w, h, txt, col):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=col, ec="none", alpha=0.92))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", color="white", fontsize=8.5, wrap=True)
def arrow(x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", color="#444", lw=1.2))
N, G, B, O = figs.PALETTE["nuit"], figs.PALETTE["vert"], figs.PALETTE["brique"], figs.PALETTE["or"]
ax.text(0.1, 4.35, "VOLET HISTORIQUE (données réelles)", fontweight="bold", color=N, fontsize=10)
ax.text(0.1, 1.95, "VOLET EXPÉRIMENTAL (graphes synthétiques)", fontweight="bold", color=G, fontsize=10)
box(0.1, 2.8, 2.2, 1.2, "01 Collecte\nPleiades, Arrien,\nPlutarque, Diodore,\nports, Natural Earth", N)
box(2.8, 2.8, 2.2, 1.2, "02 Intégration\ntables tracées,\ncitations vérifiées\ndans les textes", N)
box(5.5, 2.8, 2.2, 1.2, "03 Indicateurs\nfait / indirect /\nestimation / inconnu", N)
box(8.2, 2.8, 2.2, 1.2, "04 Neo4j\ngraphe de connaissances\navec provenance", N)
box(0.1, 0.3, 2.2, 1.3, "05 Modèle\nchemin s–t tri-objectif\nPLNE + MTZ", G)
box(2.8, 0.3, 2.2, 1.3, "06 Algorithmes\nDijkstra, PLNE (HiGHS),\nglouton, RL, recuit", G)
box(5.5, 0.3, 2.2, 1.3, "07 Multicritère\nfront exact, ε-contrainte,\nsomme pondérée, HV", G)
box(8.2, 0.3, 2.2, 1.3, "08 Benchmark\n120 instances,\nfronts exacts", G)
box(10.9, 1.4, 2.0, 1.6, "09 Analyse\nhistorique +\nsensibilité\n→ 10 Synthèse", B)
for x in (2.3, 5.0, 7.7):
    arrow(x, 3.4, x + 0.5, 3.4); arrow(x, 0.95, x + 0.5, 0.95)
arrow(10.4, 3.4, 10.9, 2.6); arrow(10.4, 0.95, 10.9, 1.8)
ax.plot([0, 10.6], [2.3, 2.3], ls=":", color="#999"); ax.text(5.3, 2.36, "séparation stricte : aucun paramètre P, D, C n'est attribué à une ville réelle", ha="center", fontsize=8, color="#666")
ax.set_title("Démarche du projet", fontsize=12)
figs.save(fig, "10_final", "methodology_diagram", "illustratif (diagramme méthodologique)", "Enchaînement des phases et séparation des deux volets"); plt.show()
"""),
("md", r"""
## 2. Graphe pondéré abstrait et une solution de compromis (expérimental)
"""),
("code", r"""
import networkx as nx
from src.optimization.instance import generate
from src.optimization.exact import solve_milp
from src.optimization.scalar import Scalarization
inst = generate(12, 0.35, seed=2, correlation=0.5)
sc = Scalarization(1, 1, 1, sum(inst.profit), sum(inst.difficulty), inst.n * np.mean(list(inst.arcs.values())))
path, val, st, _ = solve_milp(inst, sc)
Gx = nx.DiGraph(); Gx.add_weighted_edges_from((a, b, c) for (a, b), c in inst.arcs.items())
pos = {i: inst.coords[i] for i in range(inst.n)}
fig, ax = plt.subplots(figsize=(7.5, 6.2))
nx.draw_networkx_edges(Gx, pos, edge_color="#BBBBBB", arrowsize=7, width=0.6, ax=ax, node_size=500)
on = list(zip(path, path[1:]))
nx.draw_networkx_edges(Gx, pos, edgelist=on, edge_color=figs.PALETTE["brique"], width=2.4, arrowsize=14, ax=ax, node_size=500)
sizes = [200 + 60 * p for p in inst.profit]
nx.draw_networkx_nodes(Gx, pos, node_size=sizes, node_color=[inst.difficulty[i] for i in Gx], cmap="YlGnBu", edgecolors=figs.PALETTE["nuit"], ax=ax)
nx.draw_networkx_labels(Gx, pos, {i: ("s" if i == 0 else "t" if i == inst.n - 1 else str(i)) for i in Gx}, font_size=8, ax=ax)
sm = plt.cm.ScalarMappable(cmap="YlGnBu", norm=plt.Normalize(min(inst.difficulty), max(inst.difficulty)))
fig.colorbar(sm, ax=ax, shrink=0.7, label="difficulté D_i (couleur)")
ax.set_title(f"Graphe synthétique n=12 : taille ∝ profit P_i ; chemin optimal pour w=(1,1,1)\n(P, D, C) = {val}", fontsize=10)
ax.set_xlabel("coordonnée x (unités abstraites)"); ax.set_ylabel("coordonnée y"); ax.tick_params(left=True, bottom=True, labelleft=True, labelbottom=True)
figs.save(fig, "10_final", "abstract_weighted_graph", "expérimental (synthétique)", "Graphe abstrait pondéré et solution de compromis"); plt.show()
"""),
("md", r"""
## 3. Catalogue des figures

Les figures du notebook 01 (dossier `eda/`) sont ajoutées au catalogue avec leur nature historique.
"""),
("code", r"""
cat_path = figs.FIG_DIR / "figure_catalog.csv"
cat = pd.read_csv(cat_path).drop_duplicates("figure", keep="last")   # une ligne par figure
eda = [p for p in (figs.FIG_DIR / "eda").glob("*.png") if f"eda/{p.stem}" not in set(cat.figure)]
cat = pd.concat([cat, pd.DataFrame({"figure": [f"eda/{p.stem}" for p in eda], "nature": "historique (EDA, notebook 01)",
                                    "caption": [p.stem.replace("_", " ") for p in eda]})], ignore_index=True)
cat["png"] = cat.figure.map(lambda f: (figs.FIG_DIR / f"{f}.png").exists())
cat["pdf"] = cat.figure.map(lambda f: (figs.FIG_DIR / f"{f}.pdf").exists())
cat.to_csv(cat_path, index=False)
display(cat.sort_values("figure").reset_index(drop=True))
print(f"{len(cat)} figures ; PNG présents : {cat.png.sum()} ; PDF vectoriels : {cat.pdf.sum()}")
assert cat.png.all(), "figure manquante"
"""),
("md", r"""
## 4. Synthèse des résultats (valeurs lues dans `key_numbers.json`)
"""),
("code", r"""
k = K
txt = f'''
VOLET HISTORIQUE
- {k["sources_downloaded"]} sources téléchargées et vérifiées (SHA-256), {k["raw_files"]} fichiers bruts, {k["raw_size_mb"]} Mo.
- Pleiades : {k["pleiades_places_total"]:,} lieux, dont {k["places_in_scope"]:,} dans l'emprise et compatibles/incertains pour 334–323.
- {k["events"]} épisodes référencés chez Arrien ({k["events_toponym_verified"]}/{k["events"]} vérifiés dans le texte) ;
  {k["events_located"]} localisés ({k["events_located_unique"]} par nom unique, {k["events_located_resolved"]} par résolution documentée).
- {k["observations_verified"]}/{k["observations"]} observations chiffrées ou datées retrouvées dans leur source.

VOLET EXPÉRIMENTAL (synthétique)
- {k["bench_instances"]} instances, {k["bench_runs"]} exécutions ; PLNE optimale prouvée {k["bench_milp_optimal"]}/{k["bench_milp_total"]} fois
  (médiane {k["bench_milp_median_s_n60"]} s à n={k["bench_n_max"]}).
- Optimum atteint : glouton {k["opt_rate_Glouton"]} %, recherche locale {k["opt_rate_Recherche locale"]} %, recuit simulé {k["opt_rate_Recuit simulé"]} %.
- Fronts ({k["front_instances"]} instances à front exact) : couverture ε-contrainte {k["front_eps_coverage_pct"]} % (HV {k["front_eps_hv"]}),
  somme pondérée {k["front_ws_coverage_pct"]} % (HV {k["front_ws_hv"]}).
'''
if "sens_same_solution_pct_eps20" in k:
    txt += f'''- Sensibilité : à ±20 % d'incertitude, même solution optimale dans {k["sens_same_solution_pct_eps20"]} % des cas ;
  {k["sens_pareto_survival_pct_eps20"]} % des points du front restent Pareto-optimaux.
'''
print(txt)
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "10_Final_Results_and_Visualizations.ipynb"), cells)
print("ok")
