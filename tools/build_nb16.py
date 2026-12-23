"""Génère notebooks/16_Geographical_Data_Collection_and_Exploration.ipynb (source unique, versionnable).

Prérequis : tools/fetch_geo_sources.py, tools/build_geo_metadata.py --etape sources, tools/prepare_geo_data.py,
tools/build_geo_metadata.py. Exécution : python tools/run_notebooks.py 16 (noyau neuf). Aucune donnée n'est téléchargée
par le notebook ; il lit Data/processed/geo/, Data/metadata/ et quelques fichiers bruts (sans les modifier).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nbbuild import SETUP, build  # noqa: E402

cells = [
("md", r"""
# Navigation terrestre dans l'espace d'Alexandre le Grand
## Notebook 16 — Collecte et exploration des données géographiques

*Préparer une modélisation géographique de déplacements civils dans l'espace historique d'Alexandre (334–323 av. J.-C.).*
Fedi Jouili — 2e année, groupe A — ESSAI, Université de Carthage.

> **Natures des données.** *Historique* : lieux, routes et textes antiques, avec leur période d'attestation.
> *Géographie moderne* : relief, hydrographie et climat observés ou modélisés aujourd'hui, utilisés comme
> **approximation déclarée** de l'environnement antique. *Hypothèse* : conventions de modélisation (découpage régional,
> ressources supposées). Ce notebook décrit les données ; il ne lance **aucune** optimisation et ne décrit aucun
> itinéraire historique.

**Questions.** Quelles données géographiques sont réellement disponibles, avec quelle qualité, quelle couverture
spatiale et historique, et quelles incertitudes ? La partie orientale de l'espace d'Alexandre est-elle documentée comme la
partie occidentale ? Quelles variables permettent une modélisation de recherche opérationnelle défendable ?

**Plan.** 1. Inventaire — 2. Zone d'étude — 3. Couverture historique des lieux — 4. Routes documentées —
5. Relief — 6. Hydrographie — 7. Climat — 8. Observations antiques — 9. Cohérence entre sources —
10. Cartes de disponibilité — 11. Biais et incertitudes — 12. Conclusion.
"""),
("code", SETUP + r"""
import json, warnings, zipfile
import geopandas as gpd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from src.geodata import zone as Z, harmonise as H
from src.geodata.collecte import verifier_integrite
from src.visualization import figs
warnings.filterwarnings("ignore", message=".*GeoSeries.notna.*")
GEO, META = ROOT / "Data/processed/geo", ROOT / "Data/metadata"
PHASE = "16_geo"
K = json.loads((ROOT / "results/geo/chiffres_donnees_geo.json").read_text(encoding="utf-8"))
o, e, s, n = Z.EMPRISE
terre = gpd.read_file(f"zip://{ROOT / 'Data/raw/natural_earth/ne_10m_land.zip'}").clip((o - 1, s - 1, e + 1, n + 1))
lacs = gpd.read_file(f"zip://{ROOT / 'Data/raw/natural_earth/ne_10m_lakes.zip'}").clip((o - 1, s - 1, e + 1, n + 1))
zone = {c: gpd.read_file(GEO / "zone_etude.gpkg", layer=c) for c in ("emprise", "empire_alexandre", "empire_perse", "regions")}
COUL = {"ouest": figs.PALETTE["nuit"], "centre": figs.PALETTE["vert"], "est": figs.PALETTE["brique"]}

def fond(ax, titre):
    terre.plot(ax=ax, color="#EEE9DD", edgecolor="#B8B0A0", linewidth=0.3)
    lacs.plot(ax=ax, color="#D6E4EE", linewidth=0)
    zone["empire_alexandre"].boundary.plot(ax=ax, color=figs.PALETTE["or"], linewidth=0.8, linestyle="--")
    for x in Z.LIMITES_REGIONS:
        ax.axvline(x, color="#777", linewidth=0.6, linestyle=":")
    ax.set_xlim(o, e); ax.set_ylim(s, n); ax.set_aspect(1 / np.cos(np.radians(34)))
    ax.set_xlabel("longitude (° E, WGS 84)"); ax.set_ylabel("latitude (° N)"); ax.set_title(titre)
    ax.grid(alpha=0.15)

def source(fig, texte):
    fig.text(0.005, 0.005, "Source : " + texte, ha="left", va="bottom", fontsize=7, color="#555")
print("zone d'étude", Z.EMPRISE, "; régions", Z.LIMITES_REGIONS)
"""),
("md", r"""
## 1. Inventaire des données

Sources retenues ou rejetées (`Data/metadata/sources.csv`, colonne `decision`), fichiers bruts journalisés et
contrôle d'intégrité : chaque fichier journalisé comme valide est relu et son empreinte SHA-256 recalculée.
"""),
("code", r"""
src = pd.read_csv(META / "sources.csv")
geo = src[src.lot.str.startswith("extension")]
display(geo[["source_id", "name", "license", "licence_verifiee", "decision"]].style.hide(axis="index"))
print(f"{len(src)} sources au total : {src.lot.value_counts().to_dict()}")
integ = pd.DataFrame(verifier_integrite())
print(f"Intégrité : {len(integ)} fichiers bruts journalisés ; présents {integ.present.sum()} ; "
      f"empreinte conforme {integ.sha_ok.sum()} ; non conformes {(integ.present & ~integ.sha_ok).sum()}")
log = pd.read_csv(META / "download_log.csv")
nv = log[(log.timestamp >= "2026-12-18") & (log.status == "Téléchargé et validé") & log.source_id.isin(geo.source_id)]
nv = nv.drop_duplicates("local_path")
print(f"Fichiers bruts de l'extension (pilote du 18/12 et collecte du 19/12) : {len(nv)} "
      f"({nv.size_bytes.astype(float).sum() / 1e6:.1f} Mo)")
