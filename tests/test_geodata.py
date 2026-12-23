"""Tests de l'extension géographique : collecte (reprise, validation, doublons), harmonisation, métadonnées."""
import hashlib
import io
import json
import sys
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.geodata import collecte as C  # noqa: E402
from src.geodata import zone as Z  # noqa: E402

GEO = ROOT / "Data" / "processed" / "geo"
META = ROOT / "Data" / "metadata"
prepare = pytest.mark.skipif(not (GEO / "provenance.json").exists(), reason="tools/prepare_geo_data.py non exécuté")


# ------------------------------------------------------------------------------------------- serveur de test local
def _zip_bytes() -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("donnees.csv", "a,b\n" + "\n".join(f"{i},{i * i}" for i in range(20000)))
    return b.getvalue()


CONTENU = {"/archive.zip": _zip_bytes(), "/copie.zip": None, "/page.zip": b"<!DOCTYPE html><html>erreur</html>"}
CONTENU["/copie.zip"] = CONTENU["/archive.zip"]


class _Serveur(BaseHTTPRequestHandler):
    coupures: dict = {}                      # chemin → nombre de réponses à interrompre à mi-parcours
    requetes: list = []

    def log_message(self, *a):               # silencieux
        pass

    def do_GET(self):
        self.requetes.append((self.path, self.headers.get("Range")))
        data = CONTENU.get(self.path)
        if data is None:
            self.send_response(404)
            self.end_headers()
            return
        debut = 0
        rng = self.headers.get("Range")
        if rng:
            debut = int(rng.split("=")[1].split("-")[0])
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {debut}-{len(data) - 1}/{len(data)}")
        else:
            self.send_response(200)
        corps = data[debut:]
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Content-Type", "application/zip")
        self.end_headers()
        if self.coupures.get(self.path, 0) > 0:
            self.coupures[self.path] -= 1
            self.wfile.write(corps[: len(corps) // 2])        # interruption au milieu du transfert
            self.wfile.flush()
            self.close_connection = True
            return
        self.wfile.write(corps)


@pytest.fixture()
def serveur(tmp_path, monkeypatch):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), _Serveur)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    monkeypatch.setattr(C, "ROOT", tmp_path)
    monkeypatch.setattr(C, "RAW", tmp_path / "Data" / "raw")
    monkeypatch.setattr(C, "QUARANTAINE", tmp_path / "Data" / "interim" / "quarantaine")
    _Serveur.requetes.clear()
    yield f"http://127.0.0.1:{srv.server_address[1]}", tmp_path / "log.csv"
    srv.shutdown()


def test_telechargement_reprend_apres_interruption(serveur):
    base, log = serveur
    _Serveur.coupures["/archive.zip"] = 1
    f = C.Fichier("test", f"{base}/archive.zip", "t/archive.zip", "zip", membres=("donnees.csv",))
    assert C.telecharger(f, log=log, tentatives=3, attente=0.01) == C.OK
    assert f.local.read_bytes() == CONTENU["/archive.zip"]
    assert not f.local.with_name("archive.zip.part").exists()
    assert any(r and r.startswith("bytes=") for _, r in _Serveur.requetes), "la reprise doit utiliser Range"
    e = pd.read_csv(log)
    assert e.status.tolist() == [C.OK]
    assert e.sha256.iloc[0] == hashlib.sha256(CONTENU["/archive.zip"]).hexdigest()
    # idempotence : un second appel ne retélécharge rien et ne journalise rien de plus
    n = len(_Serveur.requetes)
    assert C.telecharger(f, log=log) == C.DEJA
    assert len(_Serveur.requetes) == n and len(pd.read_csv(log)) == 1


