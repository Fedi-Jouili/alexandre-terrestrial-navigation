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
from src.maps import carto  # noqa: E402

L.page_header("Cartographie et comparaison des trajectoires",
              "Ce que documentent les sources (carte historique, descriptive) et ce que calculent les solveurs (réseaux "
              "expérimentaux abstraits) : deux espaces volontairement séparés.",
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
with st.expander("Pourquoi deux espaces séparés ?", expanded=False):
    st.markdown("Les sources racontent le chemin **suivi** ; elles ne donnent ni les itinéraires possibles ni leurs coûts "
                "(1 segment sur 24 a un coût complet, aucun itinéraire non suivi n'est chiffré). Optimiser sur la carte "
                "réelle obligerait à inventer ces données. Les méthodes de recherche opérationnelle sont donc démontrées "
                "sur des **réseaux abstraits** dont toutes les données sont connues, lues dans Neo4j. Aucune solution "
                "calculée n'est projetée sur un lieu réel.")
st.markdown(C.legende_html(), unsafe_allow_html=True)

onglets = st.tabs(["Carte historique (descriptive)", "Réseau expérimental (solutions calculées)",
                   "Comparer deux scénarios", "Avant / après une modification dans Neo4j", "Requêtes Cypher et provenance"])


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
    return (f"Climat moderne {ou} ({C.MOIS[mois - 1]}, NASA POWER 2001–2025) : Tmax moyenne {z['tmax'][mois - 1]:.1f} °C, "
            f"pluie {z['pluie'][mois - 1]:.2f} mm/j, neige {z['neige'][mois - 1]:.2f} mm/j ; altitude {z['altitude_m']:.0f} m. "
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
    st.markdown(f"##### {e['libelle']} — {e['annee']} av. J.-C.")
    st.markdown(f"**Date** : {e['annee']} av. J.-C. ({e['certitude_date'] or 'certitude non documentée'}) · **Type** : {e['type']}")
    ext = carto.etendu(e["types_lieu"])
    st.markdown(f"**Lieu** : [{e['lieu']}]({e['uri']}) · {e['lat']:.4f}° N, {e['lon']:.4f}° E · **niveau de certitude de "
                f"la localisation** : {e['precision'] or 'non documenté'}"
                + (f" · *point représentatif d'une entité étendue* ({e['types_lieu']})" if ext else ""))
    st.markdown(f"**Description** : {e['notes'] or '*aucune description dans la base*'}")
    st.markdown(f"**Sources** : {', '.join(e['sources']) or '*aucune source rattachée*'}")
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
    L.md_table([dict(itinéraire=r["route"], tronçon=f"{r['leg_id']} : {r['de']} → {r['vers']}", nature=r["nature"],
                     distance=(f"{r['km_bas']:.0f}–{r['km_haut']:.0f} km" if r.get("km_bas") else "non documentée"),
                     sources=r.get("sources") or "—") for r in legs])
    ep = [e for e in H["evenements"] if e["place_id"] == pid]
    st.markdown("**Épisodes datés en ce lieu** : " + (", ".join(f"{e['libelle']} ({e['annee']})" for e in ep) or "aucun"))
    st.markdown(_climat(pid, lat, lon, mois))
    st.markdown(_geo(pid))
    st.caption("Les tronçons sont des droites schématiques entre lieux attestés ; le tracé suivi n'est pas connu.")


def fiche_troncon(tid):
    route_id, leg_id = (tid.split(":", 1) + [""])[:2]
    r = next((x for x in H["itineraires"] if x["route_id"] == route_id and x["leg_id"] == leg_id), None)
    if r is None:
        st.info("Tronçon introuvable.")
        return
    st.markdown(f"##### {r['route']} — tronçon {r['leg_id']}")
    st.markdown(f"**{r['de']} → {r['vers']}** · nature : {r['nature']} · distance : "
                + (f"{r['km_bas']:.0f}–{r['km_haut']:.0f} km" if r.get("km_bas") else "non documentée")
                + (f" · altitude maximale : {r['altitude_max_m']:.0f} m" if r.get("altitude_max_m") is not None
                   else " · altitude maximale : non documentée"))
    st.markdown(f"**Justification** : {r['justification'] or 'non documentée'} · **sources** : {r.get('sources') or '—'}")
    st.caption("Droite schématique entre deux lieux attestés : le tracé suivi n'est pas connu.")


def fiche_zone(zid, mois):
    z = next((x for x in H["zones_climat"] if x["zone_id"] == zid), None)
    if z is None:
        st.info("Point climatique introuvable.")
        return
    m = mois - 1
    st.markdown(f"##### Point climatique : {z['nom']}")
    st.markdown(f"{z['lat']:.3f}° N, {z['lon']:.3f}° E · altitude {z['altitude_m']:.0f} m · {C.MOIS[m]} (NASA POWER "
                f"2001–2025) : Tmax moyenne {z['tmax'][m]:.1f} °C, Tmin {z['tmin'][m]:.1f} °C, pluie {z['pluie'][m]:.2f} mm/j, "
                f"neige {z['neige'][m]:.2f} mm/j. *Climat moderne, pas une reconstitution du climat antique.*")


def _vers_liste():
    """La liste « fiche » a été changée : la carte suit la liste, et la sélection courante de la carte est marquée
    comme déjà traitée (sinon elle reprendrait la main au prochain affichage)."""
    st.session_state["carto_focus"] = ("episode", st.session_state["fiche"])
    pts = ((st.session_state.get("carte_hist") or {}).get("selection") or {}).get("points", [])
    st.session_state["_clic_traite"] = json.dumps(C.cible_du_clic(pts))


with onglets[0]:
    types = sorted({e["type"] for e in H["evenements"]})
    routes = {r["route_id"]: r["route"] for r in H["itineraires"]}
    COUCHES = {"etapes": "épisodes et lieux", "itineraires": "itinéraires décrits (5)", "succession": "succession chronologique",
               "regions": "étendue de l'empire d'Alexandre", "hydro": "hydrographie (Natural Earth, AWMC)",
               "climat": "climat moderne (Tmax du mois)", "chaleur": "alertes chaleur", "altitude": "altitude",
               "relief": "relief (fond OpenTopoMap, Internet)", "incertitudes": "incertitudes géographiques",
               "sources": "sources documentaires (taille ∝ observations)"}
    defaut = qget("couches", "etapes,itineraires,succession,regions,incertitudes,sources").split(",")
    cc = st.columns([2.4, 1.3, 1.3, 1.6])
    actives = cc[0].multiselect("couches affichées", list(COUCHES), [k for k in defaut if k in COUCHES],
                                format_func=COUCHES.get, key="couches", placeholder="choisir des couches")
    fond = cc[1].selectbox("fond de carte", list(C.FONDS), index=list(C.FONDS).index(qget("fond", list(C.FONDS)[0]))
                           if qget("fond", "") in C.FONDS else 0, key="fond")
    mois = cc[2].select_slider("mois (climat moderne)", list(range(1, 13)), qget("mois_climat", 7, int),
                               format_func=lambda m: C.MOIS[m - 1], key="mois_climat")
    annee_max = cc[3].select_slider("chronologie : épisodes jusqu'à", list(range(334, 322, -1)),
                                    qget("annee", 323, int), format_func=lambda a: f"{a} av. J.-C.", key="annee_max")
    with st.expander("Autres filtres : période, type d'épisode, itinéraires, région, noms", expanded=False):
        f1, f2, f3 = st.columns(3)
        annees = f1.slider("période (av. J.-C.)", 323, 334, (323, 334), key="periode")
        typ = f2.multiselect("type d'épisode", types, types, key="types", placeholder="aucun type")
        etiq = f3.checkbox("noms des épisodes sur la carte", qget("etiquettes", "1") == "1", key="etiquettes")
        f4, f5 = st.columns(2)
        rsel = f4.multiselect("itinéraires décrits", list(routes), list(routes), format_func=routes.get, key="routes",
                              placeholder="aucun itinéraire")
        regs = sorted({G["regions"][e["place_id"]] for e in H["evenements"] if e["place_id"] in G["regions"]})
        rg = f5.multiselect("région (étiquette AWMC la plus proche)", regs, [], key="regions", placeholder="toutes les régions",
                            help="Vide = toutes les régions. Rattachement approximatif : étiquette de région la plus proche.")
    focus = st.session_state.get("carto_focus")
    sel = focus[1] if focus and focus[0] == "episode" else qget("selection", None)
    opt = dict(couches=set(actives), annees=annees, annee_max=annee_max, types=set(typ), routes=set(rsel),
               regions=set(rg) or None, mois=mois, fond=fond, selection=None, etiquettes=etiq, hauteur=720)
    # Correctif D-08 : la figure ne dépend PAS de la sélection ; si elle changeait à chaque clic, Streamlit
    # réinitialiserait la sélection et le clic suivant serait perdu. La sélection est montrée dans la fiche.
    fig = C.fig_historique(H, G["regions"], G, opt)
    ev_sel = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode=("points",), key="carte_hist",
                             theme=None, config={"scrollZoom": True})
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
    L.source("Cliquer sur un épisode, une étape, un tronçon ou un point climatique ouvre sa fiche ; molette : zoom ; "
             "bouton plein écran en haut à droite de la carte. Fond « hors ligne » : Natural Earth (domaine public) et "
             "AWMC (ODbL). Tirets : droites schématiques entre lieux attestés ; le tracé suivi n'est pas connu.")
    loc = [e for e in H["evenements"] if e["lat"] is not None]
    lib = {e["event_id"]: f"{e['annee']} av. J.-C. — {e['libelle']}" for e in sorted(loc, key=lambda e: (-e["annee"], e["event_id"]))}
    ids = list(lib)
    if st.session_state.get("fiche") not in ids:
        st.session_state["fiche"] = sel if sel in ids else ids[0]
    a, b_ = st.columns([1.5, 1])
    with a:
        st.selectbox("fiche d'un épisode (ou cliquer sur la carte)", ids, format_func=lib.get, key="fiche",
                     on_change=_vers_liste)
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
        L.limits("Carte **descriptive** : les points viennent de Pleiades (lien dans chaque fiche) ; les segments sont des "
                 "droites schématiques, jamais des routes reconstituées ; le climat affiché est **moderne** (NASA POWER "
                 "2001–2025, écart ERA5 signalé) ; la proximité d'un cours d'eau n'est pas une preuve d'eau disponible. "
                 "Aucune solution calculée n'est représentée sur cette carte.", title="Lecture de la carte")
        nl = [x for x in H["evenements"] if x["lat"] is None]
        if nl:
            st.caption("Non localisé(s), donc absent(s) de la carte : " + ", ".join(f"{x['libelle']} ({x['annee']})" for x in nl)
                       + ". Aucune coordonnée n'est inventée.")

# ================================================================================================ 2. réseau expérimental
with onglets[1]:
    ids_r = [r["net_id"] for r in reseaux]
    libr = {r["net_id"]: f"{r['net_id']} — {r.get('nom') or ''}" for r in reseaux}
    defaut_r = qget("reseau", "NET-SAISON")
    r1c = st.columns([1.6, 1, 1, 1])
    net_id = r1c[0].selectbox("réseau (lu dans Neo4j)", ids_r, index=ids_r.index(defaut_r) if defaut_r in ids_r else 0,
                              format_func=libr.get, key="reseau")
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
    cons = [x["c_id"] for x in d["contraintes"]]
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
        st.plotly_chart(C.fig_reseau(d, T, pareto, tuple(afficher), hauteur=500), width="stretch", key="carte_reseau")
        L.source("Réseau abstrait (pas une carte) : sommets, arcs, zones climatiques fictives. Les solutions viennent "
                 "directement du solveur (étiquetage exact ; front par ε-contrainte) ; rien n'est projeté sur des lieux réels.")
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
        if res and res["pl"]["faisable"]:
            st.info(f"Modèle M2 (dépôts) applicable à {' → '.join(rv['arcs'])} : des livraisons optimales de coût "
                    f"{L.fr(res['pl']['cout'], 0)} jour·km rendent la chaîne faisable (PL résolu par le simplexe, dual "
                    "vérifié). Détail : page Aide à la décision.")

# ================================================================================================ 3. deux scénarios
with onglets[2]:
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

# ================================================================================================ 4. avant / après Neo4j
with onglets[3]:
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

# ================================================================================================ 5. technique
with onglets[4]:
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
    st.markdown(f"Provenance du réseau {net_id} : fichier `{man[net_id]['fichier']}` (SHA-256 `{man[net_id]['sha256'][:16]}…`), "
                f"{mes['source']}. Contraintes : " + ("; ".join(f"{x['c_id']} ({x['type']})" for x in d["contraintes"]) or "aucune") + ".")
    st.markdown("Provenance historique : lieux Pleiades (lien de chaque fiche), observations rattachées à leur passage "
                "(citation), climat NASA POWER 2001–2025 (moyenne des maxima journaliers) et écart ERA5, hydrographie "
                "Natural Earth et AWMC. Fonds en ligne : Carto (CARTO, © OpenStreetMap) et OpenTopoMap (CC-BY-SA).")
L.limits("Carte historique : descriptive. Les segments sont des droites schématiques entre lieux attestés, jamais un "
         "tracé reconstitué ; le climat est moderne ; la proximité d'un cours d'eau n'est pas une preuve d'eau disponible. "
         "Réseaux expérimentaux : abstraits ; aucune solution n'est transposée sur des lieux réels et aucun itinéraire "
         "militaire n'est optimisé.")
