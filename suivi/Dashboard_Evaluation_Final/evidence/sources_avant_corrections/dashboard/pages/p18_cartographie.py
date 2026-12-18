import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import cartes as C, layout as L, theme  # noqa: E402
from dashboard.services import cartographie as K, logistics as S  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from src.logistics import networks as nw  # noqa: E402
from src.maps import carto  # noqa: E402

st.markdown("<style>.block-container{max-width:1680px !important}</style>", unsafe_allow_html=True)
L.page_header("Cartographie et comparaison des trajectoires",
              "À gauche, les déplacements documentés d'Alexandre (334–323 av. J.-C.), descriptifs. À droite, les "
              "trajectoires calculées par les solveurs sur les réseaux expérimentaux abstraits. Les deux espaces ne sont "
              "jamais mélangés.", natures=("historique", "demonstration"), question="carte des routes et des étapes")
qp = st.query_params


def qget(k, defaut, conv=str):
    try:
        return conv(qp[k]) if k in qp else defaut
    except (TypeError, ValueError):
        return defaut


st.markdown(C.legende_html(), unsafe_allow_html=True)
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

gauche, droite = st.columns([1.15, 1], gap="medium")

# ================================================================================================ carte historique
with gauche:
    st.markdown("#### Carte historique (descriptive)")
    types = sorted({e["type"] for e in H["evenements"]})
    routes = {r["route_id"]: r["route"] for r in H["itineraires"]}
    COUCHES = {"etapes": "épisodes et lieux", "itineraires": "itinéraires décrits (5)", "succession": "succession chronologique",
               "regions": "étendue de l'empire d'Alexandre", "hydro": "hydrographie (Natural Earth, AWMC)",
               "climat": "climat moderne (Tmax du mois)", "chaleur": "alertes chaleur", "altitude": "altitude",
               "relief": "relief (fond OpenTopoMap, Internet)", "incertitudes": "incertitudes géographiques",
               "sources": "sources documentaires (taille ∝ observations)"}
    defaut = qget("couches", "etapes,itineraires,succession,regions,incertitudes,sources").split(",")
    with st.expander("Couches, fond de carte et filtres", expanded=True):
        cc = st.columns([1.3, 1])
        actives = cc[0].multiselect("couches affichées", list(COUCHES), [k for k in defaut if k in COUCHES],
                                    format_func=COUCHES.get, key="couches")
        fond = cc[1].selectbox("fond de carte", list(C.FONDS), index=list(C.FONDS).index(qget("fond", list(C.FONDS)[0]))
                               if qget("fond", "") in C.FONDS else 0, key="fond")
        f1, f2, f3 = st.columns(3)
        annees = f1.slider("période (av. J.-C.)", 323, 334, (323, 334), key="periode")
        mois = f2.select_slider("mois (climat moderne)", list(range(1, 13)), qget("mois_climat", 7, int),
                                format_func=lambda m: C.MOIS[m - 1], key="mois_climat")
        typ = f3.multiselect("type d'épisode", types, types, key="types")
        f4, f5 = st.columns(2)
        rsel = f4.multiselect("itinéraires décrits", list(routes), list(routes), format_func=routes.get, key="routes")
        regs = sorted({G["regions"][e["place_id"]] for e in H["evenements"] if e["place_id"] in G["regions"]})
        rg = f5.multiselect("région (étiquette AWMC la plus proche)", regs, [], key="regions",
                            help="Vide = toutes les régions. Rattachement approximatif : étiquette de région la plus proche.")
        etiq = st.checkbox("noms des épisodes sur la carte", qget("etiquettes", "1") == "1", key="etiquettes")
    annee_max = st.select_slider("chronologie : afficher les épisodes jusqu'à l'année", list(range(334, 322, -1)),
                                 qget("annee", 323, int), format_func=lambda a: f"{a} av. J.-C.", key="annee_max")
    sel = st.session_state.get("carto_sel") or qget("selection", None)
    opt = dict(couches=set(actives), annees=annees, annee_max=annee_max, types=set(typ), routes=set(rsel),
               regions=set(rg) or None, mois=mois, fond=fond, selection=sel, etiquettes=etiq, hauteur=680)
    fig = C.fig_historique(H, G["regions"], G, opt)
    ev_sel = st.plotly_chart(fig, width="stretch", on_select="rerun", selection_mode=("points",), key="carte_hist", theme=None,
                             config={"scrollZoom": True})
    try:
        pts = ev_sel["selection"]["points"]
    except (KeyError, TypeError):
        pts = []
    clic = [p.get("customdata") for p in pts if isinstance(p.get("customdata"), str) and p["customdata"][:1] == "E"]
    if clic and clic[0] != st.session_state.get("carto_sel"):
        st.session_state["carto_sel"] = st.session_state["fiche"] = clic[0]   # la fiche suit le clic
        st.rerun()
    L.source("Fond « hors ligne » : terres et eaux de Natural Earth (domaine public) et AWMC (ODbL), aucune connexion "
             "requise. Les fonds Carto et OpenTopoMap demandent Internet. Tirets : droites schématiques entre lieux "
             "attestés ; le tracé suivi n'est pas connu.")
    # fiche de l'épisode sélectionné (clic sur la carte ou liste)
    loc = [e for e in H["evenements"] if e["lat"] is not None]
    lib = {e["event_id"]: f"{e['annee']} av. J.-C. — {e['libelle']}" for e in sorted(loc, key=lambda e: (-e["annee"], e["event_id"]))}
    ids = list(lib)
    if st.session_state.get("fiche") not in ids:
        st.session_state["fiche"] = sel if sel in ids else ids[0]
    choix = st.selectbox("fiche d'un épisode (ou cliquer sur la carte)", ids, format_func=lib.get, key="fiche")
    if choix != st.session_state.get("carto_sel"):
        st.session_state["carto_sel"] = choix
    e = next(x for x in H["evenements"] if x["event_id"] == choix)
    obs = [o for o in H["observations"] if o["event_id"] == choix]
    zone = next((z for z in H["zones_climat"] if z["place_id"] == e["place_id"]), None)
    with st.container(border=True):
        st.markdown(f"**{e['libelle']}** — {e['annee']} av. J.-C. ({e['certitude_date']})")
        ext = carto.etendu(e["types_lieu"])
        st.markdown(f"Lieu : [{e['lieu']}]({e['uri']}) · {e['lat']:.4f}° N, {e['lon']:.4f}° E · localisation "
                    f"**{e['precision']}**" + (" · *point représentatif d'une entité étendue* "
                                               f"({e['types_lieu']})" if ext else "")
                    + f" · région la plus proche : {G['regions'].get(e['place_id'], '—')}")
        st.markdown(f"Type : {e['type']} · {e['notes'] or ''} · sources : {', '.join(e['sources']) or '—'}")
        if zone:
            st.markdown(f"Climat moderne au même point ({C.MOIS[mois - 1]}, NASA POWER 2001–2025) : Tmax moyenne "
                        f"{zone['tmax'][mois - 1]:.1f} °C, pluie {zone['pluie'][mois - 1]:.2f} mm/j, neige "
                        f"{zone['neige'][mois - 1]:.2f} mm/j ; altitude {zone['altitude_m']:.0f} m. *Pas le climat antique.*")
        if obs:
            st.caption(f"{len(obs)} observation(s) vérifiée(s) rattachée(s) à cet épisode :")
            L.md_table([dict(observation=o["obs_id"], auteur=o["auteur"], passage=o["citation"] or "—",
                             valeur=f"{o['valeur']} {o['unite']}", extrait=f"« {str(o['extrait'])[:120]} »") for o in obs[:6]])
        else:
            st.caption("Aucune observation chiffrée vérifiée pour cet épisode (absence de mention ≠ valeur nulle).")
    nl = [x for x in H["evenements"] if x["lat"] is None]
    if nl:
        st.caption("Non localisé(s), donc absent(s) de la carte : " + ", ".join(f"{x['libelle']} ({x['annee']})" for x in nl)
                   + ". Aucune coordonnée n'est inventée.")