display(nv.groupby("source_id").agg(fichiers=("local_path", "size"), mo=("size_bytes", lambda x: round(x.astype(float).sum() / 1e6, 1))))
"""),
("md", r"""
**Lecture.** Les sources rejetées le sont pour une raison écrite : redondance (SRTM, HydroLAKES, CHELSA), hors objet
(GeoNames, géographie moderne des lieux habités) ou accès par compte (ERA5 sur le Climate Data Store). Une empreinte non
conforme signalerait un fichier brut modifié après téléchargement ; il n'y en a aucune.
"""),
("md", r"""
## 2. Zone d'étude et découpage régional

L'emprise est celle du polygone « empire d'Alexandre » de l'AWMC, arrondie et étendue jusqu'à 76° E. Le découpage
**ouest** (< 40° E), **centre** (40–55° E) et **est** (≥ 55° E) est une **convention d'analyse** destinée à mesurer les
différences de documentation ; ce n'est pas une frontière antique.
"""),
("code", r"""
L = gpd.read_file(GEO / "lieux_pleiades_zone.gpkg")
fig, ax = plt.subplots(figsize=(13, 5.4))
fond(ax, "Zone d'étude : lieux Pleiades selon la compatibilité chronologique avec 334–323 av. J.-C.")
zone["empire_perse"].boundary.plot(ax=ax, color="#999", linewidth=0.5)
cats = {"compatible": figs.PALETTE["vert"], "postérieure seulement": "#8C8C8C", "antérieure seulement": figs.PALETTE["or"],
        "antérieure et postérieure (continuité non attestée)": "#C9A66B", "période inconnue": "#D0C8C0"}
for c, col in cats.items():
    d = L[(L.compat_alexandre == c) & L.precision.isin(["precise", "rough"])]
    ax.scatter(d.lon, d.lat, s=3 if c != "compatible" else 5, color=col, label=f"{c} ({len(d)})", zorder=3 if c == "compatible" else 2)
for r, x in zip(Z.REGIONS, (29.5, 47.5, 65.5)):
    ax.text(x, 45.2, r, ha="center", fontsize=10, color=COUL[r], weight="bold")
h, l = ax.get_legend_handles_labels()
ax.legend(h + [Line2D([], [], color=figs.PALETTE["or"], linestyle="--"), Line2D([], [], color="#999")],
          l + ["empire d'Alexandre (AWMC)", "empire perse (AWMC)"], loc="upper left", bbox_to_anchor=(1.01, 1.0),
          fontsize=7, markerscale=3, title="attestation (lieux localisés)", title_fontsize=7)
source(fig, "Pleiades (CC BY 3.0, extrait du 2026-12-09) ; AWMC (ODbL) ; Natural Earth (domaine public).")
figs.save(fig, PHASE, "01_zone_lieux_compatibilite", "historique", "Lieux Pleiades de la zone selon la compatibilité chronologique")
plt.show()
"""),
("md", r"""
**Interprétation.** Les lieux attestés à l'époque d'Alexandre (vert) se concentrent à l'ouest (monde égéen, Anatolie,
Levant) ; le centre et surtout l'est en comptent beaucoup moins. Cette asymétrie reflète la **documentation** (corpus
gréco-romain, intensité des recherches), pas nécessairement la densité réelle de l'habitat antique.
"""),
("md", r"""
## 3. Couverture historique des lieux

Statistiques descriptives et valeurs manquantes : précision de localisation, période d'attestation, types de lieux.
"""),
("code", r"""
t = pd.crosstab(L.region, L.compat_alexandre, margins=True, margins_name="total").reindex(["ouest", "centre", "est", "total"])
display(t)
print(f"Pleiades : {K['pleiades_non_localises_total']} lieux non localisés sur {K['pleiades_total']} "
      f"({100 * K['pleiades_non_localises_total'] / K['pleiades_total']:.1f} %) ; sans coordonnées, ils ne peuvent être "
      "attribués ni à la zone ni à une région.")
m = pd.DataFrame({"localisation approximative (%)": L.groupby("region").precision.apply(lambda x: 100 * x.isin(["rough", "related"]).mean()),
                  "période inconnue (%)": L.groupby("region").compat_alexandre.apply(lambda x: 100 * (x == "période inconnue").mean()),
                  "compatibles et précis (%)": L.groupby("region").apply(lambda d: 100 * ((d.compat_alexandre == "compatible") & (d.precision == "precise")).mean(), include_groups=False)}
                 ).reindex(list(Z.REGIONS)).round(1)
display(m)
types = L.assign(t=L.types.fillna("non renseigné").str.split(",")).explode("t")
tt = types[types.compat_alexandre == "compatible"].groupby(["t", "region"]).size().unstack(fill_value=0)
tt = tt.loc[tt.sum(axis=1).sort_values(ascending=False).index[:12]].reindex(columns=list(Z.REGIONS), fill_value=0)
fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
(t.drop(index="total").drop(columns="total").reindex(columns=list(cats)).fillna(0)
 .plot.barh(stacked=True, ax=axs[0], color=list(cats.values()), width=0.7))
