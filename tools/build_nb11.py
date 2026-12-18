import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 11 — E1 v2 : peut-on calculer la meilleure campagne ? (expérience secondaire de DM2)

> **Nature : instances SYNTHÉTIQUES abstraites.** Aucune donnée historique n'est utilisée ici. Ce notebook ne
> recalcule rien : il lit les sorties de `experiments/run_e1.py` (données brutes) et de
> `experiments/analyze_e1.py` (analyse **pré-spécifiée**, protocole DM2 v1.0 gelé le 2026-12-11).

| Question | Réponse courte |
|---|---|
| Que cherche-t-on ? | Q2 : si l'on connaissait parfaitement les gains et les coûts, les méthodes simples (glouton, recherche locale, recuit) trouveraient-elles le meilleur chemin ? |
| Pourquoi c'est utile ? | Un « bon chemin » trouvé par une règle simple n'est pas forcément optimal. Avant de tester l'optimalité d'Alexandre, il faut savoir à quel point l'optimum est difficile à atteindre. |
| Problèmes | **OP-C** : maximiser le gain P sous un budget de coût C ≤ (1+β)·C(plus court chemin). **OP-CD** : même chose avec en plus une borne sur la difficulté D, fixée au milieu entre D(plus court chemin) et D(optimum d'OP-C). |
| Référence | L'optimum exact prouvé par la PLNE (HiGHS, un fil, 60 s, sans terme de départage). |
| Plan | 6 tailles × 2 densités × 3 corrélations ρ × 2 budgets β × 10 répétitions = 720 instances, plus 120 instances de robustesse (gains exponentiels). |
"""),
("code", SETUP + r"""
import json
E1 = ROOT / "results" / "v2" / "e1" / "analysis"
S = json.loads((E1 / "summary.json").read_text(encoding="utf-8"))
print("instances analysées :", S["N_instances"], "; couples (instance, problème) :", S["N_couples_analyses"])
print("exclusions :", S["exclusions"]["total"], "; temps PLNE maximal :", round(S["temps_PLNE_max"], 1), "s (limite 60 s)")
print("part des instances triviales (optimum = plus court chemin) :", S["trivialite_globale"])
print("contrainte de difficulté active dans OP-CD :", round(S["D_active_OPCD"], 3))
"""),
("md", r"""
## 1. Instances triviales

Une instance est **triviale** quand l'optimum a le même gain que le plus court chemin : il n'y a rien à
chercher. Le protocole impose de garder toutes les instances et de présenter séparément les résultats globaux,
triviaux et non triviaux (§20.2). La part triviale baisse quand n augmente ; elle est forte pour OP-CD à n = 10.
"""),
("code", r"""
display(pd.read_csv(E1 / "trivialite_par_n.csv").round(3))
"""),
("md", r"""
## 2. Taux d'optimum par méthode

Taux = part des instances où la méthode atteint l'optimum prouvé (pour le recuit : moyenne sur 10 graines).
Intervalles de Wilson à 95 %. Sur les instances triviales, toutes les méthodes réussissent : c'est mécanique,
car elles partent du plus court chemin.
"""),
("code", r"""
t = pd.DataFrame(S["taux"])
t = t[~t.method.str.startswith("PLNE")]
display(t.pivot_table(index=["strate", "problem"], columns="method", values="taux").round(3))
from IPython.display import Image
display(Image(filename=str(E1 / "e1_taux_par_n.png")))
"""),
("md", r"""
## 3. Comparaisons appariées (E1-A, confirmatoire)

Chaque instance sert de témoin à elle-même : on compare deux méthodes sur la même instance. Six comparaisons,
correction de Holm. Test exact par permutation des signes (égal au test exact de McNemar pour des issues
binaires). **SESOI** (plus petite différence jugée utile) : 5 points.
"""),
("code", r"""
a = pd.DataFrame(S["E1A"])
display(a[["problem", "A", "B", "N", "diff_moy", "ic_bas", "ic_haut", "discordants_A", "discordants_B", "p_holm",
           "significatif_holm"]].round(4))
display(pd.DataFrame(S["E1A_non_triviales"]).round(4))
"""),
("md", r"""
**Lecture.** Dans les six comparaisons, la méthode la plus élaborée fait mieux, et les discordances vont presque
toutes dans le même sens (par exemple 0 contre 28 pour glouton contre recherche locale sur OP-C). Comme la
recherche locale part de la solution gloutonne, elle ne peut pas faire moins bien : l'écart 0/28 est attendu par
construction. Sur les instances non triviales, les écarts sont plus grands : le recuit gagne 20 à 29 points sur
le glouton.
"""),
("md", r"""
## 4. Facteurs de difficulté (E1-B, confirmatoire)

Régression logistique par GEE, avec une grappe par instance. Un rapport de cotes (OR) inférieur à 1 signifie
moins de chances d'atteindre l'optimum. La densité est codée sur son échelle naturelle (0,15 ou 0,30) :
l'OR « par unité de densité » est donc une extrapolation. L'OR pour le passage de 0,15 à 0,30 vaut OR^0,15.
"""),
("code", r"""
b = pd.DataFrame(S["E1B"])
b["OR_pour_0.15_de_densite"] = np.where(b.facteur == "dens", b.OR ** 0.15, np.nan)
display(b.round(4))
"""),
("md", r"""
### 4 bis. Analyse exploratoire non pré-spécifiée : contrôle placebo sur ρ

Le générateur tire D **après** P, C et le graphe, avec le même flux aléatoire. À graine fixée, ρ ne change donc
**que** D : OP-C ne dépend pas de ρ par construction. Ajuster le modèle séparément par problème donne un
contrôle placebo : pour OP-C, l'OR de ρ doit être compatible avec 1. Cette analyse a été ajoutée **après**
l'analyse confirmatoire ; elle est présentée comme exploratoire.
"""),
("code", r"""
display(pd.read_csv(E1 / "exploratoire_gee_par_probleme.csv").round(4))
"""),
("md", r"""
## 5. Corrélation visée et corrélation obtenue

ρ est une corrélation de **population**. Sur une petite instance, la corrélation réalisée r_emp varie beaucoup
(écart-type 0,38 à n = 10 pour ρ = 0).
"""),
("code", r"""
display(pd.DataFrame(S["correlation_empirique"]).pivot_table(index="n", columns="rho", values=["mean", "std"]).round(3))
"""),
("md", r"""
## 6. Écarts à l'optimum, temps et variabilité du recuit
"""),
("code", r"""
display(pd.DataFrame(S["ecarts"]).round(3))
display(pd.read_csv(E1 / "temps_medians.csv").round(4))
print("recuit :", {k: round(v, 3) for k, v in S["recuit_variabilite"].items()})
"""),
("md", r"""
## 7. Cas particulier OP-CD à n = 10 et bloc de robustesse
"""),
("code", r"""
print(json.dumps(S["cas_OPCD_n10"], indent=1, ensure_ascii=False))
display(pd.DataFrame(S["robustesse"]).round(3))
"""),
("md", r"""
## 8. Comparaison descriptive avec la v1

Sous-ensemble le plus proche de la v1 : OP-C, β = 1, ρ ∈ {0 ; 0,9}. Les graines, le nombre de répétitions,
le nombre de graines du recuit et la règle de départage diffèrent. Comparaison **descriptive** seulement.
"""),
("code", r"""
display(pd.read_csv(E1 / "comparaison_v1_sous_ensemble.csv"))
"""),
("md", r"""
## 9. Validation indépendante

Échantillon déclaré à l'avance : 48 instances. Chacune est recalculée dans un processus neuf, et son optimum est
vérifié par **énumération exhaustive** des chemins quand c'est faisable.

- `e1_recompute_concurrent` : recalcul pendant qu'E2 tournait, avec énumération exhaustive.
- `e1_recompute_repos` : rechronométrage machine au repos (§20.9 du protocole), sans énumération.

`ratio_temps_*_median` est la médiane, sur les instances, du rapport temps du recalcul / temps de l'exécution
confirmatoire. Au repos, il vaut environ 0,37 (PLNE) et 0,39 (heuristiques) : les temps confirmatoires, mesurés
sous charge, sont environ 2,6 à 2,7 fois trop longs. Les comparaisons de temps **entre méthodes** restent valables, car
toutes ont subi la même charge.
"""),
("code", r"""
V = ROOT / "results" / "v2" / "validation"
for f in sorted(V.glob("e1_recompute_*.json")):
    print(f.name, json.dumps(json.loads(f.read_text(encoding="utf-8"))["summary"], ensure_ascii=False))
"""),
("md", r"""
## 10. Limites

- Instances **abstraites** : leur difficulté ne dit rien de la campagne réelle.
- Paramètres des heuristiques figés à leurs valeurs v1, sans réglage : un recuit mieux réglé ferait mieux.
- Les temps ont été mesurés pendant qu'E2 tournait en parallèle sur la même machine (§20.9 du protocole). Au
  repos, ils sont environ 2,6 à 2,7 fois plus courts (section 9) ; les solutions sont identiques.
- « Atteindre l'optimum » est un critère binaire ; l'écart relatif (section 6) le complète.
"""),
]
build(str(Path(__file__).resolve().parents[1] / "notebooks" / "11_E1_Algorithm_Comparison_v2.ipynb"), cells)
print("ok")
