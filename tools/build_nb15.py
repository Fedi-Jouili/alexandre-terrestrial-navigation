"""Génère notebooks/15_Navigation_Optimization_and_Neo4j_Integration.ipynb (source unique, versionnable).

Exécution : python tools/run_notebooks.py (noyau neuf) ; Neo4j doit être démarré (docker compose up -d neo4j).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import SETUP, build  # noqa: E402

PROB = ("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il "
        "d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits de déplacement afin "
        "d'éclairer la prise de décision ?")

cells = [
("md", rf"""
# Aide à la navigation terrestre par la recherche opérationnelle
## Notebook 15 — Optimisation de la navigation et intégration Neo4j

*Alexandre le Grand (334–323 av. J.-C.) : graphes de connaissances, climat et optimisation multicritère.*
Fedi Jouili — 2e année, groupe A — ESSAI, Université de Carthage.

> **Natures des résultats.** *Historique* : sources antiques lues, présentées de façon descriptive et rétrospective.
> *Climat moderne* : NASA POWER 2001–2025, approximation déclarée. *Expérimental abstrait* : réseaux S, A, B, N07…
> sans aucun lieu réel, sur lesquels tournent **toutes** les optimisations. Aucune recommandation opérationnelle.

## Partie 1 — Introduction et problématique

**Problématique.** {PROB}

Le sujet demande un tableau de bord d'aide à la navigation (ici terrestre, adaptation autorisée) fondé sur un graphe de
connaissances Neo4j (Ship, Port, Regulation, WeatherZone, Route, Leg ; DEPARTS_FROM, ARRIVES_AT, CROSSES,
SUBJECT_TO, APPLIES_TO), des requêtes Cypher alimentant des modèles de recherche opérationnelle (OR-Tools, NetworkX),
et une validation montrant l'intérêt du couplage graphe – recherche opérationnelle.

| Sujet | Volet historique (descriptif) | Volet expérimental (abstrait) |
|---|---|---|
| Ship | Army (effectifs, besoins, autonomies) | NetVehicle (convoi générique) |
| Port | Place (lieu attesté) | NetNode |
| Leg / Route | Leg ; Route = itinéraire décrit par les sources | NetLeg ; NetRoute = itinéraire **calculé** |
| WeatherZone | normales climatiques modernes | NetZone (profil synthétique) |
| Regulation | Constraint (neige, chaleur, autonomies) | NetConstraint (neige, fermeture, autonomies) |
"""),
("code", SETUP + r"""
import json, math, time
from dataclasses import replace
from src.graphs.neo4j_client import connect
from src.logistics import model as lm, networks as nw, coupling as cp, demos
g = connect()
print(g.status())
"""),
("md", r"""
## Partie 2 — Données et contraintes