def test_reponse_invalide_mise_en_quarantaine_et_lien_absent(serveur):
    base, log = serveur
    f = C.Fichier("test", f"{base}/page.zip", "t/page.zip", "zip")
    assert C.telecharger(f, log=log, attente=0.01) == "Invalide (quarantaine)"
    assert not f.local.exists()
    assert any((C.QUARANTAINE).iterdir())
    g = C.Fichier("test", f"{base}/absent.zip", "t/absent.zip", "zip")
    assert C.telecharger(g, log=log, attente=0.01) == "Lien indisponible"
    assert [p for p, _ in _Serveur.requetes].count("/absent.zip") == 1        # pas de nouvelle tentative sur 404


def test_doublon_detecte_et_non_conserve(serveur):
    base, log = serveur
    a = C.Fichier("test", f"{base}/archive.zip", "t/archive.zip", "zip")
    b = C.Fichier("test", f"{base}/copie.zip", "u/copie.zip", "zip")
    assert C.telecharger(a, log=log) == C.OK
    assert C.telecharger(b, log=log) == "Doublon détecté"
    assert not b.local.exists()


# ------------------------------------------------------------------------------------------- zone, périodes, GeoTIFF
def test_periodes_barrington_et_compatibilite():
    assert Z.periodes_barrington("ACHRL") == ({"archaic", "classical", "hellenistic-republican", "roman",
                                               "late-antique"}, False)
    assert Z.periodes_barrington("RL?") == ({"roman", "late-antique"}, True)
    assert Z.periodes_barrington(None) == (set(), False)
    assert Z.compatibilite_alexandre({"roman"}) == "postérieure seulement"
    assert Z.compatibilite_alexandre({"classical", "roman"}) == "compatible"
    assert Z.compatibilite_alexandre({"archaic"}) == "antérieure seulement"
    assert Z.compatibilite_alexandre({"archaic", "roman"}).startswith("antérieure et postérieure")
    assert Z.compatibilite_alexandre(set()) == "période inconnue"
    assert [Z.region(x) for x in (39.9, 40.0, 54.9, 55.0)] == ["ouest", "centre", "centre", "est"]
    assert Z.statut_attestation("compatible") == 1 and Z.statut_attestation("période inconnue") == 2
    assert set(Z.STATUTS) == set(range(1, 8))


def test_geotiff_aller_retour(tmp_path):
    from src.geodata.harmonise import ecrire_geotiff, lire_geotiff
    z = np.arange(12, dtype=np.float32).reshape(3, 4) - 5
    z[0, 0] = np.nan
    ecrire_geotiff(tmp_path / "t.tif", z, 19.0, 46.0, 1 / 60)
    r = lire_geotiff(tmp_path / "t.tif")
    assert np.isnan(r["z"][0, 0]) and np.allclose(r["z"][1:], z[1:])
    assert r["ouest"] == pytest.approx(19.0) and r["nord"] == pytest.approx(46.0)
    assert r["pas_x"] == pytest.approx(1 / 60)


def test_pleiades_periodes_vocabulaire():
    from src.geodata.harmonise import PERIODES_TTL, periodes_pleiades
    if not PERIODES_TTL.exists():
        pytest.skip("vocabulaire Pleiades non téléchargé")
    p = periodes_pleiades().set_index("cle")
    assert (p.loc["classical", "debut"], p.loc["classical", "fin"]) == (-550, -330)
    assert (p.loc["hellenistic-republican", "debut"], p.loc["hellenistic-republican", "fin"]) == (-330, -30)
    assert p.loc["achaemenid-middle-east", "fin"] == -330
    assert (p.loc["fourth-bce", "debut"], p.loc["fourth-bce", "fin"]) == (-400, -301)
    # contrôle indépendant : les lieux Pleiades à clé de période unique portent exactement ces bornes
    pl = pd.read_csv(ROOT / "Data/raw/pleiades/pleiades-places-latest.csv.gz", low_memory=False,
                     usecols=["timePeriodsKeys", "minDate", "maxDate"]).dropna()
    s = pl[~pl.timePeriodsKeys.str.contains(",")].groupby("timePeriodsKeys").agg(mn=("minDate", "min"),
                                                                                 mx=("maxDate", "max"))
    j = s.join(p, how="inner").dropna(subset=["debut"])
    assert len(j) > 90 and ((j.mn == j.debut) & (j.mx == j.fin)).all()


