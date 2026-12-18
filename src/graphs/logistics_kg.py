"""Graphe Neo4j de la logistique de marche (mission v3, phase D) : ajout NON destructif au graphe du projet.

Correspondance avec le schéma du sujet : Ship → Army ; Port → Place ; Leg → Leg ; Route → Route ;
WeatherZone → WeatherZone (normales mensuelles) ; Regulation → Constraint. Relations du sujet conservées :
DEPARTS_FROM, ARRIVES_AT, CROSSES, SUBJECT_TO, APPLIES_TO. S'y ajoutent HAS_RESOURCE (effectifs documentés),
HAS_LEG et FOR_ARMY (routes enregistrées), MEASURES et ASSESSES (résistance), FROM_SOURCE (paramètres).

Le solveur lit ses entrées par Cypher (requête Q28, fonction solver_inputs) ; si la base est indisponible, il le dit
(aucun repli silencieux sur les fichiers).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
META, PROC = ROOT / "Data" / "metadata", ROOT / "Data" / "processed"
ARMY_ID = "ARMEE-ALEXANDRE"
SOURCE_ID = {"arrien": "arrian_gutenberg", "diodore": "diodorus_thayer", "plutarque": "plutarch_perseus",
             "curce": "curtius_thayer", "justin": "justin_tertullian"}
EXTERNAL_SOURCES = {  # source_id -> (auteur ou organisme, œuvre, époque)
    "herodotus_perseus": ("Hérodote", "Histoires V et VII (trad. Godley, 1920)", "Ve s. av. J.-C."),
    "thucydides_perseus": ("Thucydide", "Histoire de la guerre du Péloponnèse IV (trad. Crawley)", "Ve s. av. J.-C."),
    "polybius_thayer": ("Polybe", "Histoires VI (trad. Paton, LacusCurtius)", "IIe s. av. J.-C."),
    "smith_dictionary": ("W. Smith et al.", "A Dictionary of Greek and Roman Antiquities (1890)", "XIXe s."),
    "who_water_2020": ("OMS", "Domestic water quantity, service level and health, 2e éd. (2020)", "XXIe s."),
    "omafra_water_2023": ("OMAFRA (Ontario)", "Water requirements of livestock (2023)", "XXIe s."),
    "fao_energy_2004": ("FAO/OMS/UNU", "Human energy requirements (2004)", "XXIe s."),
    "usda_ah697": ("USDA", "Agricultural Handbook 697 (1992)", "XXe s."),
    "usda_fdc": ("USDA", "FoodData Central (SR Legacy)", "XXIe s."),
    "orbis_v2": ("Meeks, Scheidel, Weiland, Arcenas", "ORBIS v2 Network Edge and Node Tables (2014)", "XXIe s."),
    "nasa_power": ("NASA LaRC", "POWER, climatologie MERRA-2 2001–2025", "XXIe s."),
    "open_meteo_elevation": ("Open-Meteo", "API d'élévation (Copernicus DEM GLO-90)", "XXIe s."),
}
PARAM_SOURCE = {"RA01": "herodotus_perseus", "RA02": "thucydides_perseus", "RA03": "polybius_thayer",
                "RA04": "polybius_thayer", "ME01": "smith_dictionary", "ME02": "smith_dictionary",
                "ME03": "smith_dictionary", "ME04": "smith_dictionary", "ME05": "smith_dictionary",
                "BE01": "who_water_2020", "BE02": "who_water_2020", "BE03": "who_water_2020",
                "BE04": "omafra_water_2023", "BE05": "fao_energy_2004", "BE06": "fao_energy_2004", "BE07": "usda_ah697",
                "BE08": "usda_ah697", "BE09": "usda_ah697", "BE10": "orbis_v2", "BE11": "usda_fdc", "BE12": "usda_fdc",
                "BE13": "usda_fdc"}
CONSTRAINTS = [  # (id, type, description, source ou statut, contraignant)
    ("C-NEIGE", "neige", "chute de neige moyenne ≥ 1 mm/jour sur une zone traversée (normales NASA POWER)", "protocole v3, section C", True),
    ("C-CHALEUR", "chaleur", "température maximale ≥ 35 °C sur une zone traversée", "protocole v3, section C", True),
    ("C-PLUIE", "fortes pluies", "précipitations ≥ 5 mm/jour sur une zone traversée", "protocole v3, section C", False),
    ("C-ALTITUDE", "col élevé", "altitude échantillonnée ≥ 3 000 m", "protocole v3, section C", False),
    ("C-EAU", "eau emportée", "au plus 4 jours d'eau (« In four days their water had given out », Diodore 17.49)", "SU04", True),
    ("C-VIVRES", "vivres emportés", "au plus 30 jours de vivres avec les bagages (Plutarque 15, d'après Douris)", "SU01", True),
    ("C-LEGERE", "colonne légère", "2 jours de vivres (Arrien 3.21 ; Quinte-Curce 7.11)", "SU02 ; SU03", False),
]

# Route du sujet = itinéraire DÉCRIT par les sources (étapes attestées, tracé inconnu) ; aucun itinéraire optimisé
# n'est enregistré sur une géographie réelle (décision du 2026-12-16 : l'optimisation tourne sur réseaux abstraits).
ROUTES = [
    ("DOC-HK", "HK", "traversée de l'Hindou Kouch puis Bactriane (Alexandre, 329)", ["HK-a", "HK-b", "HK-c", "HK-d"],
     "Arrien 3.28–3.29 ; Diodore 17.83 ; Quinte-Curce 7.3"),
    ("DOC-GD-COTE", "GD", "route côtière (Alexandre, 325)", ["GD-c1", "GD-c2", "GD-c3", "GD-c4"], "Arrien 6.21–6.28"),
    ("DOC-GD-INTERIEUR", "GD", "route intérieure (Cratère, 325)", ["GD-i1", "GD-i2", "GD-i3"], "Arrien 6.17"),
    ("DOC-PG-PORTES", "PG", "par les Portes persiques (Alexandre, hiver 331–330)", ["PG-1", "PG-2"],
     "Arrien 3.18 ; Diodore 17.68 ; Quinte-Curce 5.3"),
    ("DOC-PG-CHARIOTS", "PG", "route des chariots (Parménion, hiver 331–330)", ["PG-3"], "Arrien 3.18 ; Quinte-Curce 5.3.16"),
]

IMPORT = {
    "sources": """UNWIND $rows AS r MERGE (s:Source {source_id: r.source_id}) SET s.work = r.work
        MERGE (a:Author {name: r.author}) SET a.written = r.written
        MERGE (s)-[w:WRITTEN_BY]->(a) SET w.source_id = r.source_id""",
    "army": """MERGE (a:Army {army_id: $id}) SET a.nom = "Armée d'Alexandre", a.periode = '334–323 av. J.-C.',
        a.note = 'véhicule du sujet (Ship) ; effectifs documentés par HAS_RESOURCE'""",
    "resources": """UNWIND $rows AS r MERGE (x:Resource {res_id: r.res_id}) SET x.nom = r.nom, x.unite = r.unite,
        x.besoin = r.besoin, x.statut = r.statut""",
    "passages": """UNWIND $rows AS r MERGE (p:Passage {citation: r.citation})
        WITH p, r MATCH (s:Source {source_id: r.source_id}) MERGE (p)-[i:IN_SOURCE]->(s) SET i.source_id = r.source_id""",
    "observations": """UNWIND $rows AS r MERGE (o:VerifiedObservation {cand_id: r.obs_id})
        SET o.portee = r.portee, o.valeur = r.valeur, o.unite = r.unite, o.repere = r.repere, o.cible = r.cible,
            o.remarque = r.remarque, o.tradition = r.tradition, o.verification = r.verification, o.jeu = r.jeu
        WITH o, r MATCH (p:Passage {citation: r.citation}) MERGE (o)-[e:EXTRACTED_FROM]->(p) SET e.source_id = r.source_id""",
    "has_resource": """UNWIND $rows AS r MATCH (a:Army {army_id: $id}), (x:Resource {res_id: r.res_id})
        MERGE (a)-[h:HAS_RESOURCE {obs_id: r.obs_id, res_id: r.res_id}]->(x)
        SET h.annee = r.annee, h.nature = r.nature, h.bas = r.bas, h.haut = r.haut, h.unite = r.unite,
            h.rattachement = r.rattachement, h.source_id = r.source_id, h.citation = r.citation""",
    "places": """UNWIND $rows AS r MERGE (p:Place {place_id: r.place_id})
        ON CREATE SET p.title = r.nom, p.lat = r.lat, p.lon = r.lon, p.note = r.note""",
    "zones": """UNWIND $rows AS r MERGE (z:WeatherZone {zone_id: r.zone_id})
        SET z.nom = r.nom, z.lat = r.lat, z.lon = r.lon, z.altitude_m = r.altitude_m, z.tmax = r.tmax, z.tmoy = r.tmoy,
            z.tmin = r.tmin, z.tmax_sd = r.tmax_sd, z.tmax_abs = r.tmax_abs, z.pluie = r.pluie, z.neige = r.neige,
            z.source = 'NASA POWER (MERRA-2) 2001–2025 : tmax/tmin = moyennes des extrêmes journaliers ; tmax_abs = maximum absolu'""",
    "legs": """UNWIND $rows AS r MERGE (l:Leg {leg_id: r.leg_id})
        SET l.cas = r.cas, l.nature = r.nature, l.option = r.option, l.distance_bas_km = r.distance_bas_km,
            l.distance_haut_km = r.distance_haut_km, l.distance_orthodromique_km = r.distance_orthodromique_km,
            l.altitude_max_m = r.altitude_max_m, l.justification = r.justification,
            l.note = CASE WHEN r.nature = 'corridor modélisé' THEN 'corridor modélisé, pas une route attestée'
                     ELSE 'variante nommée par les sources, tracé inconnu' END
        WITH l, r MATCH (a:Place {place_id: r.de_place}), (b:Place {place_id: r.vers_place})
        MERGE (l)-[:DEPARTS_FROM]->(a) MERGE (l)-[:ARRIVES_AT]->(b)""",
    "stages": """UNWIND $rows AS r MATCH (p:Place {place_id: r.place_id})
        SET p.case_node = r.node_id, p.eau = r.eau, p.vivres = r.vivres, p.ressources_justification = r.justification""",
    "crosses": """UNWIND $rows AS r MATCH (l:Leg {leg_id: r.leg_id}), (z:WeatherZone {zone_id: r.zone_id})
        MERGE (l)-[c:CROSSES]->(z) SET c.ordre = r.ordre""",
    "located": """UNWIND $rows AS r MATCH (z:WeatherZone {zone_id: r.zone_id}), (p:Place {place_id: r.place_id})
        MERGE (z)-[:LOCATED_AT]->(p)""",
    "constraints": """UNWIND $rows AS r MERGE (c:Constraint {constraint_id: r.id})
        SET c.type = r.type, c.description = r.description, c.source = r.source, c.contraignant = r.contraignant
        WITH c MATCH (a:Army {army_id: $id}) MERGE (c)-[ap:APPLIES_TO]->(a) SET ap.note = 'armée en marche'""",
    # relations dérivées du climat : resynchronisées (celles qui ne sont plus dans le calcul sont retirées)
    "subject_to_sync": """MATCH (l:Leg)-[s:SUBJECT_TO]->(c:Constraint) WHERE l.leg_id IN $legs
        AND NOT [l.leg_id, c.constraint_id] IN $keep DELETE s""",
    "subject_to": """UNWIND $rows AS r MATCH (l:Leg {leg_id: r.leg_id}), (c:Constraint {constraint_id: r.cid})
        MERGE (l)-[s:SUBJECT_TO]->(c) SET s.mois = r.mois""",
    "routes": """UNWIND $rows AS r MERGE (x:Route {route_id: r.route_id})
        SET x.cas = r.cas, x.nom = r.nom, x.sources = r.sources, x.nature = 'itinéraire décrit par les sources',
            x.note = 'étapes attestées, tracé inconnu ; ni optimisé ni recommandé'
        WITH x, r MATCH (a:Army {army_id: $id}) MERGE (x)-[:FOR_ARMY]->(a)
        WITH x, r UNWIND range(0, size(r.legs) - 1) AS i MATCH (l:Leg {leg_id: r.legs[i]})
        MERGE (x)-[h:HAS_LEG]->(l) SET h.ordre = i""",
    "params": """UNWIND $rows AS r MERGE (p:Parameter {param_id: r.param_id})
        SET p.groupe = r.groupe, p.parametre = r.parametre, p.valeur = r.valeur, p.unite = r.unite, p.statut = r.statut,
            p.extraits = r.extraits, p.remarque = r.remarque
        WITH p, r MATCH (s:Source {source_id: r.source_id}) MERGE (p)-[f:FROM_SOURCE]->(s) SET f.source_id = r.source_id""",
    "criteria": """UNWIND $rows AS r MERGE (c:ResistanceCriterion {crit_id: r.crit_id})
        SET c.episode = r.episode, c.critere = r.critere, c.documente = r.documente, c.bas = r.bas, c.haut = r.haut,
            c.sources = r.sources
        WITH c, r MATCH (e:HistoricalEvent {event_id: r.episode}) MERGE (c)-[:ASSESSES]->(e)""",
    "measures": """UNWIND $rows AS r MATCH (c:ResistanceCriterion {crit_id: r.crit_id})
        OPTIONAL MATCH (v:VerifiedObservation {cand_id: r.obs_id}) OPTIONAL MATCH (o:Observation {obs_id: r.obs_id})
        WITH c, coalesce(v, o) AS x, r WHERE x IS NOT NULL MERGE (x)-[m:MEASURES]->(c) SET m.retenu = r.retenu""",
    "assessments": """UNWIND $rows AS r MATCH (e:HistoricalEvent {event_id: r.episode})
        SET e.resistance_classable = r.classable, e.resistance_rang_moyen = r.rang_moyen, e.resistance_rang_p05 = r.rang_p05,
            e.resistance_rang_p95 = r.rang_p95, e.D_bas = r.D_bas, e.D_haut = r.D_haut, e.resistance_note =
            'résistance observée dans les sources (SMAA, protocole v3 A) : aucune valeur de recommandation'""",
}
CONSTRAINTS_DB = [f"CREATE CONSTRAINT {n} IF NOT EXISTS FOR (x:{l}) REQUIRE x.{k} IS UNIQUE" for n, l, k in (
    ("army_id", "Army", "army_id"), ("resource_id", "Resource", "res_id"), ("leg_id", "Leg", "leg_id"),
    ("route_id", "Route", "route_id"), ("zone_id", "WeatherZone", "zone_id"), ("constraint_id", "Constraint", "constraint_id"),
    ("param_id", "Parameter", "param_id"), ("crit_id", "ResistanceCriterion", "crit_id"))]


def _citation_source(cit: str) -> str:
    for k, v in (("Arr.", "arrien"), ("Diod.", "diodore"), ("Plut.", "plutarque"), ("Curt.", "curce"), ("Just.", "justin")):
        if cit.startswith(k):
            return SOURCE_ID[v]
    raise ValueError(cit)


def payload() -> dict:
    army = pd.read_csv(META / "army_strength.csv")
    sup = pd.read_csv(META / "supply_observations.csv")
    wx = pd.read_csv(META / "weather_observations.csv")
    res = pd.read_csv(META / "resistance_observations.csv")
    par = pd.read_csv(META / "logistics_parameters.csv")
    nodes = pd.read_csv(PROC / "case_nodes.csv")
    legs = pd.read_csv(PROC / "case_legs.csv")
    cl = pd.read_csv(PROC / "climate_monthly.csv")
    iv = pd.read_csv(PROC / "resistance_intervals.csv")
    smaa = pd.read_csv(PROC / "resistance_smaa.csv")
    D = pd.read_csv(PROC / "resistance_D.csv").set_index("episode")
    # observations nouvelles (effectifs, ravitaillement, météo, résistance) : VerifiedObservation
    obs = []
    for r in army.itertuples():
        obs.append(dict(obs_id=r.obs_id, citation=r.citation, portee="effectif de l'armée", valeur=f"{r.fantassins_bas}–{r.fantassins_haut} fantassins ; {r.cavaliers_bas}–{r.cavaliers_haut} cavaliers",
                        unite="hommes", repere=r.extrait, cible=r.rattachement, remarque=str(r.remarque), tradition=r.tradition,
                        verification=r.verification, jeu="logistique (2026-12-13)"))
    for r in sup.itertuples():
        obs.append(dict(obs_id=r.obs_id, citation=r.citation, portee=r.categorie, valeur=str(r.valeur), unite=str(r.unite),
                        repere=r.extrait, cible=r.rattachement, remarque=str(r.remarque), tradition=r.tradition,
                        verification=r.verification, jeu="logistique (2026-12-13)"))
    for r in wx.itertuples():
        obs.append(dict(obs_id=r.obs_id, citation=r.citation, portee=f"météo : {r.phenomene}", valeur=r.saison, unite="",
                        repere=r.extrait, cible=r.rattachement, remarque=str(r.remarque), tradition=r.tradition,
                        verification=r.verification, jeu="logistique (2026-12-13)"))
    for r in res[res.origine.str.startswith("nouvelle")].itertuples():
        obs.append(dict(obs_id=r.obs_id, citation=r.citation.split(" ; ")[0], portee=f"résistance : {r.critere}",
                        valeur=f"{r.borne_basse}–{r.borne_haute}", unite="", repere=r.extraits, cible=r.episode,
                        remarque=str(r.remarque), tradition=r.tradition, verification=r.verification, jeu="résistance (2026-12-13)"))
    for o in obs:
        o["source_id"] = _citation_source(o["citation"])
    passages = [dict(citation=o["citation"], source_id=o["source_id"]) for o in obs]
    # effectifs → HAS_RESOURCE (fantassins, cavaliers)
    hr = []
    for r in army.itertuples():
        for res_id, lo, hi in (("fantassins", r.fantassins_bas, r.fantassins_haut), ("cavaliers", r.cavaliers_bas, r.cavaliers_haut)):
            if pd.notna(lo) or pd.notna(hi):
                hr.append(dict(res_id=res_id, obs_id=r.obs_id, annee=int(r.annee), nature=r.nature,
                               bas=None if pd.isna(lo) else float(lo), haut=None if pd.isna(hi) else float(hi),
                               unite="hommes", rattachement=r.rattachement,
                               source_id=_citation_source(r.citation), citation=r.citation))
    # autonomies documentées → HAS_RESOURCE (vivres, eau) ; l'année n'est pas imputée (rattachement à l'épisode)
    for r in sup[sup.categorie.isin(["vivres emportés", "autonomie en eau"])].itertuples():
        hr.append(dict(res_id="vivres" if r.categorie == "vivres emportés" else "eau", obs_id=r.obs_id, annee=None,
                       nature=r.categorie, bas=float(r.valeur), haut=float(r.valeur), unite=str(r.unite),
                       rattachement=r.rattachement, source_id=_citation_source(r.citation), citation=r.citation))
    resources = [dict(res_id="fantassins", nom="fantassins", unite="hommes", besoin="1 chénice de blé/jour ; eau W(T)", statut="effectif documenté"),
                 dict(res_id="cavaliers", nom="cavaliers (et chevaux)", unite="hommes", besoin="cheval : 26–39 L d'eau, 7,57 kg d'orge/jour", statut="effectif documenté"),
                 dict(res_id="vivres", nom="vivres emportés", unite="jours d'autonomie", besoin="≤ 30 jours (bagages), 2 jours (colonne légère)", statut="autonomie documentée"),
                 dict(res_id="eau", nom="eau emportée", unite="jours d'autonomie", besoin="≤ 4 jours", statut="autonomie documentée")]
    # lieux : nœuds des cas (réutilise les Place existantes, en crée pour les points de passage)
    places, stages = [], []
    for r in nodes.itertuples():
        pid = r.place_id if isinstance(r.place_id, str) and r.place_id else f"echantillon:{r.point_id}"
        places.append(dict(place_id=pid, nom=r.nom, lat=float(r.lat), lon=float(r.lon),
                           note="point d'échantillonnage, pas un lieu attesté" if pid.startswith("echantillon") else "lieu Pleiades"))
        stages.append(dict(place_id=pid, node_id=r.node_id, eau=r.eau, vivres=r.vivres, justification=r.justification))
    pid_of = dict(zip(nodes.node_id, [p["place_id"] for p in places]))
    legrows = [dict(r._asdict(), de_place=pid_of[r.de], vers_place=pid_of[r.vers]) for r in legs.itertuples(index=False)]
    zones = []
    for pid, g in cl.groupby("point_id"):
        g = g.sort_values("mois")
        zones.append(dict(zone_id=pid, nom=g.nom.iloc[0], lat=float(g.lat.iloc[0]), lon=float(g.lon.iloc[0]),
                          altitude_m=float(g.altitude_m.iloc[0]), tmax=[float(v) for v in g.tmax_c],
                          tmoy=[float(v) for v in g.tmoy_c], tmin=[float(v) for v in g.tmin_c],
                          tmax_sd=[float(v) for v in g.tmax_sd_c], tmax_abs=[float(v) for v in g.tmax_abs_c],
                          pluie=[float(v) for v in g.pluie_mm_j],
                          neige=[float(v) for v in g.neige_mm_j]))
    zone_by = {z["zone_id"]: z for z in zones}
    crosses = [dict(leg_id=r.leg_id, zone_id=z, ordre=i) for r in legs.itertuples() for i, z in enumerate(r.points_climat.split(";"))]
    pt_place = cl.drop_duplicates("point_id").set_index("point_id").place_id
    located = [dict(zone_id=z, place_id=pt_place[z]) for z in pt_place.index if isinstance(pt_place[z], str) and pt_place[z]]
    places_known = {pl["place_id"] for pl in places}
    for z in located:                       # lieu des épisodes : déjà dans le graphe (Place Pleiades) ; sinon créé
        if z["place_id"] not in places_known:
            g = cl[cl.point_id == z["zone_id"]].iloc[0]
            places.append(dict(place_id=z["place_id"], nom=g.nom, lat=float(g.lat), lon=float(g.lon), note="lieu Pleiades"))
            places_known.add(z["place_id"])
    subj = []
    for r in legs.itertuples():
        zs = [zone_by[z] for z in r.points_climat.split(";")]
        for cid, key, thr in (("C-NEIGE", "neige", 1.0), ("C-CHALEUR", "tmax", 35.0), ("C-PLUIE", "pluie", 5.0)):
            mois = [m + 1 for m in range(12) if any(z[key][m] >= thr for z in zs)]
            if mois:
                subj.append(dict(leg_id=r.leg_id, cid=cid, mois=mois))
        if r.altitude_max_m >= 3000:
            subj.append(dict(leg_id=r.leg_id, cid="C-ALTITUDE", mois=list(range(1, 13))))
        for cid in ("C-EAU", "C-VIVRES"):
            subj.append(dict(leg_id=r.leg_id, cid=cid, mois=list(range(1, 13))))
    params = [dict(r._asdict(), valeur=str(r.valeur), source_id=PARAM_SOURCE[r.param_id]) for r in par.itertuples(index=False)]
    crit = []
    main = iv[iv.scenario == "enveloppe"]
    for r in main.itertuples():
        crit.append(dict(crit_id=f"{r.episode}-{r.critere}", episode=r.episode, critere=r.critere, documente=bool(r.documente),
                         bas=None if pd.isna(r.bas) else float(r.bas), haut=None if pd.isna(r.haut) else float(r.haut),
                         sources=str(r.sources)))
    meas = [dict(crit_id=f"{r.episode}-{r.critere}", obs_id=r.obs_id, retenu=bool(r.retenu)) for r in res.itertuples()]
    m = smaa[(smaa.scenario == "enveloppe") & (smaa.variante == "principale")].set_index("episode")
    assess = [dict(episode=e, classable=bool(D.loc[e, "classable"]),
                   rang_moyen=float(m.loc[e, "rang_moyen"]) if e in m.index else None,
                   rang_p05=int(m.loc[e, "rang_p05"]) if e in m.index else None,
                   rang_p95=int(m.loc[e, "rang_p95"]) if e in m.index else None,
                   D_bas=float(D.loc[e, "D_bas"]), D_haut=float(D.loc[e, "D_haut"])) for e in D.index]
    return dict(
        sources=[dict(source_id=k, author=a, work=w, written=c) for k, (a, w, c) in EXTERNAL_SOURCES.items()],
        resources=resources, passages=passages, observations=obs, has_resource=hr, places=places, zones=zones,
        legs=legrows, stages=stages, crosses=crosses, located=located,
        constraints=[dict(id=c[0], type=c[1], description=c[2], source=c[3], contraignant=c[4]) for c in CONSTRAINTS],
        subject_to=subj, params=params, criteria=crit, measures=meas, assessments=assess,
        routes=[dict(route_id=a, cas=b, nom=c, legs=d, sources=e) for a, b, c, d, e in ROUTES])


def import_neo4j(drv) -> dict[str, int]:
    pl = payload()
    with drv.session() as s:
        for c in CONSTRAINTS_DB:
            s.run(c)
        s.run(IMPORT["sources"], rows=pl["sources"])
        s.run(IMPORT["army"], id=ARMY_ID)
        for k in ("resources", "passages", "observations", "places", "zones", "legs", "stages", "crosses", "located",
                  "params", "criteria", "measures", "assessments"):
            s.run(IMPORT[k], rows=pl[k])
        s.run(IMPORT["has_resource"], rows=pl["has_resource"], id=ARMY_ID)
        s.run(IMPORT["constraints"], rows=pl["constraints"], id=ARMY_ID)
        s.run(IMPORT["subject_to_sync"], legs=[x["leg_id"] for x in pl["legs"]],
              keep=[[x["leg_id"], x["cid"]] for x in pl["subject_to"]])
        s.run(IMPORT["subject_to"], rows=pl["subject_to"])
        s.run(IMPORT["routes"], rows=pl["routes"], id=ARMY_ID)
    return {k: len(v) for k, v in pl.items()}


# ------------------------------------------------------------------------------- entrées du solveur (Cypher)
SOLVER_INPUTS = """
MATCH (l:Leg {cas: $cas})-[:DEPARTS_FROM]->(a:Place), (l)-[:ARRIVES_AT]->(b:Place)
MATCH (l)-[c:CROSSES]->(z:WeatherZone)
WITH l, a, b, z ORDER BY c.ordre
WITH l, a, b, collect(z {.zone_id, .tmax, .tmax_sd, .neige, .pluie, .altitude_m}) AS zones
RETURN l.leg_id AS leg_id, l.option AS option, l.nature AS nature, a.case_node AS de, b.case_node AS vers,
       a.eau AS eau_de, a.vivres AS vivres_de, b.eau AS eau_vers, b.vivres AS vivres_vers,
       l.distance_orthodromique_km AS distance_orthodromique_km,
       l.distance_bas_km AS distance_bas_km, l.distance_haut_km AS distance_haut_km, l.altitude_max_m AS altitude_max_m,
       zones,
       COLLECT { MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(a) WHERE e.D_bas IS NOT NULL
                 RETURN e {.event_id, .D_bas, .D_haut, .resistance_classable} } AS episodes_de,
       COLLECT { MATCH (e:HistoricalEvent)-[:OCCURRED_AT]->(b) WHERE e.D_bas IS NOT NULL
                 RETURN e {.event_id, .D_bas, .D_haut, .resistance_classable} } AS episodes_vers
