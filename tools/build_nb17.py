"""Carnet de démonstration. L'expérience lourde doit être terminée au préalable."""
from pathlib import Path

from nbbuild import build

build(Path(__file__).resolve().parents[1] / "notebooks/17_Optimisation_geographique_civile.ipynb", [
("md",r"""# 17 · Quelle durée accepter pour réduire l’exposition au climat sec ?
**Fedi Jouili · ESSAI · 2e année, groupe A**

On simule une caravane civile dans l’espace historique d’Alexandre. Les épisodes historiques sont des repères. Chaque choix de trajet appartient au modèle. On distingue les calculs confirmatoires enregistrés et les résolutions directes depuis Neo4j dans ce carnet.

Les relais et auberges cités par [Hérodote V, 52–54](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Herodotus/5b%2A.html) motivent S1 et S3. Les [rations de voyageurs](https://oi.uchicago.edu/sites/default/files/uploads/shared/docs/saoc72.pdf#page=91) motivent S2. [Strabon XV, 3, 1](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Strabo/15C%2A.html) donne une largeur régionale. X1 est exploratoire. Le pilote a exposé S1 avant le gel. Les distances antiques n’interviennent ni dans les poids ni dans le choix des paramètres. S2 et S3 sont hors pilote. Les choix de vitesse viennent d’hypothèses de marche, sans calibration statistique."""),
("code",'''import sys, json
from pathlib import Path
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/"src/geonet").is_dir())
sys.path.insert(0, str(ROOT))
import pandas as pd
from IPython.display import display, Image
from src.graphs.neo4j_client import connect
from src.graphs import civil
from src.geonet import bicritere as B
from tools.gel_geo import verifier
D = ROOT/"results/geo/confirmatoire"
gel = verifier()
print(gel)
ref = {k: json.loads((D/k/"resultats.json").read_text(encoding="utf-8")) for k in civil.CODES}
assert all(x["gel"] == gel and x["comptes"]["points_eau"] == 0 for x in ref.values())
tab = pd.read_csv(D/"comparaison.csv")
assert len(tab)==256 and not tab.duplicated(["code","mois","parametre","valeur"]).any()
pd.DataFrame({k:{**v["comptes"]["liens_par_statut"], "km minimum":v["distance_min_km"],
                  "h du plus court":v["cout_distance_h"],"h minimum":v["cout_min_h"]} for k,v in ref.items()}).T'''),
("md",r"""## De la pente au graphe espace-temps
Les longueurs en km et le coût en heures concernent le graphe fin dirigé. Le relief GMTED2010, la pente, la vitesse de caravane et le franchissement des cellules fluviales déterminent les heures. Un cours d’eau ne garantit aucun ravitaillement. La catégorie « attestée à l’époque » traduit un recouvrement de périodes possibles. Le tracé d’un raccord ou d’un lien entre lieux reste une hypothèse.

Sur le graphe d’étapes, l’état $(i,t)$ désigne le lieu et le jour. Un arc de départ à $t$ rejoint $(j,t+d_a(t))$ s’il est ouvert et respecte l’horizon. La neige POWER au départ peut fermer les cols ou réduire la vitesse. Une attente d’un jour ajoute une unité de temps et zéro exposition. Dans le mois de départ $m$, $f_{am}$ est la fraction valide en climat sec ($P<2\theta$ pour les normales mensuelles de précipitations en mm et de température en °C). Le coût d’impact en centièmes de jour est
$$e_a(t)=\mathrm{arrondi}(100\,d_a(t)\,f_{am}).$$

La programmation dynamique conserve l’exposition minimale pour chaque état, puis élimine les arrivées dominées. La PLNE utilise une variable binaire par arc temporel, conserve un flux unité de l’origine vers un puits et minimise $T=\sum d_a x_a$ sous $\sum e_a x_a\leq\varepsilon$. Les temps sont entiers et les mois ont 30 jours. La validité concerne ce graphe discrétisé."""),
("code",'''print(civil.Q_PARAM, civil.Q_ARCS, civil.Q_GEOMETRIE)
with connect() as g:
    display(g.df("""MATCH (s:GeoScenario)-[:USES_PARAMETERS]->(p:GeoParameters)
        OPTIONAL MATCH (s)-[:HAS_SOLUTION]->(x:GeoSolution)
        RETURN s.label AS trajet, p.horizon AS jours, p.expected AS effectifs,
               p.ready AS pret, count(x) AS solutions ORDER BY trajet"""))
    jan, juil = [civil.resoudre(g, "S3", m) for m in (1,7)]
    limite = civil.resoudre(g, "S3", 7, budget=4)
    coupure = civil.resoudre(g, "S2", 4)
    p, net, scenario, besoins, frac = civil.charger(g, "S3", 7)
assert p["gel"] == gel
assert limite["choix"] is None and coupure["dijkstra"] is None
pd.DataFrame([{k:v[k] for k in ("code","mois","budget","arcs","dijkstra","statut","calcul")} for v in [jan,juil,limite,coupure]])'''),
("code",'''for v in [jan,juil]:
    x = v["choix"]
    y = ref["S3"]["base"]["mois"][str(v["mois"])]["points"][0]
    assert all(x[k] == y[k] for k in ["T","E","departs","arcs","km"])
    features = json.loads((D/"S3/itineraires.geojson").read_text(encoding="utf-8"))["features"]
    f = next(z for z in features if z["properties"]["mois"] == v["mois"])
    assert list(map(list,x["coords"])) == f["geometry"]["coordinates"]
    print(v["mois"], x["arcs"],x["T"], x["E"]/100, "jours exposés",x["km"],"km")
# Contrôle sur le graphe chargé, avec une borne de temps issue du chemin témoin.
x = juil["choix"]
preuve = B.plne_epsilon(net, scenario, besoins, frac, x["E"], limite_s=60, borne_rejouee=x["T"])
assert preuve["statut"]=="optimal" and (preuve["T"],preuve["E"])==(x["T"],x["E"])
print(preuve)
pd.DataFrame([{k:s[k] for k in ("source","statut","periode","trace","km","alt")} for s in x["segments"]]).head(10)'''),
("md",r"""## Comparaisons préspécifiées
Un accord de Dijkstra concerne l’arrivée sans plafond. Le contrôle SCIP de l’expérience porte sur des sous-graphes réduits en janvier et juillet, à chaque budget du front réduit. Une limite de temps ne prouve ni l'optimalité ni l'infaisabilité. Les contrôles algorithmiques partagent la construction des données. Ils ne valident pas la géographie historique."""),
("code",'''for k,r in ref.items():
    tests = r["plne"]["controles"]
    print(k,len(tests),"contrôles SCIP",sum(t["accord"] for t in tests),"accords")
assert (tab["T"].fillna(-1)==tab.Dijkstra.fillna(-1)).all()
base = tab[tab.parametre=="base"]
display(base[["code","mois","statut","points","T","E_j","km","part_hyp","dernier_T","min_E_j"]])
display(Image(filename=str(ROOT/"results/final/figures/civil_cartes.png"),width=960))'''),
("code",'''display(tab.groupby(["code","parametre"],dropna=False).agg(cas=("T","size"),faisables=("T","count"),
                      jours_min=("T","min"),jours_max=("T","max"),max_points=("points","max")))
display(Image(filename=str(ROOT/"results/final/figures/civil_sensibilite.png"),width=900))
display(pd.read_csv(D/"hypotheses.csv"))
f = ref["S1"]["base"]["mois"]["7"]["points"]
print("Première arrivée sous 50 jours secs",next((x["T"],x["E"]/100,x["attente"]) for x in f if x["E"]<=5000))'''),
("md",r"""## Ce qui résiste aux tests
- S1 en juillet présente des compromis, avec une attente gratuite qui favorise les arrivées tardives. Même dans ce cas, le rapport d’exposition est constant sur l’échantillon des 50 chemins de juillet. Le critère conjoint H2 échoue. Le sous-réseau N3 allonge la durée sur S1. Les ex æquo peuvent changer le parcours retenu.
- S2 manque de continuité entre composantes. L'infaisabilité porte sur le réseau construit. H1 reste sans conclusion faute de confrontation sur des points faisables. Les tests suivants sont suspendus.
- S3 montre un effet sur l’exposition sans changement de durée. Le plafond de quatre jours exclut tout le front de juillet. Seule l’enveloppe des variantes recoupe l’intervalle principal des stades. Le trajet de base excède sa borne supérieure.
- X1 est entièrement hypothétique. Les intervalles de conversion reflètent plusieurs conventions et ne sont pas des intervalles de confiance.

Les températures WorldClim 1970–2000 et la neige POWER 2001–2025 servent d'analogues modernes. Le choix de cellule, les fractions renormalisées, les passages de cols lissés et la disponibilité inconnue des ressources limitent l'interprétation. Le notebook 16 examine ces données. Le protocole et son addendum précisent le gel et les hypothèses.""")
])