axs[0].set_xlabel("nombre de lieux Pleiades"); axs[0].set_ylabel("région"); axs[0].legend(fontsize=7, title="attestation")
axs[0].set_title("Lieux par région et compatibilité chronologique")
tt.plot.barh(stacked=True, ax=axs[1], color=[COUL[r] for r in tt.columns], width=0.7)
axs[1].invert_yaxis(); axs[1].set_xlabel("nombre de lieux compatibles"); axs[1].set_ylabel("type Pleiades")
axs[1].set_title("Types des lieux compatibles (12 plus fréquents)"); axs[1].legend(title="région", fontsize=8)
source(fig, "Pleiades (featureTypes, timePeriodsKeys) ; bornes des périodes : time-periods.ttl.")
fig.tight_layout()
figs.save(fig, PHASE, "02_lieux_region_types", "historique", "Lieux par région, attestation et type")
plt.show()
"""),
("md", r"""
**Interprétation.** La période d'attestation est connue pour 95 % des lieux localisés (période inconnue : 4,9 % à
l'ouest, 3,6 % au centre, mais 17,4 % à l'est). Ce n'est pas la **proportion** de lieux compatibles et précis qui
s'effondre vers l'est (37,4 %, 27,5 %, 35,8 %), c'est leur **nombre** : 4 667, 690 et 257 pour des bandes de superficie
comparable (voir partie 11). Il manque des lieux documentés, pas la datation des lieux connus. Les points d'eau attestés
(source, puits, oasis) et les stations sont rares : l'absence d'attestation ne prouve pas l'absence de ressource, d'où
le statut « inconnu » (7) des ressources hors des villes.
"""),
("md", r"""
## 4. Routes documentées : AWMC (Barrington Atlas), Itiner-e et ORBIS

Les routes de l'AWMC portent un code de période du Barrington Atlas (A, C, H, R, L). Une route n'est rattachée à
l'époque d'Alexandre que si son code contient une période qui chevauche 334–323 av. J.-C. (classique ou hellénistique).
Itiner-e et ORBIS décrivent le réseau **romain** : ils servent de comparaison, jamais de réseau de l'époque.
"""),
("code", r"""
R = gpd.read_file(GEO / "routes_antiques.gpkg", layer="awmc_barrington")
I = gpd.read_file(GEO / "routes_antiques.gpkg", layer="itinere")
A = gpd.read_file(GEO / "routes_antiques.gpkg", layer="orbis_aretes")
k = R.groupby(["region", "compat_alexandre"]).km.sum().unstack(fill_value=0).reindex(list(Z.REGIONS), fill_value=0)
ki = I.groupby(["region", "certitude"]).km.sum().unstack(fill_value=0).reindex(list(Z.REGIONS), fill_value=0)
display(k.round(0)); display(ki.round(0))
fig = plt.figure(figsize=(12, 8.2))
ax = fig.add_axes([0.05, 0.40, 0.9, 0.58])
fond(ax, "Routes numérisées : AWMC (Barrington) selon la période, et Itiner-e (romain)")
I.plot(ax=ax, color="#C8C2B8", linewidth=0.4)
cr = {"compatible": figs.PALETTE["vert"], "postérieure seulement": figs.PALETTE["brique"], "période inconnue": figs.PALETTE["nuit"],
      "antérieure seulement": figs.PALETTE["or"]}
for c, col in cr.items():
    R[R.compat_alexandre == c].plot(ax=ax, color=col, linewidth=0.9 if c == "compatible" else 0.5)
ax.legend([Line2D([], [], color=c) for c in cr.values()] + [Line2D([], [], color="#C8C2B8")],
          [f"AWMC : {c}" for c in cr] + ["Itiner-e (romain, comparaison)"], loc="lower right", fontsize=7)
ax2 = fig.add_axes([0.08, 0.11, 0.38, 0.21])
k.reindex(columns=list(cr), fill_value=0).plot.bar(stacked=True, ax=ax2, color=list(cr.values()), legend=False, rot=0)
ax2.set_ylabel("km (géodésiques)"); ax2.set_xlabel("région"); ax2.set_title("AWMC : km par région et période", fontsize=9)
ax3 = fig.add_axes([0.56, 0.11, 0.38, 0.21])
ki.plot.bar(stacked=True, ax=ax3, color=[figs.PALETTE["vert"], figs.PALETTE["or"], "#BBB"], rot=0)
ax3.set_ylabel("km (géodésiques)"); ax3.set_xlabel("région")
ax3.set_title("Itiner-e : km par région et certitude du tracé", fontsize=9); ax3.legend(fontsize=7, title="catégorie Itiner-e", title_fontsize=7)
source(fig, "AWMC/Barrington (ODbL) ; Itiner-e v1.3 (CC BY 4.0, de Soto et al. 2025) ; longueurs géodésiques WGS 84.")
figs.save(fig, PHASE, "03_routes_periode_region", "historique", "Routes AWMC par période et Itiner-e par certitude")
plt.show()
rd = A[A["type"] == "road"]               # A.type serait le type de géométrie
print(f"ORBIS (arêtes routières touchant la zone : {len(rd)}) : vitesse implicite médiane {rd.km_par_jour.median():.1f} km/j "
      f"(min {rd.km_par_jour.min():.1f}, max {rd.km_par_jour.max():.1f}) ; sinuosité médiane {rd.sinuosite.median():.2f}")
print(A["type"].value_counts().to_dict())
"""),
("md", r"""
**Interprétation.** Le contraste est le résultat central de l'exploration : les routes numérisées couvrent l'ouest
(61 026 km), très peu le centre (1 848 km, sans période) et pas du tout l'est. Seuls 1 373 km portent un code de période
compatible avec l'époque d'Alexandre, tous à l'ouest ; 25 363 km sont seulement romains ou tardifs et 34 271 km n'ont
pas de période. Les liaisons « documentées » du pilote étaient donc surtout des routes non datées ou romaines : le
protocole confirmatoire devra distinguer ces cas. Les arêtes routières d'ORBIS donnent toutes 30,0 km/j : c'est le
**paramètre** du modèle (Scheidel 2015), pas une observation indépendante (statut 5).
"""),
("md", r"""
## 5. Relief

