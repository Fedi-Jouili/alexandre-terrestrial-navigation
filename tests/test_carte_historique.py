"""Carte historique (page Cartographie, révision du 2026-12-18) : chronologie, continuité, sens, cadrage, fond.

Ces tests verrouillent la rigueur de la représentation : numéros et périodes tirés de la base, aucune continuité
supposée entre tronçons ou épisodes, flèches orientées du départ vers l'arrivée, cadre contenant tous les objets affichés,
fond et toponymes issus de sources journalisées (aucune position saisie à la main).
"""
from __future__ import annotations

import copy
import json
import math
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.maps import carte_historique as CH, carto  # noqa: E402

H = carto.lire_instantane()
LOC = [e for e in H["evenements"] if e["lat"] is not None]


# ------------------------------------------------------------------------------------------------ chronologie
def test_numeros_respectent_la_chaine_followed_by_de_la_base():
    num = CH.numeros(H)
    assert sorted(num.values()) == list(range(1, len(H["evenements"]) + 1))
    ev = {e["event_id"]: e for e in H["evenements"]}
    par_rang = {v: k for k, v in num.items()}
    for a, e in ev.items():
        if e["suivant"]:                                           # FOLLOWED_BY a → b : b vient après a, et seuls des
            b = e["suivant"]                                       # épisodes non localisés peuvent s'intercaler
            assert num[b] > num[a]
            assert all(ev[par_rang[k]]["lat"] is None for k in range(num[a] + 1, num[b]))
    assert ev["E17"]["suivant"] == "E19" and num["E18"] == 18      # la chaîne saute le Rocher sogdien, non localisé
    ordre = sorted(ev, key=num.get)
    assert all(ev[x]["annee"] >= ev[y]["annee"] for x, y in zip(ordre, ordre[1:]))   # années av. J.-C. décroissantes


def test_numeros_sans_chaine_utilisent_l_ordre_des_annees():
    h = copy.deepcopy(H)
    for e in h["evenements"]:
        e["suivant"] = None
    num = CH.numeros(h)
    assert num["E01"] == 1 and num["E25"] == 25


def test_periodes_purement_chronologiques():
    for e in LOC:
        i = CH.periode(e["annee"])
        _, debut, fin = CH.PERIODES[i]
        assert fin <= e["annee"] <= debut
    assert CH.periode(340) is None and CH.periode(None) is None
    bornes = [y for _, a, b in CH.PERIODES for y in (a, b)]
    assert bornes == sorted(bornes, reverse=True) and bornes[0] == 334 and bornes[-1] == 323


def test_numeros_au_meme_lieu_regroupes_sans_superposition():
    lab = CH.etiquettes_numeros(LOC, CH.numeros(H))
    par_id = dict(zip([e["event_id"] for e in LOC], lab))
    assert par_id["E13"] == "13·25" and par_id["E25"] == ""          # Babylone : entrée (331) et mort (323)
    assert sum(1 for t in lab if t == "") == 1
    assert {x["event_id"] for x in CH.meme_lieu(H, "E13")} == {"E25"}


# ------------------------------------------------------------------------------------------------ continuité
def test_itineraires_dans_l_ordre_de_la_base_et_sans_continuite_supposee():
    chaines = CH.chaines_itineraires(H)
    legs = {(r["route_id"], r["leg_id"]): r for r in H["itineraires"]}
    vus = [(c["route_id"], t) for c in chaines for t in c["troncons"]]
    assert sorted(vus) == sorted(legs) and len(vus) == len(set(vus)) == 14
    for c in chaines:
        rs = [legs[(c["route_id"], t)] for t in c["troncons"]]
        assert [r["ordre"] for r in rs] == sorted(r["ordre"] for r in rs)
        assert c["coords"][0] == (rs[0]["lon_de"], rs[0]["lat_de"])
        for i, r in enumerate(rs):                                   # sommet i+1 = arrivée du tronçon i
            assert c["coords"][i + 1] == (r["lon_vers"], r["lat_vers"])
        for a, b in zip(rs, rs[1:]):                                 # relié seulement si arrivée = départ suivant
            assert a["vers_id"] == b["de_id"]
    assert len({c["route_id"] for c in chaines}) == 5


