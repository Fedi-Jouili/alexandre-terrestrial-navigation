"""Fond de carte haute résolution et unités en marche (rythmes sourcés)."""
import base64
import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.logistics import networks as nw, unites as U  # noqa: E402
from src.maps import fond_relief as F  # noqa: E402

pytestmark = pytest.mark.skipif(not F.disponible(), reason="données du fond haute résolution non construites")

EGEE = dict(west=21.9, east=27.0, south=38.3, north=42.8)        # cadre de la carte Pella → Sestos


def _image(r: dict) -> np.ndarray:
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(r["source"].split(",", 1)[1]))).convert("RGB"))


def test_fond_couvre_exactement_le_cadre_a_la_resolution_demandee():
    r = F.fond(EGEE, largeur_affichee=1100)
    assert r["source"].startswith("data:image/webp;base64,")
    assert r["coordinates"] == [[21.9, 42.8], [27.0, 42.8], [27.0, 38.3], [21.9, 38.3]]
    a = _image(r)
    w = 1750                                               # 1,6 × 1 100 px, arrondi à 50 px
    h = round(w * (F.merc(42.8) - F.merc(38.3)) / (27.0 - 21.9))
    assert a.shape == (h, w, 3)


def test_fond_distingue_la_mer_de_la_terre():
    a = _image(F.fond(EGEE, largeur_affichee=1100)).astype(int)
    eau = np.array(F.EAU)
    proche_eau = (np.abs(a - eau).sum(axis=2) < 30).mean()
    assert 0.25 < proche_eau < 0.75                       # mer Égée et Thrace : ni tout mer, ni tout terre


def test_elargir_reste_dans_l_emprise():
    b = F.elargir(dict(west=80.0, east=87.0, south=48.0, north=52.0), 3.0)
    assert b["west"] >= 12 and b["east"] <= 88 and b["south"] >= 8 and b["north"] <= 53
    assert b["east"] - b["west"] > 7


def test_rythme_de_la_cavalerie_derive_de_plutarque_et_de_la_metrologie():
    # 3 300 stades en 11 jours (Plut. Alex. 42), stade de 600 pieds attiques à éginétiques (177,42 à 199,80 m)
    assert U.CAVALERIE_KMJ == (53.2, 59.9)
    assert U.rythme("cavalerie") == 53.0                  # borne basse retenue
    assert [U.rythme(k) for k in ("armee", "chargee", "convoi")] == [30.0, 20.0, 12.0]


def test_unite_par_defaut_egale_au_rythme_stocke_dans_chaque_reseau():
    # le choix par défaut de la page d'aide à la décision ne change donc aucun résultat
    assert list(U.UNITES)[0] == "armee"
    assert {nw.lire_fichier(m["net_id"])["vehicule"]["vitesse_km_j"] for m in nw.manifeste()} == {U.rythme("armee")}