GMTED2010 (moyenne 30″) agrégé à 1′ ; pentes calculées sur cette grille (statut 4) ; contrôle par Copernicus GLO-90 sur
16 dalles dont 12 stratifiées et 4 ajoutées pour couvrir le centre.
"""),
("code", r"""
rel = H.lire_geotiff(GEO / "relief_gmted2010_1min.tif")
z = rel["z"]; hh, ww = z.shape
lat = rel["nord"] - (np.arange(hh) + 0.5) * rel["pas_y"]; lon = rel["ouest"] + (np.arange(ww) + 0.5) * rel["pas_x"]
dy = rel["pas_y"] * np.pi / 180 * 6371008.8; dx = dy * np.cos(np.radians(lat))[:, None]
gy = np.gradient(z, axis=0) / dy
gx = np.gradient(z, axis=1) / dx
pente = np.degrees(np.arctan(np.hypot(gx, gy)))
from src.geonet.relief import masques
mt = masques(Z.EMPRISE, 2)["terre"]
LON = np.broadcast_to(lon, z.shape)
reg = np.where(LON < Z.LIMITES_REGIONS[0], "ouest", np.where(LON < Z.LIMITES_REGIONS[1], "centre", "est"))
st = pd.DataFrame({r: pd.Series({"altitude médiane (m)": np.nanmedian(z[mt & (reg == r)]),
                                 "altitude p95 (m)": np.nanpercentile(z[mt & (reg == r)], 95),
                                 "part > 2 000 m (%)": 100 * np.mean(z[mt & (reg == r)] > 2000),
                                 "pente médiane (°)": np.nanmedian(pente[mt & (reg == r)]),
                                 "pente p95 (°)": np.nanpercentile(pente[mt & (reg == r)], 95)}) for r in Z.REGIONS}).round(1)
display(st)
fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw=dict(width_ratios=[1.7, 1]))
im = axs[0].imshow(np.where(mt, z, np.nan), extent=(o, e, s, n), cmap="terrain", vmin=-200, vmax=5000)
fond(axs[0], "Altitude (GMTED2010, mailles de 1′)")
fig.colorbar(im, ax=axs[0], shrink=0.75, label="altitude (m)")
for r in Z.REGIONS:
    v = z[mt & (reg == r)]
    axs[1].hist(v[np.isfinite(v)], bins=np.arange(-500, 6001, 100), histtype="step", density=True, color=COUL[r], label=r, linewidth=1.3)
axs[1].set_xlabel("altitude (m)"); axs[1].set_ylabel("densité"); axs[1].set_title("Distribution des altitudes par région"); axs[1].legend()
source(fig, "GMTED2010 (USGS, moyenne 30″ agrégée à 1′) ; terres émergées Natural Earth 1:10 m.")
fig.tight_layout()
figs.save(fig, PHASE, "04_relief_altitudes", "géographie moderne (observée)", "Altitude et distribution par région")
plt.show()
"""),
("code", r"""
M = pd.read_csv(GEO / "mnt_gmted_vs_copernicus.csv")
display(M[["dalle", "region", "ecart_type_relief", "biais_m", "mae_m", "rmse_m", "p95_abs_m", "correlation", "alt_max_copernicus_3s", "alt_max_gmted_30s"]].round(2))
fig, axs = plt.subplots(1, 2, figsize=(11, 4))
axs[0].scatter(M.ecart_type_relief, M.rmse_m, color=[COUL[r] for r in M.region])
axs[0].set_xlabel("écart type de l'altitude dans la dalle (m, Copernicus 30″)"); axs[0].set_ylabel("RMSE GMTED − Copernicus (m)")
axs[0].set_title("Erreur du MNT selon le relief")
axs[0].legend(handles=[Line2D([], [], marker="o", linestyle="", color=c, label=r) for r, c in COUL.items()], fontsize=8)
axs[1].scatter(M.alt_max_copernicus_3s, M.alt_max_copernicus_3s - M.alt_max_gmted_30s, color=[COUL[r] for r in M.region])
axs[1].set_xlabel("altitude maximale de la dalle, Copernicus 3″ (m)"); axs[1].set_ylabel("sous-estimation par GMTED 30″ (m)")
axs[1].set_title("Lissage des sommets par la moyenne de 30″")
source(fig, "Copernicus DEM GLO-90 (© DLR e.V. 2010-2014 et © Airbus Defence and Space GmbH 2014-2018, Copernicus) ; GMTED2010.")
fig.tight_layout()
figs.save(fig, PHASE, "05_mnt_controle_copernicus", "géographie moderne (observée)", "Contrôle de GMTED2010 par Copernicus GLO-90")
plt.show()
"""),
("md", r"""
**Interprétation.** Le centre (Zagros, plateau iranien) et l'est (Hindou Kouch) sont plus élevés : 10,1 % et 15,5 % de
leurs terres dépassent 2 000 m, contre 0,7 % à l'ouest ; leurs reliefs forts sont plus pentus (95e centile : 8,4° et
10,4° contre 6,5°), mais la pente médiane est partout voisine de 0,5° (plaines, plateaux, déserts). Le relief y pèse
donc surtout sur certains passages et sur la fermeture saisonnière des cols. Les pentes calculées sur des mailles de 1′
sont elles-mêmes lissées. L'erreur de GMTED2010 croît avec le relief (RMSE de 1 à 14 m à 30″) et la moyenne de 30″
abaisse le point le plus haut des dalles contrôlées de 12 à 307 m (médiane 124 m). L’altitude d’un col peut être
**sous-estimée**. Le lissage local au 90e centile atteint 461 m au centre dans une dalle, ce qui justifie de traiter le seuil de col (ALT_COL) en analyse de sensibilité.
"""),
("md", r"""
## 6. Hydrographie

