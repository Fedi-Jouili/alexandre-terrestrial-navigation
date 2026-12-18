"""Matrice de disponibilité des informations nécessaires à un test d'optimalité (DM2, Q4) et provenance Neo4j.

Entrées (toutes vérifiées ou curées, aucune valeur inventée) :
- Data/metadata/verified_segment_observations.csv  (137 repérages d'Arrien vérifiés un par un)
- Data/processed/historical_observations.csv         (8 observations curées O01–O08, Arrien/Diodore/Plutarque)
- Data/metadata/curated_events_arrian.csv            (25 événements, 24 segments narratifs consécutifs)
Sorties :
- Data/processed/availability_matrix.csv              (une ligne par condition de testabilité)
- Data/processed/segment_information_coverage.csv     (ce qui est documenté pour chaque segment narratif)

Règles : une absence de mention est « non documenté », jamais zéro ; une succession narrative n'est pas une route ;
aucune valeur n'est attribuée à une ville pour la classer ; aucun itinéraire alternatif n'est construit.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
META, PROC = ROOT / "Data" / "metadata", ROOT / "Data" / "processed"
STATUTS = ("disponible", "manquant", "incertain", "contradictoire", "non identifiable", "non vérifiable")


def load():
    ver = pd.read_csv(META / "verified_segment_observations.csv")
    ver["cible"] = ver.cible.astype(str).str.replace("→", "->", regex=False)
    cur = pd.read_csv(PROC / "historical_observations.csv")
    ev = pd.read_csv(META / "curated_events_arrian.csv")
    segs = [f"{a}->{b}" for a, b in zip(ev.event_id, ev.event_id[1:])]
    return ver, cur, ev, segs


def load_cross():
    p = META / "verified_cross_source_observations.csv"
    if not p.exists():
        return pd.DataFrame(columns=["xid", "citation", "portee", "cible", "valeur", "relation_arrien"])
    x = pd.read_csv(p)
    x["cible"] = x.cible.astype(str).str.replace("→", "->", regex=False)
    return x


def segment_coverage() -> pd.DataFrame:
    ver, cur, ev, segs = load()
    useful = ver[ver.portee != "doublon"]
    cross = load_cross()
    cross = cross[cross.portee.isin(["segment_complet", "trajet_partiel", "sejour"])].rename(
        columns={"xid": "cand_id"}).assign(unite="")
    useful = pd.concat([useful, cross[["cand_id", "citation", "portee", "cible", "valeur", "unite"]]], ignore_index=True)
    rows = []
    for s in segs:
        a, b = s.split("->")
        on_seg = useful[useful.cible.astype(str).str.startswith(s)]
        rows.append(dict(
            segment=s, de=a, vers=b,
            cout_segment_complet="; ".join(f"{r.valeur} {r.unite} ({r.citation})" for r in
                                           on_seg[on_seg.portee == "segment_complet"].itertuples()) or "non documenté",
            cout_partiel_n=int((on_seg.portee == "trajet_partiel").sum()),
            sejours_n=int((on_seg.portee == "sejour").sum()),
            citations=", ".join(sorted(set(on_seg.citation))) or "—",
        ))
    out = pd.DataFrame(rows)
    # observations par événement (difficulté / valeur) — information disponible, pas un score
    ev_rows = []
    for e in ev.event_id:
        v = useful[useful.cible.astype(str).str.split(" ").str[0] == e]
        c = cur[cur.event_id == e]
        ev_rows.append(dict(event_id=e,
                            D_pertes_propres=int((v.portee == "pertes_propres").sum()),
                            D_durees=int((v.portee == "duree_evenement").sum()) + int(c.observation_type.str.contains("durée du siège").sum()),
                            P_butin=int((v.portee == "butin").sum())))
    return out, pd.DataFrame(ev_rows)


def availability_matrix() -> pd.DataFrame:
    ver, cur, ev, segs = load()
    cov, evcov = segment_coverage()
    u = ver[ver.portee != "doublon"]
    n_full = int((cov.cout_segment_complet != "non documenté").sum())
    n_part = int(((cov.cout_segment_complet == "non documenté") & (cov.cout_partiel_n > 0)).sum())
    n_none = len(cov) - n_full - n_part
    d_ev = int(((evcov.D_pertes_propres + evcov.D_durees) > 0).sum())
    p_ev = int((evcov.P_butin > 0).sum())
    cites = lambda q: ", ".join(sorted(set(u[q].citation)))  # noqa: E731
    M = [
        ("G", "Ensemble des alternatives (itinéraires possibles connus du décideur)", "non identifiable",
         "aucune des 137 mentions repérées ne décrit un itinéraire non emprunté de façon quantifiable ; les sources racontent le trajet suivi",
         "E2 : α (taux de base) dépend de |𝒫| ; sans 𝒫, ni α ni LR ne sont calculables", "—"),
        ("C-seg", "Coût de chaque segment emprunté", "manquant",
         f"segment complet documenté : {n_full}/24 ; seulement des portions : {n_part}/24 ; rien : {n_none}/24",
         "I0 et I1 exigent C pour tous les segments ; sinon régime I3 (Cor. 4)", cites(u.portee.isin(["segment_complet", "trajet_partiel"]))),
        ("C-alt", "Coût des segments non empruntés", "manquant", "0 observation", "nécessaire pour comparer le chemin observé à ses rivaux", "—"),
        ("C-unit", "Unité commune des coûts", "incertain",
         "les durées (jours) et les distances (stades) coexistent ; convertir les unes en autres exige une vitesse de marche non documentée ; la longueur du stade est une incertitude d'échelle commune",
         "Cor. 6 : un facteur d'échelle commun ne change pas les verdicts ; un mélange d'unités, si", cites(u.unite.astype(str).str.contains("stades") & u.portee.isin(["segment_complet", "trajet_partiel"]))),
        ("D", "Difficulté de chaque lieu ou événement", "manquant",
         f"au moins une observation chiffrée pour {d_ev}/25 événements (pertes propres, durées de siège ou de traversée), de natures hétérogènes",
         "D additive et comparable entre lieux (H1–H2) non établie", cites(u.portee.isin(["pertes_propres", "duree_evenement"])) + ", O01, O02, O08"),
        ("P", "Valeur de chaque lieu pour le décideur", "non identifiable",
         f"butin chiffré pour {p_ev}/25 événements ; la notion de « valeur » pour Alexandre (trésor, prestige, sécurité, ravitaillement) n'est pas définie par les sources",
         "sans P, seul le régime d'ignorance totale (Cor. 4) s'applique", cites(u.portee == "butin")),
        ("B", "Bornes d'incertitude des valeurs", "manquant",
         "les valeurs sont qualifiées par « about », « said », « some say » sans bornes ; aucune borne n'est imposée",
         "régime I2-∞ / I3 : verdicts indépendants de toute borne (Cor. 4–5)", "—"),
        ("X", "Divergences entre sources", "contradictoire",
         "Gaugamèles–Arbèles : 600 stades (3.8, 3.15) ou 500 selon d'autres auteurs (6.11) ; pertes adverses de 300 000 « said » ; largeur de l'Indus selon Ctésias mise en doute ; souffrances de la Gédrosie contestées par Néarque seul. "
         "Concordances vérifiées : Tyr, 7 mois (Diodore XVII.46, Plutarque ; Arrien muet) ; Gédrosie, 60 jours (Arrien 6.24, Plutarque, avec un cadrage géographique différent). "
         "Fausse divergence écartée à la lecture : Caucase, 16 jours (Diodore XVII.83) contre 10 jours (Arrien 4.22), qui sont deux traversées différentes",
         "traitement par scénarios séparés, jamais par moyenne ; tout rapprochement entre sources se vérifie à la lecture",
         cites(u.portee.isin(["divergence", "conteste"])) + ", Arr. Anab. 6.24, Diod. XVII.46, XVII.83"),
        ("K", "Nombre de décisions indépendantes observées", "non vérifiable",
         "24 segments narratifs, mais séquentiels : la fin de l'un est le départ du suivant ; l'information du décideur évolue",
         "E2 suppose des situations indépendantes (H-STAB, §4.5) : borne optimiste", "—"),
        ("U", "Un seul décideur, un seul chemin", "non vérifiable",
         "l'armée est souvent divisée (colonnes, détachements, flotte) : le modèle « un chemin s–t » ne décrit pas toute la campagne",
         "hypothèse de modèle violée localement (DM6)", cites(u.portee == "expedition_annexe")),
        ("H1", "Additivité des critères", "non vérifiable",
         "séjours, franchissements de fleuves et pertes ne s'additionnent pas de façon établie le long d'un trajet",
         "Proposition 1 (H1) non garantie pour l'historique", cites(u.portee == "sejour")),
        ("W", "Préférences stables et modèle de décision", "non vérifiable",
         "aucune source ne permet de tester une somme pondérée, des budgets ou une règle myope",
         "les tests E2 sont conditionnels au modèle", "—"),
    ]
    df = pd.DataFrame(M, columns=["code", "condition", "statut", "constat", "consequence_pour_le_test", "references"])
    assert df.statut.isin(STATUTS).all()
    return df


def build_files():
    cov, evcov = segment_coverage()
    mat = availability_matrix()
    PROC.mkdir(parents=True, exist_ok=True)
    cov.merge(evcov.rename(columns={"event_id": "vers"}), on="vers", how="left").to_csv(
        PROC / "segment_information_coverage.csv", index=False, encoding="utf-8")
    mat.to_csv(PROC / "availability_matrix.csv", index=False, encoding="utf-8")
    return cov, evcov, mat


# ------------------------------------------------------------------------------------------------- Neo4j
NEO4J_IMPORT = {
    "passages": """UNWIND $rows AS r MERGE (p:Passage {citation: r.citation})
        WITH p, r MATCH (s:Source {source_id: 'arrian_gutenberg'}) MERGE (p)-[:IN_SOURCE {source_id: 'arrian_gutenberg'}]->(s)""",
    "verified": """UNWIND $rows AS r MERGE (o:VerifiedObservation {cand_id: r.cand_id})
        SET o.portee = r.portee, o.critere = r.critere_potentiel, o.cible = r.cible, o.valeur = r.valeur,
            o.unite = r.unite, o.attribution = r.attribution, o.remarque = r.remarque, o.verification = r.verification,
            o.repere = r.repere
        WITH o, r MATCH (p:Passage {citation: r.citation}) MERGE (o)-[:EXTRACTED_FROM {source_id: 'arrian_gutenberg'}]->(p)""",
    "duplicates": """UNWIND $rows AS r MATCH (a:VerifiedObservation {cand_id: r.cand_id}), (b:VerifiedObservation {cand_id: r.cible})
        MERGE (a)-[:DUPLICATE_OF]->(b)""",
    "segments": """UNWIND $rows AS r MERGE (g:NarrativeSegment {segment: r.segment})
        SET g.cout_segment_complet = r.cout_segment_complet, g.cout_partiel_n = r.cout_partiel_n,
            g.note = 'succession narrative, pas une route attestée'
        WITH g, r OPTIONAL MATCH (a:HistoricalEvent {event_id: r.de}) OPTIONAL MATCH (b:HistoricalEvent {event_id: r.vers})
        FOREACH (_ IN CASE WHEN a IS NULL THEN [] ELSE [1] END | MERGE (g)-[:FROM_EVENT]->(a))
        FOREACH (_ IN CASE WHEN b IS NULL THEN [] ELSE [1] END | MERGE (g)-[:TO_EVENT]->(b))""",
    "obs_segment": """UNWIND $rows AS r MATCH (o:VerifiedObservation {cand_id: r.cand_id}), (g:NarrativeSegment {segment: r.segment})
        MERGE (o)-[:DOCUMENTS {source_id: 'arrian_gutenberg'}]->(g)""",
    "obs_event": """UNWIND $rows AS r MATCH (o:VerifiedObservation {cand_id: r.cand_id}), (e:HistoricalEvent {event_id: r.event_id})
        MERGE (o)-[:DOCUMENTS {source_id: 'arrian_gutenberg'}]->(e)""",
    "conditions": """UNWIND $rows AS r MERGE (c:TestabilityCondition {code: r.code})
        SET c.condition = r.condition, c.statut = r.statut, c.constat = r.constat, c.consequence = r.consequence_pour_le_test""",
    "obs_condition": """UNWIND $rows AS r MATCH (o:VerifiedObservation {cand_id: r.cand_id}), (c:TestabilityCondition {code: r.code})
        MERGE (o)-[:INFORMS]->(c)""",
    "cross": """UNWIND $rows AS r MERGE (p:Passage {citation: r.citation})
        MERGE (o:VerifiedObservation {cand_id: r.xid})
        SET o.portee = r.portee, o.cible = r.cible, o.valeur = r.valeur, o.relation_arrien = r.relation_arrien,
            o.remarque = r.remarque, o.verification = r.verification
        MERGE (o)-[:EXTRACTED_FROM {source_id: r.source_id}]->(p)
        WITH p, r MATCH (s:Source {source_id: r.source_id}) MERGE (p)-[:IN_SOURCE {source_id: r.source_id}]->(s)""",
    "false_divergence": """MATCH (a:VerifiedObservation {cand_id: 'X008'}), (b:VerifiedObservation {cand_id: 'K0093'})
        MERGE (a)-[d:NOT_COMPARABLE_WITH]->(b) SET d.raison = 'deux traversées différentes du Caucase (329 et 327)'""",
    "divergence": """MATCH (a:VerifiedObservation {cand_id: 'K0037'}), (b:VerifiedObservation {cand_id: 'K0119'})
        MERGE (a)-[d:DIVERGES_FROM]->(b) SET d.sujet = 'distance Gaugamèles–Arbèles', d.valeurs = '600 / 600 ou 500 stades'""",
    "concordance": """MATCH (a:Observation {obs_id: 'O01'}), (b:Observation {obs_id: 'O02'})
        MERGE (a)-[c:AGREES_WITH]->(b) SET c.sujet = 'durée du siège de Tyr : 7 mois (Plutarque, Diodore) ; Arrien ne la donne pas'""",
}

PORTEE_TO_CONDITION = {"segment_complet": "C-seg", "trajet_partiel": "C-seg", "sejour": "H1", "pertes_propres": "D",
                       "duree_evenement": "D", "butin": "P", "divergence": "X", "conteste": "X", "expedition_annexe": "U"}


def neo4j_payload():
    ver, cur, ev, segs = load()
    cov, _ = segment_coverage()
    mat = availability_matrix()
    useful = ver[ver.portee != "doublon"]
    obs_seg, obs_ev = [], []
    for r in useful.itertuples():
        tgt = str(r.cible)
        if "->" in tgt[:9]:
            seg = tgt.split(" ")[0]
            if seg in segs:
                obs_seg.append(dict(cand_id=r.cand_id, segment=seg))
        elif tgt[:3] in set(ev.event_id):
            obs_ev.append(dict(cand_id=r.cand_id, event_id=tgt.split(" ")[0]))
    return dict(
        passages=[dict(citation=c) for c in sorted(set(ver.citation))],
        verified=ver.fillna("").to_dict("records"),
        duplicates=ver[ver.portee == "doublon"][["cand_id", "cible"]].to_dict("records"),
        segments=cov.to_dict("records"), obs_segment=obs_seg, obs_event=obs_ev,
        conditions=mat.to_dict("records"),
        obs_condition=[dict(cand_id=r.cand_id, code=PORTEE_TO_CONDITION[r.portee]) for r in useful.itertuples()
                       if r.portee in PORTEE_TO_CONDITION]
        # C-unit : mêmes mentions que la colonne « references » de la matrice (portions de trajet en stades)
        + [dict(cand_id=r.cand_id, code="C-unit") for r in useful.itertuples()
           if "stades" in str(r.unite) and r.portee in ("segment_complet", "trajet_partiel")],
    )


def import_neo4j(drv) -> dict[str, int]:
    """Ajout NON destructif (MERGE, aucune suppression) au graphe existant."""
    pl = neo4j_payload()
    with drv.session() as s:
        s.run("CREATE CONSTRAINT verified_obs IF NOT EXISTS FOR (o:VerifiedObservation) REQUIRE o.cand_id IS UNIQUE")
        s.run("CREATE CONSTRAINT passage_cit IF NOT EXISTS FOR (p:Passage) REQUIRE p.citation IS UNIQUE")
        s.run("CREATE CONSTRAINT cond_code IF NOT EXISTS FOR (c:TestabilityCondition) REQUIRE c.code IS UNIQUE")
        s.run("CREATE CONSTRAINT segment_id IF NOT EXISTS FOR (g:NarrativeSegment) REQUIRE g.segment IS UNIQUE")
        for k in ("passages", "verified", "duplicates", "segments", "obs_segment", "obs_event", "conditions", "obs_condition"):
            s.run(NEO4J_IMPORT[k], rows=pl[k])
        cross = load_cross()
        cross = cross[~cross.portee.isin(["hors_sujet", "doublon"])].fillna("").assign(
            source_id=lambda d: d.document.map(lambda x: "diodorus_thayer" if x.startswith("diodore") else "plutarch_perseus"))
        s.run(NEO4J_IMPORT["cross"], rows=cross.to_dict("records"))
        s.run(NEO4J_IMPORT["false_divergence"])
        s.run(NEO4J_IMPORT["divergence"])
        s.run(NEO4J_IMPORT["concordance"])
    out = {k: len(v) for k, v in pl.items()}
    out["cross_source"] = int(len(cross))
    return out


PROVENANCE_QUERIES = {
    "statut_des_conditions": "MATCH (c:TestabilityCondition) OPTIONAL MATCH (o:VerifiedObservation)-[:INFORMS]->(c) "
                             "RETURN c.code AS code, c.statut AS statut, count(o) AS observations ORDER BY code",
    "provenance_cout_segment_complet": "MATCH (o:VerifiedObservation {portee:'segment_complet'})-[:EXTRACTED_FROM]->(p:Passage)-[:IN_SOURCE]->(s:Source) "
                                       "MATCH (o)-[:DOCUMENTS]->(g:NarrativeSegment) RETURN g.segment AS segment, o.valeur AS valeur, o.unite AS unite, p.citation AS citation, s.work AS oeuvre",
    "divergences": "MATCH (a)-[d:DIVERGES_FROM]->(b) RETURN a.cand_id AS a, b.cand_id AS b, d.sujet AS sujet, d.valeurs AS valeurs",
    "segments_sans_cout": "MATCH (g:NarrativeSegment) WHERE g.cout_segment_complet = 'non documenté' AND g.cout_partiel_n = 0 RETURN count(g) AS n",
    "observations_non_rattachees": "MATCH (o:VerifiedObservation) WHERE NOT (o)-[:EXTRACTED_FROM]->(:Passage) RETURN count(o) AS n",
}
