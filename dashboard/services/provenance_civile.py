"""Reconstituer le coût des étapes d'un choix civil, sans solliciter le solveur."""
from __future__ import annotations

import gzip
import hashlib
import json
import math
from pathlib import Path

from src.geonet import modele as M
from src.graphs import civil

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "dashboard/etapes_reference.json"
CONF = ROOT / "results/geo/confirmatoire"
BASE = M.Parametres(kappa=0.75, h_jour=7.0, phi_hors_route=0.8, reseau="N1")

# Une seule lecture par parcours. Les profils fins, absents des propriétés
# importées, sont ensuite joints par identifiant à l'archive du même gel.
Q_ETAPES = """
MATCH (s:GeoScenario {scenario_id:$id})-[:USES_PARAMETERS]->(p:GeoParameters)
WHERE p.ready AND p.fingerprint = $gel AND p.hours = $hours AND p.kappa = $kappa
UNWIND $legs AS leg
MATCH (a:Place)-[r:GEO_STEP {scenario:$id,leg:leg}]->(b:Place)
MATCH (c:ClimateCell {cell_id:r.cell})
RETURN r.leg AS leg, a.place_id AS de, b.place_id AS vers,
       r.hours AS heures, r.days AS jours, r.alt AS alt, r.cell AS cell,
       c.snow AS snow, r.dry AS dry, r.segments AS segments
"""


class PreuveInvalide(ValueError):
    """Pas de détail présenté si les références ne permettent pas de le vérifier."""


def exiger(ok, motif):
    if not ok:
        raise PreuveInvalide(motif)


def charger_reseau(code, index):
    chemin = CONF / code / "reseau.json.gz"
    with chemin.open("rb") as f:
        exiger(hashlib.file_digest(f, "sha256").hexdigest() == index["reseau"],
               "Le graphe fin diffère de la version de référence.")
        f.seek(0)
        with gzip.open(f, "rt", encoding="utf8") as contenu:
            reseau = json.load(contenu)
    exiger(reseau["gel"] == index["gel"], "Le gel du graphe fin a changé.")
    return reseau


def etapes_du_choix(vue, index, g=None):
    point = vue["choix"]
    legs = sorted(set(point["arcs"]))
    gel = vue["param"]["gel"]
    exiger(gel and gel == index["gel"], "Le calcul et les profils ne relèvent pas du même gel.")
    if "segments" in point:
        exiger(g is not None, "Neo4j indisponible pour vérifier ce calcul direct.")
        rows = g.run(Q_ETAPES, id="GEO-" + vue["code"], gel=gel, hours=BASE.h_jour,
                     kappa=BASE.kappa, legs=legs)
        etapes = {r["leg"]: r for r in rows}
        exiger(len(rows) == len(etapes) and set(etapes) == set(legs),
               "Étape ou maille absente, dupliquée ou gel incompatible dans Neo4j.")
        for k, r in etapes.items():
            if k in index["etapes"]:
                ref = index["etapes"][k]
                exiger(all(r[c] == val or (c == "heures" and r[c] is None)
                           for c, val in ref.items()),
                       "L’étape en base diffère des entrées archivées.")
        return etapes
    exiger(all(k in index["etapes"] for k in legs), "Étape absente de l’extrait de référence.")
    return {k: index["etapes"][k] for k in legs}