HydroRIVERS (tronçons de débit moyen modélisé ≥ 1 m³/s) et Natural Earth (grands fleuves). Hydrographie **moderne** :
la proximité d'un fleuve n'est jamais comptée comme une eau potable garantie.
"""),
("code", r"""
HR = gpd.read_file(GEO / "hydrographie_hydrorivers.gpkg")
ne = gpd.read_file(f"zip://{ROOT / 'Data/raw/natural_earth/ne_10m_rivers_lake_centerlines.zip'}").clip((o, s, e, n))
ne = ne[ne.featurecla.str.startswith("River")]
ne["km"] = [H.geod_km(g) for g in ne.geometry]; ne["region"] = [Z.region(g.centroid.x) for g in ne.geometry]
cmp = pd.DataFrame({"HydroRIVERS ≥ 1 m³/s (km)": HR.groupby("region").LENGTH_KM.sum(),
                    "HydroRIVERS ≥ 100 m³/s (km)": HR[HR.DIS_AV_CMS >= 100].groupby("region").LENGTH_KM.sum(),
                    "Natural Earth, rang ≤ 5 (km)": ne[ne.scalerank <= 5].groupby("region").km.sum(),
                    "Natural Earth, tous (km)": ne.groupby("region").km.sum()}).reindex(list(Z.REGIONS)).round(0)
display(cmp)
fig, ax = plt.subplots(figsize=(11, 5.4))
fond(ax, "Cours d'eau modernes : HydroRIVERS selon le débit moyen modélisé")
for (a, b), w, col in (((1, 10), 0.2, "#9DB9CF"), ((10, 100), 0.6, "#4F84AE"), ((100, 1e9), 1.4, "#1F4E79")):
    HR[(HR.DIS_AV_CMS >= a) & (HR.DIS_AV_CMS < b)].plot(ax=ax, color=col, linewidth=w)
ax.legend([Line2D([], [], color=c, linewidth=w) for c, w in (("#9DB9CF", 1), ("#4F84AE", 1.5), ("#1F4E79", 2.5))],
          ["1–10 m³/s", "10–100 m³/s", "≥ 100 m³/s"], title="débit moyen", loc="lower left", fontsize=8)
