import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 02 — Préparation et intégration des données

> **Nature : historique.** Ce notebook transforme les données **réelles** de `Data/raw/` (jamais modifiées) en
> tables propres dans `Data/processed/`. Chaque ligne conserve sa source et son identifiant d'origine.

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Nettoyer, harmoniser et relier : lieux Pleiades, noms, événements d'Arrien, observations textuelles, ports, géographie. |
| Pourquoi ? | Les sources ont des formats, des noms et des identifiants différents ; sans intégration, aucune analyse croisée n'est possible. |
| Concept clé | **Traçabilité** : toute valeur produite peut être remontée à un fichier brut et à un passage. |
| Lien avec la problématique | C'est la base factuelle du volet historique ; elle montre aussi ce qui **ne peut pas** être mesuré. |

Le code réutilisable est dans `src/preprocessing/pipeline.py` ; ce notebook en exécute les étapes une par une.
"""),
("code", SETUP + r"""
from src.preprocessing import pipeline as pp
pp.LOG.clear()
"""),
("md", r"""
## 1. Lieux Pleiades : filtrage, types, dédoublonnage

Point de départ : la table intermédiaire du notebook 01 (lieux dans l'emprise 15–80°E / 20–48°N avec leur statut
temporel). On garde les lieux **compatibles** avec 334–323 av. J.-C. **et** ceux à **datation incertaine** :
supprimer ces derniers serait une transformation arbitraire d'une donnée manquante ; ils restent marqués.

*Convention de dates* : Pleiades code les années av. J.-C. en négatif. Nous conservons aussi l'année
astronomique (334 av. J.-C. = −333), car il n'y a pas d'année 0 dans le calendrier historique.
"""),
("code", r"""
places = pp.load_places()
print(f"{len(places):,} lieux retenus")
display(places.temporal_status.value_counts().to_frame("lieux"))
display(places.location_precision.value_counts(dropna=False).to_frame("lieux"))
assert places.pleiades_id.is_unique
assert places.lat.dropna().between(20, 48).all() and places.lon.dropna().between(15, 80).all()
print("✔ identifiants uniques, coordonnées dans l'emprise (WGS84, EPSG:4326)")
"""),
("md", r"""
## 2. Noms et translittérations

Un même lieu a plusieurs noms (grec, latin, akkadien, moderne…) et plusieurs translittérations (Halikarnassos /
Halicarnassus). La fonction `norm` retire accents et ponctuation et passe en minuscules, pour comparer des chaînes :
`norm("Halikarnassós") = "halikarnassos"`. Elle ne résout **pas** les variantes orthographiques profondes
(k/c, os/us) : celles-ci sont listées explicitement dans le registre des événements.
"""),
("code", r"""
names = pp.load_names(set(places.pleiades_id))
print(f"{len(names):,} noms pour {names.place_id.nunique():,} lieux")
print("Exemples de normalisation :", {s: pp.norm(s) for s in ["Halikarnassós", "Ἀλεξάνδρεια", "Tyrus/Col. Septimia Severa"]})
display(names.language.value_counts().head(10).to_frame("noms"))
"""),
("md", r"""
**Limite visible** : la normalisation d'un nom en alphabet grec renvoie une chaîne vide (aucun caractère latin) ;
nous comparons donc uniquement les **translittérations** latines fournies par Pleiades.

## 3. Événements : registre saisi à la main, **vérifié automatiquement**

Le fichier `Data/metadata/curated_events_arrian.csv` liste 25 épisodes de la campagne avec leur référence chez
Arrien (livre.chapitre). Comme ce registre est saisi à la main, il est **contrôlé par le code** : on découpe la
traduction de Chinnock (Gutenberg 46976) en 205 chapitres, et on vérifie que le toponyme figure bien dans les
chapitres cités. Les années sont la chronologie conventionnelle des historiens modernes (Bosworth, 1988) : Arrien
date par archontes athéniens et mois attiques, pas en « av. J.-C. ».
"""),
("code", r"""
ch = pp.arrian_chapters()
print(f"Chapitres extraits : {len(ch)} (attendu : 29+27+30+30+29+30+30 = 205)")
assert len(ch) == 205
ev = pp.verified_events()
display(ev[["event_id", "label_fr", "year_bce", "citation", "toponym_in_cited_text"]])
print(f"Toponyme retrouvé dans le passage cité : {ev.toponym_in_cited_text.sum()}/{len(ev)}")
"""),
("md", r"""
## 4. Observations textuelles vérifiées