ORDER BY leg_id
"""
# Paramètres de besoins (nœuds Parameter, sources vérifiées) et autonomies documentées (HAS_RESOURCE de l'armée)
SOLVER_PARAMS = """
MATCH (p:Parameter)-[:FROM_SOURCE]->(s:Source)
RETURN p.param_id AS param_id, p.valeur AS valeur, p.unite AS unite, s.source_id AS source_id ORDER BY param_id
"""
SOLVER_AUTONOMY = """
MATCH (:Army {army_id: $army})-[h:HAS_RESOURCE]->(r:Resource) WHERE r.res_id IN ['eau', 'vivres']
RETURN r.res_id AS ressource, h.obs_id AS obs_id, h.bas AS jours, h.citation AS citation ORDER BY obs_id
"""


def solver_inputs(drv, cas: str) -> pd.DataFrame:
    with drv.session() as s:
        rows = [r.data() for r in s.run(SOLVER_INPUTS, cas=cas)]
    if not rows:
        raise ValueError(f"aucun arc pour le cas {cas} dans Neo4j (lancer tools/neo4j_import.py)")
    return pd.DataFrame(rows)


def solver_parameters(drv) -> dict:
    """Paramètres du solveur lus par Cypher ; dérivations (masses volumiques, conversions) faites ici, documentées.

    - masse volumique du blé = masse / volume d'un boisseau (BE07 / BE09) ; de l'orge : BE08 / BE09 ;
    - ration (kg de blé par homme et par jour) = RA01 chénices × ME01 L × masse volumique du blé ;
    - orge d'un cheval (kg/jour) = RA04 médimnes par mois × ME02 L × masse volumique de l'orge / 30 jours ;
    - eau d'un homme : BE01 (4,5 L, plancher), BE02 (6 L à 25 °C en travail dur), BE03 (25 L, plafond) ;
    - eau d'un cheval : BE04 (26–39 L) ; vitesse de route : BE10 (ORBIS) ;
    - autonomies en jours : eau (SU04), vivres avec bagages (SU01) et colonne légère (SU02, SU03).
    """
    with drv.session() as s:
        par = {r["param_id"]: r for r in (x.data() for x in s.run(SOLVER_PARAMS))}
        aut = [x.data() for x in s.run(SOLVER_AUTONOMY, army=ARMY_ID)]
    need = {"RA01", "RA02", "RA03", "RA04", "ME01", "ME02", "ME03", "ME04", "ME05", "BE01", "BE02", "BE03", "BE04",
            "BE07", "BE08", "BE09", "BE10"}
    if not need <= set(par) or not aut:
        raise ValueError(f"paramètres absents de Neo4j : {sorted(need - set(par))} (lancer tools/neo4j_import.py)")
    num = lambda k: float(str(par[k]["valeur"]).replace(",", "."))  # noqa: E731
    lo, hi = (float(x) for x in str(par["BE04"]["valeur"]).replace("–", "-").split("-"))
    rho_ble, rho_orge = num("BE07") / num("BE09"), num("BE08") / num("BE09")
    by = {}
    for a in aut:
        by.setdefault(a["ressource"], []).append(a)
    vivres = sorted({int(a["jours"]) for a in by.get("vivres", [])})
    eau = sorted({int(a["jours"]) for a in by.get("eau", [])})
    if len(vivres) != 2 or len(eau) != 1:
        raise ValueError(f"autonomies inattendues dans Neo4j : vivres {vivres}, eau {eau}")
    return dict(vitesse=num("BE10"), ration_kg=num("RA01") * num("ME01") * rho_ble,
                orge_kg=num("RA04") * num("ME02") * rho_orge / 30.0, eau_min=num("BE01"), eau_25=num("BE02"),
                eau_max=num("BE03"), cheval_eau=(lo, hi), autonomie_eau=eau[0],
                autonomie_vivres={"bagages": vivres[1], "legere": vivres[0]},
                rations={"RA01": num("RA01") * num("ME01") * rho_ble,                 # Hérodote : blé
                         "RA02": num("RA02") * num("ME01") * rho_orge,                # Thucydide : farine d'orge
                         "RA03": num("RA03") * num("ME02") * rho_ble / 30.0},         # Polybe : blé, par mois
                stade_km=(num("ME03") * num("ME05") / 1000.0, num("ME04") * num("ME05") / 1000.0),
                provenance={k: par[k]["source_id"] for k in sorted(need)} | {
                    "autonomies": "; ".join(f"{a['obs_id']} ({a['citation']})" for a in aut)})


REPORTED_SPEEDS = """
MATCH (o:VerifiedObservation)-[:EXTRACTED_FROM]->(p:Passage) WHERE o.cand_id IN $ids
RETURN o.cand_id AS obs_id, p.citation AS citation, o.valeur AS valeur, o.unite AS unite, o.repere AS extrait
ORDER BY obs_id
"""


def reported_speeds(drv, ids=("A124", "K0071", "A100")) -> pd.DataFrame:
    """Vitesses de marche rapportées par le corpus vérifié (lues par Cypher)."""
    with drv.session() as s:
        rows = [r.data() for r in s.run(REPORTED_SPEEDS, ids=list(ids))]
    if len(rows) != len(ids):
        raise ValueError("vitesses rapportées absentes de Neo4j")
    return pd.DataFrame(rows)
