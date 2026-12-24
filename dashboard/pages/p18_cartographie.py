import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import cartes as C, layout as L  # noqa: E402
from dashboard.services import cartographie as K, logistics as S  # noqa: E402
from src.logistics import networks as nw, resolution, statuts  # noqa: E402
from src.maps import carte_historique as CH, carto  # noqa: E402

L.page_header("Cartographie et comparaison des trajectoires",
              "Le transport de l'armée d'Alexandre tronçon par tronçon, les lieux historiques et les réseaux "
              "expérimentaux.",
              natures=("historique", "demonstration"), question="carte des routes et des étapes")
qp = st.query_params


def qget(k, defaut, conv=str):
    try:
        return conv(qp[k]) if k in qp else defaut
    except (TypeError, ValueError):
        return defaut


etapes = []

# ================================================================================================ données
t0 = time.perf_counter()
H, mode_h = K.historique()
etapes.append(("Historique : requêtes Cypher" if mode_h == "neo4j" else "Historique : instantané",
               "exécutées" if mode_h == "neo4j" else "Neo4j indisponible", H["meta"]["source"], time.perf_counter() - t0))
if mode_h != "neo4j":
    st.warning("Neo4j est indisponible : la carte historique utilise l'instantané des mêmes requêtes "
               f"({H['meta']['date']}). Démarrer la base : `docker compose up -d neo4j`.")
G = K.couches()
ctl = carto.controles_historiques(H)
NUM = CH.numeros(H)
mode_x = "neo4j"
try:
    reseaux = S.liste_reseaux("neo4j")
except S.SolverUnavailable:
    mode_x = "fichiers"
    reseaux = S.liste_reseaux("fichiers")
    st.warning("Neo4j est indisponible : les réseaux expérimentaux sont lus dans leurs fichiers JSON (mode hors "
               "connexion, qui ne démontre pas le couplage).")

c = st.columns(5)
L.kpi(c[0], f"{ctl['localises']}/{ctl['evenements']}", "épisodes datés localisés (Pleiades)")
L.kpi(c[1], f"{ctl['itineraires']} · {ctl['troncons']}", "itinéraires décrits · tronçons (Neo4j)")
L.kpi(c[2], f"{ctl['zones_climat']}", "points de climat moderne (NASA POWER)")
L.kpi(c[3], f"{len(reseaux)}", "réseaux expérimentaux abstraits")
L.kpi(c[4], "oui" if ctl["chronologie_croissante"] and ctl["coordonnees_valides"] else "NON",
      "chronologie et coordonnées cohérentes")
L.reading("Le premier onglet montre **le transport de l'armée d'Alexandre** : pour chaque tronçon documenté, le trajet "
          "le plus rapide calculé par le modèle, puis un planificateur qui recalcule la marche selon le mois, l'unité "
          "en marche (infanterie, bagages, cavalerie) et la neige, avec le plan de marche jour par jour. L'onglet « Carte historique » situe les épisodes "
          "rapportés par les sources, sans calcul. Les onglets suivants montrent les réseaux expérimentaux abstraits et "
          "leurs solveurs.", title="Comment lire cette page")

onglets = st.tabs(["Transport de l'armée d'Alexandre", "Carte historique (descriptive)",
                   "Vue d'ensemble des 19 réseaux (solveurs)", "Réseau expérimental (solutions calculées)",
                   "Comparer deux scénarios", "Avant / après une modification dans Neo4j",
                   "Cypher et provenance"])
alx_tab, onglets = onglets[0], onglets[1:]

from src.logistics import unites as U  # noqa: E402  (unités en marche et rythmes sourcés)
ARMEE = {U.libelle(k): U.rythme(k) for k in U.UNITES}
MOIS_ALX = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
            "novembre", "décembre"]
TITRES_ALX = {"A1": "A1 · Pella → Sestos (334)", "A2": "A2 · Babylone → Suse (331)",
              "A3P": "A3 · Hindou Kouch, aller (329)", "A3E": "A3 · Hindou Kouch, retour (327)",
              "A4": "A4 · Gédrosie (325)"}


def _plan_alx(AX, t, sol, cle, CA, carte_alx, lieux_documentes, reference=None):
    """Carte zoomée sur le tronçon, plan de marche jour par jour et indicateurs d'une solution de l'armée."""
    jal = AX.itineraire(t["reseau"], tuple(sol["legs"]), tuple(sol["departs"]), sol["T"])
    traces = []
    if reference:
        traces.append(("trajet optimal de référence (30 km/j, mois documenté)", reference, CA["a"], 7))
    traces.append(("marche calculée de l'armée", sol["coords"], CA["w"] if reference else CA["a"], 4))
    st.plotly_chart(carte_alx(traces, lieux_documentes(t), hauteur=520,
                              jalons=[(j["lieu"], j["lon"], j["lat"], j["jour"]) for j in jal]),
                    width="stretch", key=cle)
    k = st.columns(5)
    L.kpi(k[0], f"{sol['T']} j", f"durée de la marche (documentée : {t['jours']} j)")
    L.kpi(k[1], f"{L.fr(sol['km'], 0)} km", "distance parcourue")
    L.kpi(k[2], f"{L.fr(sol['secs'], 1)} j", "jours de marche en mois sec")
    L.kpi(k[3], f"{sol['attente']} j", "attente avant de repartir")
    L.kpi(k[4], f"{L.fr(sol['km'] / sol['T'], 1)} km/j" if sol["T"] else "—", "vitesse moyenne du trajet calculé")
    st.markdown("**Plan de marche** (lieux nommés traversés ; jour de départ de chacun)")
    L.md_table([{"jour": j["jour"], "lieu": j["lieu"], "action": j["etape"]} for j in jal])