def test_une_lacune_dans_un_itineraire_coupe_la_chaine():
    h = copy.deepcopy(H)
    r = next(x for x in h["itineraires"] if x["leg_id"] == "HK-c")
    r["de_id"] = "lieu-fictif-de-test"                               # HK-b n'arrive plus au départ de HK-c
    hk = [c for c in CH.chaines_itineraires(h, {"DOC-HK"})]
    assert [c["troncons"] for c in hk] == [["HK-a", "HK-b"], ["HK-c", "HK-d"]]


def test_succession_jamais_raccourcie():
    num = CH.numeros(H)
    vis = {e["event_id"] for e in LOC}
    ch = CH.chaines_succession(H, vis, num)
    paires = {(a, b) for c in ch for a, b in zip(c["episodes"], c["episodes"][1:])}
    assert ("E17", "E19") not in paires and not any("E18" in p for p in paires)   # Rocher sogdien non localisé
    assert len(paires) == 22                                         # 24 segments moins les 2 qui touchent E18
    ch2 = CH.chaines_succession(H, vis - {"E05"}, num)               # un épisode masqué : la chaîne s'interrompt
    paires2 = {(a, b) for c in ch2 for a, b in zip(c["episodes"], c["episodes"][1:])}
    assert ("E04", "E06") not in paires2 and ("E04", "E05") not in paires2
    for c in ch:                                                     # une couleur = une période
        assert {CH.periode(next(e["annee"] for e in LOC if e["event_id"] == x)) for x in c["episodes"][:-1]} == {c["periode"]}


# ------------------------------------------------------------------------------------------------ géométrie
def test_chevrons_orientes_du_depart_vers_l_arrivee():
    a, b = (44.42, 32.54), (48.25, 32.19)                            # Babylone → Suse
    (g, pointe, d), = CH.chevrons([a, b])
    my = CH.merc_deg
    u = (b[0] - a[0], my(b[1]) - my(a[1]))
    for aile in (g, d):                                              # les ailes sont en arrière de la pointe
        v = (aile[0] - pointe[0], my(aile[1]) - my(pointe[1]))
        assert u[0] * v[0] + u[1] * v[1] < 0
    t = (pointe[0] - a[0]) / (b[0] - a[0])
    assert abs(t - 0.56) < 1e-9 and abs(my(pointe[1]) - (my(a[1]) + t * (my(b[1]) - my(a[1])))) < 1e-9
    assert CH.chevrons([a, a]) == []                                 # segment nul : aucune flèche


@pytest.mark.parametrize("filtre", ["tout", "334-333", "325-323", "un_point"])
def test_cadrage_contient_tous_les_objets_pour_toute_largeur(filtre):
    pts = [(e["lon"], e["lat"]) for e in LOC]
    if filtre == "tout":
        pts += [c for ch in CH.chaines_itineraires(H) for c in ch["coords"]]
    elif filtre == "un_point":
        pts = pts[:1]
    else:
        a, b = map(int, filtre.split("-"))
        pts = [(e["lon"], e["lat"]) for e in LOC if b <= e["annee"] <= a]
    cad = CH.cadrage(pts)
    bx = cad["bounds"]
    e = CH.EMPRISE
    assert e["ouest"] <= bx["west"] < bx["east"] <= e["est"] and e["sud"] <= bx["south"] < bx["north"] <= e["nord"]
    larg = bx["east"] - bx["west"]
    haut = CH.merc_deg(bx["north"]) - CH.merc_deg(bx["south"])
    for x, y in pts:
        assert bx["west"] < x < bx["east"] and bx["south"] < y < bx["north"]
    # MapLibre zoome jusqu'à ce que la fenêtre tienne dans la boîte ; si haut >= a × larg, c'est la largeur qui fixe le
    # zoom, la fenêtre a la largeur de la boîte et ce rapport a : tous les points doivent y être visibles.
    ys = [CH.merc_deg(p[1]) for p in pts]
    for a in (0.45, 0.6, 0.85):                                      # 1 920, 1 600 et 1 280 px de large, carte de 700 px
        assert haut >= a * larg - 1e-6
        cy = CH.merc_deg(cad["center"]["lat"])
        bas = min(max(cy - a * larg / 2, CH.merc_deg(bx["south"])), CH.merc_deg(bx["north"]) - a * larg)
        assert bas <= min(ys) and max(ys) <= bas + a * larg
    assert larg >= 12.0 and cad["zoom"] > 0