# ================================================================================================ réseau expérimental
with droite:
    st.markdown("#### Réseau expérimental (trajectoires calculées)")
    ids_r = [r["net_id"] for r in reseaux]
    libr = {r["net_id"]: f"{r['net_id']} — {r.get('nom') or ''}" for r in reseaux}
    defaut_r = qget("reseau", "NET-SAISON")
    r1c = st.columns([1.6, 1])
    net_id = r1c[0].selectbox("réseau (lu dans Neo4j)", ids_r, index=ids_r.index(defaut_r) if defaut_r in ids_r else 0,
                              format_func=libr.get, key="reseau")
    methode = r1c[1].radio("méthode", ["étiquetage", "PLNE (SCIP)"], horizontal=False, key="methode")
    t0 = time.perf_counter()
    d, mes = S.charger(net_id, mode_x)
    etapes.append(("Expérimental : requêtes Cypher" if mode_x == "neo4j" else "Expérimental : fichier", "exécutées",
                   f"{mes['source']} ; version {mes.get('version', '—')}", time.perf_counter() - t0))
    with st.expander("Paramètres et contraintes du scénario", expanded=True):
        p1, p2, p3 = st.columns(3)
        mois_x = p1.select_slider("mois de départ", list(range(1, 13)), qget("mois", int(d["mois"]), int),
                                  format_func=lambda m: C.MOIS[m - 1], key="mois_x")
        s_neige = p2.slider("facteur de neige s", 0.2, 1.0, 0.5, 0.1, key="s_x")
        eps = p3.number_input("budget ε (j sans eau ; −1 = aucun)", -1, 30, -1, key="eps_x")
        q1, q2 = st.columns(2)
        complet = q1.toggle("transmettre les contraintes SUBJECT_TO au solveur", True, key="complet_x")
        attente = q2.toggle("attente permise aux étapes", True, key="att_x")
        cons = [x["c_id"] for x in d["contraintes"]]
        actives_c = st.multiselect("contraintes actives (désactiver = recalcul en mémoire, rien n'est écrit)", cons, cons,
                                   key="cons_x") if cons else []
    pt = K.params_tuple(mois_x, s_neige, attente, math.inf if eps < 0 else float(eps))
    djson = json.dumps(d, sort_keys=True, ensure_ascii=False)
    desact = tuple(sorted(set(cons) - set(actives_c)))
    t0 = time.perf_counter()
    T = K.trajectoires(djson, pt, "plne" if methode.startswith("PLNE") else "etiquetage", complet, desact)
    etapes.append(("Solveur", "résolu", f"{methode} ; front par ε-contrainte ; {len(T['front'])} point(s)", time.perf_counter() - t0))
    afficher = st.multiselect("trajectoires affichées", ["duree", "deficit", "pareto"], ["duree", "deficit", "pareto"],
                              format_func={"duree": "durée minimale (rouge)", "deficit": "déficit minimal (vert)",
                                           "pareto": "point choisi du front (orange)"}.get, key="afficher")
    pareto = None
    if len(T["front"]) == 1:
        pareto = 0
        st.caption("Le front de Pareto n'a qu'un point : la durée minimale ne coûte aucun jour sans eau supplémentaire.")
    elif T["front"]:
        pareto = st.select_slider("point du front de Pareto", list(range(len(T["front"]))), qget("pareto", 0, int)
                                  if qget("pareto", 0, int) < len(T["front"]) else 0,
                                  format_func=lambda i: f"{i + 1} : jour {T['front'][i]['arrivee']}, {T['front'][i]['deficit']} j sans eau",
                                  key="pareto")
    st.plotly_chart(C.fig_reseau(d, T, pareto, tuple(afficher), hauteur=470), width="stretch", key="carte_reseau")
    if not T["duree_min"].get("faisable"):
        if T["duree_min"].get("statut") == "limite de temps":
            st.warning("La PLNE n'a pas conclu dans la limite de 60 s : aucune solution n'est affichée.")
        else:
            st.error("Aucun itinéraire faisable dans ce scénario. Causes par itinéraire : " + " ; ".join(
                f"{x['itineraire']} : {', '.join(x['causes'])}" for x in T.get("diagnostic", [])[:4]))
    if T.get("rejeu"):
        rj = T["rejeu"]["duree_min"]
        st.warning(f"Plan décidé SANS les contraintes du graphe, puis rejoué avec elles : "
                   f"{'réalisable' if rj['realisable'] else 'IRRÉALISABLE'} ({rj['violations']} arc(s) fermé(s) emprunté(s), "
                   f"arrivée réelle jour {rj['arrivee_reelle']}).")
    L.source("Réseau abstrait (pas une carte) : sommets, arcs, zones climatiques fictives. Les solutions viennent "
             "directement des solveurs (étiquetage ou PLNE ; front par ε-contrainte) ; rien n'est projeté sur des lieux réels.")
    CRIT = {"arrivee": "durée (jour d'arrivée)", "deficit": "jours sans eau (déficit)", "attente": "attente (j)",
            "R_hommes": "ressources, 1 000 hommes (t)", "R_chevaux": "ressources, 1 000 animaux (t)",
            "jours_neige": "jours de marche sous la neige", "violations": "contraintes violées (rejeu)",
            "jours_sans_vivres": "jours sans vivres", "faisable": "faisabilité"}
    crit = st.multiselect("critères comparés (critères des modèles du projet)", list(CRIT),
                          ["arrivee", "deficit", "R_hommes", "faisable", "violations"], format_func=CRIT.get, key="crit")
    sols = [("durée minimale", T["duree_min"]), ("déficit minimal", T["deficit_min"])]
    if pareto is not None:
        sols.append((f"front, point {pareto + 1}", T["front"][pareto]))
    st.dataframe(pd.DataFrame([dict(critère=CRIT[k], **{n: ("oui" if s.get(k) else "non") if k == "faisable" else s.get(k, "—")
                                                         for n, s in sols}) for k in crit]).astype(str),
                 hide_index=True, width="stretch")
    if T["front"]:
        st.plotly_chart(C.fig_front(T, pareto), width="stretch", key="front")
    coh = carto.coherence_trajectoires(T)
    if coh.get("faisable"):
        st.caption("Contrôles automatiques : durée minimale = premier point du front "
                   f"{'✔' if coh['duree_min_egale_premier_point'] else '✘'} ; front strictement décroissant "
                   f"{'✔' if coh['front_decroissant'] else '✘'} ; déficit minimal sur le front "
                   f"{'✔' if coh['deficit_min_dans_front'] else '✘'}.")
    if net_id == "NET-RESSOURCES" and not T["duree_min"].get("faisable"):
        netv, _ = nw.vers_modele(d)
        if netv.chemins():
            dp = S.depots(djson, tuple(a.leg_id for a in netv.chemins()[0]))
            if dp["pl"]["faisable"]:
                st.info(f"Critère de coût (modèle M2, dépôts) : livraisons optimales de coût {dp['pl']['cout']:.0f} jour·km "
                        "rendent la chaîne faisable (PL résolu par le simplexe, dual vérifié).")