source(fig, "HydroRIVERS v1.0 (Lehner et Grill 2013), débits modélisés 1971–2000 ; Natural Earth.")
figs.save(fig, PHASE, "06_hydrographie_debits", "géographie moderne (modélisée)", "Cours d'eau HydroRIVERS par débit")
plt.show()
"""),
("md", r"""
**Interprétation.** Contrairement aux données historiques, l'hydrographie moderne ne présente pas de biais ouest–est :
Natural Earth et HydroRIVERS donnent la même hiérarchie (l'est, avec l'Indus et ses affluents et l'Amou-Daria, a le
plus de kilomètres de cours d'eau). HydroRIVERS apporte surtout le **débit**, absent de Natural Earth, et un réseau huit
à douze fois plus détaillé en longueur. Il ne dit rien des lits antiques (les fleuves de Mésopotamie ont changé de
cours), ni de la potabilité, ni de l'accès.
"""),
("md", r"""
## 7. Climat (moderne, approximation déclarée)

NASA POWER (2001–2025, grille de 2°, neige comprise) et WorldClim 2.1 (1970–2000, 10′, moyenné dans la maille POWER).
"""),
("code", r"""
P = pd.read_parquet(GEO / "climat_power_grille.parquet")
W = pd.read_parquet(GEO / "climat_worldclim_points.parquet")
P["region"] = [Z.region(x) for x in P.lon]
fig, axs = plt.subplots(2, 3, figsize=(14, 6.2))
for j, (var, lab, cmap, vmin, vmax) in enumerate((("T2M", "température moyenne (°C)", "RdYlBu_r", -15, 38),
                                                 ("PRECTOTCORR", "précipitations (mm/jour)", "YlGnBu", 0, 5),
                                                 ("PRECSNOLAND", "chute de neige (mm/jour)", "PuBu", 0, 2))):
    for i, mois in enumerate((1, 7)):
        ax = axs[i, j]; d = P[(P.variable == var) & (P.mois == mois)]
        fond(ax, f"{lab} — {'janvier' if mois == 1 else 'juillet'}")
        sc = ax.scatter(d.lon, d.lat, c=d.valeur, cmap=cmap, vmin=vmin, vmax=vmax, s=36, marker="s", zorder=3)
        fig.colorbar(sc, ax=ax, shrink=0.8); ax.set_xlabel(""); ax.set_ylabel("")
source(fig, "NASA POWER, climatologie MERRA-2 2001–2025 (grille de 2°, un point par maille) — climat moderne.")
fig.tight_layout()
figs.save(fig, PHASE, "07_climat_power_janvier_juillet", "géographie moderne (réanalyse)", "Climat POWER en janvier et juillet")
plt.show()
"""),
("code", r"""
cyc = P.groupby(["region", "variable", "mois"]).valeur.median().unstack("variable")
fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
for ax, (var, lab) in zip(axs, (("T2M", "°C"), ("PRECTOTCORR", "mm/jour"), ("PRECSNOLAND", "mm/jour"))):
    for r in Z.REGIONS:
        ax.plot(range(1, 13), cyc.loc[r, var], marker="o", color=COUL[r], label=r)
    ax.set_xticks(range(1, 13)); ax.set_xlabel("mois"); ax.set_ylabel(lab); ax.set_title(f"{var} : médiane régionale")
axs[0].legend()
source(fig, "NASA POWER 2001–2025 ; médiane des points de chaque région.")
fig.tight_layout()
figs.save(fig, PHASE, "08_climat_cycles_regionaux", "géographie moderne (réanalyse)", "Saisonnalité par région")
plt.show()
wt = W.pivot_table(index=["lat", "lon", "mois"], columns="variable", values="valeur")
pt = P.pivot_table(index=["lat", "lon", "mois"], columns="variable", values="valeur")
c = pt.join(wt, how="inner").dropna(subset=["T2M", "tmin", "tmax", "PRECTOTCORR", "prec"])
c["wc_tmoy"] = (c.tmin + c.tmax) / 2; c["power_mm_mois"] = c.PRECTOTCORR * 30.4
fig, axs = plt.subplots(1, 2, figsize=(11, 4.3))
axs[0].scatter(c.wc_tmoy, c.T2M, s=3, alpha=0.35, color=figs.PALETTE["nuit"]); lim = (-25, 40); axs[0].plot(lim, lim, color=figs.PALETTE["brique"])
axs[0].set_xlabel("WorldClim 1970–2000 : (tmin + tmax)/2 (°C)"); axs[0].set_ylabel("POWER 2001–2025 : T2M (°C)")
axs[0].set_title(f"Température : r = {c.wc_tmoy.corr(c.T2M):.3f}, écart moyen {(c.T2M - c.wc_tmoy).mean():+.2f} °C")
axs[1].scatter(c.prec, c.power_mm_mois, s=3, alpha=0.35, color=figs.PALETTE["vert"]); axs[1].plot((0, 300), (0, 300), color=figs.PALETTE["brique"])
axs[1].set_xlabel("WorldClim : précipitations (mm/mois)"); axs[1].set_ylabel("POWER : précipitations × 30,4 (mm/mois)")
axs[1].set_title(f"Précipitations : r = {c.prec.corr(c.power_mm_mois):.3f}")
source(fig, "NASA POWER ; WorldClim 2.1 (Fick et Hijmans 2017), moyenne des mailles de 10′ dans la maille POWER.")
fig.tight_layout()
figs.save(fig, PHASE, "09_climat_power_vs_worldclim", "géographie moderne (comparaison)", "Accord POWER – WorldClim")
plt.show()
"""),
("md", r"""
**Interprétation.** Les deux climatologies modernes concordent fortement à l'échelle de la maille ; l'écart moyen de
température (POWER plus chaud) est cohérent avec le décalage des périodes (2001–2025 contre 1970–2000) mais mélange aussi
des différences de méthode. L'est et le centre combinent des étés très chauds et secs en plaine et des hivers enneigés en
altitude : ce sont précisément les régions les moins documentées. Aucun de ces jeux ne décrit le climat de 334–323 av.
J.-C. ; les synthèses paléoclimatiques (Finné et al. 2011) ne donnent pas de normales mensuelles utilisables.
"""),
("md", r"""
## 8. Observations antiques : unités, distances, durées, relais

Chaque extrait est cherché mot pour mot dans la traduction téléchargée et dans le texte grec. Conversion du stade :
600 pieds de 295,7 à 333 mm (Smith 1890), soit **177,4 à 199,8 m** ; aucune conversion du schène d'Isidore (unité variable).
"""),
("code", r"""
O = pd.read_csv(GEO / "observations_antiques.csv")
display(O[["obs_id", "citation", "type", "valeur", "relation", "usage", "extrait_verifie", "extrait_grc_verifie"]].style.hide(axis="index"))
st_km = (600 * 0.2957 / 1000, 600 * 0.333 / 1000)
ref = pd.DataFrame([
    ("Hérodote 5.53 : 150 stades par jour (Route royale)", 150 * st_km[0], 150 * st_km[1], "source antique (antérieure)"),
    ("Hérodote 4.101 : 200 stades par journée de marche", 200 * st_km[0], 200 * st_km[1], "source antique (antérieure)"),
    ("ORBIS : porteur ou mulet lourdement chargé", 20, 20, "littérature (romain, modèle)"),
    ("ORBIS : marcheur, bête de somme, caravane de chameaux", 30, 30, "littérature (romain, modèle)"),
    ("Pilote : Tobler × κ = 0,75 × 7 h, terrain plat", 6 * np.exp(-3.5 * 0.05) * 0.75 * 7, 6 * np.exp(-3.5 * 0.05) * 0.75 * 7, "hypothèse du pilote"),
    ("Pilote : plage de sensibilité κ ∈ [0,6 ; 0,9], H ∈ [6 ; 8] h", 6 * np.exp(-0.175) * 0.6 * 6, 6 * np.exp(-0.175) * 0.9 * 8, "hypothèse du pilote"),
], columns=["référence", "km_min", "km_max", "nature"])
display(ref.round(1))
fig, ax = plt.subplots(figsize=(10, 3.6))
cn = {"source antique (antérieure)": figs.PALETTE["or"], "littérature (romain, modèle)": figs.PALETTE["nuit"], "hypothèse du pilote": figs.PALETTE["vert"]}
for i, r in enumerate(ref.itertuples()):
    if r.km_max - r.km_min > 0.05:
        ax.plot([r.km_min, r.km_max], [i, i], color=cn[r.nature], linewidth=6, solid_capstyle="butt")
        ax.plot([r.km_min, r.km_max], [i, i], "|", color="k", markersize=10)
    else:
        ax.plot([r.km_min], [i], "D", color=cn[r.nature], markersize=8)
ax.set_yticks(range(len(ref))); ax.set_yticklabels(ref.référence, fontsize=8); ax.invert_yaxis()
ax.set_xlabel("distance parcourue par jour (km)"); ax.set_title("Ordres de grandeur de la journée de déplacement civil")
ax.legend(handles=[Patch(color=c, label=k) for k, c in cn.items()], fontsize=8, loc="upper left",
          bbox_to_anchor=(1.01, 1.0), title="nature (barre : intervalle ; losange : valeur)", title_fontsize=7)
source(fig, "Hérodote (trad. Godley, TEI Perseus) ; Smith (1890) pour le stade ; Scheidel (2015) pour ORBIS ; pilote (results/geo/pilote).")
fig.tight_layout()
figs.save(fig, PHASE, "10_journee_de_marche", "historique et littérature", "Ordres de grandeur de la journée de déplacement")
plt.show()
"""),
("md", r"""
**Interprétation.** Les ordres de grandeur se recoupent : 27 à 40 km par jour selon les conventions d'Hérodote (avec un
stade de 177 à 200 m), 20 à 30 km par jour selon la charge dans ORBIS, 26 km par jour dans l'hypothèse centrale du
pilote. Hérodote 5.53 calcule lui-même la durée (150 stades par jour) : c'est une **convention**, pas une mesure de
voyage, et elle ne sert qu'à la validation. Hérodote 1.72 (cinq jours pour traverser l'Anatolie) est invraisemblable à
la lettre et reste un élément de contexte. L'intervalle de stade du pilote (157–192 m), non sourcé, est remplacé par
celui de Smith (1890).
"""),
("md", r"""
## 9. Cohérence entre sources

