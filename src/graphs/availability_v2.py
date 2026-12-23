"""Matrice de testabilité v2 : révision condition par condition (2026-12-12).

La v1 (src/graphs/availability.py → Data/processed/availability_matrix.csv) est CONSERVÉE telle quelle pour la
traçabilité ; la v2 la complète, elle ne la réécrit pas.

Entrées (toutes vérifiées ; aucune valeur inventée) :
- K : Data/metadata/verified_segment_observations.csv     Arrien, repérages vérifiés de DM2
- X : Data/metadata/verified_cross_source_observations.csv Diodore et Plutarque, DM2
- O : Data/processed/historical_observations.csv            8 observations curées
- A : Data/metadata/verified_event_observations.csv        révision : Arrien, Diodore, Quinte-Curce, Plutarque, Justin,
                                                             Strabon, Pline, Hérodote, Xénophon (extraits vérifiés)
- Data/metadata/source_comparisons.csv, documented_decisions.csv, army_divisions.csv
- géographie historique : routes de l'AWMC (Data/raw/awmc), relations « route_next » de Pleiades
  (Data/raw/pleiades_gis_data.zip), emprise de l'empire perse (Data/processed/territories.geojson)
- résultats d'E2 : results/v2/e2/analysis/summary.json (conditions C-A à C-D ; protocole gelé, NON modifié)

Sorties (Data/processed/) :
- unified_observations.csv        toutes les observations, une ligne chacune (doublons signalés, non recomptés)
- availability_matrix_v2.csv      une ligne par condition : statut v2, nature, indicateurs, rôle, avant/après
- availability_components_v2.csv  composantes de chaque condition : information nécessaire, disponible, manquante
- segment_coverage_v2.csv         C-seg segment par segment
- event_coverage_v2.csv           indicateurs de D et de P épisode par épisode
- method_requirements.csv         conditions exigées par chaque méthode du projet
- availability_v2_summary.json    indicateurs calculés (tableau de bord, Neo4j, tests)

Règles :
- une absence de mention est « non documenté », jamais zéro ni preuve d'inexistence ;
- aucun score global : chaque indicateur a son propre dénominateur, justifié ;
- l'indépendance des sources se compte par traditions, et n'est dite « établie » que si elle peut l'être ;
- aucune valeur n'est attribuée à une ville pour la classer ; aucun itinéraire alternatif n'est construit ; une
  route documentée ailleurs (Hérodote, Xénophon, AWMC, Pleiades) reste un indicateur indirect, jamais une route
  attestée pour l'armée d'Alexandre.
"""
from __future__ import annotations

import io
import json
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
META, PROC, RAW = ROOT / "Data" / "metadata", ROOT / "Data" / "processed", ROOT / "Data" / "raw"
E2_SUMMARY = ROOT / "results" / "v2" / "e2" / "analysis" / "summary.json"

STATUTS = ("Documenté", "Partiellement documenté", "Incertain", "Contradictoire", "Non documenté",
           "Non identifiable", "Hypothèse non vérifiable")
NATURES = ("donnée observable", "indicateur indirect", "paramètre latent", "hypothèse mathématique",
           "hypothèse statistique")
ROLES = ("strictement nécessaire", "suffisante", "utile mais non indispensable", "spécifique à une méthode",
         "hypothèse simplificatrice")
CODES = ["G", "C-seg", "C-alt", "C-unit", "D", "P", "B", "X", "K", "U", "H1", "W"]

# Traditions : l'indépendance n'est « établie » qu'entre Arrien (Ptolémée, Aristobule, nommés dans sa préface) et la
# vulgate (Clitarque, cité par Quinte-Curce 9.8.15), et pour Hérodote et Xénophon, antérieurs à la campagne.
# Plutarque, Strabon et les distances des bématistes (transmises par Ératosthène, Strabon et Pline) combinent des
# sources qu'ils ne nomment pas toujours : traditions distinctes, indépendance NON établie.
TRAD_ARR, TRAD_VUL = "Arrien (Ptolémée, Aristobule)", "vulgate (Diodore, Quinte-Curce, Justin)"
TRAD_PLU = "Plutarque (sources multiples)"
INDEP_ETABLIE = {TRAD_ARR, TRAD_VUL, "Hérodote (Ve s. av. J.-C., avant la campagne)",
                 "Xénophon (armée de Cyrus le Jeune, 401 av. J.-C.)"}

# Portée → conditions pour les jeux K, X, O (le jeu A porte ses conditions, attribuées à la lecture).
PORTEE_COND = {"segment_complet": "C-seg", "trajet_partiel": "C-seg", "sejour": "H1", "pertes_propres": "D",
               "pertes_ennemies": "D", "duree_evenement": "D", "butin": "P", "divergence": "X", "conteste": "X",
               "expedition_annexe": "U", "dimension_locale": ""}
# Doublons entre jeux (même passage, même valeur) : la ligne de droite fait foi, la ligne de gauche n'est pas recomptée.
DOUBLONS = {
    "X001": ("O02", "Diod. XVII.46, Tyr, 7 mois : même passage"),
    "X002": ("O08", "Diod. XVII.48, Gaza, 2 mois : même passage"),
    "X018": ("O01", "Plutarque, Tyr, 7 mois : même passage (Plut. Alex. 24)"),
    "X013": ("A090", "Diod. XVII.110, 4 jours jusqu'à Sambana : même passage ; rattachement révisé, la marche suit "
                     "la mutinerie (Diod. XVII.109 puis 110), donc E24->E25 et non E23->E24"),
    "X014": ("A091", "Diod. XVII.110, 7 jours à Sambana : même passage ; même révision du rattachement"),
    "X021": ("A088", "Plutarque, 7 jours en Carmanie : même passage (Plut. Alex. 67)"),
}
# Observations INDIRECTES (autres voyages, distances géographiques) : jamais comptées comme un coût observé de l'armée.
INDIRECTES = {"A098": "distance géographique (largeur de la Perside), pas l'itinéraire suivi",
              "A102": "vitesse de messagers à dromadaire, pas de l'armée",
              "A125": "distance d'Hérodote (Ve s.), même route qu'Arrien 1.17 seulement par hypothèse"}
TRAD_INDIRECTES = {"Hérodote (Ve s. av. J.-C., avant la campagne)", "Xénophon (armée de Cyrus le Jeune, 401 av. J.-C.)"}

# Vitesses documentées (stades par jour), calculées à partir des valeurs des observations citées (contrôlées ci-dessous).
VITESSES = [  # (obs, min, max, contexte, nature)
    ("A079", 40, 40, "descente du fleuve (Quinte-Curce 9.3)", "observée (environ)"),
    ("A124", 150, 150, "Route royale, convention d'Hérodote (« if »)", "hypothèse de l'auteur"),
    ("A100", 200, 600, "Gédrosie, étapes surtout de nuit (Strabon 15.2.6)", "observée (fourchette)"),
    ("K0071", 300, 300, "marche forcée vers Artacoana, 600 stades en 2 jours (Arrien 3.25)", "observée"),
    ("A112", 300, 300, "poursuite de Darius, 3 300 stades en 11 jours (Plutarque 42)", "observée"),
    ("K0083", 500, 500, "vers Maracanda, 1 500 stades en 3 jours (Arrien 4.6)", "observée"),
    ("A110", 600, 600, "navigation sur l'Indus, au moins 600 stades par jour (Pline 6.60)", "observée (au moins)"),
]


# ------------------------------------------------------------------------------------------------------ chargement
def events_and_segments():
    ev = pd.read_csv(META / "curated_events_arrian.csv")
    segs = [f"{a}->{b}" for a, b in zip(ev.event_id, ev.event_id[1:])]
    return ev, segs


def parse_cible(cible: str, segs: list[str]) -> tuple[list[str], list[str]]:
    """Segments narratifs et épisodes visés par une cible (« E06->E07 (…) », « E14;E16 », « E23 »)."""
    c = str(cible).replace("→", "->")
    found_segs = [s for s in re.findall(r"E\d\d->E\d\d", c) if s in segs]
    rest = re.sub(r"E\d\d->E\d\d", " ", c)
    found_ev = [] if found_segs else re.findall(r"\bE\d\d\b", rest)
    return found_segs, found_ev


def _qualif_k(valeur: str, attribution: str) -> str:
    v, a = str(valeur).lower(), str(attribution).lower()
    for q in ("environ", "au moins", "plus de", "moins de"):
        if q in v:
            return q
    return "rapporté" if ("said" in a or "«" in a or "rapporté" in a) else "exact"


def unified_observations() -> pd.DataFrame:
    ev, segs = events_and_segments()
    rows = []
    k = pd.read_csv(META / "verified_segment_observations.csv")
    for r in k.itertuples():
        if r.portee in ("doublon", "hors_sujet", "hors_corpus"):
            continue
        cond = PORTEE_COND.get(r.portee, "")
        if cond == "C-seg" and "stades ; jours" in str(r.unite):
            cond = "C-seg;C-unit"                       # distance ET durée : une vitesse
        rows.append(dict(obs_id=r.cand_id, jeu="K (Arrien, DM2)", auteur="Arrien", tradition=TRAD_ARR,
                         citation=r.citation, portee=r.portee, conditions=cond, cible=r.cible, valeur=r.valeur,
                         unite=r.unite, qualificatif=_qualif_k(r.valeur, r.attribution), repere=r.repere,
                         remarque=r.remarque))
    x = pd.read_csv(META / "verified_cross_source_observations.csv")
    for r in x.itertuples():
        if r.portee in ("hors_sujet", "doublon"):
            continue
        diod = str(r.document).startswith("diodore")
        rows.append(dict(obs_id=r.xid, jeu="X (Diodore, Plutarque, DM2)",
                         auteur="Diodore de Sicile" if diod else "Plutarque", tradition=TRAD_VUL if diod else TRAD_PLU,
                         citation=r.citation, portee=r.portee, conditions=PORTEE_COND.get(r.portee, ""),
                         cible=r.cible, valeur=r.valeur, unite="", qualificatif="exact", repere=r.repere,
                         remarque=r.remarque))
    o = pd.read_csv(PROC / "historical_observations.csv")
    auteur_o = {"arrian_gutenberg": ("Arrien", TRAD_ARR), "diodorus_thayer": ("Diodore de Sicile", TRAD_VUL),
                "plutarch_perseus": ("Plutarque", TRAD_PLU)}
    for r in o.itertuples():
        siege = "durée du siège" in str(r.observation_type)
        a, t = auteur_o[r.text_source_id]
        rows.append(dict(obs_id=r.obs_id, jeu="O (observations curées)", auteur=a, tradition=t, citation=r.citation,
                         portee="duree_evenement" if siege else "chronologie", conditions="D" if siege else "",
                         cible=r.event_id, valeur=r.value, unite=r.unit, qualificatif="exact",
                         repere=r.evidence_phrase, remarque=r.notes if isinstance(r.notes, str) else ""))
    a = pd.read_csv(META / "verified_event_observations.csv")
    for r in a.itertuples():
        rows.append(dict(obs_id=r.oid, jeu="A (révision 2026-12-12)", auteur=r.auteur, tradition=r.tradition,
                         citation=r.citation, portee=r.portee, conditions=r.conditions, cible=r.cible,
                         valeur=r.valeur, unite=r.unite, qualificatif=r.qualificatif, repere=r.repere,
                         remarque=r.remarque if isinstance(r.remarque, str) else ""))
    df = pd.DataFrame(rows)
    df["conditions"] = df.conditions.fillna("")
    parsed = [parse_cible(c, segs) for c in df.cible]
    df["segments"] = [";".join(p[0]) for p in parsed]
    df["episodes"] = [";".join(p[1]) for p in parsed]
    df["nature_preuve"] = [
        "indirecte" if (r.obs_id in INDIRECTES or r.tradition in TRAD_INDIRECTES) else "directe"
        for r in df.itertuples()]
    df["motif_indirect"] = [INDIRECTES.get(r.obs_id, "autre voyage ou autre époque" if r.tradition in TRAD_INDIRECTES
                                           else "") for r in df.itertuples()]
    df["statut_unification"] = [f"doublon de {DOUBLONS[i][0]} : {DOUBLONS[i][1]}" if i in DOUBLONS else "retenue"
                                for i in df.obs_id]
    assert all(DOUBLONS[i][0] in set(df.obs_id) for i in DOUBLONS if i in set(df.obs_id)), "doublon sans référence"
    return df


