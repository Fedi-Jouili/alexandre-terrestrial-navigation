import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 12 — E2 : peut-on reconnaître un optimisateur à ses choix ? (expérience principale de DM2)

> **Nature : instances SYNTHÉTIQUES abstraites.** Aucune donnée historique, aucun lieu réel. Ce notebook ne
> recalcule rien : il lit les sorties de `experiments/run_e2.py` et de `experiments/analyze_e2.py` (analyse
> **pré-spécifiée**, protocole DM2 v1.0 gelé le 2026-12-11, amendements A1–A7 consignés au §19 du protocole).

| Question | Réponse courte |
|---|---|
| Que cherche-t-on ? | Q3 : à quelles conditions un test peut-il distinguer un décideur qui optimise d'un décideur qui choisit au hasard ou de façon myope ? |
| Idée | On **simule** des décideurs dont on connaît la règle, on observe seulement le chemin choisi, puis on applique les tests. Comme on connaît la vérité, on mesure les erreurs des tests. |
| Tests | **T-PE** : le chemin est-il Pareto-efficace ? **T-WS** : est-il optimal pour une somme pondérée à poids positifs (chemin « supporté ») ? |
| Erreurs | **α** = part des choix au hasard qui passent le test (faux positifs). **β** = part des choix d'un décideur donné qui passent le test. Rapport de vraisemblance **LR = β/α**. |
| Décideurs | O-WS (somme pondérée), O-EPS (budgets), M-MYOPE (glouton à chaque étape), R1 (chemin uniforme), R2 (marche aléatoire). |
| Information | I0 (exacte), I1 (erreur relative ε), I2 (valeurs manquantes), I3 (P et D inconnus, C connu à un facteur κ près). |
"""),
("code", SETUP + r"""
import json
from IPython.display import Image
E2 = ROOT / "results" / "v2" / "e2" / "analysis"
S = json.loads((E2 / "summary.json").read_text(encoding="utf-8"))
print("instances :", S["N_instances"], S["par_bloc"])
print("violations de la Proposition 1 (contrôle interne) :", S["violations_coherence"])
print("écart maximal de Σ probabilités O-WS à 1 (après A7) :", S["somme_probas_OWS_ecart_max"])
print("instances où les chemins aléatoires sont échantillonnés (|𝒫| > 5000) :", S["instances_echantillonnees"])
"""),
("md", r"""
## 1. Exemple jouet : pourquoi la Pareto-efficacité discrimine peu