(a) Les lieux attestés sont-ils desservis par les routes numérisées ? (b) Les routes AWMC recoupent-elles le réseau
Itiner-e, numérisé indépendamment ? Distances calculées en projection équidistante azimutale centrée sur la zone.
"""),
("code", r"""
from shapely import STRtree
crs_m = "+proj=aeqd +lat_0=34 +lon_0=47 +datum=WGS84 +units=m"
Lm = L[(L.compat_alexandre == "compatible") & (L.precision == "precise")].to_crs(crs_m)
Rm, Im = R.to_crs(crs_m), I.to_crs(crs_m)
arbre = STRtree(Rm.geometry.values)
_, dist = arbre.query_nearest(Lm.geometry.values, return_distance=True, all_matches=False)
Lm["d_route_km"] = dist / 1000
pts = Rm.geometry.segmentize(2000).get_coordinates(index_parts=False)
pts = gpd.GeoDataFrame(pts, geometry=gpd.points_from_xy(pts.x, pts.y), crs=crs_m).join(Rm[["region", "compat_alexandre"]])
_, d2 = STRtree(Im.geometry.values).query_nearest(pts.geometry.values, return_distance=True, all_matches=False)
pts["d_itinere_km"] = d2 / 1000
co = pd.DataFrame({"lieux compatibles et précis": Lm.groupby("region").size(),
                   "à ≤ 5 km d'une route AWMC (%)": Lm.groupby("region").d_route_km.apply(lambda x: 100 * (x <= 5).mean()),
                   "distance médiane à une route (km)": Lm.groupby("region").d_route_km.median(),
                   "points de route AWMC à ≤ 2 km d'Itiner-e (%)": pts.groupby("region").d_itinere_km.apply(lambda x: 100 * (x <= 2).mean())}
                  ).reindex(list(Z.REGIONS)).round(1)
display(co)
fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
for r in Z.REGIONS:
    x = np.sort(Lm[Lm.region == r].d_route_km.values)
    if len(x): axs[0].plot(x, np.arange(1, len(x) + 1) / len(x), color=COUL[r], label=f"{r} ({len(x)})")