# ================================================================================================ deux scénarios
st.markdown("#### Comparer deux scénarios sur le même réseau")
z1, z2 = st.columns(2)
with z2:
    mois2 = st.select_slider("scénario 2 : mois de départ", list(range(1, 13)), qget("mois2", 7, int),
                             format_func=lambda m: C.MOIS[m - 1], key="mois2")
    complet2 = st.toggle("scénario 2 : transmettre les contraintes SUBJECT_TO", qget("info2", "complete") == "complete",
                         key="complet2")
T2 = K.trajectoires(djson, K.params_tuple(mois2, s_neige, attente, math.inf if eps < 0 else float(eps)),
                    "plne" if methode.startswith("PLNE") else "etiquetage", complet2, desact)
with z1:
    st.markdown(f"**Scénario 1** : {C.MOIS[mois_x - 1]}, contraintes {'transmises' if complet else 'ignorées'}")
    st.plotly_chart(C.fig_reseau(d, T, None, ("duree", "deficit"), hauteur=360), width="stretch", key="sc1")
with z2:
    st.plotly_chart(C.fig_reseau(d, T2, None, ("duree", "deficit"), hauteur=360), width="stretch", key="sc2")


def ind(t):
    s = t["duree_min"]
    if not s.get("faisable"):
        return dict(faisable="non", arrivée="—", déficit="—", itinéraire="—", **{"rejeu": "—"})
    rj = t.get("rejeu", {}).get("duree_min")
    return dict(faisable="oui", arrivée=f"jour {s['arrivee']}", déficit=f"{s['deficit']} j", itinéraire=" → ".join(s["arcs"]),
                rejeu=("—" if not rj else ("réalisable" if rj["realisable"] else f"irréalisable ({rj['violations']} violation(s))")))


