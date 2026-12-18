"""Télécharge les sources de la logistique (rations, mesures, besoins en eau et en énergie, vitesses).

    python tools/fetch_logistics_sources.py

| Donnée | Source (accès ouvert) | Fichier (Data/raw/…) |
|---|---|---|
| Ration antique : une chénice de blé par homme et par jour | Hérodote 7.187 (trad. Godley), Perseus | historical_texts/herodotus_7_187_godley_perseus.html |
| Ration de l'armée spartiate assiégée | Thucydide 4.16 (trad. Crawley), Perseus | historical_texts/thucydides_4_16_perseus.html |
| Rations des fantassins et cavaliers | Polybe 6.39 (trad. Paton), LacusCurtius | historical_texts/polybius_6_paton_thayer.html |
| Mesures grecques (chénice, médimne) | Smith, Dictionary of Greek and Roman Antiquities (1890), Perseus | logistics/metrology/smith_*.html |
| Eau nécessaire à l'homme (hydratation, chaleur, effort) | OMS, Domestic water quantity, service level and health, 2e éd. (2020) | logistics/needs/who_domestic_water_2020.pdf |
| Eau du cheval | Ontario OMAFRA, Water requirements of livestock (2023) | logistics/needs/omafra_water_livestock_2023.pdf |
| Énergie nécessaire à l'homme selon l'activité | FAO/OMS/UNU, Human energy requirements (2004) | logistics/needs/fao_human_energy_2004.pdf |
| Masse d'un volume de grain (boisseau) | USDA, Agricultural Handbook 697 (1992), copie AgEcon Search | logistics/needs/usda_ah697.pdf |
| Énergie du blé et de l'orge | USDA FoodData Central (API ; clé lue dans FDC_API_KEY, sinon clé publique de démonstration) | logistics/needs/fdc_*.json |
| Réseau et vitesses du monde romain | ORBIS v2, Stanford Digital Repository | logistics/orbis/orbis_v2_purl.html |

Règles : un fichier présent n'est pas retéléchargé ; chaque opération est journalisée (SHA-256) dans
Data/metadata/download_log.csv ; une réponse qui n'a pas le format attendu (page d'erreur, de cookies…) n'est pas
écrite et l'échec est journalisé.
"""
from __future__ import annotations

import csv
import hashlib
import http.cookiejar
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "Data" / "raw"
LOG = ROOT / "Data" / "metadata" / "download_log.csv"
PERSEUS = "https://www.perseus.tufts.edu/hopper/text?doc="
SOURCES = [
    ("herodotus_perseus", PERSEUS + "Perseus%3Atext%3A1999.01.0126%3Abook%3D7%3Achapter%3D187",
     "historical_texts/herodotus_7_187_godley_perseus.html", "choenix of wheat"),
    ("thucydides_perseus", PERSEUS + "Perseus%3Atext%3A1999.01.0200%3Abook%3D4%3Achapter%3D16",
     "historical_texts/thucydides_4_16_perseus.html", "two quarts of barley meal"),
    ("polybius_thayer", "https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Polybius/6*.html",
     "historical_texts/polybius_6_paton_thayer.html", "two-thirds of an Attic medimnus"),
    ("smith_dictionary", PERSEUS + "Perseus:text:1999.04.0063:entry=choenix-cn",
     "logistics/metrology/smith_choenix.html", "1.094"),
    ("smith_dictionary", PERSEUS + "Perseus:text:1999.04.0063:entry=medimnus-cn",
     "logistics/metrology/smith_medimnus.html", "MEDIMNUS"),
    ("smith_dictionary", PERSEUS + "Perseus:text:1999.04.0063:entry=stadium-cn",
     "logistics/metrology/smith_stadium.html", "600 (Greek) feet"),
    ("smith_dictionary", PERSEUS + "Perseus:text:1999.04.0063:entry=mensura-cn",
     "logistics/metrology/smith_mensura.html", "Dictionary of Greek and Roman Antiquities"),
    ("who_water_2020", "https://eprints.whiterose.ac.uk/170082/1/2nd%20edn%20water%20quant%20serv%20level%20hlth%202020.pdf",
     "logistics/needs/who_domestic_water_2020.pdf", b"%PDF"),
    # copie de l'université Rīga Stradiņš : texte extractible (la copie de Leeds ci-dessus est en images)
    ("who_water_2020", "https://www.rsu.lv/sites/default/files/book_download/9789240015241-eng.pdf",
     "logistics/needs/who_domestic_water_2020_rsu.pdf", b"%PDF"),
    ("omafra_water_2023", "https://files.ontario.ca/omafra-water-requirements-livestock-23-023-en-2023-04-25.pdf",
     "logistics/needs/omafra_water_livestock_2023.pdf", b"%PDF"),
    ("fao_energy_2004", "https://www.fao.org/3/y5686e/y5686e.pdf",
     "logistics/needs/fao_human_energy_2004.pdf", b"%PDF"),
    # copie AgEcon Search (Université du Minnesota) : le certificat SSL du site de l'ERS n'a pas pu être vérifié depuis
    # ce poste ; la vérification SSL n'est jamais désactivée
    ("usda_ah697", "https://ageconsearch.umn.edu/record/330082/files/ah697.pdf", "logistics/needs/usda_ah697.pdf", b"%PDF"),
    ("orbis_v2", "https://purl.stanford.edu/mn425tz9757", "logistics/orbis/orbis_v2_purl.html", "ORBIS"),
]
FDC = [("fdc_wheat", "wheat hard red winter"), ("fdc_barley", "barley hulled")]


