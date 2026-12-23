"""Rapport de faisabilité scientifique de l'extension géographique (results/geo/).

    python tools/build_geo_feasibility.py

Écrit results/geo/faisabilite_geo.md et results/geo/matrice_faisabilite.csv à partir des données réellement obtenues
(results/geo/chiffres_donnees_geo.json, Data/processed/geo/, Data/metadata/). Aucune optimisation n'est lancée.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402

RES = ROOT / "results" / "geo"


def fr(x) -> str:
    """Nombre décimal à la française."""
    return str(x).replace(".", ",")


def f0(x) -> str:
    return f"{x:,.0f}".replace(",", " ") if isinstance(x, (int, float)) else str(x)


def matrice(K: dict) -> pd.DataFrame:
    kc = K["routes_awmc_km_par_region_compat"]
    comp = {r: kc.get(f"{r}|compatible", 0.0) for r in ("ouest", "centre", "est")}
    L = [
        ("Graphe des étapes (nœuds = lieux attestés)", "lieux Pleiades compatibles et précis",
         "faisable", "faisable (lieux clairsemés)", "exploratoire (lieux rares)", "statuts 1–2 ; densité inégale",
         "réseau du pilote, src/geonet/"),
        ("Liaisons documentées datées de l'époque", f"routes AWMC compatibles (km : ouest {f0(comp['ouest'])}, "
         f"centre {f0(comp['centre'])}, est {f0(comp['est'])})", "partielle (quelques tronçons)", "impossible",
         "impossible", "codes de période Barrington", "classe « documentée » à scinder : datée / non datée / romaine"),
        ("Liaisons hypothétiques (corridors de moindre coût)", "relief GMTED2010, terres, fleuves",
         "faisable", "faisable", "faisable", "Tobler (statut 5), H-GUE (6)", "relief.graphe_cout"),
        ("Plus court chemin en durée et en distance (Dijkstra)", "graphe des étapes, relief", "faisable", "faisable",
         "exploratoire", "critères non proportionnels vérifiés dans le pilote", "SciPy csgraph"),
        ("M1 (étiquetage, PLNE, énumération) avec autonomies", "ressources aux lieux", "sous hypothèses",
         "sous hypothèses", "sous hypothèses", "eau et vivres hors villes : statut 7 (inconnu)", "src/logistics/model.py"),
        ("ε-contrainte durée × exposition climatique (proposé)", "POWER (neige, T2M, précipitations), WorldClim",
         "faisable", "faisable", "faisable", "climat moderne (H-CLIMAT, statut 6)", "lm.front_rcspp, à adapter"),
        ("Fermeture saisonnière des cols", "neige POWER + altitude des cols", "faisable", "faisable", "faisable",
         "altitude des cols sous-estimée (GMTED 30″) ; ALT_COL en sensibilité", "modele.climat_grille"),
        ("Validation par des distances antiques", "Hérodote 5.53–54 ; Strabon ; Isidore",
         "Route royale (Hérodote)", "Route royale, Suse–Persépolis (Strabon 15.3.1)", "Isidore (postérieur, rapports)",
         "stade 177,4–199,8 m ; schène non converti", "validation seulement, jamais calibration"),
        ("Validation par des durées antiques", "Hérodote 5.53 (durée calculée par l'auteur)", "faible", "faible",
         "aucune", "aucune durée de voyage civil observée en 334–323", "comparaison d'ordres de grandeur seulement"),
        ("Comparaison au réseau romain (ORBIS, Itiner-e)", "Itiner-e, ORBIS", "faisable", "très limitée", "impossible",
         "réseau postérieur", "sensibilité de la classe documentée"),
        ("Coût monétaire, charge, sécurité", "aucune donnée de l'époque", "impossible", "impossible", "impossible",
         "statut 7", "hors périmètre"),
    ]
    return pd.DataFrame(L, columns=["modele_ou_usage", "donnees_requises", "ouest", "centre", "est",
                                    "incertitudes_principales", "remarque"])


def rapport(K: dict, M: pd.DataFrame) -> str:
    kc = K["routes_awmc_km_par_region_compat"]
    km = K["routes_awmc_km_par_region"]
    lr = K["lieux_compat_precis_par_region"]
    lh = K["lieux_habitat_compat_precis_par_region"]
    itn = K.get("itinere_km_par_region") or {}
    t2m, pr = K.get("t2m_power_vs_worldclim") or {}, K.get("prec_power_vs_worldclim") or {}
    comp = {r: kc.get(f"{r}|compatible", 0.0) for r in ("ouest", "centre", "est")}
    sans = sum(v for k, v in kc.items() if k.endswith("période inconnue"))
    post = sum(v for k, v in kc.items() if k.endswith("postérieure seulement"))
    tab = M.to_markdown(index=False)
    return f"""# Faisabilité scientifique de l'extension géographique

