"""Zone d'étude, découpage régional, périodes historiques et vocabulaire des statuts d'incertitude.

Zone d'étude : emprise du polygone « Alexander's empire » de l'AWMC (Data/raw/awmc/…alexanders_empire.geojson,
19,34–74,03° E ; 22,90–45,45° N), arrondie vers l'extérieur et étendue à 76° E pour inclure l'Hyphase (Beas).
Le découpage ouest / centre / est est une CONVENTION d'analyse (hypothèse de découpage), pas une frontière antique :
- ouest  : longitude < 40° E (Grèce, Anatolie, Levant, Égypte) ;
- centre : 40–55° E (Mésopotamie, Zagros, Médie, Perside, Élam) ;
- est    : ≥ 55° E (Parthie orientale, Arie, Bactriane, Sogdiane, Arachosie, Gédrosie, Gandhara, Indus).

Périodes (vocabulaire Pleiades, repris du Barrington Atlas) : archaïque 750–550 av. J.-C., classique 550–330,
hellénistique-républicaine 330–30, romaine 30 av.–300 apr. J.-C., antiquité tardive 300–640. Les années
d'Alexandre (334–323) chevauchent la fin de la période classique et le début de la période hellénistique.
"""
from __future__ import annotations

EMPRISE = (19.0, 76.0, 22.0, 46.0)              # ouest, est, sud, nord (degrés, WGS 84)
CRS = "EPSG:4326"
LIMITES_REGIONS = (40.0, 55.0)
REGIONS = ("ouest", "centre", "est")
ALEXANDRE = (-334, -323)                          # années astronomiques négatives = av. J.-C.


def region(lon: float) -> str:
    a, b = LIMITES_REGIONS
    return "ouest" if lon < a else ("centre" if lon < b else "est")


# codes du Barrington Atlas (attribut « timeperiod » des routes AWMC) → périodes Pleiades
CODES_BARRINGTON = {"A": "archaic", "C": "classical", "H": "hellenistic-republican", "R": "roman",
                    "L": "late-antique"}
PERIODES_ALEXANDRE = {"classical", "hellenistic-republican"}          # chevauchent 334–323
PERIODES_ANTERIEURES = {"archaic", "achaemenid"}
BORNES_PERIODES = {"archaic": (-750, -550), "achaemenid": (-550, -330), "classical": (-550, -330),
                   "hellenistic-republican": (-330, -30), "roman": (-30, 300), "late-antique": (300, 640)}


def periodes_barrington(code: str | None) -> tuple[set[str], bool]:
    """Décode un code de période Barrington (ex. « ACHRL », « RL? »). Retourne (périodes, incertain)."""
    if code is None or str(code).strip() in ("", "None", "nan"):
        return set(), False
    c = str(code).strip()
    return {CODES_BARRINGTON[x] for x in c if x in CODES_BARRINGTON}, "?" in c


def compatibilite_alexandre(periodes: set[str]) -> str:
    """Compatibilité chronologique d'une attestation avec les années 334–323 av. J.-C."""
    if not periodes:
        return "période inconnue"
    if periodes & (PERIODES_ALEXANDRE | {"achaemenid"}):
        return "compatible"
    if periodes <= PERIODES_ANTERIEURES:
        return "antérieure seulement"
    if periodes & PERIODES_ANTERIEURES:
        return "antérieure et postérieure (continuité non attestée)"
    return "postérieure seulement"


# statuts d'incertitude demandés (une donnée reçoit exactement un statut)
STATUTS = {
    1: "Historiquement attestée",
    2: "Attestée mais période incertaine",
    3: "Observée à l'époque moderne",
    4: "Calculée à partir d'une source vérifiée",
    5: "Estimée à partir de la littérature",
    6: "Hypothèse de simulation",
    7: "Inconnue",
}
TYPES_INCERTITUDE = ("mesure", "historique", "géographique", "modèle")


def statut_attestation(compat: str) -> int:
    """Statut d'un lieu ou d'une route selon la compatibilité chronologique de son attestation."""
    return 1 if compat == "compatible" else 2