def calendrier(arc, vue, depart):
    mois = (vue["mois"] - 1 + depart // 30) % 12
    exiger(len(arc["snow"]) == len(arc["dry"]) == 12 and arc["cell"] and
           all(math.isfinite(n) and n >= 0 for n in arc["snow"]) and
           all(0 <= f <= 1 for f in arc["dry"]), "Données climatiques incomplètes.")
    neige = arc["snow"][mois]
    sec = arc["dry"][mois]
    alerte = neige >= vue["seuil"]
    exiger(not (alerte and arc["alt"] >= vue["col"]), "Étape fermée à la date indiquée.")
    vitesse = vue["facteur"] if alerte else 1.0
    duree = max(1, math.ceil(arc["jours"] / vitesse - 1e-9))
    return dict(mois=mois + 1, neige=neige, sec=sec, vitesse=vitesse,
                duree=duree, exposition=round(100 * duree * sec))


def expliquer(vue, etapes, reseau):
    """Vérifier la chaîne complète, avec les répétitions d'arcs et les attentes."""
    point = vue["choix"]
    param = vue["param"]
    exiger(reseau["gel"] == param["gel"], "Gels incompatibles.")
    lieux = {n["node_id"]: n["nom"] for n in reseau["noeuds"] if n["type"] == "lieu"}
    prefixe = "GEO-" + vue["code"] + "/"
    position = param["o"]
    arrivee = attente = exposition = curseur = 0
    detail = []
    for k, depart in zip(point["arcs"], point["departs"], strict=True):
        a = etapes[k]
        exiger(a["leg"] == k and position == a["de"] and depart >= arrivee and a["segments"],
               "Ordre des étapes, dates ou segments incohérents.")
        couts = []
        for uid in a["segments"]:
            ident = uid.removeprefix(prefixe)
            exiger(uid.startswith(prefixe) and ident.isdecimal() and int(ident) < len(reseau["liens"]),
                   "Référence de segment étrangère ou absente.")
            lien = reseau["liens"][int(ident)]
            exiger(lien["de"] == position, "La séquence des segments est interrompue.")
            position = lien["vers"]
            if "segments" in point:
                exiger(curseur < len(point["segments"]), "Segment manquant dans le calcul direct.")
                geo = point["segments"][curseur]
                exiger(all(geo[x] == lien[y] for x, y in (
                    ("source", "source"), ("statut", "statut_liaison"), ("km", "km"),
                    ("periode", "code_periode"), ("trace", "sous_classe"), ("alt", "alt_max")))
                    and list(zip(geo["lon"], geo["lat"], strict=True)) == list(map(tuple, lien["coords"])),
                    "Le segment lu dans Neo4j diffère du profil archivé.")
                curseur += 1
            couts.append(dict(uid=uid, de=lien["de"], vers=position, source=lien["source"],
                statut=lien["statut_liaison"], classe=lien["classe"], km=lien["km"], alt=lien["alt_max"],
                pied=lien["h_pied"], phi=BASE.phi_lien(lien), gue=lien["gue_h"],
                heures=M.duree_lien(lien, BASE)))
        heures = sum(c["heures"] for c in couts)
        # Les imports antérieurs à A n'avaient pas de propriété r.hours.
        # La somme provient toujours des profils. Confronter aussi toute valeur disponible.
        heures_absentes = "segments" in point and a["heures"] is None
        exiger(position == a["vers"] and round(max(c["alt"] for c in couts)) == a["alt"] and
               (heures_absentes or round(heures, 2) == a["heures"]) and
               max(1, round(heures / BASE.h_jour)) == a["jours"],
               "Les profils et les valeurs d’étape ne concordent pas.")
        saison = calendrier(a, vue, depart)
        pause = depart - arrivee
        attente += pause
        arrivee = depart + saison["duree"]
        exposition += saison["exposition"]
        detail.append(dict(leg=k, de=a["de"], vers=position, origine=lieux[a["de"]],
            destination=lieux[position], segments=couts, heures=heures, jours=a["jours"],
            alt=a["alt"], cell=a["cell"], depart=depart, arrivee=arrivee, attente=pause,
            heures_absentes=heures_absentes, **saison))
    exiger(curseur == len(point.get("segments", [])) and position == param["d"] and
           (arrivee, attente, exposition) == (point["T"], point["attente"], point["E"]),
           "Les coûts reconstitués diffèrent du parcours affiché.")
    return detail


def provenance(vue, g=None):
    code = vue["code"]
    exiger(code in civil.CODES and vue["choix"], "Aucun choix à expliquer.")
    index = json.loads(INDEX.read_text(encoding="utf8"))[code]
    etapes = etapes_du_choix(vue, index, g)
    return expliquer(vue, etapes, charger_reseau(code, index))
