"""Non-régression de la révision de la page Cartographie (2026-12-18).

    .venv\\Scripts\\python -m pytest dashboard/tests/test_cartographie_revision.py -q

1. Cause de « AttributeError: module 'dashboard.components.cartes' has no attribute 'cible_du_clic' » : un serveur
   démarré avant une modification exécute la page nouvelle avec le module ancien. Reproduite ici sur un paquet temporaire,
   puis corrigée par dashboard/rechargement.py.
2. Carte historique : fond de relief hors ligne, cadrage, numéros, périodes, itinéraires, sens, filtres, fiches.
3. Espace expérimental : vue d'ensemble des 19 réseaux égale aux solveurs ; avant / après une contrainte.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard import rechargement as R  # noqa: E402
from dashboard.components import cartes as C  # noqa: E402
from dashboard.services import cartographie as K, graph  # noqa: E402
from dashboard.tests.test_dashboard import page, run_page, texts  # noqa: E402
from src.logistics import model as lm, networks as nw  # noqa: E402
from src.maps import carte_historique as CH, carto  # noqa: E402

P18 = page("p18")


# ------------------------------------------------------------------------------------------ 1. cause de l'erreur
@pytest.fixture
def paquet(tmp_path, monkeypatch):
    """Paquet temporaire « paqtest » (même structure que dashboard.components.cartes), surveillé par rechargement."""
    (tmp_path / "paqtest" / "components").mkdir(parents=True)
    (tmp_path / "paqtest" / "__init__.py").write_text("", encoding="utf-8")
    (tmp_path / "paqtest" / "components" / "__init__.py").write_text("", encoding="utf-8")
    f = tmp_path / "paqtest" / "components" / "cartes.py"
    f.write_text("def legende():\n    return 1\n", encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(R, "RACINE", tmp_path)
    monkeypatch.setattr(R, "PREFIXES", ("paqtest.",))
    monkeypatch.setattr(R, "_vus", {})
    monkeypatch.setattr(R, "JOURNAL", [])
    monkeypatch.setattr(R, "_premier_appel", False)
    yield f
    for n in [n for n in sys.modules if n == "paqtest" or n.startswith("paqtest.")]:
        del sys.modules[n]


def _modifier(f: Path):
    f.write_text("def legende():\n    return 2\n\n\ndef cible_du_clic(points):\n    return 'cible'\n", encoding="utf-8")
    st = f.stat()
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))      # date de modification nettement postérieure


def test_reproduction_de_l_erreur_puis_correctif(paquet):
    from paqtest.components import cartes as C1
    assert C1.legende() == 1
    R.enregistrer()
    _modifier(paquet)
    from paqtest.components import cartes as C2                          # sans correctif : l'ancien module est renvoyé
    assert C2 is C1 and not hasattr(C2, "cible_du_clic")                 # → AttributeError dans la page
    assert R.verifier() == ["paqtest.components.cartes"]                 # avec correctif : détecté et purgé
    from paqtest.components import cartes as C3
    assert C3 is not C1 and C3.cible_du_clic([]) == "cible" and C3.legende() == 2
    assert R.resume() and "cartes" in R.resume()


def test_correctif_quand_streamlit_a_retire_le_module(paquet):
    """Surveillance de Streamlit active : le module est retiré de sys.modules mais reste attribut de son paquet."""
    from paqtest.components import cartes as C1
    R.enregistrer()
    _modifier(paquet)
    del sys.modules["paqtest.components.cartes"]
    from paqtest.components import cartes as C2
    assert C2 is C1 and not hasattr(C2, "cible_du_clic")                 # l'import renvoie encore l'ancien objet
    assert R.verifier() == ["paqtest.components.cartes"]
    from paqtest.components import cartes as C3
    assert C3.cible_du_clic([]) == "cible"


def test_premier_appel_rattrape_un_serveur_demarre_avant_la_mise_a_jour(paquet, monkeypatch):
    from paqtest.components import cartes as C1                          # chargé avant que rechargement ne relève rien
    _modifier(paquet)
    monkeypatch.setattr(R, "_premier_appel", True)
    monkeypatch.setattr(R, "debut_processus", lambda: time.time() - 3600)  # serveur démarré il y a une heure
    assert "paqtest.components.cartes" in R.verifier()                    # (le paquet, créé ensuite, l'est aussi)
    from paqtest.components import cartes as C2
    assert C2 is not C1 and hasattr(C2, "cible_du_clic")


def test_sans_modification_rien_n_est_recharge(paquet, monkeypatch):
    from paqtest.components import cartes as C1
    monkeypatch.setattr(R, "_premier_appel", True)
    monkeypatch.setattr(R, "debut_processus", lambda: time.time() + 60)   # fichiers antérieurs au démarrage
    assert R.verifier() == []
    R.enregistrer()
    assert R.verifier() == [] and R.resume() is None
    from paqtest.components import cartes as C2
    assert C2 is C1


def test_debut_du_processus_connu_sur_ce_systeme():
    t = R.debut_processus()
    assert t is not None and 0 <= time.time() - t < 7 * 24 * 3600


def test_app_verifie_le_code_avant_les_imports_du_projet():
    src = (ROOT / "dashboard" / "app.py").read_text(encoding="utf-8")
    assert src.index("rechargement.verifier()") < src.index("from dashboard.components import")
    assert "finally:" in src and "rechargement.enregistrer()" in src.split("nav.run()")[-1]


# ------------------------------------------------------------------------------------------ 2. carte historique
def _carte(at):
    """La carte historique (clé « carte_hist ») : la page porte d'autres cartes, dont celle des trajets optimaux."""
    return next(json.loads(e.proto.spec) for e in at.get("plotly_chart") if e.proto.id.endswith("-carte_hist"))


