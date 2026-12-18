"""Phase 02 — Préparation et intégration des données historiques.

Entrées : Data/raw (jamais modifié), Data/interim/pleiades_candidates_bbox_period.csv (produit du nb 01),
          Data/metadata/curated_events_arrian.csv (registre saisi à la main, références vérifiées ici).
Sorties : Data/processed/*.csv (+ .parquet), Data/processed/transformation_log.csv
Chaque ligne produite garde sa source (`source_id`) et son identifiant d'origine.
"""
from __future__ import annotations

import gzip
import json
import math
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, INTERIM, META, PROC = (ROOT / "Data" / d for d in ("raw", "interim", "metadata", "processed"))
LOG: list[dict] = []


def log(step: str, table: str, n_in: int, n_out: int, note: str) -> None:
    LOG.append(dict(step=step, table=table, rows_in=n_in, rows_out=n_out,
                    loss_pct=round(100 * (n_in - n_out) / n_in, 2) if n_in else 0.0, note=note))


def norm(s) -> str:
    """Normalisation des noms : suppression des accents/diacritiques, minuscules, alphanumérique seul."""
    if not isinstance(s, str):
        return ""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.sub(r"[^a-z0-9]", "", s)


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    """Distance orthodromique (km, sphère R=6371 km). Ce n'est PAS une distance d'itinéraire."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl, dp = math.radians(lon2 - lon1), p2 - p1
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


# ----------------------------------------------------------------------------------------------
# Textes : découpage d'Arrien (trad. Chinnock, Gutenberg 46976) en livres/chapitres
# ----------------------------------------------------------------------------------------------
ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}


def roman_to_int(r: str) -> int:
    v = 0
    for a, b in zip(r, r[1:] + " "):
        v += -ROMAN[a] if b in ROMAN and ROMAN[b] > ROMAN[a] else ROMAN[a]
    return v


def arrian_chapters() -> dict[tuple[int, int], str]:
    txt = (RAW / "historical_texts" / "gutenberg_46976.txt").read_text(encoding="utf-8")
    body = txt[txt.index("\nBOOK I.\n"):]          # saute la table des matières
    end = body.find("*** END OF")
    body = body[:end] if end > 0 else body
    chapters, book, ch, buf = {}, 0, 0, []
    for line in body.splitlines():
        mb = re.match(r"^BOOK ([IVX]+)\.\s*$", line)
        mc = re.match(r"^CHAPTER ([IVXL]+)\.\s*$", line)
        if mb or mc:
            if book and ch:
                chapters[(book, ch)] = "\n".join(buf)
            buf = []
            if mb:
                book, ch = roman_to_int(mb.group(1)), 0
            else:
                ch = roman_to_int(mc.group(1))
        else:
            buf.append(line)
    if book and ch:
        chapters[(book, ch)] = "\n".join(buf)
    return chapters


def plutarch_chapters() -> dict[int, str]:
    from lxml import etree
    t = etree.parse(str(RAW / "historical_texts" / "tlg0007.tlg047.perseus-eng2.xml"))
    ns = {"t": "http://www.tei-c.org/ns/1.0"}
    return {int(d.get("n")): " ".join(d.itertext()) for d in t.xpath('//t:div[@subtype="chapter"]', namespaces=ns)}


def diodorus_chapters() -> dict[int, str]:
    """Diodore XVII (LacusCurtius, trad. Welles 1963) : chapitres repérés par <A CLASS="chapter" NAME="n">."""
    from bs4 import BeautifulSoup
    out: dict[int, str] = {}
    for f in sorted((RAW / "historical_texts").glob("diodorus_xvii_*_thayer.html")):
        html = f.read_text(encoding="utf-8", errors="replace")
        html = html.split("Loeb Editor's Notes")[0]          # retire l'apparat de notes en fin de page
        parts = re.split(r'<A CLASS="chapter" NAME="(\d+)">', html)
        for num, chunk in zip(parts[1::2], parts[2::2]):
            out[int(num)] = re.sub(r"\s+", " ", BeautifulSoup(chunk, "html.parser").get_text(" "))
    return out


def verified_observations() -> pd.DataFrame:
    """Chaque observation est vérifiée par recherche de sa phrase-preuve dans le texte cité."""
    ob = pd.read_csv(META / "curated_observations.csv")
    arr, plu, dio = arrian_chapters(), plutarch_chapters(), diodorus_chapters()
    full = (RAW / "historical_texts" / "gutenberg_46976.txt").read_text(encoding="utf-8")
    ok, cit = [], []
    for r in ob.itertuples():
        if r.text_source_id == "arrian_gutenberg":
            text, c = arr.get((int(r.book), int(r.chapter)), ""), f"Arr. Anab. {int(r.book)}.{int(r.chapter)}"
        elif r.text_source_id == "plutarch_perseus":
            text, c = plu.get(int(r.chapter), ""), f"Plut. Alex. {int(r.chapter)}"
        elif r.text_source_id == "diodorus_thayer":
            text, c = dio.get(int(r.chapter), ""), f"Diod. XVII.{int(r.chapter)}"
        else:  # note du traducteur : recherche dans tout le fichier
            text, c = full, "Chinnock (1884), note à Arr. Anab. 2.24, citant Diod. XVII.46"
        ok.append(bool(re.search(r.evidence_phrase, text, re.I)))
        cit.append(c)
    ob["evidence_phrase_found"] = ok
    ob["citation"] = cit
    return ob


def verified_events() -> pd.DataFrame:
    ev = pd.read_csv(META / "curated_events_arrian.csv")
    ch = arrian_chapters()
    found, n_chap = [], []
    for r in ev.itertuples():
        text = "\n".join(ch.get((r.arrian_book, c), "") for c in range(r.arrian_ch_from, r.arrian_ch_to + 1))
        n_chap.append(sum((r.arrian_book, c) in ch for c in range(r.arrian_ch_from, r.arrian_ch_to + 1)))
        found.append(any(re.search(rf"\b{re.escape(v)}", text, re.I) for v in r.toponym_variants.split("|")))
    ev["chapters_found"] = n_chap
    ev["toponym_in_cited_text"] = found
    ev["source_id"] = "arrian_gutenberg"
    ev["citation"] = [f"Arr. Anab. {b}.{a}" + (f"–{c}" if c != a else "") for b, a, c in
                      zip(ev.arrian_book, ev.arrian_ch_from, ev.arrian_ch_to)]
    ev["year_ce_astronomical"] = 1 - ev.year_bce        # 334 av. J.-C. = -333 (année astronomique)
    return ev


# ----------------------------------------------------------------------------------------------
# Pleiades
# ----------------------------------------------------------------------------------------------
def load_places() -> pd.DataFrame:
    cand = pd.read_csv(INTERIM / "pleiades_candidates_bbox_period.csv", low_memory=False)
    n0 = len(cand)
    keep = cand[cand.in_bbox & cand.compat_period.isin(["compatible", "datation incertaine"])].copy()
    log("filtre emprise+période", "places", n0, len(keep),
        "emprise 15–80°E / 20–48°N ; période compatible 334–323 ou datation incertaine (conservée, marquée)")
    places = pd.DataFrame({
        "place_id": "pleiades:" + keep["id"].astype(str), "pleiades_id": keep["id"],
        "title": keep["title"], "lat": keep["reprLat"], "lon": keep["reprLong"],
        "feature_types": keep["featureTypes"], "location_precision": keep["locationPrecision"],
        "min_date": keep["minDate"], "max_date": keep["maxDate"], "time_periods": keep["timePeriodsKeys"],
        "temporal_status": keep["compat_period"], "connects_with": keep["connectsWith"],
        "source_id": "pleiades", "source_uri": "https://pleiades.stoa.org" + keep["path"],
    })
    dup = places.duplicated("pleiades_id").sum()
    places = places.drop_duplicates("pleiades_id")
    log("dédoublonnage par identifiant", "places", len(keep), len(places), f"{dup} doublons d'identifiant")
    return places.reset_index(drop=True)


def load_names(place_ids: set[int]) -> pd.DataFrame:
    nm = pd.read_csv(RAW / "pleiades" / "pleiades-names-latest.csv.gz", low_memory=False)
    nm["pleiades_id"] = pd.to_numeric(nm["pid"].str.extract(r"/places/(\d+)")[0], errors="coerce")
    n0 = len(nm)
    nm = nm[nm.pleiades_id.isin(place_ids)]
    log("noms des lieux retenus", "place_names", n0, len(nm), "jointure sur pid")
    out = pd.DataFrame({
        "place_id": "pleiades:" + nm.pleiades_id.astype("Int64").astype(str), "name_attested": nm.nameAttested,
        "name_transliterated": nm.nameTransliterated, "language": nm.nameLanguage, "time_periods": nm.timePeriodsKeys,
        "name_norm": nm.nameTransliterated.map(norm), "source_id": "pleiades", "source_uri": "https://pleiades.stoa.org" + nm.path,
    })
    return out.reset_index(drop=True)


def match_events(ev: pd.DataFrame, places: pd.DataFrame, names: pd.DataFrame) -> pd.DataFrame:
    """Rapprochement nom d'événement → lieu Pleiades par égalité de nom normalisé (titre OU nom attesté).
    Statuts : unique / ambigu (plusieurs candidats, NON résolu automatiquement) / aucun."""
    title_norm = places.assign(name_norm=places.title.map(lambda t: norm(str(t).split("/")[0].split("(")[0])))[["place_id", "name_norm"]]
    idx = pd.concat([title_norm, names[["place_id", "name_norm"]]]).drop_duplicates()
    rows = []
    for r in ev.itertuples():
        if not isinstance(r.pleiades_variants, str) or not r.pleiades_variants:
            rows.append(dict(event_id=r.event_id, candidates="", n_candidates=0, match_status="aucun"))
            continue
        keys = {norm(v.split("/")[0]) for v in r.pleiades_variants.split("|")} | {norm(v) for v in r.pleiades_variants.split("|")}
        c = sorted(set(idx[idx.name_norm.isin(keys)].place_id))
        rows.append(dict(event_id=r.event_id, candidates=";".join(c), n_candidates=len(c),
                         match_status="unique" if len(c) == 1 else ("ambigu" if c else "aucun")))
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------
# Indicateurs indirects : ports (de Graauw 2014) et géographie (Natural Earth)
# ----------------------------------------------------------------------------------------------
def load_ports() -> pd.DataFrame:
    f = next((RAW / "ancient_ports").glob("*.xlsx"))
    p = pd.read_excel(f, sheet_name="PLACES")
    n0 = len(p)
    for c in ("LATITUDE", "LONGITUDE"):
        p[c] = pd.to_numeric(p[c], errors="coerce")   # valeurs textuelles ('void', etc.) -> NaN
    p = p.dropna(subset=["LATITUDE", "LONGITUDE"])
    log("ports avec coordonnées numériques", "ports", n0, len(p), "coordonnées absentes ou non numériques (ex. 'void') écartées")
    return p


def port_label(row) -> str:
    """Nom antique si présent, sinon nom moderne (tronqué), sinon numéro de la base."""
    for col in ("NAME", "NAME_MOD"):
        v = row.get(col)
        if isinstance(v, str) and v.strip():
            return v.strip()[:60]
    return f"port n°{row.get('NB')}"


def nearest_km(lat, lon, plat: np.ndarray, plon: np.ndarray) -> tuple[float, int]:
    la, lo, pla, plo = map(np.radians, (lat, lon, plat, plon))
    a = np.sin((pla - la) / 2) ** 2 + np.cos(la) * np.cos(pla) * np.sin((plo - lo) / 2) ** 2
    d = 2 * 6371 * np.arcsin(np.sqrt(a))
    i = int(np.argmin(d))
    return float(d[i]), i


def run() -> dict[str, pd.DataFrame]:
    LOG.clear()
    PROC.mkdir(parents=True, exist_ok=True)
    places = load_places()
    names = load_names(set(places.pleiades_id))
    ev = verified_events()
    m = match_events(ev, places, names)
    ev = ev.merge(m, on="event_id")
    single = dict(zip(m.event_id[m.match_status == "unique"], m.candidates[m.match_status == "unique"]))
    res = pd.read_csv(META / "match_resolutions.csv")
    for r in res.itertuples():   # résolution manuelle documentée, seulement parmi les candidats proposés
        cands = m.set_index("event_id").loc[r.event_id, "candidates"].split(";")
        if r.chosen_place_id not in cands:
            raise ValueError(f"{r.event_id}: {r.chosen_place_id} n'est pas un candidat automatique")
        single[r.event_id] = r.chosen_place_id
    ev["place_id"] = ev.event_id.map(single)
    ev["match_method"] = np.where(ev.event_id.isin(res.event_id), "résolution manuelle documentée",
                                  np.where(ev.match_status == "unique", "nom unique", "non localisé"))
    log("localisation des événements", "historical_events", len(ev), int(ev.place_id.notna().sum()),
        "événements sans lieu Pleiades unique conservés avec place_id vide")

    ports = load_ports()
    plat, plon = ports.LATITUDE.to_numpy(float), ports.LONGITUDE.to_numpy(float)
    econ, geo = [], []
    import geopandas as gpd
    from shapely.geometry import Point
    coast = gpd.read_file(RAW / "natural_earth" / "ne_10m_coastline.zip", bbox=(15, 20, 80, 48)).to_crs(3857)
    rivers = gpd.read_file(RAW / "natural_earth" / "ne_10m_rivers_lake_centerlines.zip", bbox=(15, 20, 80, 48)).to_crs(3857)
    located = places.set_index("place_id")
    for pid in sorted(set(ev.place_id.dropna())):
        r = located.loc[pid]
        if pd.isna(r.lat):
            continue
        d, i = nearest_km(r.lat, r.lon, plat, plon)
        econ.append(dict(place_id=pid, indicator="port_antique_a_moins_de_10km", value=bool(d <= 10),
                         value_detail=f"{port_label(ports.iloc[i])} ({d:.1f} km)", category="indicateur indirect",
                         source_id="ports_dataverse", note="Base couvrant toute l'Antiquité, surtout époque romaine : biais temporel"))
        types = str(r.feature_types)
        econ.append(dict(place_id=pid, indicator="type_pleiades", value=types, value_detail="",
                         category="fait documenté (classification Pleiades)", source_id="pleiades", note=""))
        pt = gpd.GeoSeries([Point(r.lon, r.lat)], crs=4326).to_crs(3857).iloc[0]
        # distances en EPSG:3857 corrigées du facteur d'échelle cos(lat) : approximation documentée (< 1 %)
        k = math.cos(math.radians(r.lat))
        geo.append(dict(place_id=pid, feature="distance_cote_km", value=round(coast.distance(pt).min() * k / 1000, 1),
                        category="indicateur indirect (géographie MODERNE)", source_id="natural_earth",
                        note="Les littoraux ont changé depuis l'Antiquité (ex. Milet, Tyr)"))
        geo.append(dict(place_id=pid, feature="distance_grand_fleuve_km", value=round(rivers.distance(pt).min() * k / 1000, 1),
                        category="indicateur indirect (géographie MODERNE)", source_id="natural_earth", note="Fleuves Natural Earth 1:10m"))
        geo.append(dict(place_id=pid, feature="altitude_m", value=np.nan, category="donnée inconnue",
                        source_id="", note="Aucun MNT téléchargé (Copernicus/GEBCO : accès non automatisable)"))

    # connexions : (a) ordre narratif consécutif des événements localisés ; (b) connectsWith Pleiades
    seq = ev.dropna(subset=["place_id"]).sort_values("event_id")
    conn = []
    for a, b in zip(seq.itertuples(), seq.iloc[1:].itertuples()):
        if a.place_id == b.place_id:
            continue
        ra, rb = located.loc[a.place_id], located.loc[b.place_id]
        conn.append(dict(from_place=a.place_id, to_place=b.place_id, relation="SUCCESSION_NARRATIVE",
                         from_event=a.event_id, to_event=b.event_id,
                         great_circle_km=round(haversine_km(ra.lat, ra.lon, rb.lat, rb.lon), 1),
                         validity="ordre des événements chez Arrien ; le trajet réel n'est pas connu",
                         source_id="arrian_gutenberg", uncertainty="distance à vol d'oiseau, pas un itinéraire"))
    cw = places.dropna(subset=["connects_with"])
    for r in cw.itertuples():
        for tgt in str(r.connects_with).replace(".0", "").split(","):
            tgt = tgt.strip()
            if tgt:
                conn.append(dict(from_place=r.place_id, to_place=f"pleiades:{tgt}", relation="CONNECTS_WITH_PLEIADES",
                                 from_event=None, to_event=None, great_circle_km=np.nan,
                                 validity="période non précisée par Pleiades (peut être romaine)",
                                 source_id="pleiades", uncertainty="relation géographique, non datée"))

    observations = verified_observations()
    sources = pd.read_csv(META / "sources.csv")

    tables = {
        "places": places, "place_names": names,
        "historical_events": ev,
        "historical_observations": observations, "economic_indicators": pd.DataFrame(econ),
        "geographical_features": pd.DataFrame(geo), "historical_connections": pd.DataFrame(conn), "sources": sources,
    }
    for name, df in tables.items():
        df.to_csv(PROC / f"{name}.csv", index=False)
        try:
            df.astype({c: str for c in df.columns if df[c].dtype == object}).to_parquet(PROC / f"{name}.parquet", index=False)
        except Exception as e:  # parquet optionnel
            print("parquet ignoré pour", name, e)
    pd.DataFrame(LOG).to_csv(PROC / "transformation_log.csv", index=False)
    return tables


if __name__ == "__main__":
    t = run()
    for k, v in t.items():
        print(f"{k:28s} {len(v):>7,d} lignes")