with alx_tab:
    from dashboard.components.alexandre import COUL as CA, carte as carte_alx, lieux_documentes
    from dashboard.services import alexandre as AX
    try:
        sc_alx = AX.scenarios()
    except RuntimeError as e:
        L.unavailable("Transport de l'armée d'Alexandre", e)
    else:
        st.markdown("#### 1. Le trajet le plus rapide de l'armée, tronçon par tronçon")
        st.caption("Chaque carte est cadrée sur son tronçon : trajet le plus rapide selon le modèle (bleu, 30 km/j, mois "
                   "documenté), passage par les étapes qu'Arrien nomme (ocre, A1), lieux nommés par la source (rouge).")
        for ligne_codes in (("A1", "A2"), ("A3P", "A4")):
            for col, code in zip(st.columns(2), ligne_codes):
                t = sc_alx[code]
                a, b = AX.reference(code, "a", t["mois"]), AX.reference(code, "b", t["mois"])
                with col:
                    titre = TITRES_ALX[code] if code != "A3P" else "A3 · Hindou Kouch (329 et 327)"
                    detail = (f"documenté {t['jours']} j · optimum {a['jours']} j, {L.fr(a['km'], 0)} km" if a
                              else "aucun trajet")
                    if code == "A3P":
                        e3 = sc_alx["A3E"]
                        a3 = AX.reference("A3E", "a", e3["mois"])
                        detail += f" (avril 329) · retour 327 : documenté {e3['jours']} j, optimum {a3['jours']} j (juin)"
                    st.markdown(f"**{titre}**  \n{detail}")
                    traces = [("trajet optimal (a)", AX.geometrie(t["reseau"], tuple(a["legs"])), CA["a"], 5)] if a else []
                    if b:
                        traces.append(("par les étapes d'Arrien (b)", AX.geometrie(t["reseau"], tuple(b["legs"])),
                                       CA["b"], 3))
                    st.plotly_chart(carte_alx(traces, lieux_documentes(t), hauteur=340, largeur_min=1.2, marge=0.2,
                                              zoom=-0.2, largeur_px=560),                 # demi-largeur de page
                                    width="stretch", key=f"alx_grille_{code}")
        st.caption(AX.LEGENDE)

        st.markdown("#### 2. Planifier la marche de l'armée")
        st.markdown("Choisissez un tronçon, puis le mois de départ, l'unité en marche et la règle de neige. Sans "
                    "calcul, la carte montre la solution de référence enregistrée dans Neo4j ; **Calculer la marche** "
                    "relit le tronçon par Cypher et relance le solveur exact.")
        code = st.radio("Tronçon", list(sc_alx), format_func=lambda c: TITRES_ALX.get(c, c), horizontal=True,
                        key="carto_alx_code")
        t = sc_alx[code]
        with st.form("carto_alx_form"):
            f1, f2, f3 = st.columns(3)
            mois_m = f1.select_slider("Mois de départ", options=list(range(1, 13)), value=t["mois"],
                                      format_func=lambda m: MOIS_ALX[m - 1])
            armee = f2.radio("Unité en marche", list(ARMEE),
                             help="Rythmes : " + " ; ".join(f"{U.UNITES[k][0]} : {U.source(k)}" for k in U.UNITES)
                                  + ". Pour la cavalerie, la pente est traitée comme pour la marche à pied "
                                    "(approximation).")
            neige = f3.radio("Neige", ["la neige ralentit la marche", "les cols enneigés sont fermés"])
            etapes_m = st.toggle("Passer par les étapes documentées", value=bool(t["etapes"]), disabled=not t["etapes"])
            lancer = st.form_submit_button("Calculer la marche", type="primary")
        ref = AX.reference(code, "a", t["mois"])
        ref_xy = AX.geometrie(t["reseau"], tuple(ref["legs"])) if ref else []
        if lancer:
            st.session_state["carto_alx_run"] = dict(code=code, mois=mois_m, rythme=ARMEE[armee],
                                                     fermetures=neige.startswith("les cols"), etapes=etapes_m,
                                                     plafond=None, seuil=1.0, col=2200.0, s=0.5)
        run = st.session_state.get("carto_alx_run")
        if run and run["code"] == code:
            with st.spinner("Lecture du tronçon dans Neo4j et calcul de la marche…"):
                r = AX.et_si(**run)
            x = r["b"] if (run["etapes"] and r["b"]) else r["a"]
            ch = x["choix"] if x else None
            unite = next((k for k in U.UNITES if U.rythme(k) == run["rythme"]), None)
            st.markdown(f"**Marche calculée** : départ en {MOIS_ALX[run['mois'] - 1]}, "
                        f"{U.UNITES[unite][0].lower() + ' · ' if unite else ''}{run['rythme']:.0f} km/j, "
                        f"{'cols enneigés fermés' if run['fermetures'] else 'la neige ralentit'}.")
            if ch is None:
                st.warning("Aucun trajet possible dans l'horizon du tronçon avec ces réglages (par exemple des cols "
                           "fermés par la neige pendant tout l'horizon).")
            else:
                _plan_alx(AX, t, dict(legs=ch["arcs"], departs=ch["departs"], T=ch["T"], km=ch["km"],
                                      secs=ch["E"] / 100, attente=ch["attente"], coords=ch["coords"]),
                          "carto_alx_calcul", CA, carte_alx, lieux_documentes, reference=ref_xy)
        elif ref:
            st.markdown(f"**Solution de référence** : départ en {MOIS_ALX[t['mois'] - 1]}, 30 km/j, la neige ralentit "
                        "(lue dans Neo4j).")
            _plan_alx(AX, t, dict(legs=ref["legs"], departs=ref["departs"], T=ref["jours"], km=ref["km"],
                                  secs=ref["secs"], attente=ref["attente"], coords=ref_xy),
                      "carto_alx_reference", CA, carte_alx, lieux_documentes)
        L.source("tronçons, étapes et solutions lus dans Neo4j (GeoScenario, GEO_STEP, GeoSegment, GeoSolution) ; "
                 "lieux Pleiades. Simulations du modèle, pas des routes attestées. Analyse complète et verdicts : page "
                 "« Les choix d'Alexandre ».")