def log(sid, url, rel, status, data=b"", msg="ok", http=""):
    with LOG.open("a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, fieldnames=["timestamp", "source_id", "url", "local_path", "status", "http_status",
                                      "size_bytes", "sha256", "content_type", "message"]).writerow(dict(
            timestamp=time.strftime("%Y-%m-%dT%H:%M:%S"), source_id=sid, url=url.split("api_key=")[0],
            local_path=("Data/raw/" + rel).replace("/", "\\"), status=status, http_status=http, size_bytes=len(data),
            sha256=hashlib.sha256(data).hexdigest() if data else "", content_type="", message=msg))


def opener():
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    op.addheaders = [("User-Agent", "Mozilla/5.0 (projet universitaire de recherche operationnelle)")]
    try:
        op.open("https://www.perseus.tufts.edu/hopper/", timeout=60).read()     # cookie de session Perseus
    except Exception:  # noqa: BLE001
        pass
    return op


def save(op, sid, url, rel, marker) -> bool:
    dest = RAW / rel
    if dest.exists():
        log(sid, url, rel, "Déjà disponible localement", dest.read_bytes(), "fichier valide réutilisé")
        print(f"déjà présent : {rel}")
        return True
    try:
        with op.open(url, timeout=180) as r:
            data, status = r.read(), r.status
        ok = data.startswith(marker) if isinstance(marker, bytes) else marker in data.decode("utf-8", "replace")
        if not ok:
            raise ValueError("contenu inattendu (page d'erreur, de cookies ou de maintenance)")
    except Exception as e:  # noqa: BLE001
        log(sid, url, rel, "Échec", msg=f"{type(e).__name__}: {str(e)[:150]}")
        print(f"ÉCHEC : {rel} — {e}")
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    log(sid, url, rel, "Téléchargé et validé", data, http=status)
    print(f"téléchargé : {rel} ({len(data):,} octets)")
    time.sleep(1.0)
    return True


def main() -> int:
    op = opener()
    ok = all([save(op, *s) for s in SOURCES])
    key = os.environ.get("FDC_API_KEY", "DEMO_KEY")      # DEMO_KEY : clé publique de démonstration d'api.data.gov
    for sid, q in FDC:
        url = ("https://api.nal.usda.gov/fdc/v1/foods/search?dataType=SR%20Legacy&pageSize=5&query="
               + urllib.parse.quote(q) + "&api_key=" + key)
        ok &= save(op, sid, url, f"logistics/needs/{sid}.json", '"foods"')
    return 0 if ok else 1


if __name__ == "__main__":
    import urllib.parse  # noqa: E402,F401
    sys.exit(main())