Trois chemins : A (P = 10, D = 5, C = 100), B (P = 6, D = 2, C = 80), Z (P = 5, D = 6, C = 120). A et B sont
efficaces (aucun ne bat l'autre partout) ; Z est dominé par A. Un choix au hasard parmi les trois passe T-PE avec
probabilité 2/3 : α = 0,67. Un optimisateur passe toujours : β = 1. LR = 1/0,67 = 1,5 : observer un chemin
efficace ne rend l'hypothèse « optimisateur » que 1,5 fois plus vraisemblable que « hasard ». Le test ne devient
informatif que si les chemins efficaces sont **rares** parmi les chemins possibles.
"""),
("md", r"""
## 2. Taux de base en information exacte (I0)
"""),
("code", r"""
base = pd.read_csv(E2 / "taux_de_base_par_cellule.csv")
display(base.round(3))
display(Image(filename=str(E2 / "e2_alpha_vs_chemins.png")))
"""),
("md", r"""
## 3. Famille confirmatoire E2-A

- **H2a** : α_R1(T-PE) diminue quand le nombre de chemins |𝒫| augmente (logit fractionnaire, erreurs HC0).
- **H2a′** : même relation à taille n fixée (graphes en couches 4 × 4), pour séparer « nombre d'alternatives » et
  « taille du graphe ».
- **H2b** : α_R1 et α_R2 diffèrent (le modèle de hasard compte).

Correction de Holm sur les trois tests.
"""),
("code", r"""
print(json.dumps(S["E2A"], indent=1, ensure_ascii=False))
print("C-A : |𝒫| pour lequel α_R1 prédit = 0,05 :", S["C_A_chemins_pour_alpha_005"])
print("C-A (R2) :", S["C_A_R2_chemins_pour_alpha_005"])
"""),
("md", r"""
## 4. Rapports de vraisemblance (I0) et hypothèses H2c, H2d

- **H2c** : T-PE ne distingue pas un optimisateur O-WS d'un décideur myope (LR médian < 3).
- **H2d** : une part non négligeable (> 5 %) des choix d'un optimisateur par budgets (O-EPS) n'est pas supportée :
  T-WS rejetterait à tort un vrai optimisateur.

Seuils de Kass et Raftery : LR ≥ 3 « positif », ≥ 20 « fort », ≥ 150 « très fort ».
"""),
("code", r"""
lr = pd.DataFrame(S["LR_I0_principal"]).T
display(lr[["N", "mediane", "part_ge_3", "part_ge_20", "part_ge_150", "non_informatifs"]].round(3))
print("H2c :", json.dumps(S["H2c"], ensure_ascii=False))
print("H2d :", json.dumps(S["H2d"], ensure_ascii=False))
display(pd.read_csv(E2 / "LR_TPE_OWS_R1_par_cellule.csv").round(3))
"""),
("md", r"""
## 5. Identifiabilité des préférences

Pour chaque chemin efficace, la **région compatible** W(p) est l'ensemble des poids pour lesquels il est optimal.
Son aire mesure ce qu'une observation apprend sur les préférences : une grande aire signifie que beaucoup de
pondérations l'expliquent, donc qu'on apprend peu. Dimensions : vide (non supporté), point, segment, surface.
"""),
("code", r"""
print("dimensions des régions des chemins efficaces :", S["dimensions_regions_chemins_efficaces"])
print("part des chemins efficaces supportés :", round(S["part_efficaces_supportes"], 3))
print("choix O-EPS par dimension :", {k: round(v, 3) for k, v in S["part_choix_OEPS_par_dimension"].items()})
print("aire attendue de la région du choix O-WS :", json.dumps(S["aire_attendue_OWS"], ensure_ascii=False))
"""),
("md", r"""
## 6. Incertitude et données manquantes

Avec des valeurs incertaines, chaque chemin reçoit un verdict : **N** (efficace dans tous les scénarios
compatibles : nécessairement efficace), **D** (dominé dans tous : nécessairement dominé) ou **P** (possible : on
ne peut pas trancher). La Proposition 1 permet de calculer ces verdicts exactement avec deux scénarios extrêmes.
"""),
("code", r"""
U = pd.read_csv(E2 / "incertitude_verdicts.csv")
display(U[U.bloc == "principal"].round(3))
print("C-B : plus grand ε où un optimisateur est jugé N dans ≥ 80 % des cas :", S["C_B_epsilon_max_80pct_necessaire"])
print("C-C : plus grande part manquante (non bornée) avec LR médian ≥ 3 :", S["C_C_m_max_LR_median_ge3"])
print("C-C, sensibilité (instances non informatives comptées LR = 1, A6) :", S["C_C_sensibilite_noninf_eq1"])
display(Image(filename=str(E2 / "e2_verdicts_incertitude.png")))
"""),
("md", r"""
**Attention à la lecture de C-C.** Quand P et D sont entièrement inconnus (I2-∞ avec m = 1, identique à I3 avec
κ = 1), le Corollaire 4 dit qu'un chemin est « nécessairement efficace » si et seulement s'il est **strictement le
moins coûteux** (à l'exception des réordonnancements des mêmes sommets). Le verdict N ne porte alors plus sur un
compromis entre valeur, difficulté et coût : il dit seulement « c'est le chemin le moins cher ». Un LR élevé à
m = 1 signifie qu'O-WS choisit souvent le chemin le moins cher et que le hasard le choisit rarement, rien de plus.
Les lignes `I2inf_m1.0` et `I3_k1.0` sont identiques : deux chemins de code différents donnent le même résultat,
comme le prévoit le Corollaire 4.
"""),
("md", r"""
## 7. Décisions multiples

Si l'on observe k choix du **même** décideur (mêmes poids) dans k situations différentes, l'intersection des
régions compatibles se resserre. La condition C-D cherche le plus petit k pour lequel l'aire médiane tombe sous
10 % du simplexe.
"""),
("code", r"""
display(pd.read_csv(E2 / "decisions_multiples.csv").round(4))
print("aire médiane pour k = 1 :", round(S["aire_mediane_k1"], 4))
print("C-D :", S["C_D_k_star_aire_le_10pct"])
print("dépendance conditionnelle (β conjoint − produit des β) :", json.dumps(S["dependance_conditionnelle"]))
print("vrais poids dans l'intersection (minimum sur les groupes) :", S["w_dans_intersection_min"])
display(Image(filename=str(E2 / "e2_aire_vs_k.png")))
"""),
("md", r"""
## 8. Analyses secondaires : écart d'optimalité δ_W, T-WS sous incertitude, structure, robustesse
"""),
("code", r"""
print("AUC de δ_W :", {k: round(v, 3) for k, v in S["AUC_deltaW"].items()})
print("T-WS sous incertitude :", {k: round(v, 3) for k, v in S["TWS_incertitude"].items()})
display(pd.DataFrame(S["couches"]))
print("robustesse (gains exponentiels) :", json.dumps(S["robustesse_exp_vs_unif"]))
print("effet de ρ :", json.dumps(S["effet_rho"]))
"""),
("md", r"""
## 9. Amendement A7 : chemins « jumeaux »

Les données d'entrée sont arrondies (P et D à 0,01 près, C à 0,1 près). Deux chemins distincts peuvent donc avoir
exactement les mêmes critères. Leurs régions W sont alors identiques. Avant correction, la probabilité de choix
d'O-WS comptait cette région deux fois (somme > 1). Le décideur ne choisit pourtant qu'un des deux chemins : selon
le protocole (§8.3), celui dont la suite de sommets est la plus petite. 38 instances sur 1 440 contiennent des
jumeaux ; elles ont été recalculées. Le tableau donne chaque valeur du résumé d'analyse qui a changé.
"""),
("code", r"""
C7 = ROOT / "results" / "v2" / "e2" / "correction_A7"
cmp = json.loads((C7 / "comparaison.json").read_text(encoding="utf-8"))
print("instances recalculées :", cmp["instances"], "; écarts hors champs O-WS / O-EPS :", len(cmp["ecarts_inattendus"]))
eff = pd.read_csv(C7 / "effet_A7_resume.csv")
print("valeurs du résumé modifiées :", len(eff))
eff["abs"] = pd.to_numeric(eff.ecart, errors="coerce").abs()
display(eff.sort_values("abs", ascending=False).drop(columns="abs").head(20))
"""),
("md", r"""
## 10. Validation indépendante

Échantillon déclaré avant les résultats (39 instances), recalculé par du code écrit à part. Le contrôle des choix
d'O-WS (point 6 du validateur) a été ajouté après la détection du défaut A7 ; il est appliqué à l'échantillon et,
a posteriori, aux 38 instances à jumeaux.
"""),
("code", r"""
for name in ("e2_recompute.json", "e2_recompute_jumeaux.json"):
    V = ROOT / "results" / "v2" / "validation" / name
    if V.exists():
        print(name, json.dumps(json.loads(V.read_text(encoding="utf-8"))["summary"], ensure_ascii=False))
"""),
]
build(str(Path(__file__).resolve().parents[1] / "notebooks" / "12_E2_Testability_Experiment.ipynb"), cells)
print("ok")