# ------------------------------------------------------------------------------------------- textes antiques
def test_observations_antiques_verifiees_dans_les_textes():
    from src.geodata import textes as T
    if not (T.HT / T.TEI[("hdt", "eng")][0]).exists():
        pytest.skip("textes TEI non téléchargés")
    obs = T.observations()
    assert len({o["obs_id"] for o in obs}) == len(obs)
    for o in obs:
        assert o["extrait_verifie"], f"extrait introuvable : {o['obs_id']}"
        if o["extrait_grc_verifie"] is not None:
            assert o["extrait_grc_verifie"], f"extrait grec introuvable : {o['obs_id']}"
        assert o["statut"] in Z.STATUTS
    roy = next(o for o in obs if o["obs_id"] == "GA05")
    assert "ἐνενήκοντα" in roy["passage_original"] and "ninety" in roy["traduction"]
    assert roy["usage"].startswith("VALIDATION")


# ------------------------------------------------------------------------------------------- sorties harmonisées
@prepare
def test_sorties_geo_coherentes_et_tracees():
    import geopandas as gpd
    prov = json.loads((GEO / "provenance.json").read_text(encoding="utf-8"))
    assert prov["crs"] == "EPSG:4326"
    for rel, h in prov["fichiers_bruts"].items():
        assert C.sha256(ROOT / rel) == h, f"fichier brut modifié depuis la préparation : {rel}"
    L = gpd.read_file(GEO / "lieux_pleiades_zone.gpkg")
    assert L.crs.to_epsg() == 4326 and L.place_id.is_unique and L.statut.isin([1, 2]).all()
    o, e, s, n = Z.EMPRISE
    assert L.lon.between(o, e).all() and L.lat.between(s, n).all()
    R = gpd.read_file(GEO / "routes_antiques.gpkg", layer="awmc_barrington")
    assert R.route_id.is_unique and (R.km > 0).all() and R.statut.isin([1, 2]).all()
    assert (R[R.compat_alexandre == "compatible"].periodes.str.contains("classical|hellenistic")).all()
    obs = pd.read_csv(GEO / "observations_antiques.csv")
    assert obs.extrait_verifie.all()
    ctl = json.loads((GEO / "neo4j" / "controle_integrite.json").read_text(encoding="utf-8"))
    assert ctl["erreurs"] == []


@prepare
def test_metadonnees_geo():
    src = pd.read_csv(META / "sources.csv")
    assert src.source_id.is_unique
    ext = src[src.lot.fillna("").str.startswith("extension")]
    assert len(ext) >= 15 and ext.decision.notna().all() and (ext.decision.str.len() > 0).all()
    assert ext.licence_verifiee.str.match(r"^(oui \(\d{4}-\d{2}-\d{2}\)|à vérifier|—)$").all()
    dispo = pd.read_csv(META / "geographical_data_availability.csv")
    for c in ("variable", "definition", "utilite_scientifique", "modele_concerne", "source_existante",
              "couverture_geographique", "couverture_temporelle", "resolution", "taux_valeurs_manquantes", "qualite",
              "incertitude", "collecte_complementaire", "priorite", "statut"):
        assert c in dispo, c
    assert dispo.variable.is_unique and dispo.statut.isin(list(Z.STATUTS)).all()
    reg = pd.read_csv(META / "uncertainty_register.csv")
    assert reg.id.is_unique and reg.statut.isin(list(Z.STATUTS)).all()
    assert (reg.statut_libelle == reg.statut.map(Z.STATUTS)).all()
    assert set(reg.type_incertitude) <= set(Z.TYPES_INCERTITUDE)
    inv = pd.read_csv(META / "data_inventory.csv")
    assert set(src.source_id) == set(inv.source_id)