*Déplacements civils dans l'espace historique d'Alexandre le Grand (334–323 av. J.-C.) — rapport établi le 2026-12-19 à
partir des données réellement obtenues (`results/geo/chiffres_donnees_geo.json`). Aucune optimisation confirmatoire n'a
été lancée.*

## 1. Ce que les données montrent

**Un déséquilibre ouest–est d'origine documentaire.** Les variables physiques modernes couvrent toute la zone de
manière homogène : relief, hydrographie, climat avec {K['power_points']} points POWER et WorldClim à 10′. Les variables
historiques, elles, s'effondrent vers l'est :

| | ouest (< 40° E) | centre (40–55° E) | est (≥ 55° E) |
|---|---|---|---|
| lieux Pleiades compatibles et précis (tous types) | {f0(lr.get('ouest', 0))} | {f0(lr.get('centre', 0))} | {f0(lr.get('est', 0))} |
| dont habitats, villes, stations, points d'eau (nœuds potentiels) | {f0(lh.get('ouest', 0))} | {f0(lh.get('centre', 0))} | {f0(lh.get('est', 0))} |
| routes AWMC numérisées (km) | {f0(km.get('ouest', 0))} | {f0(km.get('centre', 0))} | {f0(km.get('est', 0))} |
| dont datées d'une période compatible (km) | {f0(comp['ouest'])} | {f0(comp['centre'])} | {f0(comp['est'])} |
| routes romaines Itiner-e (km, comparaison) | {f0(itn.get('ouest', 0))} | {f0(itn.get('centre', 0))} | {f0(itn.get('est', 0))} |

**Les routes « documentées » sont surtout non datées ou romaines.** Sur {f0(K['routes_awmc_km'])} km de routes AWMC
dans la zone, {f0(sans)} km n'ont aucun code de période et {f0(post)} km ne sont attestés qu'à l'époque romaine ou
tardive. Seuls {f0(sum(comp.values()))} km portent un code compatible avec 334–323 av. J.-C., tous à l'ouest.
Conséquence pour le pilote : la classe « documentée » regroupait surtout des tracés non datés. Le protocole
confirmatoire devra la scinder en trois classes : datée de l'époque, non datée, postérieure.

**Le MNT est fiable à l'échelle des étapes, pas à celle des cols.** Sur {K.get('mnt_dalles')} dalles de contrôle
Copernicus GLO-90, la RMSE médiane de GMTED2010 est de {fr(K.get('mnt_rmse_median_m'))} m (maximum
{fr(K.get('mnt_rmse_max_m'))} m, dans la dalle au relief le plus fort). La moyenne de 30″ abaisse les sommets d'environ
{f0(K.get('mnt_sommet_sous_estime_median_m'))} m (médiane). L'altitude des cols est donc sous-estimée : le seuil de
fermeture (ALT_COL) doit rester en analyse de sensibilité. Le tirage, stratifié par relief, n'a placé aucune dalle dans
la région centre (Zagros) : un contrôle ciblé y serait utile avant le protocole confirmatoire.

**Les deux climatologies modernes concordent.** Température : r = {fr(t2m.get('correlation'))}, écart moyen POWER −
WorldClim de {fr(t2m.get('biais'))} °C. Précipitations : r = {fr(pr.get('correlation'))}, écart moyen
{fr(pr.get('biais_mm_mois'))} mm/mois. Aucune des deux ne représente le
climat de 334–323 ; la neige n'est disponible que dans POWER.

**Observations antiques.** {K['observations_verifiees']} extraits sur {K['observations']} ont été retrouvés mot pour mot
dans les textes téléchargés, en anglais et en grec. Unités : parasange = 30 stades, schène = 60 stades
(Hérodote 2.6) ; journée de marche = 200 stades (4.101) ; Route royale = 13 500 stades à 150 stades par jour, soit
90 jours (5.53). Le stade (600 pieds de 295,7 à 333 mm, Smith 1890) vaut 177,4 à 199,8 m. L'intervalle 157–192 m du
pilote, non sourcé, doit être remplacé : la Route royale mesure alors 2 395 à 2 697 km, contre 2 120 à 2 590 km
auparavant.

## 2. Variables désormais exploitables