a1, a2 = ind(T), ind(T2)
st.dataframe(pd.DataFrame([dict(indicateur=k, **{"scénario 1": a1[k], "scénario 2": a2[k]}) for k in a1]),
             hide_index=True, width="stretch")

# ================================================================================================ avant / après Neo4j
st.markdown("#### Avant et après une modification dans Neo4j (réseau isolé NET-DYN)")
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
    st.plotly_chart(C.fig_reseau(dyn_ref, Ta, None, ("duree",), hauteur=300, titre="référence (fichier, version 1)"),
                    width="stretch", key="dyn_a")
with y2:
    st.plotly_chart(C.fig_reseau(dyn_now, Tb, None, ("duree",), hauteur=300,
                                 titre=f"état actuel dans Neo4j (version {mes_dyn.get('version', '—')})"),
                    width="stretch", key="dyn_b")
st.caption(("Une fermeture K-DYN-FERMETURE est enregistrée dans Neo4j : " if modif else "Aucune modification en cours : ")
           + f"référence jour {Ta['duree_min'].get('arrivee')} par {' → '.join(Ta['duree_min'].get('arcs', []))} ; "
           f"état actuel jour {Tb['duree_min'].get('arrivee', '—')} par {' → '.join(Tb['duree_min'].get('arcs', [])) or '—'}.")
