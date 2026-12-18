import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import build, SETUP

cells = [
("md", r"""
# Alexandre le Grand — Le conquérant optimal ?
## Notebook 03 — Indicateurs historiques : disponibilité, validité, pertinence

> **Nature : historique.** Ce notebook **ne classe pas** les villes réelles selon leur intérêt ou leur facilité de
> conquête. Il évalue ce que les données réelles permettent — ou non — de mesurer pour chacune des trois
> dimensions du modèle (P, D, C).

| Question | Réponse courte |
|---|---|
| Que faisons-nous ? | Pour chaque dimension, nous inventorions les indicateurs disponibles et leur statut épistémique. |
| Pourquoi ? | Un modèle d'optimisation n'a de valeur historique que si ses paramètres sont mesurables ; il faut le vérifier **avant** de conclure. |
| Concept clé | Échelle de statut : **fait documenté / indicateur indirect / estimation / hypothèse / inconnu**. |
| Lien avec la problématique | Ce notebook décide si l'on peut, scientifiquement, attribuer des P, D, C aux villes réelles. |
"""),
("code", SETUP + r"""
P = ROOT / "Data" / "processed"
places = pd.read_csv(P / "places.csv"); ev = pd.read_csv(P / "historical_events.csv")
obs = pd.read_csv(P / "historical_observations.csv"); eco = pd.read_csv(P / "economic_indicators.csv")
geo = pd.read_csv(P / "geographical_features.csv"); conn = pd.read_csv(P / "historical_connections.csv")
loc = ev.dropna(subset=["place_id"]).merge(places[["place_id", "title", "feature_types", "lat", "lon"]], on="place_id")
loc["est_un_site"] = loc.feature_types.str.contains("settlement|urban|fort", na=False)
print(f"Événements localisés : {len(loc)} / {len(ev)} ; dont lieux de type site/ville : {loc.est_un_site.sum()}")
display(loc[["event_id", "title", "feature_types", "est_un_site"]])
"""),
("md", r"""
**Remarque méthodologique** : certains événements sont rattachés à un fleuve (Granique, Hydaspe, Hyphase), une
région (Gédrosie) ou un peuple (Malles). Pour eux, un « point représentatif » Pleiades n'a pas de sens
géographique fin : les indicateurs ponctuels (distance à la côte, port proche) ne sont interprétés **que pour les
sites**.

## 1. Grille de statut des indicateurs
"""),
("code", r"""
grid = pd.DataFrame([
 ("P — économique/politique", "Port antique à ≤ 10 km", "indicateur indirect", "de Graauw 2014", "présence ≠ importance ; base surtout romaine"),
 ("P — économique/politique", "Type Pleiades (urban, settlement, port…)", "fait documenté", "Pleiades", "classification moderne d'un lieu, pas de mesure de richesse"),
 ("P — économique/politique", "Atelier monétaire actif en 334–323", "inconnu", "PELLA/Nomisma non téléchargés (pas d'export direct testé)", "biais : seuls les trésors publiés sont visibles"),
 ("P — économique/politique", "Population", "inconnu", "aucune source quantitative fiable pour l'époque", "les chiffres antiques sont rares et souvent rhétoriques"),
 ("P — économique/politique", "Fonction administrative (satrapie, capitale)", "fait documenté (qualitatif)", "textes (Arrien)", "non codé ici : nécessiterait une lecture experte"),
 ("D — difficulté historique", "Durée d'un siège", "fait documenté", "Plutarque, Diodore", "2 valeurs chiffrées vérifiées (Tyr 7 mois, Gaza 2 mois) sur 7 sièges"),
 ("D — difficulté historique", "Type d'épisode (siège, bataille, reddition)", "fait documenté (qualitatif)", "registre vérifié dans Arrien", "ordinal au mieux ; dépend du récit"),
 ("D — difficulté historique", "Pertes humaines", "inconnu / divergent", "textes", "chiffres divergents selon les auteurs, non extraits"),
 ("C — déplacement", "Distance orthodromique entre épisodes", "estimation", "calcul sur coordonnées Pleiades", "borne inférieure ; l'itinéraire réel est inconnu"),
 ("C — déplacement", "Distance à la côte / au fleuve", "indicateur indirect", "Natural Earth (géographie moderne)", "côtes et cours d'eau ont changé"),
 ("C — déplacement", "Altitude / relief", "inconnu", "MNT non obtenu (accès authentifié)", "—"),
 ("C — déplacement", "Durée de marche documentée", "fait documenté (rare)", "textes", "non extrait systématiquement"),
], columns=["dimension", "indicateur", "statut", "source", "limite principale"])
display(grid)
fig, ax = plt.subplots(figsize=(7, 3))
order = ["fait documenté", "fait documenté (qualitatif)", "fait documenté (rare)", "indicateur indirect", "estimation", "inconnu", "inconnu / divergent"]
ct = pd.crosstab(grid.dimension, grid.statut).reindex(columns=[o for o in order if o in grid.statut.unique()])
ct.plot.barh(stacked=True, ax=ax, color=["#346B5B", "#5E9A88", "#9CC3B6", "#B39457", "#D8C49B", "#973E35", "#C27A72"][:ct.shape[1]], width=0.6)
ax.set(xlabel="nombre d'indicateurs envisagés", ylabel="", title="Statut épistémique des indicateurs par dimension")
ax.legend(fontsize=7, bbox_to_anchor=(1, 1)); figs.save(fig, "03_indicators", "indicator_status", "historique (méta-analyse)", "Statut des indicateurs envisagés pour P, D, C"); plt.show()
"""),
("md", r"""
## 2. Dimension économique et politique : ce que montrent les données
"""),
("code", r"""
port = eco[eco.indicator == "port_antique_a_moins_de_10km"].merge(loc[["place_id", "title", "est_un_site"]].drop_duplicates(), on="place_id")
display(port[port.est_un_site][["title", "value", "value_detail"]].rename(columns={"value": "port ≤ 10 km", "value_detail": "port le plus proche (distance)"}))
"""),
("md", r"""
**Interprétation** : la présence d'un port antique distingue les sites littoraux (Tyr, Gaza, Milet, Halicarnasse)
des sites intérieurs. C'est une information **binaire et indirecte** : elle ne dit rien de l'importance
économique en 334–323. Les données monétaires (PELLA, Nomisma) n'ont pas été intégrées : leur exploitation
exigerait de dater chaque émission et de corriger le biais des trouvailles publiées.

## 3. Dimension historique : chronologie, durées, divergences
"""),
("code", r"""
fig, ax = plt.subplots(figsize=(11, 4.2))
colors = {"bataille": figs.PALETTE["brique"], "siège": figs.PALETTE["nuit"], "reddition": figs.PALETTE["vert"], "séjour": figs.PALETTE["or"],
          "déplacement": "#6B7B8C", "décision": "#8E6C8A", "mort": "black"}
yr = ev.year_bce.astype(int)
jit = ev.groupby("year_bce").cumcount()
for r, j in zip(ev.itertuples(), jit):
    ax.scatter(-r.year_bce, j, color=colors[r.event_type], s=60, zorder=3)
    ax.annotate(r.label_fr, (-r.year_bce, j), xytext=(5, 0), textcoords="offset points", fontsize=7, va="center")
ax.set_xticks(range(-334, -322), [f"{-x}" for x in range(-334, -322)]); ax.set_yticks([])
ax.set(xlabel="année av. J.-C. (chronologie conventionnelle)", title="Chronologie des 25 épisodes du registre (source : Arrien, références vérifiées)")
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=c, label=k) for k, c in colors.items()], fontsize=7, loc="upper right")
ax.set_xlim(-334.5, -321.5); ax.grid(axis="y", visible=False)
figs.save(fig, "03_indicators", "chronology", "historique", "Chronologie des épisodes (Arrien, années conventionnelles)"); plt.show()
display(ev.event_type.value_counts().to_frame("épisodes"))
display(obs[["obs_id", "event_id", "observation_type", "value", "citation", "category"]])
"""),
("md", r"""
**Divergences entre auteurs** : les deux durées chiffrées vérifiées (Tyr, 7 mois ; Gaza, 2 mois) proviennent de
Plutarque et de Diodore, pas d'Arrien. Les chiffres de pertes humaines, quand ils existent, varient selon les auteurs et sont
discutés par la critique moderne (Bosworth, 1988) : nous ne les avons ni extraits ni codés. **Les durées et pertes de la plupart des épisodes restent inconnues.**

## 4. Dimension géographique : distances entre épisodes consécutifs
"""),
("code", r"""
succ = conn[conn.relation == "SUCCESSION_NARRATIVE"].copy()
display(succ[["from_event", "to_event", "great_circle_km"]].describe().round(1))
print(f"Somme des distances orthodromiques entre épisodes localisés : {succ.great_circle_km.sum():,.0f} km "
      "(borne inférieure grossière ; ce n'est PAS la longueur de la marche)")
geo_s = geo.merge(loc[["place_id", "title", "est_un_site"]].drop_duplicates(), on="place_id").query("est_un_site")
display(geo_s.pivot(index="title", columns="feature", values="value"))
"""),
("code", r"""
import geopandas as gpd
land = gpd.read_file(ROOT / "Data/raw/natural_earth/ne_10m_land.zip", bbox=(15, 20, 80, 48))
rivers = gpd.read_file(ROOT / "Data/raw/natural_earth/ne_10m_rivers_lake_centerlines.zip", bbox=(15, 20, 80, 48))
fig, ax = plt.subplots(figsize=(12, 5.6))
land.plot(ax=ax, color="#EFE8D8", edgecolor="#C9BFA8", lw=0.4); rivers.plot(ax=ax, color="#8FB3C9", lw=0.5)
s = loc.sort_values("event_id")
ax.plot(s.lon, s.lat, color=figs.PALETTE["brique"], lw=0.8, ls="--", alpha=0.7, label="ordre narratif (segments droits, PAS un itinéraire)")
ax.scatter(s.lon, s.lat, color=figs.PALETTE["nuit"], s=28, zorder=3, label="lieu Pleiades rattaché à un épisode")
ax.set(xlim=(20, 76), ylim=(22, 44), xlabel="longitude (°E, WGS84)", ylabel="latitude (°N)",
       title="Lieux des épisodes documentés (Arrien × Pleiades) sur fond géographique moderne")
ax.legend(loc="lower left", fontsize=8); ax.set_aspect(1.2)
# Étiquette = toponyme français du registre (place_label, sans « (fleuve) ») ; le titre Pleiades reste dans places.csv.
# Placement sans chevauchement : pour chaque lieu, on essaie 8 positions autour du point et on garde la première qui
# reste dans le cadre et ne recouvre ni une étiquette déjà posée ni un point (boîtes mesurées par le moteur de rendu) ;
# à défaut, la position de moindre recouvrement.
import matplotlib.patheffects as pe
from matplotlib.transforms import Bbox
fig.canvas.draw(); rend = fig.canvas.get_renderer()
u = s.drop_duplicates("place_id")
pts = ax.transData.transform(u[["lon", "lat"]].to_numpy())
r_px = 3 * fig.dpi / 72
taken = [Bbox.from_extents(x - r_px, y - r_px, x + r_px, y + r_px) for x, y in pts]
frame = ax.get_window_extent(rend)
cands = [((4, 3), "left", "bottom"), ((4, -3), "left", "top"), ((-4, 3), "right", "bottom"), ((-4, -3), "right", "top"),
         ((0, 7), "center", "bottom"), ((0, -7), "center", "top"), ((6, 0), "left", "center"), ((-6, 0), "right", "center")]
def cost(bb):
    out = 0 if (frame.x0 <= bb.x0 and bb.x1 <= frame.x1 and frame.y0 <= bb.y0 and bb.y1 <= frame.y1) else 1e9
    return out + sum(max(0, min(bb.x1, o.x1) - max(bb.x0, o.x0)) * max(0, min(bb.y1, o.y1) - max(bb.y0, o.y0)) for o in taken)
for r in u.itertuples():
    name = r.place_label.replace(" (fleuve)", "")
    best = None
    for (dx, dy), ha, va in cands:
        lab = ax.annotate(name, (r.lon, r.lat), xytext=(dx, dy), textcoords="offset points", fontsize=6.5, ha=ha, va=va,
                          zorder=4, path_effects=[pe.withStroke(linewidth=2, foreground="white")])
        bb = lab.get_window_extent(rend); c = cost(bb)
        if best is None or c < best[0]:
            if best: best[1].remove()
            best = (c, lab, bb)
        else:
            lab.remove()
        if c == 0:
            break
    taken.append(best[2])
fig.text(0.01, 0.005, "Sources : Pleiades (lieux), Arrien trad. Chinnock (épisodes), Natural Earth (fond moderne).", fontsize=7, color="#555")
figs.save(fig, "03_indicators", "map_documented_episodes", "historique", "Carte des lieux des épisodes ; tracé = ordre narratif, pas itinéraire"); plt.show()
"""),
("md", r"""
## 5. Biais documentaires mesurables

La densité des lieux connus dans Pleiades varie fortement selon les régions. Une région « vide » sur la carte
signifie souvent **moins étudiée ou moins encodée**, pas moins peuplée.
"""),
("code", r"""
pl = places.dropna(subset=["lat", "lon"])
pl = pl.assign(bande=pd.cut(pl.lon, [15, 30, 40, 50, 60, 70, 80], labels=["15–30°E (Égée)", "30–40°E (Anatolie/Levant/Égypte)", "40–50°E (Mésopotamie)", "50–60°E (Iran)", "60–70°E (Asie centrale)", "70–80°E (Indus)"]))
dens = pl.groupby("bande", observed=True).agg(lieux=("place_id", "count"), precision_rough=("location_precision", lambda s: (s == "rough").mean() * 100))
dens["épisodes du registre"] = loc.assign(b=pd.cut(loc.lon, [15, 30, 40, 50, 60, 70, 80], labels=dens.index)).groupby("b", observed=True).size()
display(dens.round(1))
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.bar(range(len(dens)), dens.lieux, color=figs.PALETTE["nuit"]); ax.set_xticks(range(len(dens)), dens.index, rotation=20, ha="right", fontsize=8)
ax.set(ylabel="lieux Pleiades (période compatible ou incertaine)", title="Biais de couverture : lieux connus par bande de longitude")
figs.save(fig, "03_indicators", "coverage_bias", "historique (méta-analyse)", "Nombre de lieux Pleiades par bande de longitude"); plt.show()
"""),
("md", r"""
**Lecture** : la couverture s'effondre vers l'est (Iran, Asie centrale, Indus), précisément là où se déroule la
seconde moitié de la campagne. Tout indicateur fondé sur la « densité de lieux connus » serait donc biaisé
géographiquement.

## 6. Méthodologie de normalisation (pour les instances **abstraites** uniquement)

Les paramètres $P_i$, $D_i$, $C_{ij}$ utilisés en optimisation sont **générés** (notebooks 05–08), jamais dérivés
des villes réelles. Leur normalisation est :
* **Unités** : P et D sans unité ($[1,10]$ par sommet), C en unités de distance euclidienne dans un carré $100\times100$.
* **Normalisation des objectifs** : par l'étendue idéal–nadir du front (notebook 07) ou, pour le benchmark, par
  $\sum_i P_i$, $\sum_i D_i$ et $n\cdot\overline{C}$ (échelles calculables sans résoudre le problème).
* **Pondérations** : jamais fixées a priori ; on les fait varier (sensibilité) puisque les préférences du décideur
  historique sont inconnues.
* **Incertitude** : étudiée en perturbant les paramètres et en mesurant la stabilité des solutions (notebook 09).

## 7. Diagnostic

| Dimension | Données disponibles | Verdict |
|---|---|---|
| P | présence de port, type de lieu | **insuffisant** pour une valeur numérique par ville |
| D | type d'épisode, 2 durées chiffrées sur 7 sièges | **insuffisant** : la difficulté n'est pas mesurée de façon homogène |
| C | distances orthodromiques, géographie moderne | **partiel** : borne inférieure, sans relief ni itinéraire réel |

**Conclusion** : les données réelles ne permettent **pas** de construire une instance historique de notre modèle
sans hypothèses fortes et arbitraires. C'est pourquoi l'optimisation est menée sur des graphes **abstraits**, et
la question historique est reformulée au notebook 09.

**À l'oral** : « Avant d'optimiser, nous avons vérifié si les paramètres sont mesurables. Pour la difficulté et la
valeur des villes, ils ne le sont pas de façon homogène : inventer des notes aurait produit des résultats
illusoires. »
"""),
]

build(str(Path(__file__).resolve().parents[1] / "notebooks" / "03_Historical_Indicators.ipynb"), cells)
print("ok")