def has(df: pd.DataFrame, code: str) -> pd.Series:
    return df.conditions.str.split(";").apply(lambda xs: code in xs)


# ------------------------------------------------------------------------------------------------ couvertures
def segment_coverage_v2(obs: pd.DataFrame) -> pd.DataFrame:
    _, segs = events_and_segments()
    c = obs[(obs.statut_unification == "retenue") & has(obs, "C-seg")]
    rows = []
    for s in segs:
        on = c[c.segments.str.split(";").apply(lambda xs: s in xs)]
        d, i = on[on.nature_preuve == "directe"], on[on.nature_preuve == "indirecte"]
        if (d.portee == "segment_complet").any():
            statut = "coût complet documenté"
        elif len(d):
            statut = "portions documentées"
        elif len(i):
            statut = "indicateur indirect seulement"
        else:
            statut = "non documenté"
        txt = (on.unite.astype(str) + " " + on.valeur.astype(str)).str.cat(sep=" ")
        units = sorted(u for u, rx in UNITES.items() if re.search(rx, txt))
        rows.append(dict(segment=s, de=s[:3], vers=s[-3:], statut=statut, n_directes=len(d), n_indirectes=len(i),
                         complet=" ; ".join(f"{r.valeur} {r.unite} ({r.citation})" for r in
                                            d[d.portee == "segment_complet"].itertuples()) or "—",
                         unites=", ".join(units) or "—", auteurs=", ".join(sorted(set(on.auteur))) or "—",
                         traditions=len(set(on.tradition)), observations=", ".join(on.obs_id) or "—"))
    return pd.DataFrame(rows)


UNITES = {"jours": r"\bjours?\b", "mois": r"\bmois\b", "stades": r"\bstades?\b", "milles": r"\bmilles?\b",
          "parasanges": r"parasange"}
D_TYPES = ["pertes_propres", "pertes_ennemies", "duree_evenement", "forces_adverses", "blessure_roi"]
P_TYPES = ["butin", "prime"]


def event_coverage_v2(obs: pd.DataFrame) -> pd.DataFrame:
    ev, _ = events_and_segments()
    r_ = obs[obs.statut_unification == "retenue"]
    rows = []
    for e, lab in zip(ev.event_id, ev.label_fr):
        on = r_[r_.episodes.str.split(";").apply(lambda xs: e in xs)]
        d = on[has(on, "D") & on.portee.isin(D_TYPES)]
        p = on[has(on, "P") & on.portee.isin(P_TYPES)]
        rows.append(dict(event_id=e, episode=lab, **{f"D_{t}": int((d.portee == t).sum()) for t in D_TYPES},
                         D_total=len(d), D_traditions=len(set(d.tradition)),
                         D_observations=", ".join(d.obs_id) or "—",
                         P_butin=int((p.portee == "butin").sum()), P_prime=int((p.portee == "prime").sum()),
                         P_total=len(p), P_traditions=len(set(p.tradition)), P_observations=", ".join(p.obs_id) or "—"))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------- géographie historique (G)
def network_documentation() -> dict:
    """Ce que les jeux de géographie historique disent du réseau de routes en 334–323 (sans construire de chemin)."""
    from shapely.geometry import shape
    from shapely.ops import unary_union
    from shapely.validation import make_valid
    terr = json.loads((PROC / "territories.geojson").read_text(encoding="utf-8"))["features"]
    perse = unary_union([make_valid(shape(f["geometry"])) for f in terr if f["properties"]["couche"] == "empire_perse"])
    roads = json.loads((RAW / "awmc" / "Cultural-Data__roads__roads.geojson").read_text(encoding="utf-8"))["features"]
    # Codes de période du Barrington Atlas : A archaïque, C classique (550–330), H hellénistique, R romaine, L tardive.
    awmc = {"total_dans_emprise_perse": 0, "attestees_avant_330": 0, "posterieures_seulement": 0, "non_datees": 0}
    pre_ouest = []
    for f in roads:
        g = shape(f["geometry"])
        if not g.intersects(perse):
            continue
        tp = (f["properties"].get("timeperiod") or "").replace("?", "")
        awmc["total_dans_emprise_perse"] += 1
        if not tp:
            awmc["non_datees"] += 1
        elif "A" in tp or "C" in tp:
            awmc["attestees_avant_330"] += 1
            pre_ouest.append(round(g.centroid.x, 1))
        else:
            awmc["posterieures_seulement"] += 1
    awmc["longitudes_des_routes_avant_330"] = sorted(pre_ouest)
    z = zipfile.ZipFile(RAW / "pleiades_gis_data.zip")
    con = pd.read_csv(io.BytesIO(z.read("data/gis/connections.csv")))
    pl = pd.read_csv(io.BytesIO(z.read("data/gis/places.csv")), low_memory=False,
                     usecols=["id", "representative_latitude", "representative_longitude"])
    rn = con[con.connection_type == "route_next"].copy()
    rn["to_id"] = pd.to_numeric(rn.connects_to.str.extract(r"/places/(\d+)")[0], errors="coerce")
    xy = pl.set_index("id")[["representative_longitude", "representative_latitude"]]
    from shapely.geometry import Point

    def inside(pid):
        if pid not in xy.index or pd.isna(xy.loc[pid].iloc[0]):
            return False
        return perse.contains(Point(float(xy.loc[pid].iloc[0]), float(xy.loc[pid].iloc[1])))
    rn["dans"] = [inside(a) or inside(b) for a, b in zip(rn.place_id, rn.to_id)]
    rz = rn[rn.dans]
    avant = rz[rz.year_before_which <= -330]
    pleiades = {"route_next_total": int(len(rn)), "route_next_dans_emprise_perse": int(len(rz)),
                "datees_avant_330": int(len(avant)),
                "datees_avant_330_titres": [f"{t} ({int(a)} à {int(b)})" for t, a, b in
                                            zip(avant.title, avant.year_after_which, avant.year_before_which)],
                "datees_apres_330": int((rz.year_after_which > -330).sum()),
                "non_datees": int(rz.year_before_which.isna().sum())}
    return dict(awmc_routes=awmc, pleiades_route_next=pleiades)


# ------------------------------------------------------------------------------------------- indicateurs
def bilan_comparaisons(comp: pd.DataFrame, portee: pd.Series) -> dict:
    """Séparer décompte des paires, groupes et indépendance des traditions."""
    grp = comp.groupby("groupe").verdict.agg(lambda v: set(v))
    indep = comp[comp.independantes]
    est = comp[comp.tradition_a.isin(INDEP_ETABLIE) & comp.tradition_b.isin(INDEP_ETABLIE)
               & (comp.tradition_a != comp.tradition_b)]
    return dict(paires=len(comp), concordances=int((comp.verdict == "concordance").sum()),
                    contradictions=int((comp.verdict == "contradiction").sum()),
                    differences_de_contexte=int((comp.verdict == "différence de contexte").sum()),
                    groupes=int(len(grp)), groupes_avec_contradiction=int(sum("contradiction" in v for v in grp)),
                    groupes_concordants_seulement=int(sum(v == {"concordance"} for v in grp)),
                    groupes_contexte_seulement=int(sum(v == {"différence de contexte"} for v in grp)),
                    paires_traditions_differentes=len(indep),
                    paires_independance_etablie=len(est),
                    concordances_independance_etablie=int((est.verdict == "concordance").sum()),
                    contradictions_independance_etablie=int((est.verdict == "contradiction").sum()),
                    divergences_internes_arrien=int(portee.isin(["divergence", "conteste"]).sum()))