Une **observation** est une information chiffrée ou datée attribuée à un auteur antique. Chacune est accompagnée
d'une *phrase-preuve* recherchée dans le texte. Cette vérification a déjà corrigé une erreur : la durée de
« sept mois » du siège de Tyr n'est **pas** chez Arrien (qui donne seulement le mois de la prise), mais chez
Plutarque (*Alex.* 24) et chez Diodore (XVII.46). La même vérification apporte une seconde durée, absente
d'Arrien : deux mois pour le siège de Gaza (Diodore XVII.48).
"""),
("code", r"""
obs = pp.verified_observations()
display(obs[["obs_id", "event_id", "observation_type", "value", "unit", "citation", "category", "evidence_phrase_found"]])
assert obs.evidence_phrase_found.all()
print(f"✔ {obs.evidence_phrase_found.sum()}/{len(obs)} observations retrouvées dans le texte cité")
"""),
("md", r"""
## 5. Rapprochement événements → lieux Pleiades

Règle : égalité de nom normalisé avec le titre **ou** un nom attesté du lieu. Trois issues :
* **unique** : un seul candidat → accepté ;
* **ambigu** : plusieurs homonymes (deux Gaza, deux Babylone…) → **jamais** tranché automatiquement ; une
  résolution manuelle est consignée dans `match_resolutions.csv` avec sa justification, et le code vérifie que le
  lieu choisi fait partie des candidats ;
* **aucun** → l'événement reste sans lieu (valeur inconnue conservée).
"""),
("code", r"""
tables = pp.run()   # exécute toute la chaîne et écrit Data/processed/
ev = tables["historical_events"]
display(ev[["event_id", "place_label", "match_status", "n_candidates", "match_method", "place_id"]])
display(pd.read_csv(pp.META / "match_resolutions.csv"))
"""),
("md", r"""
## 6. Indicateurs indirects et géographie

* **Port antique à ≤ 10 km** (base de Graauw 2014, Harvard Dataverse) : indicateur *indirect* d'activité maritime.
  Biais : la base couvre toute l'Antiquité, surtout l'époque romaine.
* **Distance à la côte / au grand fleuve le plus proche** (Natural Earth 1:10m) : géographie **moderne** ; les côtes
  ont bougé (Milet est aujourd'hui à l'intérieur des terres).
* **Altitude** : **inconnue** (aucun modèle numérique de terrain téléchargeable sans compte) — laissée vide.

Projection : les distances sont calculées en EPSG:3857 et corrigées du facteur $\cos(\text{lat})$ ; l'erreur
résiduelle sur quelques dizaines de km est inférieure à 1 %, suffisante pour un indicateur descriptif.
"""),
("code", r"""
eco = tables["economic_indicators"]; geo = tables["geographical_features"]
wide = geo.pivot(index="place_id", columns="feature", values="value")
wide["port_≤10km"] = eco[eco.indicator == "port_antique_a_moins_de_10km"].set_index("place_id").value
wide = wide.join(tables["places"].set_index("place_id")[["title"]]).set_index("title")
display(wide.sort_values("distance_cote_km"))
"""),
("md", r"""
## 7. Connexions

Deux types de relations, **jamais confondus** :
* `SUCCESSION_NARRATIVE` : deux épisodes consécutifs chez Arrien. La distance associée est une distance à vol
  d'oiseau, **pas** un itinéraire : la route réelle est inconnue.
* `CONNECTS_WITH_PLEIADES` : relation géographique déclarée par Pleiades, **non datée** (elle peut refléter une
  route romaine, postérieure à Alexandre).
"""),
("code", r"""
conn = tables["historical_connections"]
display(conn.relation.value_counts().to_frame("relations"))
display(conn[conn.relation == "SUCCESSION_NARRATIVE"][["from_event", "to_event", "great_circle_km", "uncertainty"]])
"""),
("md", r"""
## 8. Bilan des transformations et pertes d'information
"""),
("code", r"""
tl = pd.read_csv(pp.PROC / "transformation_log.csv")
display(tl)
for f in sorted(pp.PROC.glob("*.csv")):
    print(f"{f.name:32s} {sum(1 for _ in open(f, encoding='utf-8')) - 1:>7,d} lignes")
"""),
("md", r"""
**Interprétation**
* La « perte » de 68 % sur les noms n'est pas une perte d'information : ce sont les noms des lieux hors emprise/période.
* 24 événements sur 25 sont localisés (15 par nom unique, 9 par résolution documentée) ; le Rocher sogdien reste
  non localisé, conformément à l'état de la recherche.
* Aucune valeur manquante n'a été imputée.

**Limites** : registre de 25 épisodes (sélection, pas exhaustivité) ; une seule source narrative principale
(Arrien), complétée ponctuellement par Plutarque ; les années sont conventionnelles.

**À l'oral** : « Nous avons intégré quatre sources réelles en conservant la provenance de chaque ligne. Le
registre des événements est saisi à la main mais vérifié automatiquement dans le texte d'Arrien ; cette
vérification nous a d'ailleurs fait corriger une attribution erronée. Les homonymes ne sont jamais résolus
automatiquement. »
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "02_Data_Preprocessing_and_Integration.ipynb"), cells)
print("ok")