# ------------------------------------------------------------------------------------------------ fond et toponymes
def test_fond_de_relief_en_mercator_et_sources_journalisees():
    meta = json.loads((CH.FOND / "fond_meta.json").read_text(encoding="utf-8"))
    e = meta["emprise"]
    assert e == CH.EMPRISE
    assert meta["coins"] == [[e["ouest"], e["nord"]], [e["est"], e["nord"]], [e["est"], e["sud"]], [e["ouest"], e["sud"]]]
    from PIL import Image
    for nom in ("relief_ombre", "relief_couleur"):
        for usage in ("ecran", "impression"):
            w, h = Image.open(CH.FOND / f"{nom}_{usage}.jpg").size
            attendu = w * math.radians(CH.merc_deg(e["nord"]) - CH.merc_deg(e["sud"])) / math.radians(e["est"] - e["ouest"])
            assert abs(h - attendu) <= 1                             # lignes à latitude exacte (Web Mercator)
        img = CH.fond_image(nom)
        assert img["source"].startswith("data:image/jpeg;base64,") and img["coordinates"] == meta["coins"]
    log = pd.read_csv(ROOT / "Data" / "metadata" / "download_log.csv")
    ok = log[log.status == "Téléchargé et validé"]
    for f in ("SR_50M.zip", "HYP_50M_SR_W.zip", "ne_10m_geography_marine_polys.zip", "ne_10m_geography_regions_polys.zip"):
        assert ok.local_path.str.endswith(f).any(), f                # chaque source brute est journalisée (SHA-256)


def test_toponymes_issus_des_sources_et_proches_de_la_campagne():
    topo = CH.toponymes()
    assert topo and {t["type"] for t in topo} == {"mer", "relief", "désert", "fleuve", "région antique"}
    lieux = [(e["lon"], e["lat"]) for e in LOC] + [(r[f"lon_{c}"], r[f"lat_{c}"]) for r in H["itineraires"] for c in ("de", "vers")]
    for t in topo:
        assert t["source"].startswith(("Natural Earth", "AWMC")) and t["nom"]
        assert CH.EMPRISE["ouest"] <= t["lon"] <= CH.EMPRISE["est"] and CH.EMPRISE["sud"] <= t["lat"] <= CH.EMPRISE["nord"]
        if t["type"] != "fleuve":                                    # fleuves : distance au cours, contrôlée à la construction
            d = min(math.hypot(t["lon"] - x, t["lat"] - y) for x, y in lieux)
            assert d <= (10.0 if t["type"] == "mer" else 7.0) + 1e-6, t["nom"]
    assert "Pendjab" not in {t["nom"] for t in topo}                 # classé « désert » à tort par Natural Earth
    regions = {t["nom_source"] for t in topo if t["type"] == "région antique"}
    assert regions <= {"Ionia", "Lydia/Maionia", "Caria", "Phrygia", "Cappadocia", "Cilicia", "Armenia", "Phoenice",
                       "Mesopotamia", "Babylonia", "Elymais/Susiana", "Persis/Pars", "Media/Mad(aya)", "Bactria",
                       "Sogdiana", "Arachosia", "Margiana/Margush/Merv", "Gandaris", "India"}


def test_incertitude_lue_dans_les_champs_pleiades():
    e = next(x for x in LOC if x["event_id"] == "E23")               # Gédrosie : une région
    assert CH.incertitude(e, carto.etendu(e["types_lieu"]))[0] == "entité étendue"
    e = next(x for x in LOC if x["event_id"] == "E13")               # Babylone : lieu ponctuel
    assert CH.incertitude(e, carto.etendu(e["types_lieu"]))[0] == "précise"