def indicators(obs: pd.DataFrame, segcov: pd.DataFrame, evcov: pd.DataFrame) -> dict:
    ret = obs[obs.statut_unification == "retenue"]
    comp = pd.read_csv(META / "source_comparisons.csv")
    dec = pd.read_csv(META / "documented_decisions.csv")
    div = pd.read_csv(META / "army_divisions.csv")
    e2 = json.loads(E2_SUMMARY.read_text(encoding="utf-8"))
    net = network_documentation()

    def trad_stats(sub: pd.DataFrame) -> dict:
        tr = set(sub.tradition)
        return dict(traditions=len(tr), independantes_etablies=len(tr & INDEP_ETABLIE),
                    autres_traditions=len(tr - INDEP_ETABLIE))

    def comp_stats(code: str) -> dict:
        c = comp[comp.condition == code]
        same = c[c.verdict != "différence de contexte"]
        return dict(paires=len(c), concordances=int((c.verdict == "concordance").sum()),
                    contradictions=int((c.verdict == "contradiction").sum()),
                    differences_de_contexte=int((c.verdict == "différence de contexte").sum()),
                    paires_comparables=len(same), groupes=int(c.groupe.nunique()))
    out: dict = {}
    # G
    dseg = sorted(set(dec.segment_decision))
    out["G"] = dict(decisions_documentees=len(dec), segments_avec_decision=len(dseg), segments_total=len(segcov),
                    segments=dseg, reseau=net,
                    route_royale_etapes=len(str(ret.set_index("obs_id").valeur.get("A122", "")).split(";")),
                    xenophon_etapes=int((ret.tradition == "Xénophon (armée de Cyrus le Jeune, 401 av. J.-C.)").sum()),
                    C_A_chemins_pour_alpha_005=round(e2["C_A_chemins_pour_alpha_005"]),
                    C_A_R2_chemins_pour_alpha_005=round(e2["C_A_R2_chemins_pour_alpha_005"]))
    # C-seg
    cs = ret[has(ret, "C-seg")]
    out["C-seg"] = dict(observations=len(cs), directes=int((cs.nature_preuve == "directe").sum()),
                        indirectes=int((cs.nature_preuve == "indirecte").sum()),
                        exploitables=int((cs.portee == "segment_complet").sum()),
                        segments_total=len(segcov), **{
                            k: int((segcov.statut == v).sum()) for k, v in (
                                ("segments_complets", "coût complet documenté"), ("segments_portions", "portions documentées"),
                                ("segments_indirects", "indicateur indirect seulement"), ("segments_vides", "non documenté"))},
                        segments_complets_liste=list(segcov[segcov.statut == "coût complet documenté"].segment),
                        segments_complets_detail=[f"{r.segment} : {r.complet}" for r in
                                                  segcov[segcov.statut == "coût complet documenté"].itertuples()],
                        dans_un_episode=int((cs.segments == "").sum()), **trad_stats(cs), comparaisons=comp_stats("C-seg"))
    # C-alt
    ca = ret[has(ret, "C-alt")]
    dec_calt = dec[dec.information_option_rejetee.str.contains("C-alt")]
    dec_ind = dec[dec.information_option_rejetee.str.startswith("indirecte")]
    out["C-alt"] = dict(observations=len(ca), directes=int((ca.nature_preuve == "directe").sum()),
                        indirectes=int((ca.nature_preuve == "indirecte").sum()),
                        decisions_documentees=len(dec), decisions_cout_alternative_partiel=len(dec_calt),
                        decisions_cout_alternative_indirect=len(dec_ind), decisions_cout_alternative_complet=0,
                        liste_partiel=list(dec_calt.did), liste_indirect=list(dec_ind.did),
                        routes_documentees_non_suivies=int(ret.obs_id.isin(["A123"]).sum()),
                        **trad_stats(ca), comparaisons=comp_stats("C-alt"))
    # C-unit
    cu = ret[has(ret, "C-unit")]
    vit = pd.DataFrame(VITESSES, columns=["obs", "min", "max", "contexte", "nature"])
    assert set(vit.obs) <= set(ret.obs_id), "vitesse sans observation"
    obs_vit = vit[vit.nature.str.startswith("observée")]
    out["C-unit"] = dict(observations=len(cu), stade_mille=comp_stats("C-unit"),
                         parasange_stade=30, parasange_source="Hdt. 5.53 (déclarée par l'auteur, au conditionnel)",
                         vitesses=vit.to_dict("records"), vitesse_min=int(obs_vit["min"].min()),
                         vitesse_max=int(obs_vit["max"].max()),
                         rapport_max_min=round(obs_vit["max"].max() / obs_vit["min"].min(), 1),
                         segments_unites_multiples=int((segcov.unites.str.count(",") >= 1).sum()),
                         **trad_stats(cu))
    # D
    dd = ret[has(ret, "D")]
    out["D"] = dict(observations=len(dd), indicateurs_d_episode=int(dd.portee.isin(D_TYPES).sum()),
                    episodes_intermediaires=int((dd.portee == "pertes_intermediaires").sum()),
                    episodes_total=len(evcov), episodes_couverts=int((evcov.D_total > 0).sum()),
                    episodes_pertes_propres=int((evcov.D_pertes_propres > 0).sum()),
                    episodes_deux_traditions=int((evcov.D_traditions >= 2).sum()),
                    **trad_stats(dd), comparaisons=comp_stats("D"))
    # P
    pp = ret[has(ret, "P")]
    out["P"] = dict(observations=len(pp), indicateurs_economiques=int(pp.portee.isin(P_TYPES).sum()),
                    valeur_option_rejetee=int((pp.portee == "valeur_alternative").sum()),
                    episodes_total=len(evcov), episodes_couverts=int((evcov.P_total > 0).sum()),
                    episodes_deux_traditions=int((evcov.P_traditions >= 2).sum()),
                    **trad_stats(pp), comparaisons=comp_stats("P"))
    # B
    num = ret[ret.conditions.str.contains(r"C-seg|C-alt|C-unit|\bD\b|\bP\b", regex=True)]
    q = num.qualificatif.astype(str)
    lower = q.isin(["plus de", "au moins"]).sum()
    upper = q.isin(["moins de", "au plus", "pas plus de"]).sum()
    interval = q.isin(["fourchette"]).sum()
    approx = q.isin(["environ", "rapporté", "hypothèse de l'auteur"]).sum()
    same = comp[(comp.verdict != "différence de contexte")]
    contra = same[same.verdict == "contradiction"]
    out["B"] = dict(observations_chiffrees=len(num), borne_inferieure=int(lower), borne_superieure=int(upper),
                    intervalle=int(interval), approximation_sans_borne=int(approx),
                    sans_qualificatif=int(len(num) - lower - upper - interval - approx),
                    groupes_avec_enveloppe=int(same.groupe.nunique()),
                    paires_contradictoires=len(contra),
                    ecart_contradictions_median=round(float(contra.ecart_relatif.median()), 3),
                    ecart_contradictions_min=round(float(contra.ecart_relatif.min()), 3),
                    ecart_contradictions_max=round(float(contra.ecart_relatif.max()), 3),
                    C_B_epsilon_max=e2["C_B_epsilon_max_80pct_necessaire"])
    # X
    out["X"] = bilan_comparaisons(comp, ret.portee)
    # K
    out["K"] = dict(decisions_documentees=len(dec), decisions_exploitables_C_D=0,
                    k_star=e2["C_D_k_star_aire_le_10pct"], segments_total=len(segcov),
                    decisions_imposees_ou_contestees=int(div.uid.isin(["U07", "U08"]).sum()))
    # U
    out["U"] = dict(cas_documentes=len(div), divisions=int((~div.uid.isin(["U07", "U08"])).sum()),
                    decisions_collectives=int(div.uid.isin(["U07", "U08"]).sum()),
                    episodes_ou_segments=int(div.cible.str.extract(r"(E\d\d(?:->E\d\d)?)")[0].nunique()))
    # H1
    hs = ret[has(ret, "H1")]
    out["H1"] = dict(sejours=len(hs), segments_avec_sejour=int(len({s for x in hs.segments for s in x.split(";") if s})),
                     episodes_avec_sejour=int(len({e for x in hs.episodes for e in x.split(";") if e})),
                     segments_total=len(segcov))
    # W
    hors_vdc = dec[dec.motif_rapporte.str.match(r"(gloire|émulation|présage|curiosité)")]
    out["W"] = dict(decisions_documentees=len(dec),
                    motifs_rapportes=int((~dec.motif_rapporte.str.startswith("non rapporté")).sum()),
                    motifs_hors_valeur_difficulte_cout=len(hors_vdc), liste=list(hors_vdc.did))
    return out


# --------------------------------------------------------------------------------------------- la matrice
def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100 * a / b:.0f} %)" if b else f"{a}/0"