def _trace(carte, debut):
    return next(t for t in carte["data"] if t.get("name", "").startswith(debut))


def test_carte_fond_relief_cadrage_numeros_periodes():
    at = run_page(P18)
    assert not at.exception
    carte = _carte(at)
    m = carte["layout"]["map"]
    img = [l for l in m["layers"] if l.get("sourcetype") == "image"]
    assert img and img[0]["source"].startswith(("data:image/webp;base64,", "data:image/jpeg;base64,"))  # relief hors ligne
    h = K.historique()[0]
    num = CH.numeros(h)
    ep = _trace(carte, "épisodes datés")
    loc = {e["event_id"]: e for e in h["evenements"]}
    assert len(ep["lon"]) == 24 and ep["text"] == CH.etiquettes_numeros([loc[x] for x in ep["customdata"]], num)
    k13, k25 = ep["customdata"].index("E13"), ep["customdata"].index("E25")
    assert k25 < k13 and ep["marker"]["size"][k13] < ep["marker"]["size"][k25]   # 13 dessus, plus petit : il reçoit le clic
    for eid, lon, lat, col in zip(ep["customdata"], ep["lon"], ep["lat"], ep["marker"]["color"]):
        assert (lon, lat) == (loc[eid]["lon"], loc[eid]["lat"])                    # coordonnées de la base, inchangées
        assert col == C.PERIODE_COULEURS[CH.periode(loc[eid]["annee"])]
    b = m["bounds"]
    assert all(b["west"] < x < b["east"] and b["south"] < y < b["north"] for x, y in zip(ep["lon"], ep["lat"]))
    assert m["zoom"] == 1.0                                                        # MapLibre zoome jusqu'au cadre
    tirets = [l for l in m["layers"] if l.get("type") == "line" and l.get("line", {}).get("dash")]
    pleins = [l for l in m["layers"] if l.get("type") == "line" and not l.get("line", {}).get("dash")
              and l["source"]["features"] and len(l["source"]["features"][0]["geometry"]["coordinates"]) == 3]
    assert len(tirets) >= 3 and len(pleins) >= 3                                   # traits schématiques et flèches
    assert "Épisodes datés" in texts(at) or any("Épisodes datés" in str(x.value) for x in at.markdown)


def test_filtres_periodes_et_itineraires_recadrent_la_carte():
    at = run_page(P18)
    b_tout = _carte(at)["layout"]["map"]["bounds"]
    at.session_state["periodes"] = [0]
    at.session_state["routes"] = ["DOC-HK"]
    at.run()
    assert not at.exception
    carte = _carte(at)
    ep = _trace(carte, "épisodes datés")
    h = K.historique()[0]
    assert {CH.periode(e["annee"]) for e in h["evenements"] if e["event_id"] in ep["customdata"]} == {0}
    assert len(ep["customdata"]) == 7
    tr = _trace(carte, "tronçons des itinéraires")
    assert {c.split(":")[1] for c in tr["customdata"]} == {"DOC-HK"}
    b = carte["layout"]["map"]["bounds"]
    assert b != b_tout                                                             # le cadre suit les objets affichés
    for x, y in zip(ep["lon"] + tr["lon"], ep["lat"] + tr["lat"]):
        assert b["west"] < x < b["east"] and b["south"] < y < b["north"]


def test_cadrage_desactive_laisse_la_carte_libre():
    at = run_page(P18)
    at.toggle(key="cadrage").set_value(False).run()
    m = _carte(at)["layout"]["map"]
    assert "bounds" not in m and m["zoom"] > 1.0 and not at.exception


@pytest.mark.parametrize("fond", list(C.FONDS))
def test_tous_les_fonds_sans_exception(fond):
    at = run_page(P18)
    at.selectbox(key="fond").set_value(fond).run()
    assert not at.exception
    m = _carte(at)["layout"]["map"]
    if C.FONDS[fond] in ("ombre", "couleur"):
        assert any(l.get("sourcetype") == "image" for l in m["layers"])
    if C.FONDS[fond] == "plat":
        assert not any(l.get("sourcetype") == "image" for l in m["layers"])