Les données historiques sont **descriptives** : effectifs rapportés (16 passages), ravitaillement (19), météo
rapportée (15), paramètres de besoins (22), tous avec un extrait vérifié dans le chapitre cité. Le climat est moderne :
moyenne des **maxima journaliers** recalculée sur les séries journalières NASA POWER (la variable `T2M_MAX` de la
climatologie est le maximum absolu ; elle n'est pas utilisée pour les alertes).
"""),
("code", r"""
D = ROOT / "Data"
qual = pd.DataFrame([dict(fichier=f, lignes=len(pd.read_csv(D / "metadata" / f"{f}.csv"))) for f in
                     ("army_strength", "supply_observations", "weather_observations", "logistics_parameters")])
cl = pd.read_csv(D / "processed" / "climate_monthly.csv")
print(qual.to_string(index=False))
print("points climatiques :", cl.point_id.nunique(), "; mois-points :", len(cl), "; valeurs manquantes :", int(cl[["tmax_c", "neige_mm_j"]].isna().sum().sum()))
print("écart moyen maximum absolu − moyenne des maxima journaliers : %.1f °C" % (cl.tmax_abs_c - cl.tmax_c).mean())
al = pd.read_csv(D / "processed" / "climate_alerts.csv")
print("alertes :", len(al), al[["alerte_chaleur", "alerte_neige", "alerte_pluie", "alerte_altitude"]].sum().to_dict())
"""),
("md", r"""
**Lecture.** Les jeux historiques n'alimentent aucune optimisation : ils documentent le contexte et fixent des ordres
de grandeur déclarés (vitesse de 30 km/j, 4 jours d'eau, 30 jours de vivres), réutilisés pour le véhicule abstrait.
Les informations absentes des sources (distances de route, points d'eau intermédiaires, effectifs d'ensemble de l'armement) ne sont pas
complétées.

## Partie 3 — Neo4j et Cypher : le couplage fonctionnel

Les réseaux expérimentaux sont définis dans `src/logistics/networks.py`, écrits en JSON (empreintes SHA-256), importés
dans Neo4j par MERGE (idempotent) et relus par cinq requêtes Cypher. L'adaptateur `vers_modele` transforme le résultat
en objets du modèle. On vérifie que **les mêmes données, venues du fichier ou de Neo4j, donnent le même modèle**.
"""),
("code", r"""
print(pd.DataFrame(g.run(nw.Q["liste"])).to_string(index=False))
print(nw.Q["contraintes"])
d_neo, mes = nw.lire_neo4j(g.driver, "NET-SAISON")
pd.DataFrame(g.run("MATCH (l:NetLeg {net_id: 'NET-SAISON'})-[s:SUBJECT_TO]->(k:NetConstraint)-[:APPLIES_TO]->(v:NetVehicle) "
                   "RETURN l.leg_id AS arc, k.type AS contrainte, s.mois AS mois, k.valeur AS valeur ORDER BY arc, contrainte"))
"""),
("code", r"""
egaux = []
for m in nw.manifeste():
    a = nw.vers_modele(nw.lire_neo4j(g.driver, m["net_id"])[0])
    b = nw.vers_modele(nw.lire_fichier(m["net_id"]))
    egaux.append(a == b)
print(f"modèles identiques fichier / Neo4j : {sum(egaux)}/{len(egaux)} réseaux ; extraction Cypher : {mes['secondes_cypher']} s")
"""),
("md", r"""
## Partie 4 — Modèle M1 : plus court chemin sous contraintes de ressources

**Données.** Graphe orienté $G=(V,A)$, durée $\tau_{ij}(t)=\lceil d_{ij} f / (v\,m_{ij}\,s_{ij}(t)) \rceil$ (jours
entiers), fermetures saisonnières $\Phi_{ij}\subset\{1,\dots,12\}$, autonomies $\bar W$ (eau) et $\bar F$ (vivres),
étapes ravitaillées $L_W, L_F$.

**Programmation dynamique (étiquetage).** État $(i,t,w,f,\delta)$ ; transition par un arc ouvert au mois de $t$ si
$f\ge\tau$ et $\delta+(\tau-w)^+\le\varepsilon$ :
$w'=\bar W$ si $j\in L_W$ sinon $(w-\tau)^+$ ; $f'=\bar F$ si $j\in L_F$ sinon $f-\tau$ ; $\delta'=\delta+(\tau-w)^+$.
Dominance à $(i,t)$ égal : $(w,f,\delta)\succeq(w',f',\delta')$ si $w\ge w'$, $f\ge f'$, $\delta\le\delta'$ ; l'attente
est un arc explicite (temps non FIFO à cause des saisons).

**PLNE espace-temps (OR-Tools, SCIP).** Flot unitaire $x_a\in\{0,1\}$ sur le réseau $(i,t)$, ressources $W_v,F_v,\Delta_v$,
manque $g_a$ ; $M_W=\bar W+c_{\max}$ et $M_F=\bar F+c_{\max}$ sont les plus petites constantes communes à tous les
arcs qui relâchent les contraintes quand $x_a=0$ ($M_\Delta=\min(\varepsilon,H)+c_{\max}$ est valide sans être minimale) ;
objectif lexicographique
arrivée $+\sum\Delta/(H+2)$.
"""),
("code", r"""
for nid in ("NET-SIMPLE", "NET-PARETO", "NET-SAISON"):
    net, b, d, _ = cp.charger(nid, "C", g.driver)
    sc = nw.scenario_defaut(d)
    fe = [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, b, lm.etiquetage)]
    fp = [(s.arrivee, s.deficit) for s in lm.front_rcspp(net, sc, b, lm.plne)]
    print(f"{nid:12s} front étiquetage {fe} | PLNE {fp} | exhaustif {lm.exhaustif(net, sc, b)[0]}")
"""),
("md", r"""
**Vérification manuelle (NET-SIMPLE, 30 km/j, 4 jours d'eau).** Par A : 3 + 3 = 6 jours ; on arrive en A avec 1 jour
d'eau, A–T en demande 3 : **2 jours sans eau**. Par B : 5 + 2 = 7 jours, 1 jour sans eau sur S–B. Direct : 8 jours,
4 jours sans eau (dominé). Le front {(6 ; 2), (7 ; 1)} est retrouvé par les trois méthodes. Sur NET-SAISON en
janvier, le col est fermé : la plaine (10 jours) est choisie.

## Partie 5 — Modèle M2 : programmation linéaire, primal et dual

Chaîne S–A–B–C–T (NET-RESSOURCES), besoins $\tau=(10,15,12,14)$ jours, capacité $F=30$, coût $c_k$ = distance de la base.
Primal : $\min\sum_k c_k q_k$ s.c. bilans $y_{k-1}+q_k+r_k-y_k=\tau_{k-1}$, capacité $y_k\le F$, **couverture**
$y_k\ge\tau_k$ (le stock au départ couvre l'arc : aucun stock négatif en route). Dual :
$\max\sum\tau_{k-1}u_k+F\sum v_k+\sum\tau_k w_k$ s.c. $-u_k+u_{k+1}+v_k+w_k\le0$, $u_k\le c_k$, avec $v\le0$, $w\ge0$.
Résolution par le simplexe de GLOP, dual écrit explicitement et résolu par le simplexe dual de HiGHS.
"""),
("code", r"""
net, b, d, _ = cp.charger("NET-RESSOURCES", "C", g.driver)
ch = net.chemins()[0]
print("RCSPP faisable sans dépôt ?", lm.etiquetage(net, nw.scenario_defaut(d), b).faisable)
pl = lm.depots_pl(net, lm.Scenario(f=1.0), b, ch)
pdl = demos.primal_dual(pl["jours_arcs"], 30, [0.0, 300.0, 750.0, 1110.0], [True, False, False, False])
print("coût primal", round(pl["cout"], 3), "| dual", round(pdl["dual"], 3), "| écart", pdl["ecart_dualite"],
      "| écarts complémentaires", pdl["ecarts_complementaires_max"])
print("livraisons", {k: round(v, 3) for k, v in pl["livraisons"].items()})
print("coûts marginaux d'un jour de besoin", {k: round(v) for k, v in pl["duaux_besoin"].items()})
print("valeurs d'un jour de capacité", {k: round(v) for k, v in pl["duaux_capacite"].items()})
"""),
("md", r"""
**Lecture économique.** 51 jours de besoin, 30 emportés : 21 jours à livrer. On remplit A (10 jours à 300 km) puis
B (11 jours à 750 km) : 11 250 jour·km. Un jour de besoin en plus sur S–A se livre en A (300) ; sur les arcs suivants
en B (750) car A est plein ; un jour de capacité en plus en A ferait économiser 750 − 300 = 450. La contrainte de
couverture corrige une erreur trouvée par le banc d'essai : sans elle, une livraison à l'arrivée compensait un stock
négatif en route (test de non-régression `test_depots_pas_de_stock_negatif_en_route`).

## Partie 6 — Modèle M3 : variables binaires et grand M

Ouverture des dépôts : $z_k\in\{0,1\}$, $q_k\le F z_k$, $\sum z_k\le K'$. Le grand M vaut $F$ : cette valeur est
valide, car $q_k\le F-a_k\le F$ ($a_k\ge0$ stock d'arrivée), et atteinte quand le convoi arrive sans stock. On compare à l'énumération de tous les
sous-ensembles de dépôts.
"""),
("code", r"""
fr = lm.depots_front(net, lm.Scenario(f=1.0), b, ch)
bf = lm.depots_force_brute(net, lm.Scenario(f=1.0), b, ch)
pd.DataFrame([dict(depots_autorises=x["max_depots"], grand_M=x.get("cout"), enumeration=y["cout"], depots=x.get("depots"))
              for x, y in zip(fr, bf)])
"""),
("md", r"""
## Partie 7 — Optimisation multicritère

Cinq critères à minimiser pour chaque itinéraire : durée, jours sans eau (indicateur déclaré de pertes), ressources
pour 1 000 hommes et pour 1 000 animaux (deux composantes : aucune composition n'est imputée), difficulté D. Dominance
de Pareto ; solutions **supportées** (optimales pour une somme pondérée à poids strictement positifs, test par PL) ;
ε-contrainte. On ne prétend pas que la somme pondérée atteint tout le front : un point efficace non supporté lui
échappe toujours.
"""),
("code", r"""
net, b, d, _ = cp.charger("NET-MULTICRITERE", "C", g.driver)
df = lm.evaluer(net, b, mois=[1, 7])
an = lm.analyse(df)
print(an[["alternative", "verdict_prop1", "part_scenarios_efficace", "efficace_prudent", "supportee_prudent"]].to_string(index=False))
F = np.array([[0, 4], [1, 2.5], [4, 0], [2.2, 2.2], [3, 3]], float)
e = lm.efficaces(F); s = lm.supportees(F, e)
print("exemple : efficaces", e.tolist(), "supportées", s.tolist(), "→ (2,2 ; 2,2) efficace non supportée")
"""),
("md", r"""
## Partie 8 — Sensibilité et incertitude

Paramètres **exacts** (topologie, distances des réseaux abstraits), **expérimentaux** (f, m, s, mois), **intervalles**
(Proposition 1 : efficacité possible ou nécessaire). La Proposition 1 au niveau des alternatives traite chaque
alternative comme une boîte indépendante : elle est prudente (toutes « possiblement efficaces » ici), alors que les
scénarios communs sont plus informatifs. On ne qualifie aucune incertitude de « réaliste » : les plages sont des
hypothèses déclarées.
"""),
("code", r"""
net, b, d, _ = cp.charger("NET-SAISON", "C", g.driver)
rows = []
for mois in range(1, 13):
    for s_ in (0.3, 0.5, 1.0):
        sol = lm.etiquetage(net, nw.scenario_defaut(d, mois=mois, s=s_), b)
        rows.append(dict(mois=mois, s=s_, arrivee=sol.arrivee, attente=sol.attente, itineraire="+".join(sol.arcs)))
sens = pd.DataFrame(rows)
fig, ax = plt.subplots(figsize=(7, 3))
for s_, gr in sens.groupby("s"):
    ax.plot(gr.mois, gr.arrivee, marker="o", label=f"s = {s_}")
ax.set(xlabel="mois de départ", ylabel="arrivée au plus tôt (jours)", title="NET-SAISON : effet de la saison et de la neige")
ax.legend(); plt.show()
sens.pivot(index="mois", columns="s", values="itineraire")
"""),
("md", r"""
## Partie 9 — Expérience comparative A/B/C et mise à jour dynamique

Protocole figé avant les calculs confirmatoires : `experiments/PROTOCOL_couplage_ABC.md` (empreinte vérifiée).
**A** : informations incomplètes (sans contraintes saisonnières SUBJECT_TO) ; **B** : informations complètes, fichiers ;
**C** : informations complètes, Neo4j. A/B mesure l'effet de l'**information** ; B/C l'effet du **support**.
"""),
("code", r"""
S = json.loads((ROOT / "results/final/summary.json").read_text(encoding="utf-8"))
A = S["abc"]
print(json.dumps({k: A[k] for k in ("cas", "reseaux", "donnees_B_egales_C", "solutions_B_egales_C", "A_faisables_annonces",
                                    "A_irrealisables", "A_irrealisables_causes", "A_violations_total", "A_retard_max",
                                    "B_infaisables_A_faisables", "extraction_s_fichiers_mediane", "extraction_s_cypher_mediane",
                                    "plne_optimal", "plne_infaisable_prouve", "plne_limite_atteinte", "plne_conclus",
                                    "etiquetage_egal_plne", "etiquetage_different_plne")}, indent=1, ensure_ascii=False))
print("hors fermeture permanente, par mois :", A["A_irrealisables_hors_fermeture_permanente_par_mois"])
pd.DataFrame(A["A_irrealisables_par_mois"])
"""),
("code", r"""
res = cp.experience_dynamique(g.driver)
print("contrôles :", res["controles"])
pd.DataFrame([dict(etape=e["etape"], version=e["version"], arrivee=e["arrivee"], arcs=e["arcs"]) for e in res["journal"]])
"""),
("md", r"""
**Interprétation.** Neo4j n'est pas un solveur et ne change pas l'optimum : avec les mêmes informations, B et C donnent
les mêmes solutions, l'extraction par Cypher étant plus lente que la lecture d'un fichier. Ce que montre l'expérience,
c'est la valeur de l'**information structurée dans le graphe** : sans les contraintes saisonnières (A), des plans
annoncés faisables sont irréalisables. Hors de NET-INCOMPATIBLE, ils partent tous en janvier, comme le protocole
l'attendait. NET-INCOMPATIBLE donne un plan irréalisable chaque mois, car son arc est fermé toute l'année et A ignore
aussi cette fermeture : l'attendu « aucun en été » ne valait que pour les contraintes saisonnières. La PLNE de
contrôle n'a pas conclu en 120 s dans une partie des cas ; ces cas sont rapportés comme non conclus (ni accord ni
désaccord), puis repris hors protocole (partie 10). Le graphe apporte en outre des contraintes typées et reliées aux arcs et au
véhicule, une provenance interrogeable et une mise à jour propagée sans toucher au code (expérience dynamique).
Un fichier structuré bien tenu porterait la même information : l'avantage du graphe tient à l'intégration, aux
requêtes et à la traçabilité, pas à la performance.

## Partie 10 — Banc d'essai complémentaire
"""),
("code", r"""
Bc = S["banc"]
print(json.dumps({k: Bc[k] for k in ("rcspp_cas", "rcspp_faisables", "plne_resolus", "accord_etiq_plne", "plne_limite_atteinte",
                                     "exhaustif_execute", "exhaustif_plafond", "accord_etiq_exhaustif",
                                     "verifies_par_plne_ou_exhaustif", "non_verifies", "depots_cas", "depots_faisables",
                                     "depots_dualite_forte", "depots_grand_M_egal")}, indent=1, ensure_ascii=False))
banc = pd.read_csv(ROOT / "results/final/banc_rcspp.csv")
gr = banc.groupby("n")[["ms_etiquetage", "ms_plne", "ms_exhaustif"]].median()
ax = gr.plot(marker="o", logy=True, figsize=(7, 3), title="Temps médian selon la taille (ms)"); plt.show()
print(Bc["temps_indicatifs"])
pd.DataFrame(Bc["par_taille"])
"""),
("md", r"""
**Lecture.** Aucune méthode ne contredit l'étiquetage. Le temps médian de la PLNE ne croît pas avec le nombre de nœuds
(il est le plus fort pour 10 nœuds) ; l'énumération des dépôts croît avec le nombre de dépôts candidats. Les cas que
ni la PLNE ni l'exploration exhaustive n'ont conclus sont repris ci-dessous, **hors protocole**, avec un plafond de
1 000 000 d'états et une limite de 600 s : ces résultats complètent ceux du protocole sans les remplacer.
"""),
("code", r"""
Cm = json.loads((ROOT / "results/final/complement_non_conclus_summary.json").read_text(encoding="utf-8"))
print(json.dumps(Cm, indent=1, ensure_ascii=False))
pd.read_csv(ROOT / "results/final/complement_non_conclus.csv")[["source", "reseau", "mois", "etiquetage", "exhaustif",
                                                               "plne_statut", "plne", "s_plne"]]
"""),
("md", r"""
## Partie 11 — Confrontation historique rétrospective

Comparaison **descriptive** de durées rapportées par les sources avec un simple calcul distance / vitesse (aucun
itinéraire optimisé). On distingue calibrage, concordance, désaccord.
"""),
("code", r"""
R = json.loads((ROOT / "results/v3/historical/retrospective_validation.json").read_text(encoding="utf-8"))
h, c9, gd, pg = R["hindou_kouch"]["validation_327"], R["hindou_kouch"]["calage_329"], R["gedrosie"], R["portes_persiques"]
pd.DataFrame([
    dict(cas="Hindou Kouch 327", source=h["source"], rapporte="10 j", calcul=f"{h['modele_min']}–{h['modele_max']} j", nature="concordance (plage large)"),
    dict(cas="Hindou Kouch 329", source=c9["source"], rapporte="16–17 j", calcul=f"s ∈ {c9['s_compatible_meme_trace_que_327']}", nature="calibrage"),
    dict(cas="Gédrosie", source=gd["source"], rapporte="60 j", calcul=" ; ".join(f"{r['jours']} j" for r in gd["tableau"][2:4]), nature="désaccord (×4 à ×5)"),
    dict(cas="Portes persiques", source=pg["source"], rapporte=f"{pg['distance_km']} km", calcul=f"f implicite {pg['f_implicite']}", nature="accord partiel"),
])
"""),
("md", r"""
### Cartographie : les deux espaces côte à côte, sans mélange

La page 18 du tableau de bord (« Cartographie et comparaison des trajectoires ») lit l'espace **historique** par cinq
requêtes Cypher (`src/maps/carto.py`, `Q_HIST`) et trace des segments **schématiques** entre lieux attestés. Elle
lit l'espace **expérimental** par les requêtes des réseaux et trace les solutions calculées par les solveurs. La
cellule suivante exécute les mêmes fonctions que la page.
"""),
("code", r"""
from src.maps import carto
with connect() as g2:
    H = carto.lire_historique(g2.driver)
    d_s = nw.lire_neo4j(g2.driver, "NET-SAISON")[0]
print(json.dumps(carto.controles_historiques(H), indent=1, ensure_ascii=False))
for mois in (1, 7):
    t = carto.trajectoires(d_s, dict(mois=mois))
    print(f"NET-SAISON, départ {lm.MOIS_FR[mois - 1]} : durée minimale jour {t['duree_min']['arrivee']} par "
          f"{' → '.join(t['duree_min']['arcs'])} ; déficit minimal jour {t['deficit_min']['arrivee']} par "
          f"{' → '.join(t['deficit_min']['arcs'])} ; arcs fermés {t['fermes']} ; contrôles {carto.coherence_trajectoires(t)}")
"""),
("md", rf"""
## Partie 12 — Conclusion

**Réponse à la problématique.** Le couplage fonctionne de bout en bout : les contraintes de navigation (neige,
fermetures, autonomies) sont des nœuds Neo4j reliés aux arcs (SUBJECT_TO) et au véhicule (APPLIES_TO) ; Cypher les
transmet à l'adaptateur ; les solveurs exacts (étiquetage, PLNE, PL et dual, grand M) produisent des scénarios
comparables, affichés et comparés dans le tableau de bord, et une modification dans le graphe se propage jusqu'au
résultat. L'expérience A/B/C sépare ce qui revient à l'information (des plans irréalisables sans elle) de ce qui revient
au support (aucun effet sur l'optimum, un coût d'extraction, un gain d'intégration et de traçabilité).

**Résultats démontrés.** Exactitude des modèles (calculs manuels, énumération, formulation indépendante, PLNE contre
étiquetage) ; dualité forte ; correction et non-régression du défaut de stock négatif ; mise à jour dynamique.

**Limites.** Réseaux abstraits de petite à moyenne taille ; vitesses et autonomies sont des ordres de grandeur
déclarés ; le climat moderne ne reconstitue pas le climat antique ; la confrontation historique est descriptive (une
concordance large, un calibrage, un désaccord). Les optimisations ne portent sur aucun lieu réel.
"""),
("code", r"""
g.close()
"""),
]
build(str(Path(__file__).resolve().parents[1] / "notebooks" / "15_Navigation_Optimization_and_Neo4j_Integration.ipynb"), cells)
print("ok")