axs[0].set_xscale("symlog", linthresh=1); axs[0].set_xlabel("distance à la route AWMC la plus proche (km)")
axs[0].set_ylabel("part cumulée des lieux"); axs[0].set_title("Desserte des lieux compatibles"); axs[0].legend(fontsize=8)
w = pts[pts.region == "ouest"]
axs[1].hist(np.clip(w.d_itinere_km, 0, 30), bins=60, color=figs.PALETTE["nuit"])
axs[1].set_xlabel("distance d'un point de route AWMC à Itiner-e (km, tronqué à 30)"); axs[1].set_ylabel("points (tous les 2 km)")
axs[1].set_title("Recoupement AWMC – Itiner-e (ouest)")
source(fig, "Pleiades ; AWMC ; Itiner-e ; projection équidistante azimutale (34° N, 47° E).")
fig.tight_layout()
figs.save(fig, PHASE, "11_coherence_sources", "historique (cohérence)", "Desserte des lieux et recoupement des réseaux")
plt.show()
"""),
("md", r"""
**Interprétation.** Même à l'ouest, seul un tiers des lieux compatibles (33,5 %) est à moins de 5 km d'une route AWMC
(distance médiane 16 km) : les routes numérisées ne desservent pas directement la plupart des lieux, d'où les
raccordements du pilote. Au centre, 3,5 % (médiane 225 km) ; à l'est, aucun (médiane 1 544 km). À l'ouest, 77 % des
points des routes AWMC sont à moins de 2 km d'une route Itiner-e : deux numérisations largement concordantes, mais pas
indépendantes (toutes deux s'appuient en partie sur le Barrington Atlas). Au centre et à l'est, les liaisons seront
**hypothétiques** (corridors de moindre coût), ce qui doit être dit dans tout résultat.
"""),
("md", r"""
## 10. Cartes de disponibilité des données

Pour chaque maille de 2° × 2° : lieux pouvant servir de nœuds (habitats, villes, stations, points d'eau ; les mers,
fleuves et régions de Pleiades sont exclus), kilomètres de routes AWMC (toutes périodes et compatibles), points d'eau
attestés. Le relief et le climat moderne sont disponibles partout (non cartographiés ici).
"""),
("code", r"""
def maille(lon, lat):
    return (np.floor((lon - o) / 2).astype(int), np.floor((lat - s) / 2).astype(int))
nx, ny = int((e - o) / 2), int((n - s) / 2)
def grille_compte(lon, lat, poids=None):
    g = np.zeros((ny, nx)); ix, iy = maille(np.asarray(lon), np.asarray(lat)); ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    np.add.at(g, (iy[ok], ix[ok]), 1 if poids is None else np.asarray(poids)[ok]); return g
from src.geonet.reseau import TYPES_HABITAT        # types retenus comme nœuds du réseau (pilote)
Lc = L[(L.compat_alexandre == "compatible") & (L.precision == "precise")]
Lh = Lc[Lc.types.fillna("").map(lambda x: bool(set(x.split(",")) & set(TYPES_HABITAT)))]
seg = R.copy(); seg["geometry"] = seg.geometry.segmentize(0.05)
pp = seg.geometry.get_coordinates(index_parts=False).join(seg[["compat_alexandre"]])
eau = L[L.types.fillna("").str.contains("spring|well|oasis") & (L.compat_alexandre == "compatible")]
G = {"habitats, villes, stations, points d'eau compatibles et précis": grille_compte(Lh.lon, Lh.lat),
     "routes AWMC, toutes périodes (km ≈)": grille_compte(pp.x, pp.y) * 5.5,
     "routes AWMC compatibles (km ≈)": grille_compte(pp[pp.compat_alexandre == "compatible"].x, pp[pp.compat_alexandre == "compatible"].y) * 5.5,
     "points d'eau attestés compatibles": grille_compte(eau.lon, eau.lat)}
fig, axs = plt.subplots(2, 2, figsize=(14, 7.2))
for ax, (titre, g) in zip(axs.ravel(), G.items()):
    fond(ax, titre)
    im = ax.imshow(np.where(g > 0, g, np.nan)[::-1], extent=(o, e, s, n), cmap="viridis", alpha=0.85, zorder=3)
    fig.colorbar(im, ax=ax, shrink=0.8, label="par maille de 2°")
source(fig, "Pleiades ; AWMC (longueurs approchées par échantillonnage tous les 0,05°, ≈ 5,5 km) ; mailles de 2° × 2°.")
fig.tight_layout()
figs.save(fig, PHASE, "12_cartes_disponibilite", "historique (disponibilité)", "Disponibilité des données par maille de 2°")
plt.show()
dispo = pd.read_csv(META / "geographical_data_availability.csv")
display(dispo[["variable", "definition", "source_existante", "taux_valeurs_manquantes", "statut", "priorite"]].style.hide(axis="index"))
"""),
("md", r"""
**Interprétation.** La disponibilité est maximale en mer Égée, en Anatolie occidentale et au Levant ; elle s'effondre à
l'est de l'Euphrate pour les routes et devient ponctuelle pour les lieux. Les variables physiques modernes (relief,
climat, fleuves) sont, elles, homogènes : le déséquilibre est **historique et documentaire**, pas physique.
"""),
("md", r"""
## 11. Biais et incertitudes

Registre des incertitudes (`Data/metadata/uncertainty_register.csv`) : un statut (1 attestée … 7 inconnue) et un type
(mesure, historique, géographique, modèle) par donnée ; aucune borne n'est inventée pour une donnée inconnue.
"""),
("code", r"""
U = pd.read_csv(META / "uncertainty_register.csv")
display(U[["id", "donnee", "statut", "statut_libelle", "type_incertitude", "quantification", "traitement"]].style.hide(axis="index"))
b = pd.DataFrame({
    "lieux compatibles et précis": Lc.groupby("region").size(),
    "routes AWMC (km)": R.groupby("region").km.sum(),
    "routes AWMC compatibles (km)": R[R.compat_alexandre == "compatible"].groupby("region").km.sum(),
    "routes Itiner-e (km)": I.groupby("region").km.sum(),
    "HydroRIVERS ≥ 1 m³/s (km)": HR.groupby("region").LENGTH_KM.sum(),
    "points climat POWER": P.drop_duplicates(["lat", "lon"]).groupby("region").size(),
}).reindex(list(Z.REGIONS)).fillna(0).round(0)
surf = {r: zone["regions"].set_index("region").to_crs(crs_m).area[r] / 1e6 for r in Z.REGIONS}
b["superficie de la bande (km²)"] = pd.Series(surf).round(-3)
display(b)
"""),
("md", r"""
**Biais identifiés.** (1) **Biais de documentation ouest–est** : lieux, routes et observations proviennent surtout du
corpus gréco-romain ; à l'est, les données historiques manquent alors que les données physiques sont complètes. (2)
**Biais chronologique** : la plupart des routes datées sont romaines (postérieures de trois à cinq siècles). (3)
**Biais de source moderne** : relief, fleuves et climat décrivent la Terre actuelle. (4) **Biais de sélection des
textes** : les distances et durées viennent d'auteurs antérieurs (Hérodote, Xénophon) ou postérieurs (Strabon, Pline,
Isidore) ; aucune n'est un relevé de voyage civil de 334–323.
"""),
("md", r"""
## 12. Conclusion sur l'exploitabilité

- **Exploitables** : relief (GMTED2010, contrôlé), hydrographie (HydroRIVERS, homogène), climat moderne (POWER avec la
  neige, WorldClim à 10′), lieux Pleiades datés par période, routes AWMC avec leur code de période, observations antiques
  vérifiées (unités, Route royale), paramètres de littérature (ORBIS) pour les plages de sensibilité.
- **Insuffisantes** : routes datées de l'époque hors de l'ouest ; points d'eau et ravitaillement attestés ; charge
  transportable ; sécurité et accès ; climat antique au pas mensuel.
- **Conséquence pour la modélisation** : des scénarios civils sont défendables à l'ouest et sur la Route royale
  (validation par Hérodote), avec des liaisons explicitement classées ; à l'est, seuls des scénarios exploratoires sont
  possibles, sur des corridors hypothétiques, avec Isidore de Charax comme repère postérieur. Le rapport de faisabilité
  (`results/geo/faisabilite_geo.md`) détaille la matrice données → modèles.
"""),
]
build(str(Path(__file__).resolve().parents[1] / "notebooks" / "16_Geographical_Data_Collection_and_Exploration.ipynb"), cells)
print("ok")