def test_couches_climat_hydrographie_toponymes():
    at = run_page(P18)
    at.multiselect(key="couches").set_value(["etapes", "itineraires", "toponymes", "hydro", "eaux_awmc", "climat",
                                             "chaleur", "regions"]).run()
    assert not at.exception
    carte = _carte(at)
    noms = {t.get("name", "") for t in carte["data"]}
    assert any(n.startswith("climat moderne") for n in noms)
    assert {"noms : région antique", "noms : mer", "noms : fleuve"} <= noms
    for t in carte["data"]:                                                        # toute cible cliquable ouvre une fiche
        for cd in t.get("customdata") or []:
            assert C.cible_du_clic([{"customdata": cd}]) is not None, cd


def test_fiche_d_un_episode_numerotee_avec_meme_lieu():
    at = run_page(P18)
    at.session_state["carto_focus"] = ("episode", "E13")
    at.run()
    corps = texts(at)
    assert not at.exception and "n° 13 · Entrée à Babylone" in corps and "Autres épisodes au même lieu" in corps
    assert "n° 25" in corps


def test_chronologie_numerotee_et_non_localise_signale():
    at = run_page(P18)
    df = next(d.value for d in at.dataframe if "épisode" in d.value.columns)
    assert list(df["n°"]) == sorted(df["n°"]) and len(df) == 24 and 18 not in list(df["n°"])
    assert "Rocher sogdien" in texts(at) and "aucun raccourci" in texts(at)


# ------------------------------------------------------------------------------------------ 3. espace expérimental
def test_vue_d_ensemble_egale_aux_solveurs():
    at = run_page(P18)
    assert not at.exception
    fig = next(json.loads(e.proto.spec) for e in at.get("plotly_chart")
               if any(t.get("name") == "référence : durée minimale" for t in json.loads(e.proto.spec)["data"]))
    tr = next(t for t in fig["data"] if t.get("name") == "référence : durée minimale" and t.get("xaxis", "x") == "x")
    vus = dict(zip(tr["customdata"], tr["x"]))
    assert len(vus) == 17                                                          # 19 réseaux, 2 infaisables
    for m in nw.manifeste():
        d = nw.lire_fichier(m["net_id"])
        net, b = nw.vers_modele(d)
        s = lm.etiquetage(net, nw.scenario_defaut(d, mois=int(d["mois"])), b)
        if s.faisable:
            assert vus[m["net_id"]] == s.arrivee, m["net_id"]
        else:
            assert m["net_id"] not in vus
    assert all(t["type"] == "scatter" for t in fig["data"])                       # pas une carte : rien de géographique


def test_vue_d_ensemble_configuration_a_et_sans_contraintes():
    v = {x["net_id"]: x for x in K.vue_ensemble("fichiers")}
    assert len(v) == 19
    s = v["NET-SAISON"]
    assert s["ref"]["duree_min"]["arrivee"] == 10 and s["sans"]["duree_min"]["arrivee"] == 4
    rj = s["info_a"]["rejeu"]["duree_min"]
    assert rj["realisable"] is False and rj["arrivee_reelle"] == 8                 # plan sans SUBJECT_TO irréalisable
    assert v["NET-INCOMPATIBLE"]["ref"]["duree_min"].get("faisable") is False
    assert v["NET-SIMPLE"]["sans"] is None                                         # aucune contrainte à désactiver


def test_avant_apres_une_contrainte_superpose_la_reference():
    at = run_page(P18)
    at.multiselect(key="cons_x_NET-SAISON").set_value(["K-NEIGE"]).run()
    assert not at.exception
    fig = next(json.loads(e.proto.spec) for e in at.get("plotly_chart")
               if any(t.get("name", "").startswith("référence (toutes contraintes)") for t in json.loads(e.proto.spec)["data"]))
    noms = [t.get("name", "") for t in fig["data"]]
    assert any(n.startswith("référence (toutes contraintes) : jour 10") for n in noms)
    assert any(n.startswith("durée minimale : jour 8") for n in noms)
    assert "Avant / après : référence jour 10" in texts(at)


def test_page_sans_neo4j_carte_et_vue_d_ensemble(monkeypatch):
    monkeypatch.setenv("NEO4J_URI", "bolt://127.0.0.1:1")
    graph._client.clear()
    try:
        at = run_page(P18)
    finally:
        graph._client.clear()
    assert not at.exception
    carte = _carte(at)
    assert any(l.get("sourcetype") == "image" for l in carte["layout"]["map"]["layers"])   # relief : aucun réseau requis
    assert len(_trace(carte, "épisodes datés")["lon"]) == 24
    assert "dans leurs fichiers" in texts(at)