def build_matrix(ind: dict, v1: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    I = ind  # noqa: E741
    g, cs, ca, cu, d, p, b, x, k, u, h, w = (I[c] for c in CODES)
    net = g["reseau"]
    rows = [
        dict(code="G", condition="Ensemble des alternatives (itinéraires possibles connus du décideur)",
             statut="Non identifiable", nature="paramètre latent",
             information_necessaire="l'ensemble 𝒫 des chemins que le décideur pouvait choisir (C-A : au moins ≈ "
                                    f"{format(g['C_A_chemins_pour_alpha_005'], ',').replace(',', ' ')} chemins pour que "
                                    "α_R1 ≤ 0,05)",
             information_disponible=f"{g['decisions_documentees']} décisions où une alternative est nommée, sur "
                                    f"{pct(g['segments_avec_decision'], g['segments_total'])} segments ; réseau : Route royale "
                                    f"(Hérodote, 6 étapes) et {g['xenophon_etapes']} étapes de Xénophon, antérieures",
             unite_de_compte="segments narratifs (24 transitions entre les 25 épisodes)",
             observations=g["decisions_documentees"], exploitables=0,
             couverture=pct(g["segments_avec_decision"], g["segments_total"]),
             traditions="", independantes_etablies="", concordances="", contradictions="", differences_de_contexte="",
             manques="les options connues ou envisagées par le décideur à chaque étape ; l'état du réseau en 334–323 hors "
                     "de l'Anatolie occidentale",
             justification=(f"Les sources nomment une alternative pour {g['decisions_documentees']} décisions seulement, et "
                            "jamais l'ensemble des options. Le réseau est mal daté : couche AWMC, "
                            f"{net['awmc_routes']['total_dans_emprise_perse']} tronçons dans l'empire perse, dont "
                            f"{net['awmc_routes']['attestees_avant_330']} attestés avant 330 (tous vers "
                            f"{min(net['awmc_routes']['longitudes_des_routes_avant_330'])}–{max(net['awmc_routes']['longitudes_des_routes_avant_330'])}° E), "
                            f"{net['awmc_routes']['non_datees']} non datés ; Pleiades, "
                            f"{net['pleiades_route_next']['route_next_dans_emprise_perse']} relations d'itinéraire dans la zone, "
                            f"{net['pleiades_route_next']['datees_avant_330']} datée avant 330 "
                            f"({'; '.join(net['pleiades_route_next']['datees_avant_330_titres'])} : deux temples d'un même "
                            "site, sans rapport avec un trajet régional). Ce que le décideur savait n'est observable "
                            "dans aucune source."),
             consequence="α (taux de base) et LR d'E2 ne sont pas calculables : C-A non évaluable. Les décisions "
                         "documentées permettent seulement de dire où un choix a existé.",
             ce_qui_est_etabli="10 points de choix attestés, avec preuve vérifiée ; le réseau antérieur à 334 est "
                               "documenté pour la Route royale et la route de Cyrus ; les couches de routes "
                               "disponibles sont essentiellement romaines (vérifié).",
             limite="limite historique fondamentale (connaissance du décideur) + lacune comblable en partie "
                    "(géographie historique achéménide : tablettes de Persépolis, non exploitées ici)"),
        dict(code="C-seg", condition="Coût de chaque segment emprunté",
             statut="Partiellement documenté", nature="donnée observable",
             information_necessaire="le coût C de chacun des 24 segments, dans une même unité",
             information_disponible=f"coût complet : {cs['segments_complets']} segments ; portions : "
                                    f"{cs['segments_portions']} ; indirect seulement : {cs['segments_indirects']} ; rien : "
                                    f"{cs['segments_vides']}",
             unite_de_compte="segments narratifs (24)", observations=cs["observations"], exploitables=cs["exploitables"],
             couverture=f"complet {pct(cs['segments_complets'], 24)} ; au moins une portion "
                        f"{pct(cs['segments_complets'] + cs['segments_portions'], 24)}",
             traditions=cs["traditions"], independantes_etablies=cs["independantes_etablies"],
             concordances=cs["comparaisons"]["concordances"], contradictions=cs["comparaisons"]["contradictions"],
             differences_de_contexte=cs["comparaisons"]["differences_de_contexte"],
             manques=f"coût complet de {24 - cs['segments_complets']} segments ; {cs['segments_vides']} segments sans "
                     "aucune information",
             justification=(f"{cs['observations']} observations ({cs['directes']} directes, {cs['indirectes']} indirectes). "
                            f"Coût complet : {' ; '.join(cs['segments_complets_detail'])}. Les autres portions (jours de "
                            "marche, stades, étapes) ne couvrent pas tout le segment."),
             consequence="I0 et I1 exigent C sur tous les segments : impossible. Une portion ne remplace pas un coût de "
                         "segment ; elle n'est jamais extrapolée.",
             ce_qui_est_etabli=f"au moins une portion chiffrée pour {cs['segments_complets'] + cs['segments_portions']} "
                               "segments sur 24 (v1 : 9) ; un second coût complet (Pline) ; des indicateurs indirects "
                               "(Hérodote, Xénophon) pour 3 segments, signalés comme tels.",
             limite="lacune en partie comblée ; le reste est une limite des sources (les récits ne chiffrent pas "
                    "chaque étape)"),
        dict(code="C-alt", condition="Coût des segments non empruntés",
             statut="Partiellement documenté", nature="donnée observable",
             information_necessaire="le coût de chaque chemin rival de 𝒫",
             information_disponible=f"coût partiel de l'option rejetée : {ca['decisions_cout_alternative_partiel']} "
                                    f"décision (D07 : 12 jours de désert) ; indirect : {ca['decisions_cout_alternative_indirect']} "
                                    "(D06) ; une route documentée non suivie (Route royale)",
             unite_de_compte="décisions documentées (10)", observations=ca["observations"], exploitables=0,
             couverture=f"partiel {pct(ca['decisions_cout_alternative_partiel'], ca['decisions_documentees'])} ; "
                        f"complet 0/{ca['decisions_documentees']}",
             traditions=ca["traditions"], independantes_etablies=ca["independantes_etablies"],
             concordances=ca["comparaisons"]["concordances"], contradictions=ca["comparaisons"]["contradictions"],
             differences_de_contexte=ca["comparaisons"]["differences_de_contexte"],
             manques="le coût complet d'au moins une option rejetée ; le coût des options non nommées",
             justification=("Hyphase (D07) : désert de 12 jours, concordance Diodore = Quinte-Curce (même tradition) ; "
                            "forces annoncées contradictoires (20 000 contre 80 000 cavaliers). La Route royale "
                            "(Hdt. 5.52–53 : 111 relais, 450 parasanges) relie Sardes à Suse sans être le trajet suivi ; "
                            "son coût est celui d'un voyageur du Ve siècle."),
             consequence="aucun chemin rival n'a de coût complet : le test du Cor. 4 (le chemin suivi était-il le moins "
                         "cher ?) n'est exécutable pour aucune décision.",
             ce_qui_est_etabli="une alternative chiffrée en partie (D07) et une route documentée non suivie ; v1 : 0.",
             limite="limite historique fondamentale : les sources chiffrent rarement ce qui n'a pas été fait"),
        dict(code="C-unit", condition="Unité commune des coûts",
             statut="Incertain", nature="indicateur indirect",
             information_necessaire="un facteur de conversion entre jours, stades, milles et parasanges, constant le "
                                    "long du chemin (Cor. 6 : seul un facteur commun est inoffensif)",
             information_disponible=(f"stade ↔ mille : rapport 8 concordant sur {cu['stade_mille']['concordances']} des "
                                     f"{cu['stade_mille']['paires']} étapes ; parasange = {cu['parasange_stade']} stades "
                                     f"(Hdt. 5.53) ; vitesses observées de {cu['vitesse_min']} à {cu['vitesse_max']} stades "
                                     "par jour"),
             unite_de_compte="conversions documentées", observations=cu["observations"],
             exploitables=cu["stade_mille"]["concordances"] + 1,
             couverture=f"stade ↔ mille {pct(cu['stade_mille']['concordances'], cu['stade_mille']['paires'])} ; "
                        "jours ↔ stades : aucun facteur unique",
             traditions=cu["traditions"], independantes_etablies=cu["independantes_etablies"],
             concordances=cu["stade_mille"]["concordances"], contradictions=cu["stade_mille"]["contradictions"],
             differences_de_contexte=cu["stade_mille"]["differences_de_contexte"],
             manques="une vitesse de marche applicable à tout le parcours ; la longueur absolue du stade",
             justification=(f"Les vitesses documentées varient d'un facteur {cu['rapport_max_min']:.0f} selon le contexte "
                            "(fleuve, désert de nuit, poursuite à cheval, marche forcée). Convertir des jours en stades "
                            "avec une vitesse unique créerait des coûts que les sources ne donnent pas. "
                            f"{cu['segments_unites_multiples']} segments sont documentés dans plusieurs unités."),
             consequence="la longueur du stade est un facteur commun, sans effet sur les verdicts (Cor. 6) ; la "
                         "conversion jours ↔ distance ne l'est pas : des coûts en unités différentes restent "
                         "incomparables.",
             ce_qui_est_etabli="la conversion stade ↔ mille est vérifiée (4 étapes sur 5) ; la parasange est convertie "
                               "par sa source ; l'écart des vitesses est mesuré.",
             limite="limite fondamentale pour la conversion jours ↔ distance ; l'échelle commune est sans effet"),
        dict(code="D", condition="Difficulté de chaque lieu ou épisode",
             statut="Partiellement documenté", nature="indicateur indirect",
             information_necessaire="une difficulté D_i par lieu, sur une échelle commune et additive",
             information_disponible=f"au moins un indicateur chiffré pour {d['episodes_couverts']} épisodes sur 25 ; "
                                    f"pertes propres : {d['episodes_pertes_propres']} épisodes",
             unite_de_compte="épisodes du corpus (25)", observations=d["observations"],
             exploitables=d["indicateurs_d_episode"],
             couverture=f"{pct(d['episodes_couverts'], 25)} ; deux traditions ou plus : {pct(d['episodes_deux_traditions'], 25)}",
             traditions=d["traditions"], independantes_etablies=d["independantes_etablies"],
             concordances=d["comparaisons"]["concordances"], contradictions=d["comparaisons"]["contradictions"],
             differences_de_contexte=d["comparaisons"]["differences_de_contexte"],
             manques="une règle pour passer d'indicateurs hétérogènes (pertes, durées, forces) à une difficulté D_i",
             justification=(f"{d['indicateurs_d_episode']} indicateurs rattachés à un épisode (pertes propres, pertes "
                            f"adverses, durées de siège, forces adverses, blessure du roi) et {d['episodes_intermediaires']} "
                            "pour des épisodes intermédiaires. Les pertes divergent souvent entre traditions "
                            f"({d['comparaisons']['contradictions']} paires contradictoires sur "
                            f"{d['comparaisons']['paires_comparables']} comparables)."),
             consequence="un D_i exige une agrégation choisie par le modélisateur : ce serait une hypothèse, pas une "
                         "donnée. Les tests de compromis (T-PE, T-WS) restent impossibles ; le Cor. 4 s'en passe.",
             ce_qui_est_etabli=f"indicateurs pour {d['episodes_couverts']} épisodes (v1 : 7), avec leurs divergences "
                               "mesurées.",
             limite="lacune en partie comblée ; l'échelle commune est une limite de modèle, non documentaire"),
        dict(code="P", condition="Valeur de chaque lieu pour le décideur",
             statut="Non identifiable", nature="paramètre latent",
             information_necessaire="la valeur P_i qu'avait chaque lieu pour le décideur, avant la décision",
             information_disponible=f"indicateurs économiques (butin, trésors, primes) pour {p['episodes_couverts']} "
                                    f"épisodes ; valeur de l'option rejetée pour 1 décision (D03, {p['valeur_option_rejetee']} sources)",
             unite_de_compte="épisodes du corpus (25)", observations=p["observations"],
             exploitables=p["indicateurs_economiques"],
             couverture=pct(p["episodes_couverts"], 25),
             traditions=p["traditions"], independantes_etablies=p["independantes_etablies"],
             concordances=p["comparaisons"]["concordances"], contradictions=p["comparaisons"]["contradictions"],
             differences_de_contexte=p["comparaisons"]["differences_de_contexte"],
             manques="la valeur pour le décideur (préférence), qu'aucune source n'observe",
             justification=("Un trésor est mesuré après la prise (ex post) ; la valeur que le décideur attendait n'est "
                            "pas observée ; prestige, sécurité ou ravitaillement n'ont pas d'indicateur. Les offres de "
                            "Darius (D03) chiffrent une option rejetée : 10 000 talents (Arrien, Plutarque) contre 30 000 "
                            "(vulgate)."),
             consequence="seul le régime d'ignorance de P (Cor. 4–5) s'applique ; un indicateur économique ne peut pas "
                         "être pris pour P sans hypothèse.",
             ce_qui_est_etabli=f"indicateurs économiques pour {p['episodes_couverts']} épisodes (v1 : 2), dont plusieurs "
                               "concordants (Persépolis, Ecbatane) ; une valeur d'option rejetée chiffrée.",
             limite="limite fondamentale : la préférence est latente, pas seulement non documentée"),
        dict(code="B", condition="Bornes d'incertitude des valeurs",
             statut="Partiellement documenté", nature="donnée observable",
             information_necessaire="un intervalle sûr pour chaque paramètre (I1), sinon le régime sans borne (Cor. 4–5)",
             information_disponible=f"bornes données par les sources : {b['borne_inferieure']} inférieures, "
                                    f"{b['borne_superieure']} supérieures, {b['intervalle']} intervalles ; enveloppes entre "
                                    f"sources pour {b['groupes_avec_enveloppe']} grandeurs",
             unite_de_compte="observations chiffrées (C, D, P)", observations=b["observations_chiffrees"],
             exploitables=b["borne_inferieure"] + b["borne_superieure"] + b["intervalle"],
             couverture=pct(b["borne_inferieure"] + b["borne_superieure"] + b["intervalle"], b["observations_chiffrees"]),
             traditions="", independantes_etablies="", concordances="", contradictions="", differences_de_contexte="",
             manques="des bornes sûres pour les paramètres du chemin suivi et de ses rivaux",
             justification=(f"{b['approximation_sans_borne']} valeurs sont dites « environ » ou rapportées, sans borne. "
                            "Quand deux sources donnent a et b (écart relatif g), l'une au moins s'écarte d'au moins g/2 "
                            f"de la vraie valeur, quelle qu'elle soit. Pour les {b['paires_contradictoires']} paires "
                            f"contradictoires, g va de {100 * b['ecart_contradictions_min']:.0f} % à "
                            f"{100 * b['ecart_contradictions_max']:.0f} % (médiane {100 * b['ecart_contradictions_median']:.0f} %) : "
                            f"une erreur d'au moins {50 * b['ecart_contradictions_median']:.0f} % pour la paire médiane."),
             consequence=f"C-B exige ε ≤ {b['C_B_epsilon_max']:.2f} : pour toute grandeur contradictoire, au moins une "
                         "source la viole, quelle que soit la vraie valeur (conséquence directe de la règle des 10 %). "
                         "Les enveloppes ne servent que de bornes prudentes (Cor. 1).",
             ce_qui_est_etabli="les bornes explicites sont recensées ; l'écart minimal implicite des contradictions est "
                               "calculé.",
             limite="limite des sources (approximations) ; non comblable par la recherche documentaire"),
        dict(code="X", condition="Divergences entre sources",
             statut="Contradictoire", nature="donnée observable",
             information_necessaire="savoir, pour chaque grandeur, si les sources concordent, se contredisent ou ne "
                                    "parlent pas de la même chose",
             information_disponible=f"{x['paires']} paires comparées dans {x['groupes']} grandeurs : "
                                    f"{x['concordances']} concordances, {x['contradictions']} contradictions, "
                                    f"{x['differences_de_contexte']} différences de contexte",
             unite_de_compte="paires d'observations d'une même grandeur", observations=x["paires"],
             exploitables=x["paires"] - x["differences_de_contexte"],
             couverture=f"grandeurs avec contradiction {pct(x['groupes_avec_contradiction'], x['groupes'])}",
             traditions="", independantes_etablies=x["paires_independance_etablie"], concordances=x["concordances"],
             contradictions=x["contradictions"], differences_de_contexte=x["differences_de_contexte"],
             manques="un moyen de trancher une contradiction (aucun n'est retenu : pas de moyenne, pas de vote)",
             justification=(f"Règle déclarée : même grandeur et même périmètre, concordance si l'écart relatif ≤ 10 %. "
                            f"Entre traditions dont l'indépendance est établie (Arrien, vulgate) : "
                            f"{x['concordances_independance_etablie']} concordances et "
                            f"{x['contradictions_independance_etablie']} contradictions. "
                            f"{x['groupes_concordants_seulement']} grandeurs ne présentent que des concordances."),
             consequence="un scénario par source, jamais de moyenne ; les concordances entre traditions indépendantes "
                         "sont les seules valeurs confirmées.",
             ce_qui_est_etabli="les divergences sont classées en concordances, vraies contradictions et différences de "
                               "contexte (v1 : 4 divergences et 2 concordances citées).",
             limite="limite historique fondamentale quand deux traditions se contredisent sans arbitre"),
        dict(code="K", condition="Nombre de décisions indépendantes observées",
             statut="Hypothèse non vérifiable", nature="hypothèse statistique",
             information_necessaire=f"au moins k* = {k['k_star']} décisions indépendantes, de mêmes préférences, dont "
                                    "les trois critères sont connus pour l'option retenue et ses rivales (C-D)",
             information_disponible=f"{k['decisions_documentees']} décisions documentées ; aucune avec les trois critères "
                                    "des options",
             unite_de_compte="décisions documentées (10)", observations=k["decisions_documentees"],
             exploitables=k["decisions_exploitables_C_D"],
             couverture=pct(k["decisions_exploitables_C_D"], k["decisions_documentees"]),
             traditions="", independantes_etablies="", concordances="", contradictions="", differences_de_contexte="",
             manques="l'indépendance des décisions (inobservable) ; les critères des options",
             justification=("Les décisions sont séquentielles : la fin d'une étape est le départ de la suivante, et "
                            "l'information du décideur change. L'indépendance supposée par E2 est une idéalisation "
                            f"favorable (§4.5) ; {k['decisions_imposees_ou_contestees']} décisions royales sont imposées "
                            "(Hyphase) ou contestées (Opis) par l'armée."),
             consequence="C-D (k ≥ 4) non satisfaite : 0 décision exploitable ; multiplier des LR surestimerait la "
                         "preuve.",
             ce_qui_est_etabli="10 décisions avec preuve vérifiée (v1 : aucune inventoriée).",
             limite="hypothèse statistique invérifiable ; le nombre de décisions n'est pas le facteur limitant"),
        dict(code="U", condition="Un seul décideur, un seul chemin",
             statut="Documenté", nature="hypothèse mathématique",
             information_necessaire="savoir si l'armée suit un seul chemin, décidé par un seul décideur",
             information_disponible=f"{u['cas_documentes']} cas : {u['divisions']} divisions de l'armée, "
                                    f"{u['decisions_collectives']} décisions imposées ou contestées par l'armée",
             unite_de_compte="cas documentés", observations=u["cas_documentes"], exploitables=u["cas_documentes"],
             couverture=f"{u['episodes_ou_segments']} épisodes ou segments distincts",
             traditions="", independantes_etablies="", concordances="", contradictions="", differences_de_contexte="",
             manques="—",
             justification="Chaque cas porte un extrait vérifié (Arrien, Quinte-Curce, Strabon).",
             consequence="l'hypothèse « un chemin s–t, un décideur » est contredite localement : un test ne vaut que "
                         "pour les portions où l'armée marche ensemble.",
             ce_qui_est_etabli="la violation est documentée et localisée.",
             limite="limite du modèle (hypothèse simplificatrice), pas des sources"),
        dict(code="H1", condition="Additivité des critères",
             statut="Hypothèse non vérifiable", nature="hypothèse mathématique",
             information_necessaire="que chaque critère d'un chemin soit la somme de ceux de ses éléments",
             information_disponible=f"{h['sejours']} séjours chiffrés (durées non motrices) sur "
                                    f"{h['segments_avec_sejour']} segments et {h['episodes_avec_sejour']} épisodes",
             unite_de_compte="segments narratifs (24)", observations=h["sejours"], exploitables=0,
             couverture=pct(h["segments_avec_sejour"], 24),
             traditions="", independantes_etablies="", concordances="", contradictions="", differences_de_contexte="",
             manques="une observation où un critère de chemin et ses composantes sont tous connus",
             justification="Séjours, hivernages et maladies s'intercalent entre les marches : la durée d'un trajet "
                           "dépend de décisions prises aux étapes. Pour une durée de campagne, aucune source ne donne à "
                           "la fois un total et toutes ses parts. Pour une longueur, la Route royale le fait (Hdt. "
                           "5.52–53 : six étapes dont les sommes redonnent exactement 111 relais et 450 parasanges) : "
                           "cela vérifie l'additivité d'une distance, pas celle d'un coût de campagne.",
             consequence="la Proposition 1 (Lemme 1) et le calcul des critères des chemins rivaux supposent H1 : "
                         "hypothèse de modèle, non vérifiée.",
             ce_qui_est_etabli="les séjours sont séparés des coûts de déplacement (v1 les mêlait dans les citations).",
             limite="hypothèse mathématique invérifiable avec ces sources"),
        dict(code="W", condition="Préférences stables et modèle de décision",
             statut="Hypothèse non vérifiable", nature="hypothèse statistique",
             information_necessaire="un même vecteur de poids (somme pondérée) pour toutes les décisions (H-STAB)",
             information_disponible=f"motifs rapportés pour {w['motifs_rapportes']} décisions, dont "
                                    f"{w['motifs_hors_valeur_difficulte_cout']} hors valeur, difficulté et coût "
                                    f"({', '.join(w['liste'])})",
             unite_de_compte="décisions documentées (10)", observations=w["motifs_rapportes"], exploitables=0,
             couverture=pct(w["motifs_hors_valeur_difficulte_cout"], w["decisions_documentees"]),
             traditions="", independantes_etablies="", concordances="", contradictions="", differences_de_contexte="",
             manques="des décisions répétées avec critères connus, seules capables de tester des poids stables",
             justification="Gloire (D02), émulation (D08), présage (D09), curiosité (D10) : les motifs rapportés "
                           "débordent les trois critères du modèle. Ce n'est pas une réfutation : un modèle pourrait les "
                           "inclure, mais rien ne permet de le tester.",
             consequence="T-WS et la région de poids sont conditionnels au modèle ; T-PE ne suppose pas W.",
             ce_qui_est_etabli="les motifs rapportés sont inventoriés avec preuve.",
             limite="hypothèse invérifiable ; limite du modèle"),
    ]
    mat = pd.DataFrame(rows)
    assert list(mat.code) == CODES and mat.statut.isin(STATUTS).all() and mat.nature.isin(NATURES).all()
    v1s = dict(zip(v1.code, v1.statut))
    mat.insert(2, "statut_v1", mat.code.map(v1s))
    mat.insert(3, "constat_v1", mat.code.map(dict(zip(v1.code, v1.constat))))
    mat["recherches_effectuees"] = mat.code.map(RECHERCHES)
    mat.insert(mat.columns.get_loc("unite_de_compte") + 1, "justification_denominateur", mat.code.map(DENOM))
    mat["role"] = mat.code.map(ROLE)
    mat["methodes"] = mat.code.map(METHODES_TXT)
    assert mat.role.str.split(" \\(").str[0].isin(ROLES).all()
    return mat, components(ind)


RECHERCHES = {
    "G": "choix explicites relevés dans les cinq récits (10 décisions, extraits vérifiés) ; Hérodote 5.52–54 ; "
         "Xénophon, Anabase I ; couche des routes de l'AWMC et relations d'itinéraire de Pleiades (déjà collectées, "
         "datation examinée)",
    "C-seg": "repérage automatique puis lecture une à une des mentions chiffrées (Arrien, Diodore, Quinte-Curce, "
             "Plutarque, Justin) ; Strabon 11.8.9 et 15.1–3 ; Pline 6.17 et 6.21 ; Hérodote ; Xénophon",
    "C-alt": "mêmes lectures, centrées sur les options rejetées ; Route royale (Hérodote) ; distances de Pline",
    "C-unit": "comparaison des étapes en stades (Strabon, d'après Ératosthène) et en milles (Pline), une à une ; "
              "conversion d'Hérodote 5.53 ; vitesses rapportées",
    "D": "pertes, durées de siège, forces adverses et blessures dans les cinq récits",
    "P": "trésors, butins, primes et offres de Darius dans les cinq récits et chez Strabon 15.3.9",
    "B": "qualificatifs des sources (environ, plus de, au plus, fourchette) ; enveloppes entre sources",
    "X": "comparaison par paires selon une règle déclarée ; identification des traditions",
    "K": "inventaire des décisions explicites, avec preuves",
    "U": "inventaire des divisions de l'armée et des décisions collectives, avec preuves",
    "H1": "séparation des séjours et des marches",
    "W": "motifs rapportés des décisions, avec preuves",
}
DENOM = {
    "G": "24 transitions entre épisodes consécutifs : chacune est un point où un choix a pu exister ; une décision "
         "n'est comptée que si une source nomme une option",
    "C-seg": "les 24 segments narratifs consécutifs du corpus (succession chez Arrien, pas des routes attestées)",
    "C-alt": "les 10 décisions documentées : le coût d'une option ne peut être cherché que là où une option est "
             "identifiée (G) ; les options non nommées n'ont pas de dénominateur",
    "C-unit": "les conversions nécessaires : étapes communes à Strabon (stades) et à Pline (milles), parasange, "
              "jours ↔ distance",
    "D": "les 25 épisodes du corpus, sommets du graphe", "P": "les 25 épisodes du corpus, sommets du graphe",
    "B": "les observations chiffrées rattachées à C, D ou P : ce sont elles qui auraient besoin de bornes",
    "X": "les paires d'observations d'une même grandeur, seule unité où concordance et contradiction ont un sens",
    "K": "les 10 décisions documentées", "W": "les 10 décisions documentées",
    "U": "les cas documentés ; aucune proportion n'est calculée, faute de dénominateur naturel (une marche commune "
         "n'est pas toujours signalée)",
    "H1": "les 24 segments : un séjour s'intercale dans un segment",
}
ROLE = {"G": "strictement nécessaire (toutes les méthodes)", "C-seg": "strictement nécessaire (toutes les méthodes)",
        "C-alt": "strictement nécessaire (toutes les méthodes)",
        "C-unit": "strictement nécessaire (à un facteur commun près, Cor. 6)",
        "D": "spécifique à une méthode (tests de compromis ; inutile au test dégénéré du Cor. 4)",
        "P": "spécifique à une méthode (tests de compromis ; inutile au test dégénéré du Cor. 4)",
        "B": "spécifique à une méthode (régime I1 seulement ; inutile sous I2-∞ et I3)",
        "X": "utile mais non indispensable (traitée par scénarios, une source à la fois)",
        "K": "spécifique à une méthode (décisions multiples, C-D ; cumul des preuves)",
        "U": "hypothèse simplificatrice (modèle « un chemin s–t, un décideur »)",
        "H1": "hypothèse simplificatrice (nécessaire à la Prop. 1 et au calcul des chemins rivaux)",
        "W": "spécifique à une méthode (T-WS, région de poids, C-D ; pas T-PE)"}
METHODES_TXT = {"G": "toutes", "C-seg": "toutes", "C-alt": "toutes", "C-unit": "toutes",
                "D": "T-PE, T-WS (I0), Prop. 1 (I1)", "P": "T-PE, T-WS (I0), Prop. 1 (I1)", "B": "Prop. 1 (I1)",
                "X": "toutes (un scénario par source)", "K": "décisions multiples (C-D), cumul des LR",
                "U": "toutes", "H1": "toutes (Prop. 1 : Lemme 1)", "W": "T-WS, décisions multiples"}

# Exigences de chaque méthode (lecture du protocole gelé PROTOCOL_v2 §3, §4.5, §20.4 ; aucune modification).
N, NR, FC, SC = "nécessaire", "non requise", "facteur commun suffit (Cor. 6)", "par scénario"
METHODES = [
    ("T-PE sous I0", "efficacité de Pareto, information exacte",
     dict(G=N, **{"C-seg": N, "C-alt": N, "C-unit": FC}, D=N, P=N, B=NR, X=SC, K=NR, U=N, H1=N, W=NR)),
    ("T-WS sous I0", "chemin supporté (somme pondérée)",
     dict(G=N, **{"C-seg": N, "C-alt": N, "C-unit": FC}, D=N, P=N, B=NR, X=SC, K=NR, U=N, H1=N, W=N)),
    ("Prop. 1 sous I1", "erreurs bornées ±ε (boîtes)",
     dict(G=N, **{"C-seg": N, "C-alt": N, "C-unit": FC}, D=N, P=N, B=N, X=SC, K=NR, U=N, H1=N, W="T-WS seulement")),
    ("Cor. 4–5 sous I2-∞ / I3", "P et D inconnus, sans borne : le test ne porte plus que sur C",
     dict(G=N, **{"C-seg": N, "C-alt": N, "C-unit": FC}, D=NR, P=NR, B=NR, X=SC, K=NR, U=N, H1=N, W=NR)),
    ("Décisions multiples (C-D)", "intersection des régions de poids",
     dict(G=N, **{"C-seg": N, "C-alt": N, "C-unit": FC}, D=N, P=N, B="si I1", X=SC, K="k ≥ 4, indépendantes", U=N,
          H1=N, W="même w (H-STAB)")),
    ("LR d'E2 (α, β)", "force de la preuve contre un modèle nul",
     dict(G="|𝒫| ≥ 1 101 (C-A)", **{"C-seg": N, "C-alt": N, "C-unit": FC}, D="selon le test", P="selon le test",
          B="selon le régime", X=SC, K="pour cumuler", U=N, H1=N, W="pour β d'O-WS")),
]


DONNEES, HYPOTHESES = ["G", "C-seg", "C-alt", "C-unit", "D", "P", "B"], ["K", "U", "H1", "W"]


def method_requirements(mat: pd.DataFrame) -> pd.DataFrame:
    """Pour chaque méthode : les données requises qui manquent (le test ne peut pas être calculé) et les hypothèses
    requises non vérifiées (le test serait calculable, mais sa conclusion resterait conditionnelle). X se traite par
    scénarios : elle n'empêche jamais le calcul."""
    stat = dict(zip(mat.code, mat.statut))
    rows = []
    for m, desc, req in METHODES:
        manque = [c for c in DONNEES if req[c] != NR and stat[c] != "Documenté"]
        hyp = [f"{c} (contredite localement)" if (c == "U" and stat[c] == "Documenté") else c
               for c in HYPOTHESES if req[c] != NR]
        rows.append(dict(methode=m, description=desc, **req, donnees_manquantes=", ".join(manque) or "aucune",
                         hypotheses_non_verifiees=", ".join(hyp) or "aucune",
                         calculable_avec_les_sources="non" if manque else "oui, sous hypothèses"))
    return pd.DataFrame(rows)


def components(ind: dict) -> pd.DataFrame:
    g, cs, ca, cu, d, p, b = (ind[c] for c in ["G", "C-seg", "C-alt", "C-unit", "D", "P", "B"])
    net = g["reseau"]
    C = [
        ("G", "réseau des routes en 334–323", "indicateur indirect", "Partiellement documenté",
         f"Route royale (Hdt.), route de Cyrus (Xén.) ; AWMC : {net['awmc_routes']['attestees_avant_330']} tronçons "
         f"avant 330 sur {net['awmc_routes']['total_dans_emprise_perse']} ; Pleiades : "
         f"{net['pleiades_route_next']['datees_avant_330']} relation datée avant 330",
         "lacune comblable en partie (géographie achéménide : tablettes de Persépolis)"),
        ("G", "alternatives nommées à un point de décision", "donnée observable", "Partiellement documenté",
         f"{g['decisions_documentees']} décisions, {g['segments_avec_decision']}/24 segments", "inventaire non exhaustif"),
        ("G", "ensemble des options connues du décideur (𝒫)", "paramètre latent", "Non identifiable",
         "aucune source", "limite historique fondamentale"),
        ("C-seg", "coût complet d'un segment", "donnée observable", "Partiellement documenté",
         f"{cs['segments_complets']}/24 segments", "limite des sources"),
        ("C-seg", "portions chiffrées (jours, stades, étapes)", "donnée observable", "Partiellement documenté",
         f"{cs['segments_complets'] + cs['segments_portions']}/24 segments", "lacune en partie comblée"),
        ("C-seg", "indicateurs indirects (autres voyages, distances géographiques)", "indicateur indirect",
         "Partiellement documenté", f"{cs['indirectes']} observations", "ne remplacent pas un coût observé"),
        ("C-alt", "coût d'une option rejetée", "donnée observable", "Partiellement documenté",
         f"partiel : {ca['decisions_cout_alternative_partiel']}/10 décisions ; complet : 0/10", "limite historique fondamentale"),
        ("C-alt", "coût d'une route documentée non suivie", "indicateur indirect", "Partiellement documenté",
         "Route royale (Hdt. 5.52–53)", "autre époque, autre voyageur"),
        ("C-unit", "stade ↔ mille", "indicateur indirect", "Partiellement documenté",
         f"{cu['stade_mille']['concordances']}/{cu['stade_mille']['paires']} étapes concordantes (× 8)", "—"),
        ("C-unit", "parasange ↔ stade", "donnée observable", "Documenté", "30 stades (Hdt. 5.53, au conditionnel)",
         "une seule source"),
        ("C-unit", "jours ↔ distance (vitesse)", "indicateur indirect", "Incertain",
         f"{cu['vitesse_min']} à {cu['vitesse_max']} stades par jour (× {cu['rapport_max_min']})",
         "limite fondamentale : la vitesse dépend du contexte"),
        ("C-unit", "longueur absolue du stade", "hypothèse mathématique", "Hypothèse non vérifiable",
         "facteur commun", "sans effet (Cor. 6)"),
        ("D", "indicateurs par épisode", "indicateur indirect", "Partiellement documenté",
         f"{d['episodes_couverts']}/25 épisodes", "lacune en partie comblée"),
        ("D", "difficulté D_i sur une échelle commune", "paramètre latent", "Non identifiable",
         "exige une règle d'agrégation", "limite du modèle"),
        ("P", "indicateurs économiques (trésors, butin, primes)", "indicateur indirect", "Partiellement documenté",
         f"{p['episodes_couverts']}/25 épisodes", "ex post, pas la valeur attendue"),
        ("P", "valeur d'une option rejetée (offres de Darius)", "donnée observable", "Contradictoire",
         "10 000 (Arrien, Plutarque) ou 30 000 talents (vulgate)", "une seule décision"),
        ("P", "valeur pour le décideur (préférence)", "paramètre latent", "Non identifiable", "aucune source",
         "limite historique fondamentale"),
        ("B", "bornes données par les sources", "donnée observable", "Partiellement documenté",
         f"{b['borne_inferieure'] + b['borne_superieure'] + b['intervalle']}/{b['observations_chiffrees']} observations", "—"),
        ("B", "enveloppes entre sources", "indicateur indirect", "Partiellement documenté",
         f"{b['groupes_avec_enveloppe']} grandeurs", "bornes prudentes seulement (Cor. 1)"),
        ("B", "bornes sûres pour tous les paramètres", "donnée observable", "Non documenté", "—",
         "non comblable par les sources ; le régime sans borne (Cor. 4–5) s'en passe"),
    ]
    return pd.DataFrame(C, columns=["code", "composante", "nature", "statut", "disponible", "type_de_limite"])


def build_files() -> dict:
    obs = unified_observations()
    segcov = segment_coverage_v2(obs)
    evcov = event_coverage_v2(obs)
    ind = indicators(obs, segcov, evcov)
    v1 = pd.read_csv(PROC / "availability_matrix.csv")
    mat, comp = build_matrix(ind, v1)
    assert comp.statut.isin(STATUTS).all() and comp.nature.isin(NATURES).all()
    req = method_requirements(mat)
    obs.to_csv(PROC / "unified_observations.csv", index=False, encoding="utf-8")
    segcov.to_csv(PROC / "segment_coverage_v2.csv", index=False, encoding="utf-8")
    evcov.to_csv(PROC / "event_coverage_v2.csv", index=False, encoding="utf-8")
    mat.to_csv(PROC / "availability_matrix_v2.csv", index=False, encoding="utf-8")
    comp.to_csv(PROC / "availability_components_v2.csv", index=False, encoding="utf-8")
    req.to_csv(PROC / "method_requirements.csv", index=False, encoding="utf-8")
    ret = obs[obs.statut_unification == "retenue"]
    summary = dict(
        observations_total=len(obs), observations_retenues=len(ret), doublons_signales=int((obs.statut_unification != "retenue").sum()),
        par_jeu=ret.jeu.value_counts().to_dict(), par_auteur=ret.auteur.value_counts().to_dict(),
        par_tradition=ret.tradition.value_counts().to_dict(),
        observations_sans_condition=int((ret.conditions == "").sum()),
        statuts_v2=mat.statut.value_counts().to_dict(), statuts_v1=v1.statut.value_counts().to_dict(),
        indicateurs=ind)
    (PROC / "availability_v2_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, default=str),
                                                       encoding="utf-8")
    return summary


if __name__ == "__main__":
    s = build_files()
    print(json.dumps({k: v for k, v in s.items() if k != "indicateurs"}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------------------------------------ Neo4j (v2)
# Ajout NON destructif (MERGE, aucune suppression) au graphe v1. Les relations documentaires portent `source_id` ;
# les relations d'analyse (établies par la lecture du projet) n'en portent pas (src/graphs/queries.py).
SOURCES_V2 = {  # source_id -> (auteur, œuvre, époque de rédaction) ; Arrien, Diodore et Plutarque existent déjà
    "curtius_thayer": ("Quinte-Curce", "Histoires d'Alexandre, texte latin (éd. Vogel, LacusCurtius)", "Ier s. apr. J.-C."),
    "justin_tertullian": ("Justin", "Abrégé de Trogue Pompée, livres XI–XII (trad. Watson, 1853)",
                          "IIe–IVe s. apr. J.-C. (date débattue)"),
    "strabo_thayer": ("Strabon", "Géographie XI et XV (trad. Jones, LacusCurtius)", "début du Ier s. apr. J.-C."),
    "pliny_perseus": ("Pline l'Ancien", "Histoire naturelle VI (trad. Bostock et Riley, 1855)", "Ier s. apr. J.-C."),
    "herodotus_perseus": ("Hérodote", "Histoires V (trad. Godley, 1920)", "Ve s. av. J.-C."),
    "xenophon_perseus": ("Xénophon", "Anabase I (trad. Brownson, 1922)", "IVe s. av. J.-C."),
}
AUTEUR_SOURCE = {"Arrien": "arrian_gutenberg", "Diodore de Sicile": "diodorus_thayer", "Plutarque": "plutarch_perseus",
                 **{a: sid for sid, (a, _, _) in SOURCES_V2.items()}}
# Composantes absentes : leur nature distingue l'absence de donnée de l'impossibilité d'identifier.
NATURE_MANQUE = {"Non documenté": "absence de donnée", "Partiellement documenté": "absence de donnée",
                 "Incertain": "incertitude", "Contradictoire": "contradiction",
                 "Non identifiable": "impossibilité d'identification", "Hypothèse non vérifiable": "hypothèse non vérifiable"}

NEO4J_V2 = {
    "sources": """UNWIND $rows AS r MERGE (s:Source {source_id: r.source_id}) SET s.work = r.work
        MERGE (a:Author {name: r.author}) SET a.written = r.written
        MERGE (s)-[w:WRITTEN_BY]->(a) SET w.source_id = r.source_id""",
    "passages": """UNWIND $rows AS r MERGE (p:Passage {citation: r.citation})
        WITH p, r MATCH (s:Source {source_id: r.source_id}) MERGE (p)-[i:IN_SOURCE]->(s) SET i.source_id = r.source_id""",
    "traditions": """UNWIND $rows AS r MERGE (t:Tradition {name: r.name}) SET t.independance_etablie = r.etablie""",
    "observations": """UNWIND $rows AS r MERGE (o:VerifiedObservation {cand_id: r.obs_id})
        SET o.portee = r.portee, o.conditions_v2 = r.conditions, o.cible = r.cible, o.valeur = r.valeur, o.unite = r.unite,
            o.qualificatif = r.qualificatif, o.repere = r.repere, o.remarque = r.remarque, o.auteur = r.auteur,
            o.tradition = r.tradition, o.nature_preuve = r.nature_preuve, o.jeu = r.jeu,
            o.statut_unification = r.statut_unification, o.verification = r.verification
        WITH o, r MATCH (p:Passage {citation: r.citation}) MERGE (o)-[e:EXTRACTED_FROM]->(p) SET e.source_id = r.source_id""",
    "anciennes": """UNWIND $rows AS r OPTIONAL MATCH (v:VerifiedObservation {cand_id: r.obs_id})
        OPTIONAL MATCH (c:Observation {obs_id: r.obs_id}) WITH coalesce(v, c) AS o, r WHERE o IS NOT NULL
        SET o.conditions_v2 = r.conditions, o.tradition = r.tradition, o.nature_preuve = r.nature_preuve,
            o.statut_unification = r.statut_unification, o.jeu = r.jeu""",
    "doublons": """UNWIND $rows AS r MATCH (a:VerifiedObservation {cand_id: r.a})
        OPTIONAL MATCH (vb:VerifiedObservation {cand_id: r.b}) OPTIONAL MATCH (ob:Observation {obs_id: r.b})
        WITH a, coalesce(vb, ob) AS b, r WHERE b IS NOT NULL MERGE (a)-[d:DUPLICATE_OF]->(b) SET d.raison = r.raison""",
    "in_tradition": """UNWIND $rows AS r OPTIONAL MATCH (v:VerifiedObservation {cand_id: r.obs_id})
        OPTIONAL MATCH (c:Observation {obs_id: r.obs_id}) WITH coalesce(v, c) AS o, r WHERE o IS NOT NULL
        MATCH (t:Tradition {name: r.tradition}) MERGE (o)-[:IN_TRADITION]->(t)""",
    "documents_segment": """UNWIND $rows AS r MATCH (o:VerifiedObservation {cand_id: r.obs_id}), (g:NarrativeSegment {segment: r.cible})
        MERGE (o)-[d:DOCUMENTS]->(g) SET d.source_id = r.source_id""",
    "documents_event": """UNWIND $rows AS r MATCH (o:VerifiedObservation {cand_id: r.obs_id}), (e:HistoricalEvent {event_id: r.cible})
        MERGE (o)-[d:DOCUMENTS]->(e) SET d.source_id = r.source_id""",
    "informs_v1": """MATCH ()-[r:INFORMS]->(:TestabilityCondition) WHERE r.matrice IS NULL SET r.matrice = 'v1'""",
    "informs": """UNWIND $rows AS r OPTIONAL MATCH (v:VerifiedObservation {cand_id: r.id})
        OPTIONAL MATCH (c0:Observation {obs_id: r.id}) OPTIONAL MATCH (d:DocumentedDecision {did: r.id})
        OPTIONAL MATCH (u:ArmyDivision {uid: r.id})
        WITH coalesce(v, c0, d, u) AS o, r WHERE o IS NOT NULL MATCH (c:TestabilityCondition {code: r.code})
        MERGE (o)-[i:INFORMS]->(c)
        ON CREATE SET i.matrice = 'v2'
        ON MATCH SET i.matrice = CASE WHEN i.matrice IN ['v1', 'v1+v2'] THEN 'v1+v2' ELSE 'v2' END""",
    "comparaisons": """UNWIND $rows AS r OPTIONAL MATCH (va:VerifiedObservation {cand_id: r.a}) OPTIONAL MATCH (oa:Observation {obs_id: r.a})
        OPTIONAL MATCH (vb:VerifiedObservation {cand_id: r.b}) OPTIONAL MATCH (ob:Observation {obs_id: r.b})
        WITH coalesce(va, oa) AS a, coalesce(vb, ob) AS b, r WHERE a IS NOT NULL AND b IS NOT NULL
        CALL (a, b, r) {
          WITH a, b, r WHERE r.verdict = 'concordance' MERGE (a)-[x:AGREES_WITH]->(b) SET x += r.props
          UNION WITH a, b, r WHERE r.verdict = 'contradiction' MERGE (a)-[x:DIVERGES_FROM]->(b) SET x += r.props
          UNION WITH a, b, r WHERE r.verdict = 'différence de contexte' MERGE (a)-[x:NOT_COMPARABLE_WITH]->(b) SET x += r.props
        }""",
    "decisions": """UNWIND $rows AS r MERGE (d:DocumentedDecision {did: r.did})
        SET d.choix = r.choix, d.option_retenue = r.option_retenue, d.decideur = r.decideur, d.sources = r.sources,
            d.remarque = r.remarque, d.information_option_rejetee = r.information_option_rejetee,
            d.motif_rapporte = r.motif_rapporte, d.preuves_verifiees = r.preuves_verifiees
        WITH d, r MATCH (g:NarrativeSegment {segment: r.segment_decision}) MERGE (d)-[:AT_SEGMENT]->(g)""",
    "divisions": """UNWIND $rows AS r MERGE (u:ArmyDivision {uid: r.uid})
        SET u.division = r.division, u.sources = r.sources, u.cible = r.cible, u.preuves_verifiees = r.preuves_verifiees
        WITH u, r OPTIONAL MATCH (g:NarrativeSegment {segment: r.segment}) OPTIONAL MATCH (e:HistoricalEvent {event_id: r.event})
        FOREACH (_ IN CASE WHEN g IS NULL THEN [] ELSE [1] END | MERGE (u)-[:AT_SEGMENT]->(g))
        FOREACH (_ IN CASE WHEN e IS NULL THEN [] ELSE [1] END | MERGE (u)-[:AT_EVENT]->(e))""",
    "preuves": """UNWIND $rows AS r OPTIONAL MATCH (d:DocumentedDecision {did: r.id}) OPTIONAL MATCH (u:ArmyDivision {uid: r.id})
        WITH coalesce(d, u) AS x, r WHERE x IS NOT NULL MATCH (p:Passage {citation: r.citation})
        MERGE (x)-[e:EVIDENCED_BY {extrait: r.extrait}]->(p) SET e.source_id = r.source_id, e.verifie = r.verifie""",
    "conditions": """UNWIND $rows AS r MERGE (c:TestabilityCondition {code: r.code}) SET c += r.props""",
    "composantes": """UNWIND $rows AS r MERGE (k:ConditionComponent {component_id: r.component_id})
        SET k.composante = r.composante, k.nature = r.nature, k.statut = r.statut, k.disponible = r.disponible,
            k.type_de_limite = r.type_de_limite
        WITH k, r MATCH (c:TestabilityCondition {code: r.code}) MERGE (k)-[:COMPONENT_OF]->(c)""",
    "lacunes": """UNWIND $rows AS r MERGE (g:InformationGap {gap_id: r.gap_id})
        SET g.description = r.description, g.nature = r.nature, g.type_de_limite = r.type_de_limite, g.code = r.code
        WITH g, r MATCH (c:TestabilityCondition {code: r.code}) MERGE (g)-[:MISSING_FOR]->(c)
        WITH g, r OPTIONAL MATCH (s:NarrativeSegment {segment: r.cible}) OPTIONAL MATCH (e:HistoricalEvent {event_id: r.cible})
        OPTIONAL MATCH (d:DocumentedDecision {did: r.cible})
        WITH g, coalesce(s, e, d) AS x WHERE x IS NOT NULL MERGE (g)-[:CONCERNS]->(x)""",
}
CONSTRAINTS_V2 = [
    "CREATE CONSTRAINT decision_id IF NOT EXISTS FOR (d:DocumentedDecision) REQUIRE d.did IS UNIQUE",
    "CREATE CONSTRAINT division_id IF NOT EXISTS FOR (u:ArmyDivision) REQUIRE u.uid IS UNIQUE",
    "CREATE CONSTRAINT component_id IF NOT EXISTS FOR (k:ConditionComponent) REQUIRE k.component_id IS UNIQUE",
    "CREATE CONSTRAINT gap_id IF NOT EXISTS FOR (g:InformationGap) REQUIRE g.gap_id IS UNIQUE",
    "CREATE CONSTRAINT tradition_name IF NOT EXISTS FOR (t:Tradition) REQUIRE t.name IS UNIQUE",
]


def neo4j_payload_v2() -> dict:
    obs = pd.read_csv(PROC / "unified_observations.csv").fillna("")
    mat = pd.read_csv(PROC / "availability_matrix_v2.csv").fillna("")
    comp = pd.read_csv(PROC / "availability_components_v2.csv").fillna("")
    segcov = pd.read_csv(PROC / "segment_coverage_v2.csv")
    evcov = pd.read_csv(PROC / "event_coverage_v2.csv")
    cmp_ = pd.read_csv(META / "source_comparisons.csv")
    dec = pd.read_csv(META / "documented_decisions.csv").fillna("")
    div = pd.read_csv(META / "army_divisions.csv").fillna("")
    evd = pd.read_csv(META / "decision_evidence.csv")
    a_obs = obs[obs.jeu.str.startswith("A")].assign(source_id=lambda d: d.auteur.map(AUTEUR_SOURCE),
                                                    verification=pd.read_csv(META / "verified_event_observations.csv")
                                                    .set_index("oid").verification.reindex(obs[obs.jeu.str.startswith("A")].obs_id).values)
    assert a_obs.source_id.notna().all()
    ret = obs[obs.statut_unification == "retenue"]
    passages = (a_obs[["citation", "source_id"]].drop_duplicates().to_dict("records")
                + evd[["citation", "source_id"]].drop_duplicates().to_dict("records"))
    docs_seg = [dict(obs_id=r.obs_id, cible=s, source_id=r.source_id) for r in a_obs.itertuples()
                for s in str(r.segments).split(";") if s]
    docs_ev = [dict(obs_id=r.obs_id, cible=e, source_id=r.source_id) for r in a_obs.itertuples()
               for e in str(r.episodes).split(";") if e]
    informs = [dict(id=r.obs_id, code=c) for r in ret.itertuples() for c in str(r.conditions).split(";") if c]
    for d in dec.itertuples():
        codes = ["G", "K"] + (["W"] if not d.motif_rapporte.startswith("non rapporté") else [])
        codes += ["C-alt"] if ("C-alt" in d.information_option_rejetee or d.information_option_rejetee.startswith("indirecte")) else []
        codes += ["P"] if "valeur (P)" in d.information_option_rejetee else []
        informs += [dict(id=d.did, code=c) for c in codes]
    informs += [dict(id=u.uid, code="U") for u in div.itertuples()]
    comparisons = [dict(a=r.a, b=r.b, verdict=r.verdict,
                        props=dict(groupe=r.groupe, sujet=r.sujet, condition=r.condition, ecart_relatif=float(r.ecart_relatif),
                                   independantes=bool(r.independantes), perimetres=f"{r.perimetre_a} / {r.perimetre_b}",
                                   regle="même grandeur et même périmètre ; concordance si écart relatif ≤ 10 %"))
                   for r in cmp_.itertuples()]
    divisions = []
    for u in div.itertuples():
        tok = re.findall(r"E\d\d(?:->E\d\d)?", str(u.cible))
        t = tok[0] if tok else ""
        divisions.append(dict(uid=u.uid, division=u.division, sources=u.sources, cible=u.cible,
                              preuves_verifiees=u.preuves_verifiees, segment=t if "->" in t else "",
                              event=t if t and "->" not in t else ""))
    keep = ["statut", "nature", "information_necessaire", "information_disponible", "unite_de_compte",
            "justification_denominateur", "observations", "exploitables", "couverture", "manques", "justification",
            "consequence", "ce_qui_est_etabli", "limite", "recherches_effectuees", "role", "methodes"]
    conditions = [dict(code=r["code"], props={("statut_v2" if k == "statut" else f"{k}_v2" if k in (
        "observations", "justification", "consequence") else k): (str(r[k]) if k not in ("observations", "exploitables")
                                                                  else int(r[k])) for k in keep})
                  for r in mat.to_dict("records")]
    for c in conditions:
        r = mat[mat.code == c["code"]].iloc[0]
        for k in ("traditions", "independantes_etablies", "concordances", "contradictions", "differences_de_contexte"):
            if str(r[k]) != "":
                c["props"][f"{k}_v2"] = int(float(r[k]))
    composantes = [dict(component_id=f"{r.code}-{i + 1}", code=r.code, composante=r.composante, nature=r.nature,
                        statut=r.statut, disponible=r.disponible, type_de_limite=r.type_de_limite)
                   for _, grp in comp.groupby("code", sort=False) for i, r in enumerate(grp.itertuples())]
    lacunes = []
    for r in segcov.itertuples():
        if r.statut != "coût complet documenté":
            lacunes.append(dict(gap_id=f"C-seg:{r.segment}", code="C-seg", cible=r.segment,
                                description=f"coût complet du segment non documenté ({r.statut})",
                                nature="absence de donnée", type_de_limite="limite des sources"))
    for r in evcov.itertuples():
        if r.D_total == 0:
            lacunes.append(dict(gap_id=f"D:{r.event_id}", code="D", cible=r.event_id,
                                description="aucun indicateur chiffré de difficulté", nature="absence de donnée",
                                type_de_limite="limite des sources"))
        if r.P_total == 0:
            lacunes.append(dict(gap_id=f"P:{r.event_id}", code="P", cible=r.event_id,
                                description="aucun indicateur économique chiffré", nature="absence de donnée",
                                type_de_limite="limite des sources"))
    for d in dec.itertuples():
        if "C-alt" not in d.information_option_rejetee and not d.information_option_rejetee.startswith("indirecte"):
            lacunes.append(dict(gap_id=f"C-alt:{d.did}", code="C-alt", cible=d.did,
                                description="coût de l'option rejetée non chiffré", nature="absence de donnée",
                                type_de_limite="limite historique fondamentale"))
    for k in composantes:
        if k["statut"] in ("Non identifiable", "Hypothèse non vérifiable", "Non documenté", "Incertain"):
            lacunes.append(dict(gap_id=f"{k['code']}:{k['component_id']}", code=k["code"], cible="",
                                description=k["composante"], nature=NATURE_MANQUE[k["statut"]],
                                type_de_limite=k["type_de_limite"]))
    for c in ("K", "H1", "W"):
        r = mat[mat.code == c].iloc[0]
        lacunes.append(dict(gap_id=f"{c}:hypothese", code=c, cible="", description=r.manques,
                            nature="hypothèse non vérifiable", type_de_limite=r.limite))
    traditions = [dict(name=t, etablie=t in INDEP_ETABLIE) for t in sorted(set(ret.tradition))]
    return dict(
        sources=[dict(source_id=k, author=a, work=w, written=c) for k, (a, w, c) in SOURCES_V2.items()],
        passages=passages, traditions=traditions,
        observations=a_obs.drop(columns=["remarque"]).assign(remarque=a_obs.remarque.astype(str)).to_dict("records"),
        anciennes=obs[~obs.jeu.str.startswith("A")][["obs_id", "conditions", "tradition", "nature_preuve",
                                                       "statut_unification", "jeu"]].to_dict("records"),
        doublons=[dict(a=k, b=v[0], raison=v[1]) for k, v in DOUBLONS.items()],
        in_tradition=ret[["obs_id", "tradition"]].to_dict("records"),
        documents_segment=docs_seg, documents_event=docs_ev, informs=informs, comparaisons=comparisons,
        decisions=dec.to_dict("records"), divisions=divisions, preuves=evd.to_dict("records"),
        conditions=conditions, composantes=composantes, lacunes=lacunes)


def import_neo4j(drv) -> dict[str, int]:
    """Ajout NON destructif (MERGE, aucune suppression). Ordre : nœuds, puis relations."""
    pl = neo4j_payload_v2()
    with drv.session() as s:
        for c in CONSTRAINTS_V2:
            s.run(c)
        for k in ("sources", "passages", "traditions", "observations", "anciennes", "doublons", "in_tradition",
                  "documents_segment", "documents_event", "decisions", "divisions", "preuves", "conditions",
                  "composantes", "lacunes", "comparaisons"):
            s.run(NEO4J_V2[k], rows=pl[k])
        s.run(NEO4J_V2["informs_v1"])
        s.run(NEO4J_V2["informs"], rows=pl["informs"])
    return {k: len(v) for k, v in pl.items()}
