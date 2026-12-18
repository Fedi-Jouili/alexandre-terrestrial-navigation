import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 13 — Disponibilité des informations nécessaires à un test d'optimalité (volet historique de DM2)

> **Nature : documentaire, à partir des textes antiques.** Aucune optimisation n'est faite sur des données
> historiques. Aucune valeur n'est attribuée à une ville pour la classer. Aucun itinéraire alternatif n'est
> construit. Ce notebook ne fait que lire des fichiers produits et vérifiés en amont, sans recalcul.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nous recensons, passage par passage, ce qu'Arrien documente de façon chiffrée, et nous le confrontons aux conditions qu'un test d'optimalité exige (E2). |
| Pourquoi ? | Pour répondre à Q4 : les conditions d'un test concluant sont-elles réunies ? |
| Méthode | 1) Repérage **automatique** des mentions chiffrées entre deux événements consécutifs du corpus. 2) Vérification **individuelle** de chaque mention à la lecture. 3) Matrice de disponibilité, une ligne par condition. |
"""),
("code", SETUP + r"""
D = ROOT / "Data"
cand = pd.read_csv(D / "interim" / "segment_candidates.csv")
ver = pd.read_csv(D / "metadata" / "verified_segment_observations.csv")
cov = pd.read_csv(D / "processed" / "segment_information_coverage.csv")
mat = pd.read_csv(D / "processed" / "availability_matrix.csv")
print(f"{len(cand)} mentions repérées automatiquement ; {len(ver)} verdicts de lecture ; "
      f"{(ver.portee != 'doublon').sum()} passages distincts")
display(ver.portee.value_counts().rename("nombre").to_frame())
"""),
("md", r"""
## 1. Que mesurent vraiment les mentions chiffrées ?

Un repérage par motifs (« 20 stades », « ten days »…) trouve beaucoup de nombres. Seule une minorité mesure le
**trajet** entre deux événements. Les autres portent sur :
- une dimension locale (camp à 5 stades d'une ville, largeur d'un fleuve) ;
- une opération d'un détachement ;
- une somme d'argent ;
- un discours.

C'est la raison d'être de la vérification individuelle.
"""),
("code", r"""
utile = ver[ver.portee.isin(["segment_complet", "trajet_partiel", "duree_evenement", "pertes_propres", "butin",
                             "divergence", "conteste", "expedition_annexe"])]
display(utile[["cand_id", "citation", "portee", "cible", "valeur", "unite", "attribution", "remarque"]])
"""),
("md", r"""
## 2. Couverture des 24 segments narratifs

Un « segment » relie deux événements consécutifs du récit. **Ce n'est pas une route attestée** : c'est une
succession narrative.
"""),
("code", r"""
display(cov[["segment", "cout_segment_complet", "cout_partiel_n", "sejours_n", "citations"]])
full = (cov.cout_segment_complet != "non documenté").sum()
part = ((cov.cout_segment_complet == "non documenté") & (cov.cout_partiel_n > 0)).sum()
print(f"coût complet documenté : {full}/24 ; seulement des portions : {part}/24 ; rien : {24 - full - part}/24")
"""),
("md", r"""
## 2 bis. Confrontation avec Diodore et Plutarque

Les mêmes motifs chiffrés ont été cherchés dans Diodore (livre XVII) et dans la *Vie d'Alexandre* de Plutarque :
23 mentions, chacune lue et classée. Trois cas comptent pour la suite :
- **concordances** : Tyr, 7 mois de siège (Diodore et Plutarque ; Arrien ne chiffre pas) ; Gédrosie, 60 jours
  (Arrien 6.24 et Plutarque, avec un cadrage géographique différent) ;
- **portions nouvelles** : Suse→Tigre en 4 jours (Diodore XVII.67) ; 4 jours, 7 jours de séjour, puis 3 jours
  (Diodore XVII.110) ; 7 jours en Carmanie (Plutarque) ;
- **fausse divergence écartée** : 16 jours (Diodore XVII.83) et 10 jours (Arrien 4.22) décrivent **deux
  traversées différentes** du Caucase. Les comparer aurait créé une contradiction qui n'existe pas.
"""),
("code", r"""
cross = pd.read_csv(D / "metadata" / "verified_cross_source_observations.csv")
display(cross.portee.value_counts().rename("nombre").to_frame())
display(cross[~cross.portee.isin(["hors_sujet", "doublon"])][["xid", "citation", "repere", "portee", "relation_arrien"]])
"""),
("md", r"""
## 3. Matrice de disponibilité

Chaque condition reçoit un seul statut parmi : **disponible**, **manquant**, **incertain**, **contradictoire**,
**non identifiable**, **non vérifiable**.
"""),
("code", r"""
display(mat[["code", "condition", "statut", "constat", "consequence_pour_le_test"]])
"""),
("md", r"""
## 4. Provenance (Neo4j)

`tools/build_availability.py` ajoute au graphe, sans rien supprimer :
- les passages ;
- les observations vérifiées (`VerifiedObservation -[:EXTRACTED_FROM]-> Passage -[:IN_SOURCE]-> Source`) ;
- les segments narratifs ;
- les conditions de testabilité ;
- les divergences (`DIVERGES_FROM`) et les concordances (`AGREES_WITH`).

Le rapport d'import est lu ci-dessous. Si le serveur était arrêté, l'échec y est consigné.
"""),
("code", r"""
import json
rep = json.loads((D / "processed" / "availability_neo4j_check.json").read_text(encoding="utf-8"))
print("statut Neo4j :", rep["statut_neo4j"])
for k, v in rep.get("requetes", {}).items():
    print("\n#", k); display(pd.DataFrame(v))
"""),
("md", r"""
## 5. Limites

- Lecture de la **traduction anglaise** de Chinnock, et non du texte grec.
- Repérage limité aux motifs chiffrés. Une information qualitative (« many of the horses died ») est notée en
  remarque mais n'est pas chiffrée.
- Diodore et Plutarque sont lus en traduction anglaise ; seules les mentions chiffrées ont été repérées, puis
  vérifiées une à une (section 2 bis).
- Quinte-Curce n'a pas été obtenu.
- Un passage absent de nos repérages n'est **pas** une preuve d'absence dans les sources.
"""),
]
build(str(Path(__file__).resolve().parents[1] / "notebooks" / "13_Historical_Information_Availability.ipynb"), cells)
print("ok")