if L.exploring() and mode_x == "neo4j":
    b1, b2 = st.columns(2)
    if b1.button("Fermer d1 toute l'année dans Neo4j (NET-DYN)", key="dyn_on"):
        st.success(f"Modification enregistrée ; version {S.modifier_dynamique(True)['version']}.")
        st.rerun()
    if b2.button("Restaurer NET-DYN", key="dyn_off"):
        st.success(f"Restauré ; version {S.modifier_dynamique(False)['version']}.")
        st.rerun()

# ================================================================================================ technique
with st.expander("Requêtes Cypher, chaîne exécutée et provenance", expanded=False):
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
                f"{mes['source']}. Contraintes : " + "; ".join(f"{x['c_id']} ({x['type']})" for x in d["contraintes"]) + ".")
    st.markdown("Provenance historique : lieux Pleiades (lien de chaque fiche), observations rattachées à leur passage "
                "(citation), climat NASA POWER 2001–2025 (moyenne des maxima journaliers) et écart ERA5, hydrographie "
                "Natural Earth et AWMC. Fonds en ligne : Carto (CARTO, © OpenStreetMap) et OpenTopoMap (CC-BY-SA).")
L.limits("Carte historique : descriptive. Les segments sont des droites schématiques entre lieux attestés, jamais un "
         "tracé reconstitué ; le climat est moderne ; la proximité d'un cours d'eau n'est pas une preuve d'eau disponible. "
         "Réseaux expérimentaux : abstraits ; aucune solution n'est transposée sur des lieux réels et aucun itinéraire "
         "militaire n'est optimisé.")