Altitude et pente ; fleuves et débits modernes ; normales mensuelles de température, de précipitations et de neige ;
lieux Pleiades datés par période (vocabulaire officiel, bornes vérifiées sur les lieux à clé unique) ; routes AWMC avec
leur code de période ; certitude des tracés romains (Itiner-e) ; vitesses de littérature (ORBIS : 20 à 30 km/j selon la
charge) ; observations antiques vérifiées (unités, Route royale, relais, totaux d'Isidore de Charax).

## 3. Données qui restent insuffisantes

- Routes datées de l'époque hors de l'ouest : aucune source ouverte identifiée.
- Points d'eau et ravitaillement attestés : l'absence d'attestation ne vaut pas absence de ressource (statut 7).
- Localisation des 111 relais de la Route royale : non localisés individuellement.
- Climat antique au pas mensuel : aucune série ; CHELSA-TraCE21k (simulé) n'a pas été collecté.
- Charge transportable, coût monétaire, sécurité, péages, accès politique : aucune donnée de l'époque.
- Itinéraire d'Isidore de Charax étape par étape : OCR à relire avant toute extraction.

## 4. Hypothèses nécessaires

H-CLIMAT (le climat moderne approche le climat antique) ; H-TOBLER (vitesse selon la pente, facteur de caravane) ;
H-GUE (franchissement des fleuves) ; H-E1 à H-E4 (ressources) ; découpage régional conventionnel ; tracé des liaisons
hypothétiques par corridors de moindre coût. Chacune est déclarée (`Data/processed/geo/neo4j/nodes_hypothesis.csv`) et
doit être soumise à une analyse de sensibilité.

## 5. Régions et scénarios civils défendables

- **Ouest (Égée, Anatolie, Levant)** : documentation suffisante pour des scénarios civils dont les liaisons sont
  classées. Les tronçons datés de l'époque, non datés et romains doivent être distingués.
- **Route royale Sardes → Suse (S1)** : défendable comme scénario confirmatoire. La validation repose sur Hérodote 5.53
  (distance), jamais utilisé en calibration. La partie orientale du trajet repose sur des liaisons hypothétiques.
- **Suse → Persépolis (S2)** : défendable seulement en corridors hypothétiques (aucune route numérisée). La validation
  repose sur la distance d'Ératosthène (Strabon 15.3.1, 4 200 stades, soit 745 à 839 km avec le stade de Smith).
  Résultat à présenter comme conditionnel.
- **Est (Bactriane, Arachosie, Gandhara)** : seulement exploratoire. Lieux rares, aucune route numérisée ; Isidore de
  Charax, postérieur d'environ 300 ans, ne fournit que des rapports de distances.

## 6. Modèles de recherche opérationnelle réutilisables

M1 (étiquetage, PLNE, énumération exhaustive, front ε-contrainte) via l'adaptateur du pilote ; Dijkstra sur la grille
de coût et sur le graphe des étapes ; analyse de sensibilité un facteur à la fois. Ils sont réutilisables sans
modification. Le critère « jours sans point d'eau attesté » mesure la densité de Pleiades plutôt que l'aridité : il faut
le remplacer par un critère d'exposition climatique, défini avant tout calcul.

## 7. Matrice de faisabilité (données → modèles)

{tab}

## 8. Conclusions légitimes et conclusions impossibles

**Légitimes** :
- comparer des itinéraires calculés pour un voyageur civil générique, sous hypothèses déclarées, sur un réseau dont
  chaque liaison porte sa classe et son statut ;
- mesurer la sensibilité des résultats aux paramètres de littérature ;
- confronter longueurs et ordres de grandeur aux distances antiques réservées à la validation ;
- décrire le déséquilibre documentaire ouest–est.

**Impossibles** :
- affirmer qu'un itinéraire calculé a été emprunté ;
- conclure à l'optimalité historique des déplacements d'Alexandre ou de quiconque ;
- dater une route romaine ou non datée à l'époque d'Alexandre ;
- traiter la proximité d'un fleuve comme une eau potable disponible ;
- présenter le climat moderne comme celui de 334–323 ;
- fixer des bornes pour les données inconnues (ravitaillement, sécurité, coût).

## 9. Décisions à prendre avant de geler le protocole

1. Classes de liaisons : scinder « documentée » en datée / non datée / postérieure (recommandé).
2. Conversion du stade : adopter 177,4–199,8 m (Smith 1890) à la place de 157–192 m (recommandé).
3. Second critère : exposition climatique (POWER, WorldClim) à la place des « jours sans point d'eau attesté »
   (proposé lors du pilote, en attente de validation).
4. Hypothèses de ravitaillement graduées (favorable, intermédiaire, prudente) (proposé, en attente).
5. Scénarios confirmatoires S1 (Sardes → Suse) et S2 (Suse → Persépolis) ; est exploratoire (proposé, en attente).
"""


def main() -> int:
    K = json.loads((RES / "chiffres_donnees_geo.json").read_text(encoding="utf-8"))
    M = matrice(K)
    M.to_csv(RES / "matrice_faisabilite.csv", index=False)
    (RES / "faisabilite_geo.md").write_text(rapport(K, M), encoding="utf-8")
    print("results/geo/faisabilite_geo.md et matrice_faisabilite.csv écrits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