# ================================================================================================ 1. carte historique
def _haversine(lat1, lon1, lat2, lon2):
    r = math.radians
    a = math.sin(r(lat2 - lat1) / 2) ** 2 + math.cos(r(lat1)) * math.cos(r(lat2)) * math.sin(r(lon2 - lon1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def _climat(place_id, lat, lon, mois):
    """Climat moderne au lieu, ou au point climatique le plus proche (distance affichée) ; jamais inventé."""
    zones = H["zones_climat"]
    z = next((x for x in zones if x["place_id"] == place_id), None)
    dist = 0.0
    if z is None and zones and lat is not None:
        z = min(zones, key=lambda x: _haversine(lat, lon, x["lat"], x["lon"]))
        dist = _haversine(lat, lon, z["lat"], z["lon"])
        if dist > 150:
            return "Aucun point climatique à moins de 150 km : **non disponible**."
    if z is None:
        return "Climat moderne : **non disponible**."
    ou = "au même point" if dist == 0 else f"au point « {z['nom']} », à {dist:.0f} km"
    return (f"Climat moderne {ou} ({C.MOIS[mois - 1]}, NASA POWER 2001–2025) : Tmax moyenne {L.fr(z['tmax'][mois - 1], 1)} °C, "
            f"pluie {L.fr(z['pluie'][mois - 1], 2)} mm/j, neige {L.fr(z['neige'][mois - 1], 2)} mm/j ; altitude {z['altitude_m']:.0f} m. "
            "*Pas le climat antique.*")


def _geo(place_id):
    hy = G.get("hydro_lieux", {}).get(place_id)
    reg = G["regions"].get(place_id)
    txt = f"Région la plus proche (étiquette AWMC) : {reg or '**non disponible**'}"
    txt += (f" · cours d'eau Natural Earth le plus proche : {hy['riviere']} ; eau AWMC : {hy['awmc']} "
            "(indication géographique, pas une preuve d'eau disponible)." if hy else
            " · hydrographie au lieu : **non calculée** pour ce lieu.")
    return txt


def fiche_episode(e, mois):
    obs = [o for o in H["observations"] if o["event_id"] == e["event_id"]]
    p = CH.periode(e["annee"])
    st.markdown(f"##### n° {NUM.get(e['event_id'], '?')} · {e['libelle']} — {e['annee']} av. J.-C.")
    st.markdown(f"**Date** : {e['annee']} av. J.-C. ({e['certitude_date'] or 'certitude non documentée'}) · **période** : "
                f"{CH.PERIODES[p][0] if p is not None else '—'} · **type** : {e['type']}")
    cls = CH.incertitude(e, carto.etendu(e["types_lieu"]))
    st.markdown(f"**Lieu** : [{e['lieu']}]({e['uri']}) · {e['lat']:.4f}° N, {e['lon']:.4f}° E · **localisation** : "
                f"{cls[0]} — {cls[1]}")
    notes = (e["notes"] or "").strip()
    if notes.lower().startswith("date:"):           # note de datation (E01) : affichée comme datation
        st.markdown(f"**Datation** : {notes[5:].strip()}")
    else:
        st.markdown(f"**Description** : {notes or '*aucune description dans la base*'}")
    st.markdown(f"**Sources** : {', '.join(e['sources']) or '*aucune source rattachée*'}")
    autres = CH.meme_lieu(H, e["event_id"])
    if autres:
        st.markdown("**Autres épisodes au même lieu** : " + " ; ".join(
            f"n° {NUM.get(x['event_id'], '?')} {x['libelle']} ({x['annee']} av. J.-C.)" for x in autres))
    legs = [r for r in H["itineraires"] if e["place_id"] in (r["de_id"], r["vers_id"])]
    if legs:
        st.markdown("**Itinéraires décrits passant par ce lieu** : " + " ; ".join(
            f"{r['route']} ({r['leg_id']} : {r['de']} → {r['vers']})" for r in legs))
    st.markdown(_climat(e["place_id"], e["lat"], e["lon"], mois))
    st.markdown(_geo(e["place_id"]))
    if obs:
        st.caption(f"{len(obs)} observation(s) vérifiée(s) rattachée(s) à cet épisode :")
        L.md_table([dict(observation=o["obs_id"], auteur=o["auteur"], passage=o["citation"] or "—",
                         valeur=f"{o['valeur']} {o['unite']}", extrait=f"« {str(o['extrait'])[:120]} »") for o in obs[:6]])
    else:
        st.caption("Aucune observation chiffrée vérifiée pour cet épisode (absence de mention ≠ valeur nulle).")


def fiche_lieu(pid, mois):
    legs = [r for r in H["itineraires"] if pid in (r["de_id"], r["vers_id"])]
    if not legs:
        st.info("Lieu sans tronçon d'itinéraire dans la base.")
        return
    r0 = legs[0]
    cote = "de" if r0["de_id"] == pid else "vers"
    nom, lat, lon = r0[cote], r0[f"lat_{cote}"], r0[f"lon_{cote}"]
    st.markdown(f"##### {nom} — étape d'un itinéraire décrit")
    if str(pid).startswith("echantillon:"):
        st.caption("Point d'échantillonnage du corridor modélisé, pas un lieu attesté par les sources.")
    st.markdown(f"**Coordonnées** : {lat:.4f}° N, {lon:.4f}° E · **niveau de certitude** : "
                f"{r0.get(f'precision_{cote}') or 'non documenté'} · identifiant `{pid}`")
    st.markdown(f"**Eau documentée** : {r0.get(f'eau_{cote}') or 'non documentée'} · **vivres** : "
                f"{r0.get(f'vivres_{cote}') or 'non documentés'}" + (f" · {r0.get(f'note_{cote}')}" if r0.get(f"note_{cote}") else ""))
    L.md_table([dict(itinéraire=r["route"], tronçon=f"{r['leg_id']} ({CH.rang_troncon(r['ordre'])}) : {r['de']} → {r['vers']}",
                     nature=r["nature"],
                     distance=(f"{r['km_bas']:.0f}–{r['km_haut']:.0f} km" if r.get("km_bas") else "non documentée"),
                     sources=r.get("sources") or "—") for r in legs])
    ep = [e for e in H["evenements"] if e["place_id"] == pid]
    st.markdown("**Épisodes datés en ce lieu** : " + (", ".join(f"n° {NUM.get(e['event_id'], '?')} {e['libelle']} "
                                                              f"({e['annee']})" for e in ep) or "aucun"))
    st.markdown(_climat(pid, lat, lon, mois))
    st.markdown(_geo(pid))
    st.caption("Les tronçons sont des droites schématiques entre lieux attestés ; le tracé suivi n'est pas connu.")


def fiche_troncon(tid):
    route_id, leg_id = (tid.split(":", 1) + [""])[:2]
    r = next((x for x in H["itineraires"] if x["route_id"] == route_id and x["leg_id"] == leg_id), None)
    if r is None:
        st.info("Tronçon introuvable.")
        return
    st.markdown(f"##### {r['route']} — tronçon {r['leg_id']} ({CH.rang_troncon(r['ordre'])})")
    st.markdown(f"**{r['de']} → {r['vers']}** · nature : {r['nature']} · distance : "
                + (f"{r['km_bas']:.0f}–{r['km_haut']:.0f} km" if r.get("km_bas") else "non documentée")
                + (f" · altitude maximale : {r['altitude_max_m']:.0f} m" if r.get("altitude_max_m") is not None
                   else " · altitude maximale : non documentée"))
    st.markdown(f"**Justification** : {r['justification'] or 'non documentée'} · **sources** : {r.get('sources') or '—'}")
    st.caption("Droite schématique entre deux lieux attestés : le tracé suivi n'est pas connu. La flèche indique l'ordre "
               "des tronçons enregistré dans la base.")


def fiche_zone(zid, mois):
    z = next((x for x in H["zones_climat"] if x["zone_id"] == zid), None)
    if z is None:
        st.info("Point climatique introuvable.")
        return
    m = mois - 1
    st.markdown(f"##### Point climatique : {z['nom']}")
    st.markdown(f"{z['lat']:.3f}° N, {z['lon']:.3f}° E · altitude {z['altitude_m']:.0f} m · {C.MOIS[m]} (NASA POWER "
                f"2001–2025) : Tmax moyenne {L.fr(z['tmax'][m], 1)} °C, Tmin {L.fr(z['tmin'][m], 1)} °C, "
                f"pluie {L.fr(z['pluie'][m], 2)} mm/j, neige {L.fr(z['neige'][m], 2)} mm/j. *Climat moderne, pas une reconstitution du climat antique.*")


def _vers_liste():
    """La liste « fiche » a été changée : la carte suit la liste, et la sélection courante de la carte est marquée
    comme déjà traitée (sinon elle reprendrait la main au prochain affichage)."""
    st.session_state["carto_focus"] = ("episode", st.session_state["fiche"])
    pts = ((st.session_state.get("carte_hist") or {}).get("selection") or {}).get("points", [])
    st.session_state["_clic_traite"] = json.dumps(C.cible_du_clic(pts))


with onglets[0]:
    types = sorted({e["type"] for e in H["evenements"]})
    routes: dict[str, str] = {}
    for r in sorted(H["itineraires"], key=lambda r: r["route_id"]):
        routes.setdefault(r["route_id"], r["route"])
    COUCHES = {"etapes": "épisodes datés et étapes", "itineraires": "itinéraires décrits (Neo4j)",
               "succession": "ordre chronologique", "toponymes": "noms (régions antiques, mers, fleuves, reliefs)",
               "incertitudes": "incertitudes géographiques", "hydro": "fleuves et lacs (Natural Earth)",
               "eaux_awmc": "eaux intérieures détaillées (AWMC)",
               "regions": "étendue de l'empire d'Alexandre", "climat": "climat moderne (Tmax du mois)",
               "chaleur": "alertes chaleur", "altitude": "altitude des points climatiques",
               "sources": "taille ∝ observations vérifiées"}
    defaut = qget("couches", "etapes,itineraires,succession,toponymes,incertitudes,hydro").split(",")
    r1 = st.columns([2.4, 1.35, 1.6, 1.15])
    actives = r1[0].multiselect("couches affichées", list(COUCHES), [k for k in defaut if k in COUCHES],
                                format_func=COUCHES.get, key="couches", placeholder="choisir des couches")
    fond = r1[1].selectbox("fond de carte", list(C.FONDS), index=list(C.FONDS).index(qget("fond", "")) if qget("fond", "")
                           in C.FONDS else 0, key="fond",
                           help="Les fonds « hors ligne » (relief GMTED2010, côtes et fleuves Natural Earth, domaine public) "
                                "sont rendus pour le cadre de la carte et ne demandent pas Internet ; Carto et OpenTopoMap "
                                "sont des tuiles en ligne.")
    annee_max = r1[2].select_slider("chronologie : épisodes jusqu'à", list(range(334, 322, -1)), qget("annee", 323, int),
                                    format_func=lambda a: f"{a} av. J.-C.", key="annee_max",
                                    help="Faire avancer le curseur pour dérouler la campagne année par année.")
    mois = r1[3].select_slider("mois (climat moderne)", list(range(1, 13)), qget("mois_climat", 7, int),
                               format_func=lambda m: C.MOIS[m - 1], key="mois_climat")
    loc = [e for e in H["evenements"] if e["lat"] is not None]
    n_per = [sum(1 for e in loc if CH.periode(e["annee"]) == i) for i in range(len(CH.PERIODES))]
    per = st.pills("périodes affichées (couleur des épisodes ; nombre d'épisodes localisés)", list(range(len(CH.PERIODES))),
                   selection_mode="multi", default=list(range(len(CH.PERIODES))), key="periodes",
                   format_func=lambda i: CH.PERIODES[i][0] + f" ({n_per[i]})")
    rsel = st.pills("itinéraires décrits enregistrés dans Neo4j (5)", list(routes), selection_mode="multi",
                    default=list(routes), format_func=routes.get, key="routes")
    r3 = st.columns([1, 1, 1, 1.6])
    cadrer = r3[0].toggle("cadrage automatique", True, key="cadrage",
                          help="La carte se cadre sur les objets affichés (épisodes ET itinéraires), quelle que soit la "
                               "largeur de l'écran : pour recentrer sur une période, désélectionner aussi les itinéraires. "
                               "Désactiver pour s'éloigner librement.")
    grande = r3[1].toggle("grande carte", False, key="grande", help="Hauteur 900 px ; plein écran : bouton en haut à "
                                                                    "droite de la carte.")
    etiq = r3[2].toggle("noms des épisodes", qget("etiquettes", "0") == "1", key="etiquettes",
                        help="Les numéros sont toujours affichés ; les noms se masquent d'eux-mêmes s'ils se chevauchent.")
    with r3[3].expander("Autres filtres : type d'épisode, région", expanded=False):
        typ = st.multiselect("type d'épisode", types, types, key="types", placeholder="aucun type")
        regs = sorted({G["regions"][e["place_id"]] for e in H["evenements"] if e["place_id"] in G["regions"]})
        rg = st.multiselect("région (étiquette AWMC la plus proche)", regs, [], key="regions",
                            placeholder="toutes les régions",
                            help="Vide = toutes les régions. Rattachement approximatif : étiquette de région la plus proche.")
    opt = dict(couches=set(actives), annees=(323, 334), annee_max=annee_max, periodes=set(per or []), types=set(typ),
               routes=set(rsel or []), regions=set(rg) or None, mois=mois, fond=fond, etiquettes=etiq, cadrage=cadrer,
               hauteur=900 if grande else 700)
    if C.FONDS[fond] in ("ombre", "couleur") and CH.fond_image("relief_ombre") is None:
        st.warning("Fond de relief indisponible : fond « sans relief » utilisé.")
    ev_vis = C.episodes_affiches(H, G["regions"], opt)
    # Correctif D-08 : la figure ne dépend PAS de la sélection ; si elle changeait à chaque clic, Streamlit
    # réinitialiserait la sélection et le clic suivant serait perdu. La sélection est montrée dans la fiche.
    fig = C.fig_historique(H, G["regions"], G, opt)
    ev_sel = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode=("points",), key="carte_hist",
                             theme=None, config={"scrollZoom": True, "displaylogo": False})
    try:
        pts = ev_sel["selection"]["points"]
    except (KeyError, TypeError):
        pts = []
    cible = C.cible_du_clic(pts)
    sig = json.dumps(cible)
    if cible and sig != st.session_state.get("_clic_traite"):        # nouveau clic : la fiche suit la carte
        st.session_state["_clic_traite"] = sig
        st.session_state["carto_focus"] = cible
        if cible[0] == "episode":
            st.session_state["fiche"] = cible[1]                      # avant la création de la liste : autorisé
    n_it = len({r["route_id"] for r in H["itineraires"] if r["route_id"] in opt["routes"]}) if "itineraires" in actives else 0
    L.source(f"{len(ev_vis)} épisode(s) affiché(s) sur {ctl['localises']} localisés ; {n_it} itinéraire(s) décrit(s). "
             "Cliquer sur un épisode, une étape, un tronçon ou un point climatique ouvre sa fiche ; molette : zoom ; bouton "
             "plein écran en haut à droite de la carte. Tirets : droites schématiques entre lieux attestés ; le tracé suivi "
             "n'est pas connu. Les étiquettes qui se chevaucheraient sont masquées par la carte (elles demandent Internet ; "
             "les symboles, le relief et les fiches fonctionnent hors ligne).")
    st.markdown(C.legende_carte_html([sum(1 for e in ev_vis if CH.periode(e["annee"]) == i) for i in range(len(CH.PERIODES))],
                                     opt, fond), unsafe_allow_html=True)

    # liste chronologique numérotée (sélection d'une ligne = fiche)
    vis_tri = sorted(ev_vis, key=lambda e: NUM.get(e["event_id"], 0))
    lignes_chrono = pd.DataFrame([{"n°": NUM.get(e["event_id"]), "av. J.-C.": e["annee"], "épisode": e["libelle"],
                                   "localisation": CH.incertitude(e, carto.etendu(e["types_lieu"]))[0]}
                                  for e in vis_tri])
    rows = ((st.session_state.get("chrono") or {}).get("selection") or {}).get("rows", [])
    if rows and rows[0] < len(vis_tri) and rows[0] != st.session_state.get("_chrono_traite"):
        st.session_state["_chrono_traite"] = rows[0]
        st.session_state["carto_focus"] = ("episode", vis_tri[rows[0]]["event_id"])
        st.session_state["fiche"] = vis_tri[rows[0]]["event_id"]
    elif not rows:
        st.session_state["_chrono_traite"] = None
    sel = (st.session_state.get("carto_focus") or (None, None))
    lib = {e["event_id"]: f"n° {NUM.get(e['event_id'])} · {e['annee']} av. J.-C. — {e['libelle']}"
           for e in sorted(loc, key=lambda e: NUM.get(e["event_id"], 0))}
    ids = list(lib)
    if st.session_state.get("fiche") not in ids:
        st.session_state["fiche"] = sel[1] if sel[0] == "episode" and sel[1] in ids else qget("selection", ids[0])
        if st.session_state["fiche"] not in ids:
            st.session_state["fiche"] = ids[0]
    a, b_ = st.columns([1.35, 1])
    with a:
        st.selectbox("fiche d'un épisode (ou cliquer sur la carte, ou sur une ligne de la chronologie)", ids,
                     format_func=lib.get, key="fiche", on_change=_vers_liste)
        focus = st.session_state.get("carto_focus") or ("episode", st.session_state["fiche"])
        with st.container(border=True):
            if focus[0] == "episode":
                fiche_episode(next(x for x in H["evenements"] if x["event_id"] == focus[1]), mois)
            elif focus[0] == "lieu":
                fiche_lieu(focus[1], mois)
            elif focus[0] == "troncon":
                fiche_troncon(focus[1])
            else:
                fiche_zone(focus[1], mois)
    with b_:
        st.markdown("**Chronologie des épisodes affichés** (cliquer sur une ligne pour sa fiche)")
        if len(lignes_chrono):
            st.dataframe(lignes_chrono, hide_index=True, width="stretch", height=min(36 * (len(lignes_chrono) + 1) + 4, 460),
                         on_select="rerun", selection_mode="single-row", key="chrono",
                         column_config={"n°": st.column_config.NumberColumn(width=40),
                                        "av. J.-C.": st.column_config.NumberColumn(width=70, format="%d"),
                                        "épisode": st.column_config.TextColumn(width="large")})
        else:
            st.info("Aucun épisode ne correspond aux filtres (périodes, chronologie, types, régions).")
        nl = [x for x in H["evenements"] if x["lat"] is None]
        if nl:
            st.caption("Non localisé(s), donc absent(s) de la carte : " + ", ".join(
                f"n° {NUM.get(x['event_id'])} {x['libelle']} ({x['annee']})" for x in nl)
                + ". Aucune coordonnée n'est inventée ; l'ordre chronologique est interrompu à cet endroit.")
        L.limits("Carte **descriptive** : lieux Pleiades (lien dans chaque fiche) ; tronçons et ordre chronologique "
                 "tracés en **droites schématiques**, jamais des routes reconstituées ; fond de **géographie physique "
                 "actuelle** (côtes et cours d'eau modernes) ; climat **moderne** (NASA POWER 2001–2025) ; la proximité "
                 "d'un cours d'eau n'est pas une preuve d'eau disponible. Aucune solution calculée n'est représentée "
                 "sur cette carte.", title="Lecture de la carte")


# ================================================================================================ 2. vue d'ensemble
def _ouvrir_reseau():
    pts = ((st.session_state.get("vue_ensemble") or {}).get("selection") or {}).get("points", [])
    cds = [p.get("customdata") for p in pts if isinstance(p, dict)]
    cds = [x[0] if isinstance(x, (list, tuple)) else x for x in cds]
    ids_ok = {r["net_id"] for r in reseaux}
    net = next((x for x in cds if x in ids_ok), None)
    if net:
        st.session_state["reseau"] = net
        st.session_state["_reseau_ouvert"] = net


with onglets[1]:
    st.markdown("**Espace expérimental, abstrait** : les 19 réseaux lus " + ("dans Neo4j" if mode_x == "neo4j" else
                "dans leurs fichiers (Neo4j indisponible)") + ", résolus à l'instant par les solveurs (étiquetage exact, "
                "front de Pareto par ε-contrainte) au mois de départ de chaque réseau. Aucune de ces solutions ne concerne "
                "un lieu réel.")
    t0 = time.perf_counter()
    VUE = K.vue_ensemble(mode_x)
    etapes.append(("Vue d'ensemble", "résolue", f"{len(VUE)} réseaux × 3 scénarios", time.perf_counter() - t0))
    st.plotly_chart(C.fig_vue_ensemble(VUE), width="stretch", on_select=_ouvrir_reseau, selection_mode=("points",),
                    key="vue_ensemble", theme=None)
    if st.session_state.get("_reseau_ouvert") and st.session_state.get("_reseau_ouvert") == st.session_state.get("reseau"):
        st.success(f"Réseau {st.session_state['_reseau_ouvert']} ouvert dans l'onglet « Réseau expérimental (solutions "
                   "calculées) ».")
    L.source("Rouge : durée minimale ; vert : déficit minimal (référence, toutes les contraintes du graphe) ; cercle gris "
             "vide : même réseau sans ses contraintes saisonnières (scénario modifié en mémoire) ; croix grise puis croix "
             "rouge foncé (ou grise si le plan reste réalisable) : configuration A (le solveur ignore SUBJECT_TO) puis arrivée "
             "réelle quand ce plan est rejoué sous les vraies contraintes ; orange : tous les points du front de Pareto. Cliquer sur un marqueur ouvre "
             "le réseau dans l'onglet suivant.")

    def _cellule(s):
        return f"jour {s['arrivee']} · {s['deficit']} j sans eau" if s.get("faisable") else "—"

    tab = []
    for x in VUE:
        ref, rj = x["ref"], (x["info_a"].get("rejeu") or {}).get("duree_min")
        tab.append({"réseau": x["net_id"], "nœuds · arcs": f"{x['n_noeuds']} · {x['n_arcs']}",
                    "contraintes": ", ".join(x["contraintes"]) or "aucune",
                    "statut (référence)": statuts.libelle(ref.get("statut")),
                    "durée minimale": _cellule(ref["duree_min"]), "déficit minimal": _cellule(ref["deficit_min"]),
                    "points du front": len(ref["front"]),
                    "sans contraintes": _cellule(x["sans"]["duree_min"]) if x["sans"] else "— (aucune contrainte)",
                    "configuration A rejouée": ("—" if not rj else
                                                f"prévu jour {x['info_a']['duree_min']['arrivee']} → réel jour "
                                                f"{rj['arrivee_reelle']} ; " + ("réalisable" if rj["realisable"] else
                                                f"IRRÉALISABLE ({rj['violations']} arc(s) fermé(s), "
                                                f"{rj['jours_sans_vivres']} j sans vivres)"))})
    st.dataframe(pd.DataFrame(tab), hide_index=True, width="stretch")
    n_dif = sum(1 for x in VUE if x["sans"] and x["sans"]["duree_min"].get("arrivee") != x["ref"]["duree_min"].get("arrivee"))
    n_irr = sum(1 for x in VUE if ((x["info_a"].get("rejeu") or {}).get("duree_min") or {}).get("realisable") is False)
    st.caption(f"Lecture : sur {len(VUE)} réseaux, les contraintes du graphe changent la durée minimale de {n_dif} réseau(x) ; "
               f"le plan calculé sans elles (configuration A) est irréalisable dans {n_irr} cas une fois rejoué. Les valeurs "
               "viennent des solveurs à chaque affichage ; aucune n'est saisie.")

# ================================================================================================ 3. réseau expérimental
with onglets[2]:
    st.markdown(C.legende_html(), unsafe_allow_html=True)
    ids_r = [r["net_id"] for r in reseaux]
    libr = {r["net_id"]: f"{r['net_id']} — {r.get('nom') or ''}" for r in reseaux}
    defaut_r = qget("reseau", "NET-SAISON")
    r1c = st.columns([1.6, 1, 1, 1])
    if st.session_state.get("reseau") not in ids_r:        # valeur initiale (URL) ou réseau ouvert depuis la vue d'ensemble
        st.session_state["reseau"] = defaut_r if defaut_r in ids_r else ids_r[0]
    net_id = r1c[0].selectbox("réseau (lu dans Neo4j)", ids_r, format_func=libr.get, key="reseau")
    t0 = time.perf_counter()
    d, mes = S.charger(net_id, mode_x)
    etapes.append(("Expérimental : requêtes Cypher" if mode_x == "neo4j" else "Expérimental : fichier", "exécutées",
                   f"{mes['source']} ; version {mes.get('version', '—')}", time.perf_counter() - t0))
    mois_x = r1c[1].select_slider("mois de départ", list(range(1, 13)), qget("mois", int(d["mois"]), int),
                                  format_func=lambda m: C.MOIS[m - 1], key="mois_x")
    s_neige = r1c[2].slider("facteur de neige s", 0.2, 1.0, 0.5, 0.1, key="s_x")
    eps = r1c[3].number_input("budget ε (j sans eau ; −1 = aucun)", -1, 30, -1, key="eps_x")
    q1, q2, q3 = st.columns([1.2, 1, 2.2])
    complet = q1.toggle("contraintes SUBJECT_TO transmises", True, key="complet_x",
                        help="Désactivé : configuration A, le solveur ignore les contraintes saisonnières du graphe.")
    attente = q2.toggle("attente permise aux étapes", True, key="att_x")
    cons = sorted(x["c_id"] for x in d["contraintes"])
    # Correctif D-02 : l'état du sélecteur est PROPRE À CHAQUE RÉSEAU (clé dépendant du réseau) ; par défaut, toutes les
    # contraintes du scénario de référence sont actives ; rien n'est hérité d'un autre réseau.
    actives_c = q3.multiselect("contraintes actives (désactiver = scénario modifié, recalcul en mémoire)", cons, cons,
                               key=f"cons_x_{net_id}", disabled=not (complet and cons),
                               placeholder="aucune contrainte active") if cons else []
    desact = tuple(sorted(set(cons) - set(actives_c))) if complet else ()
    if not complet:
        st.info("**Information incomplète (configuration A)** : le solveur ignore les contraintes saisonnières "
                "SUBJECT_TO ; le plan obtenu est rejoué sous les vraies contraintes du graphe.")
    elif desact:
        st.warning(f"**Scénario modifié** : contrainte(s) désactivée(s) {', '.join(desact)}. Recalcul en mémoire, Neo4j "
                   "n'est pas modifié ; ces résultats ne décrivent plus le réseau de référence.")
    else:
        st.caption("Scénario de référence : " + (f"toutes les contraintes du graphe sont actives ({', '.join(cons)})."
                                                  if cons else "ce réseau n'a pas de contrainte saisonnière."))
    pt = K.params_tuple(mois_x, s_neige, attente, math.inf if eps < 0 else float(eps))
    djson = json.dumps(d, sort_keys=True, ensure_ascii=False)
    t0 = time.perf_counter()
    T = K.trajectoires(djson, pt, "etiquetage", complet, desact)
    T_ref = K.trajectoires(djson, pt, "etiquetage", True, ()) if (desact or not complet) else None
    etapes.append(("Solveur", "résolu", f"étiquetage ; front par ε-contrainte ; {len(T['front'])} point(s)", time.perf_counter() - t0))
    g1, g2 = st.columns([1.35, 1])
    with g1:
        afficher = st.multiselect("trajectoires affichées", ["duree", "deficit", "pareto"], ["duree", "deficit", "pareto"],
                                  format_func={"duree": "durée minimale (rouge)", "deficit": "déficit minimal (vert)",
                                               "pareto": "point choisi du front (orange)"}.get, key="afficher",
                                  placeholder="aucune trajectoire")
        pareto = None
        if len(T["front"]) == 1:
            pareto = 0
            st.caption("Le front de Pareto n'a qu'un point : la durée minimale ne coûte aucun jour sans eau supplémentaire.")
        elif T["front"]:
            pareto = st.select_slider("point du front de Pareto", list(range(len(T["front"]))), qget("pareto", 0, int)
                                      if qget("pareto", 0, int) < len(T["front"]) else 0,
                                      format_func=lambda i: f"{i + 1} : jour {T['front'][i]['arrivee']}, {T['front'][i]['deficit']} j sans eau",
                                      key=f"pareto_{net_id}_{len(T['front'])}")
        st.plotly_chart(C.fig_reseau(d, T, pareto, tuple(afficher), hauteur=500, reference=T_ref), width="stretch",
                        key="carte_reseau")
        L.source("Réseau abstrait (pas une carte) : sommets, arcs, zones climatiques fictives. Les solutions viennent "
                 "directement du solveur (étiquetage exact ; front par ε-contrainte) ; flèches : sens de parcours ; rien "
                 "n'est projeté sur des lieux réels." + (" Pointillés ardoise : solution de référence (toutes les "
                                                         "contraintes), pour comparer avant et après." if T_ref else ""))
        if T_ref is not None:
            r0, r1_ = T_ref["duree_min"], T["duree_min"]
            st.caption("Avant / après : référence " + (f"jour {r0['arrivee']} par {' → '.join(r0['arcs'])}" if r0.get("faisable")
                                                       else statuts.libelle(T_ref.get("statut")).lower())
                       + " ; scénario affiché " + (f"jour {r1_['arrivee']} par {' → '.join(r1_['arcs'])}" if r1_.get("faisable")
                                                   else statuts.libelle(T.get("statut")).lower()) + ".")
    with g2:
        code = T.get("statut", statuts.OPTIMAL)
        if not T["duree_min"].get("faisable"):
            if statuts.infaisabilite_prouvee(code):
                L.statut(code, "Aucun itinéraire ne respecte les contraintes sur l'horizon (étiquetage, méthode exacte). "
                               "Causes par itinéraire : " + " ; ".join(
                                   f"{x['itineraire']} : {', '.join(x['causes'])}" for x in T.get("diagnostic", [])[:4]))
            else:
                L.statut(code)
        else:
            L.statut(code, "Étiquetage (programmation dynamique) : la solution de durée minimale est optimale ; le front "
                           "(arrivée, jours sans eau) est exact.")
        if T.get("rejeu"):
            rj = T["rejeu"]["duree_min"]
            st.warning(f"Plan décidé SANS les contraintes du graphe, puis rejoué avec elles : "
                       f"{'réalisable' if rj['realisable'] else 'IRRÉALISABLE'} ({rj['violations']} arc(s) fermé(s) emprunté(s), "
                       f"arrivée réelle jour {rj['arrivee_reelle']}).")
        CRIT = {"arrivee": "durée (jour d'arrivée)", "deficit": "jours sans eau (déficit)", "attente": "attente (j)",
                "R_hommes": "ressources, 1 000 hommes (t)", "R_chevaux": "ressources, 1 000 animaux (t)",
                "jours_neige": "jours de marche sous la neige", "violations": "contraintes violées (rejeu)",
                "jours_sans_vivres": "jours sans vivres", "statut": "statut de la solution"}
        crit = st.multiselect("critères comparés (critères des modèles du projet)", list(CRIT),
                              ["arrivee", "deficit", "attente", "R_hommes", "statut"], format_func=CRIT.get, key="crit",
                              placeholder="aucun critère")
        sols = [("durée minimale", T["duree_min"]), ("déficit minimal", T["deficit_min"])]
        if pareto is not None:
            sols.append((f"front, point {pareto + 1}", T["front"][pareto]))
        if T_ref is not None:
            sols.append(("référence (toutes contraintes)", T_ref["duree_min"]))

        def val(s, k):
            if k == "statut":
                return statuts.libelle(s.get("statut") or code)
            if not s.get("faisable"):
                return "—"
            v = s.get(k)
            return "—" if v is None else (L.tonnes(v) if k.startswith("R_") else L.jours(v))
        st.dataframe(pd.DataFrame([dict(critère=CRIT[k], **{n: val(s, k) for n, s in sols}) for k in crit]).astype(str),
                     hide_index=True, width="stretch")
        if T["front"]:
            st.plotly_chart(C.fig_front(T, pareto), width="stretch", key="front")
            f0, f1 = T["front"][0], T["front"][-1]
            if len(T["front"]) > 1:
                gain, cout = f0["deficit"] - f1["deficit"], f1["arrivee"] - f0["arrivee"]
                st.caption(f"Lecture du compromis : passer de la durée minimale (jour {f0['arrivee']}) au déficit minimal "
                           f"(jour {f1['arrivee']}) évite {gain} jour(s) sans eau pour {cout} jour(s) de plus, soit "
                           f"{cout / gain:.1f} jour(s) par jour sans eau évité. Un point efficace n'est pas forcément un bon "
                           "choix : tout dépend de la priorité du décideur.")
        coh = carto.coherence_trajectoires(T)
        if coh.get("faisable"):
            st.caption("Contrôles automatiques : durée minimale = premier point du front "
                       f"{'✔' if coh['duree_min_egale_premier_point'] else '✘'} ; front strictement décroissant "
                       f"{'✔' if coh['front_decroissant'] else '✘'} ; déficit minimal sur le front "
                       f"{'✔' if coh['deficit_min_dans_front'] else '✘'}.")
        # Correctif D-13 : la PLNE n'est jamais relancée à chaque interaction ; elle est demandée explicitement,
        # avec une limite interactive déclarée, et son résultat est mis en cache.
        st.markdown("**Contrôle indépendant par la PLNE (SCIP)**")
        cle = "plne_" + hashlib.sha1(f"{djson}|{pt}|{complet}|{desact}".encode()).hexdigest()[:16]
        if st.button(f"Contrôler ce scénario par la PLNE (limite interactive {resolution.LIMITE_INTERACTIVE_S:.0f} s)",
                     key=f"btn_{cle}"):
            with st.status("Résolution de la PLNE espace-temps en cours (SCIP)…", expanded=False) as stt:
                st.session_state[cle] = K.controle_plne(djson, pt, complet, desact)
                stt.update(label=f"PLNE terminée : {st.session_state[cle]['libelle'].lower()}", state="complete")
        ctrl = st.session_state.get(cle)
        if ctrl:
            ref = ctrl["reference"]
            acc = {True: "accord ✔", False: "DÉSACCORD ✘", None: "comparaison impossible (la PLNE n'a pas conclu)"}[ctrl["accord"]]
            L.statut(ctrl["statut"], f"{ctrl['explication']} PLNE : "
                     + (f"jour {ctrl['arrivee']}, {ctrl['deficit']} j sans eau" if ctrl["arrivee"] is not None else "aucune solution")
                     + f" en {ctrl['secondes']:.1f} s (limite {ctrl['limite_s']:.0f} s). Référence (étiquetage) : "
                     + (f"jour {ref['arrivee']}, {ref['deficit']} j sans eau" if ref["arrivee"] is not None else ref["libelle"].lower())
                     + f" — {acc}.", titre=f"PLNE : {ctrl['libelle']}")
        else:
            st.caption("La solution affichée vient de l'étiquetage, exact et rapide. La PLNE (même problème, formulation "
                       "différente) peut le confirmer ; sur les grands réseaux, elle peut ne pas conclure dans la limite.")
    if net_id == "NET-RESSOURCES" and not T["duree_min"].get("faisable"):
        rv = S.ravitaillement(djson, pt)
        res = rv["resultat"]
        if res and res["pl"]["statut"] == "optimal":
            st.info(f"Modèle M2 (dépôts) applicable à {' → '.join(rv['arcs'])} : des livraisons optimales de coût "
                    f"{L.fr(res['pl']['cout'], 0)} jour·km rendent la chaîne faisable (PL résolu par le simplexe, dual "
                    "vérifié). Détail : page Aide à la décision.")

# ================================================================================================ 4. deux scénarios
with onglets[3]:
    st.markdown(f"Réseau **{net_id}** (choisi dans l'onglet « Réseau expérimental »). Le scénario 1 reprend ses réglages.")
    z1, z2 = st.columns(2)
    with z2:
        mois2 = st.select_slider("scénario 2 : mois de départ", list(range(1, 13)), qget("mois2", 7, int),
                                 format_func=lambda m: C.MOIS[m - 1], key="mois2")
        complet2 = st.toggle("scénario 2 : transmettre les contraintes SUBJECT_TO", qget("info2", "complete") == "complete",
                             key="complet2")
    T2 = K.trajectoires(djson, K.params_tuple(mois2, s_neige, attente, math.inf if eps < 0 else float(eps)),
                        "etiquetage", complet2, desact)
    with z1:
        st.markdown(f"**Scénario 1** : {C.MOIS[mois_x - 1]}, contraintes {'transmises' if complet else 'ignorées'}"
                    + (f", sans {', '.join(desact)}" if desact else ""))
    with z1:
        st.plotly_chart(C.fig_reseau(d, T, None, ("duree", "deficit"), hauteur=380), width="stretch", key="sc1")
    with z2:
        st.plotly_chart(C.fig_reseau(d, T2, None, ("duree", "deficit"), hauteur=380), width="stretch", key="sc2")

    def ind(t):
        s = t["duree_min"]
        stat = statuts.libelle(t.get("statut") or s.get("statut"))
        if not s.get("faisable"):
            return dict(statut=stat, arrivée="—", déficit="—", attente="—", itinéraire="—", rejeu="—")
        rj = t.get("rejeu", {}).get("duree_min")
        return dict(statut=stat, arrivée=f"jour {s['arrivee']}", déficit=f"{s['deficit']} j", attente=f"{s['attente']} j",
                    itinéraire=" → ".join(s["arcs"]),
                    rejeu=("— (contraintes transmises)" if not rj else ("réalisable" if rj["realisable"] else
                           f"IRRÉALISABLE ({rj['violations']} arc(s) fermé(s), arrivée réelle jour {rj['arrivee_reelle']})")))

    a1, a2 = ind(T), ind(T2)
    st.dataframe(pd.DataFrame([dict(indicateur=k, **{"scénario 1": a1[k], "scénario 2": a2[k]}) for k in a1]),
                 hide_index=True, width="stretch")
    if a1 != a2:
        diff = [k for k in a1 if a1[k] != a2[k]]
        st.caption("Différences : " + ", ".join(diff) + ". " + ("Les mois de départ diffèrent : fermetures et neige ne "
                   "s'appliquent pas aux mêmes dates. " if mois_x != mois2 else "") + ("Un scénario ignore les contraintes "
                   "du graphe : son plan est rejoué sous les vraies contraintes." if complet != complet2 else ""))

# ================================================================================================ 5. avant / après Neo4j
with onglets[4]:
    dyn_ref = nw.lire_fichier("NET-DYN")
    try:
        dyn_now, mes_dyn = S.charger("NET-DYN", mode_x)
    except Exception as err:  # noqa: BLE001
        dyn_now, mes_dyn = dyn_ref, dict(version="—", source=f"indisponible ({type(err).__name__})")
    pt_dyn = K.params_tuple(int(dyn_ref["mois"]))
    Ta = K.trajectoires(json.dumps(dyn_ref, sort_keys=True, ensure_ascii=False), pt_dyn, "etiquetage", True, ())
    Tb = K.trajectoires(json.dumps(dyn_now, sort_keys=True, ensure_ascii=False), pt_dyn, "etiquetage", True, ())
    modif = any(c_["c_id"] == "K-DYN-FERMETURE" for c_ in dyn_now["contraintes"])
    y1, y2 = st.columns(2)
    with y1:
        st.plotly_chart(C.fig_reseau(dyn_ref, Ta, None, ("duree",), hauteur=320, titre="référence (fichier, version 1)"),
                        width="stretch", key="dyn_a")
    with y2:
        st.plotly_chart(C.fig_reseau(dyn_now, Tb, None, ("duree",), hauteur=320,
                                     titre=f"état actuel dans Neo4j (version {mes_dyn.get('version', '—')})"),
                        width="stretch", key="dyn_b")
    st.caption(("Une fermeture K-DYN-FERMETURE est enregistrée dans Neo4j : " if modif else "Aucune modification en cours : ")
               + f"référence jour {Ta['duree_min'].get('arrivee')} par {' → '.join(Ta['duree_min'].get('arcs', []))} ; "
               f"état actuel jour {Tb['duree_min'].get('arrivee', '—')} par {' → '.join(Tb['duree_min'].get('arcs', [])) or '—'}. "
               "La version compte les écritures dans le graphe (elle augmente aussi à la restauration).")
    if L.exploring() and mode_x == "neo4j":
        b1, b2 = st.columns(2)
        if b1.button("Fermer d1 toute l'année dans Neo4j (NET-DYN)", key="dyn_on"):
            st.success(f"Modification enregistrée ; version {S.modifier_dynamique(True)['version']}.")
            st.rerun()
        if b2.button("Restaurer NET-DYN", key="dyn_off"):
            st.success(f"Restauré ; version {S.modifier_dynamique(False)['version']}.")
            st.rerun()
    else:
        st.caption("Les boutons de modification sont disponibles en mode Exploration (barre latérale).")

# ================================================================================================ 6. technique
with onglets[5]:
    st.markdown("**Espace historique** (étiquettes historiques seulement : HistoricalEvent, Place, NarrativeSegment, "
                "Route, Leg, WeatherZone, VerifiedObservation, Passage, Source)")
    for k, q in carto.Q_HIST.items():
        st.markdown(f"*{k}* ({H['meta'].get('temps_s', {}).get(k, '—')} s)")
        st.code(q, language="cypher")
    st.markdown("**Espace expérimental** (Network, NetNode, NetLeg, NetZone, NetConstraint, NetVehicle)")
    for k in ("reseau", "noeuds", "zones", "arcs", "contraintes"):
        st.code(nw.Q[k], language="cypher")
    st.dataframe(pd.DataFrame([dict(étape=a, état=b, détail=c_, durée_ms=round(1000 * t, 1)) for a, b, c_, t in etapes]),
                 hide_index=True, width="stretch")
    man = {m["net_id"]: m for m in nw.manifeste()}
    st.markdown(f"Provenance du réseau {net_id} : version de référence d'empreinte SHA-256 `{man[net_id]['sha256'][:16]}…`, "
                f"{mes['source']}. Contraintes : " + ("; ".join(f"{x['c_id']} ({x['type']})" for x in d["contraintes"]) or "aucune") + ".")
    st.markdown("Provenance historique : lieux Pleiades (lien de chaque fiche), observations rattachées à leur passage "
                "(citation), climat NASA POWER 2001–2025 (moyenne des maxima journaliers) et écart ERA5, hydrographie "
                "Natural Earth et AWMC. Fonds hors ligne : relief GMTED2010 (USGS/NGA, domaine public), ombré et teinté selon "
                "l'altitude, côtes, lacs et fleuves Natural Earth 1:10 m (domaine public), rendus pour le cadre de chaque carte "
                "en projection Web Mercator ; noms des mers, "
                "reliefs et fleuves Natural Earth (name_fr), régions antiques AWMC (ODbL). Fonds en ligne : Carto (CARTO, "
                "© OpenStreetMap) et OpenTopoMap (CC-BY-SA).")
L.limits("Carte historique : descriptive. Les segments sont des droites schématiques entre lieux attestés, jamais un "
         "tracé reconstitué ; le fond est la géographie physique actuelle ; le climat est moderne ; la proximité d'un cours "
         "d'eau n'est pas une preuve d'eau disponible. Réseaux expérimentaux : abstraits ; aucune de leurs solutions n'est "
         "transposée sur des lieux réels. Transport de l'armée : simulations du modèle, conditionnelles à ses hypothèses.")

