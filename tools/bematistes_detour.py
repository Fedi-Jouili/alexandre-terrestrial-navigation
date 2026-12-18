"""Facteur de détour implicite des distances des bématistes (amélioration des données, 2026-12-16).

    python tools/bematistes_detour.py

Les distances viennent des observations déjà vérifiées (Data/metadata/verified_event_observations.csv : A098, A104,
A105, A107, A108). Chaque extrémité est rattachée à un lieu du gazetteer Pleiades local, avec un degré
d'identification déclaré. Le facteur implicite est f = distance rapportée (km) / distance orthodromique (WGS84).

Conversions (hypothèses déclarées, jamais une valeur unique imposée) :
- stade : 177,42 à 199,8 m (fourchette déjà utilisée par le projet) ;
- mille romain : 1 480 m (pied romain de 296 mm, Smith, MENSURA ; 5 000 pieds). Pline convertit les stades à raison
  de 8 stades par mille (Smith, STADIUM) : ses milles dérivent donc des stades.

Ne sont PAS calculés :
- un segment dont une extrémité n'est pas localisée dans Pleiades (Ortospana) ;
- un segment dont une extrémité est un fleuve, une région ou une frontière (Hydaspe, « l'Inde ») ;
- un segment dont le rattachement est incertain dans l'observation elle-même (A106).

Ils sont listés avec la raison. Les lieux marqués « ? » dans Pleiades (Portes Caspiennes, Hécatompylos) sont
calculés, avec l'identification « incertaine ». Le facteur décrit le texte transmis, avec ses erreurs de copie
possibles (Pline 6.61 : « dans certaines copies les nombres diffèrent ») ; ce n'est ni une mesure du terrain, ni un
itinéraire.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from pyproj import Geod

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Data" / "processed"
STADE_KM = (0.17742, 0.1998)
MILLE_KM = 1.480

# lieu -> (identifiant Pleiades ou None, degré d'identification, justification)
LIEUX = {
    "Portes Caspiennes": (903004, "incertaine", "pleiades:903004 « Caspiae Portae? » (col) ; point d'interrogation dans Pleiades"),
    "Hécatompylos": (942276, "incertaine", "pleiades:942276 « Hecatompylos?/Komish/(Shahr-i) Qumis » ; point d'interrogation dans Pleiades"),
    "Alexandrie d'Arie": (961874, "probable", "pleiades:961874 « Alexandria Ariorum/Artacavan/Harey » (Hérat)"),
    "Prophthasia": (29718, "probable", "pleiades:29718 « Phra(da)/Prophthasia/Frakh-kar-Peroz »"),
    "Arachotoi (Alexandrie d'Arachosie)": (630721027, "incertaine",
                                           "pleiades:630721027 « Old Kandahar citadel » ; autre candidat pleiades:59694 « Arachosiorum Oppidum/Alexandria » (calcul de contrôle)"),
    "Ortospana": (None, "non localisée", "pleiades:60606 « Ortospana/Kaboura » sans coordonnées"),
    "Alexandrie du Caucase": (59668, "probable", "pleiades:59668 « Alexandria/Kapisa »"),
    "Peucolaïtis": (59993, "probable", "pleiades:59993 « Peukelaotis/Kaspatyros? »"),
    "Taxila": (60083, "certaine", "pleiades:60083 « Taxila »"),
    "Hydaspe": (None, "fleuve", "pleiades:59837 est un fleuve : pas de point d'étape"),
    "Inde (frontière)": (None, "région", "frontière non ponctuelle"),
    "Suse": (912936, "certaine", "pleiades:912936 « Susa/Seleucia ad Eulaeum »"),
    "Persépolis": (922695, "certaine", "pleiades:922695 « Persepolis »"),
}

# (observation, citation, ordre, de, vers, valeur, unité) — valeurs copiées des lignes vérifiées
SEGMENTS = [
    ("A098", "Strab. 15.3.1", 1, "Suse", "Persépolis", 4200, "stades"),
    ("A104", "Strab. 11.8.9", 1, "Portes Caspiennes", "Hécatompylos", 1960, "stades"),
    ("A104", "Strab. 11.8.9", 2, "Hécatompylos", "Alexandrie d'Arie", 4530, "stades"),
    ("A104", "Strab. 11.8.9", 3, "Alexandrie d'Arie", "Prophthasia", 1600, "stades"),
    ("A104", "Strab. 11.8.9", 3, "Alexandrie d'Arie", "Prophthasia", 1500, "stades"),
    ("A104", "Strab. 11.8.9", 4, "Prophthasia", "Arachotoi (Alexandrie d'Arachosie)", 4120, "stades"),
    ("A104", "Strab. 11.8.9", 5, "Arachotoi (Alexandrie d'Arachosie)", "Ortospana", 2000, "stades"),
    ("A104", "Strab. 11.8.9", 6, "Ortospana", "Inde (frontière)", 1000, "stades"),
    ("A105", "Plin. NH 6.44", 1, "Portes Caspiennes", "Hécatompylos", 133, "milles"),
    ("A107", "Plin. NH 6.61", 1, "Hécatompylos", "Alexandrie d'Arie", 575, "milles"),
    ("A107", "Plin. NH 6.61", 2, "Alexandrie d'Arie", "Prophthasia", 199, "milles"),
    ("A107", "Plin. NH 6.61", 3, "Prophthasia", "Arachotoi (Alexandrie d'Arachosie)", 565, "milles"),
    ("A107", "Plin. NH 6.61", 4, "Arachotoi (Alexandrie d'Arachosie)", "Ortospana", 175, "milles"),
    ("A107", "Plin. NH 6.61", 5, "Ortospana", "Alexandrie du Caucase", 50, "milles"),
    ("A107", "Plin. NH 6.61", 6, "Alexandrie du Caucase", "Peucolaïtis", 237, "milles"),
    ("A108", "Plin. NH 6.62", 1, "Peucolaïtis", "Taxila", 60, "milles"),
    ("A108", "Plin. NH 6.62", 2, "Taxila", "Hydaspe", 120, "milles"),
]
NON_TRAITES = [("A106", "Plin. NH 6.45", "rattachement des distances aux étapes incertain dans l'observation même"),
               ("A109", "Plin. NH 6.62", "extrémités = deux fleuves (Hydaspe, Hyphase)"),
               ("A110", "Plin. NH 6.60", "vitesse de navigation, pas une distance entre deux lieux")]


def main() -> int:
    pl = pd.read_csv(ROOT / "Data/raw/pleiades/pleiades-places-latest.csv.gz", low_memory=False).set_index("id")
    obs = pd.read_csv(ROOT / "Data/metadata/verified_event_observations.csv").set_index("oid")
    geod = Geod(ellps="WGS84")
    rows = []
    for oid, cit, ordre, de, vers, val, unite in SEGMENTS:
        assert str(val) in obs.loc[oid, "valeur"], (oid, val)          # la valeur figure dans l'observation vérifiée
        assert obs.loc[oid, "citation"] == cit, oid
        (pa, ia, ja), (pb, ib, jb) = LIEUX[de], LIEUX[vers]
        km = (val * STADE_KM[0], val * STADE_KM[1]) if unite == "stades" else (val * MILLE_KM, val * MILLE_KM)
        r = dict(observation=oid, citation=cit, ordre=ordre, de=de, vers=vers, valeur=val, unite=unite,
                 km_rapporte_bas=round(km[0], 1), km_rapporte_haut=round(km[1], 1),
                 de_pleiades=f"pleiades:{pa}" if pa else "", vers_pleiades=f"pleiades:{pb}" if pb else "",
                 identification=" / ".join(sorted({ia, ib})), justification=f"{ja} ; {jb}")
        if pa is None or pb is None:
            r.update(statut="non calculé", raison=f"extrémité {de if pa is None else vers} : {ia if pa is None else ib}")
        else:
            a, b = pl.loc[pa], pl.loc[pb]
            d = geod.inv(a.reprLong, a.reprLat, b.reprLong, b.reprLat)[2] / 1000
            r.update(statut="calculé", orthodromie_km=round(d, 1), f_bas=round(km[0] / d, 3), f_haut=round(km[1] / d, 3), raison="")
            if pb == 630721027 or pa == 630721027:                  # second candidat pour Arachotoi
                alt = pl.loc[59694]
                o = pl.loc[pa] if pb == 630721027 else pl.loc[pb]
                d2 = geod.inv(o.reprLong, o.reprLat, alt.reprLong, alt.reprLat)[2] / 1000
                r["controle_autre_candidat"] = f"avec pleiades:59694 : {d2:.0f} km, f = {km[0] / d2:.2f}–{km[1] / d2:.2f}"
        rows.append(r)
    D = pd.DataFrame(rows)
    D.to_csv(OUT / "bematist_detour.csv", index=False, encoding="utf-8")
    c = D[D.statut == "calculé"]
    S = dict(nature="facteur de détour implicite du texte transmis ; descriptif, n'alimente aucune optimisation",
             segments=len(D), calcules=len(c), non_calcules=int((D.statut != "calculé").sum()),
             observations_non_traitees=[dict(oid=o, citation=ci, raison=ra) for o, ci, ra in NON_TRAITES],
             f_min=float(c[["f_bas", "f_haut"]].min().min()), f_max=float(c[["f_bas", "f_haut"]].max().max()),
             segments_dans_1_2_1_5=int(((c.f_haut >= 1.2) & (c.f_bas <= 1.5)).sum()),
             segments_sous_1=int((c.f_haut < 1.0).sum()),
             conversions=dict(stade_km=list(STADE_KM), mille_km=MILLE_KM))
    (OUT / "bematist_detour_summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")
    print(c[["observation", "de", "vers", "valeur", "unite", "orthodromie_km", "f_bas", "f_haut", "identification"]].to_string())
    print(json.dumps(S, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
