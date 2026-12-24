import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
from uuid import uuid4  # noqa: E402

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import cartes as C, layout as L, theme  # noqa: E402
from dashboard.services import cartographie as K, logistics as S  # noqa: E402
from src.logistics import model as lm, networks as nw, resolution, statuts, unites as U  # noqa: E402

L.page_header("Aide à la décision et comparaison des scénarios",
              "Neo4j → Cypher → modèle M1 → solveur → scénarios comparés : quel itinéraire, quelle date de départ, à quel "
              "prix en jours et en eau ?", natures=("demonstration",), question="scénarios comparables")
L.reading("La page déroule la chaîne complète sur un petit réseau : lecture dans Neo4j, calcul de l'itinéraire optimal, "
          "puis comparaison de deux scénarios (par exemple deux mois de départ). Le tableau des étapes montre que chaque "
          "maillon a fonctionné ; la synthèse en bas de page donne le plan conseillé, ses compromis et, s'il y a lieu, "
          "la cause d'une infaisabilité. Pour les trajets réels d'Alexandre, voir la page « Les choix d'Alexandre ».",
          title="Comment lire cette page")
L.limits("Les réseaux de cette page sont **expérimentaux et abstraits** (nœuds S, A, B, N07…) : aucun ne correspond à "
         "un lieu réel. Ils démontrent le couplage graphe de connaissances – recherche opérationnelle ; ils ne décrivent "
         "pas l'armée d'Alexandre et ne recommandent aucun itinéraire réel.", title="Nature")

# ------------------------------------------------------------------------------------------ 1. connexion et réseau
etapes = []
mode = "neo4j"
try:
    t0 = time.perf_counter()
    reseaux = S.liste_reseaux("neo4j")
    etapes.append(("1. Connexion Neo4j", "réussie", f"{len(reseaux)} réseaux expérimentaux (requête Q31)", time.perf_counter() - t0))
except S.SolverUnavailable as err:
    st.error(f"Neo4j indisponible ({err}) : le couplage ne peut pas être démontré. Démarrer la base : "
             "`docker compose up -d neo4j`.")
    st.info("Mode hors connexion · réseaux JSON locaux. Les solutions restent calculées, le couplage est inactif.")
    mode = "fichiers"
    reseaux = S.liste_reseaux("fichiers")
    etapes.append(("1. Connexion Neo4j", "ÉCHEC", "mode hors connexion choisi : fichiers JSON", 0.0))

ids = [r["net_id"] for r in reseaux]
lib = {r["net_id"]: f"{r['net_id']} — {r.get('nom') or r.get('role') or ''}" for r in reseaux}
net_id = st.selectbox("Réseau expérimental (lu dans Neo4j)" if mode == "neo4j" else "Réseau expérimental (fichier)", ids, index=ids.index("NET-SAISON") if "NET-SAISON" in ids else 0,
                      format_func=lib.get)
try:
    d, mes = S.charger(net_id, mode)
except nw.DonneesInvalides as err:
    st.error(f"Données invalides ou absentes pour {net_id} : {err}. Aucune valeur n'est complétée.")
    st.stop()
etapes.append(("2. Requête Cypher" if mode == "neo4j" else "2. Lecture du fichier", "exécutée",
               f"{mes['source']} ; version du réseau : {mes.get('version', '—')}", mes["secondes_extraction"]))
etapes.append(("3. Données extraites", "validées",
               f"{len(d['noeuds'])} nœuds, {len(d['arcs'])} arcs, {len(d['zones'])} zones, "
               f"{sum(len(c['arcs']) for c in d['contraintes'])} relations SUBJECT_TO", 0.0))
# Unité en marche : le nœud NetVehicle du graphe est une colonne qui avance à 30 km/j (référence ORBIS d'une armée en
# marche). Choisir une autre unité change son rythme pour ce calcul seulement, jamais ses autonomies ni la base.
cles = list(U.UNITES)
unite = st.selectbox("Unité en marche", cles, format_func=U.libelle, key="unite16",
                     help="Rythme de marche de la colonne, en km par jour. Sources : " +
                          " ; ".join(f"{U.UNITES[k][0]} : {U.source(k)}" for k in cles) + ".")
v = d["vehicule"]
if U.rythme(unite) != float(v["vitesse_km_j"]):
    d = json.loads(json.dumps(d))
    d["vehicule"].update(vitesse_km_j=U.rythme(unite), nom=U.UNITES[unite][0])
    v = d["vehicule"]
djson = json.dumps(d, sort_keys=True, ensure_ascii=False)

c = st.columns(4)
L.kpi(c[0], f"{v['vitesse_km_j']:g} km/j", f"rythme de marche : {U.UNITES[unite][0].lower()}")
L.kpi(c[1], f"{v['autonomie_eau_j']} j", "eau emportée par la colonne (autonomie lue dans le graphe)")
L.kpi(c[2], f"{v['autonomie_vivres_j']} j", "vivres emportés par la colonne (contrainte dure)")
L.kpi(c[3], f"{d['horizon']} j", "horizon de planification")
st.caption(f"Rythme : {U.source(unite)}. Les autonomies sont celles du réseau, quelle que soit l'unité.")
st.caption(f"{d['nom']}. {d['description']}")

st.markdown("#### 1. Le problème posé au solveur")
st.markdown("**Décision** : l'itinéraire de S à T et les jours d'attente aux étapes. **Objectif** (lexicographique) : "
            "arriver au plus tôt, puis faire le moins de jours de marche sans eau. **Contraintes** : vivres (autonomie "
            "dure), eau (le manque est compté, borné par le budget ε), fermetures et neige saisonnières lues dans le "
            "graphe. **Modèle** : M1, plus court chemin sous contraintes de ressources dépendant du temps (page "
            "« Modèles mathématiques »), résolu par étiquetage (programmation dynamique, exacte).")
EFFET = {"fermeture": "ACTIVE : arc interdit au départ ces mois-là", "neige": "ACTIVE : rythme × s ces mois-là",
         "chaleur": "informative : la consommation d'eau suit la température de la zone ; aucune règle ajoutée",
         "autonomie_eau": "informative : la valeur vient des propriétés de la colonne",
         "autonomie_vivres": "informative : la valeur vient des propriétés de la colonne"}
cons = [dict(contrainte=x["c_id"], type=x["type"], **{"effet dans le modèle": EFFET.get(x["type"], "non utilisée")},
             description=x["description"], arc=leg, mois=", ".join(map(str, m)))
        for x in d["contraintes"] for leg, m in x["arcs"].items()]
if cons:
    st.markdown("**Contraintes lues dans le graphe** (segment -SUBJECT_TO-> contrainte -APPLIES_TO-> colonne en "
                "marche)")
    st.dataframe(pd.DataFrame(cons), hide_index=True, width="stretch")
else:
    st.caption("Aucune contrainte saisonnière sur ce réseau (seulement les autonomies de la colonne).")
with st.expander("Requêtes Cypher exécutées et données extraites", expanded=False):
    for k in ("reseau", "noeuds", "zones", "arcs", "contraintes"):
        st.code(nw.Q[k], language="cypher")
    st.dataframe(pd.DataFrame(d["arcs"]), hide_index=True, width="stretch")
    st.dataframe(pd.DataFrame(d["noeuds"]), hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------ 2. deux scénarios
st.markdown("#### 2. Comparer deux scénarios")


def reglages(col, k, defaut_mois):
    with col:
        st.markdown(f"**Scénario {k}**")
        mois = st.select_slider("mois de départ", list(range(1, 13)), defaut_mois, format_func=lambda m: lm.MOIS_FR[m - 1], key=f"m{k}")
        info = st.radio("information transmise au solveur", ["complète (graphe)", "incomplète (sans SUBJECT_TO saisonnier)"],
                        key=f"i{k}", horizontal=True)
        a, b = st.columns(2)
        s = a.slider("facteur de neige s", 0.2, 1.0, 0.5, 0.1, key=f"s{k}")
        eps = b.number_input("jours sans eau tolérés au plus (ε) ; −1 : aucun plafond", -1, 30, -1, key=f"e{k}",
                             help="Laisser −1 pour ne fixer aucun plafond ; 0 à 30 : nombre maximal de jours sans eau.")
        att = st.checkbox("attente permise aux étapes", True, key=f"a{k}")
    return K.params_tuple(mois, s, att, math.inf if eps < 0 else float(eps)), info.startswith("complète"), mois


cl, cr = st.columns(2)
p1, c1, mois1 = reglages(cl, 1, int(d["mois"]))
p2, c2, mois2 = reglages(cr, 2, 7)
etapes.append(("4. Paramètres du modèle", "transmis",
               f"scénario 1 : {lm.MOIS_FR[mois1 - 1]}, information {'complète' if c1 else 'incomplète'} ; scénario 2 : "
               f"{lm.MOIS_FR[mois2 - 1]}, information {'complète' if c2 else 'incomplète'}", 0.0))
t0 = time.perf_counter()
T1 = K.trajectoires(djson, p1, "etiquetage", c1)
T2 = K.trajectoires(djson, p2, "etiquetage", c2)
etapes.append(("5. Résolution", "terminée", "étiquetage (programmation dynamique, exacte) ; front par ε-contrainte",
               time.perf_counter() - t0))


def colonne(t):
    s, rj = t["duree_min"], (t.get("rejeu") or {}).get("duree_min")
    fais = bool(s.get("faisable"))
    return {"statut": statuts.libelle(t.get("statut")),
            "faisable": "oui" if fais else "non",
            "arrivée": f"jour {s['arrivee']}" if fais else "—",
            "jours sans eau": f"{s['deficit']} j" if fais else "—",
            "attente": (f"{s['attente']} j" + (" (" + ", ".join(f"{j} j en {n}" for n, j in s.get("attentes", [])) + ")"
                                                if s.get("attentes") else "")) if fais else "—",
            "itinéraire": " → ".join(s["arcs"]) if fais else "—",
            "réalisable sous les vraies contraintes (rejeu)": ("— (contraintes transmises au solveur)" if not rj else
                                                               ("oui" if rj["realisable"] else
                                                                f"NON : {rj['violations']} arc(s) fermé(s) emprunté(s)")),
            "arrivée réelle (rejeu)": f"jour {rj['arrivee_reelle']}" if rj else "—",
            "ressources, 1 000 hommes (t)": L.tonnes(s.get("R_hommes")) if fais else "—",
            "ressources, 1 000 animaux (t)": L.tonnes(s.get("R_chevaux")) if fais else "—",
            "jours de marche sous la neige": L.jours(s.get("jours_neige")) if fais else "—"}


k1, k2 = colonne(T1), colonne(T2)
st.dataframe(pd.DataFrame([dict(indicateur=k, **{"scénario 1": k1[k], "scénario 2": k2[k]}) for k in k1]),
             hide_index=True, width="stretch")
etapes.append(("6. Résultats", "affichés", f"scénario 1 : {statuts.libelle(T1.get('statut')).lower()} ; scénario 2 : "
               f"{statuts.libelle(T2.get('statut')).lower()}", 0.0))

# pourquoi les résultats diffèrent (seulement s'ils diffèrent, avec la cause précise : correctif D-25)
expl = []
for k, (t, cpl) in enumerate(((T1, c1), (T2, c2)), start=1):
    rj = (t.get("rejeu") or {}).get("duree_min")
    if not cpl and rj:
        expl.append(f"Scénario {k} : décidé SANS les contraintes saisonnières du graphe (annoncé jour {t['duree_min']['arrivee']}) ; "
                    f"rejoué avec elles, le plan est **{'réalisable' if rj['realisable'] else 'irréalisable'}** "
                    f"({rj['violations']} arc(s) fermé(s) emprunté(s), arrivée réelle jour {rj['arrivee_reelle']}).")
    if statuts.infaisabilite_prouvee(t.get("statut")):
        expl.append(f"Scénario {k} : infaisabilité démontrée. Causes par itinéraire : " + " ; ".join(
            f"{x['itineraire']} : {', '.join(x['causes'])}" for x in t.get("diagnostic", [])[:4]))
if k1["itinéraire"] != k2["itinéraire"] or k1["arrivée"] != k2["arrivée"]:
    ferm1, ferm2 = set(T1["fermes"]), set(T2["fermes"])
    if mois1 != mois2 and (ferm1 != ferm2 or set(T1["enneiges"]) != set(T2["enneiges"])):
        expl.append(f"Les mois de départ diffèrent ({lm.MOIS_FR[mois1 - 1]} contre {lm.MOIS_FR[mois2 - 1]}) : arcs fermés au "
                    f"départ {', '.join(sorted(ferm1)) or 'aucun'} contre {', '.join(sorted(ferm2)) or 'aucun'} ; arcs "
                    f"enneigés {', '.join(T1['enneiges']) or 'aucun'} contre {', '.join(T2['enneiges']) or 'aucun'}.")
    elif p1 != p2 and c1 == c2:
        expl.append("Les paramètres du scénario (facteur de neige, budget ε ou attente) diffèrent : voir les réglages.")
if expl:
    L.reading("<br>".join(expl), title="Pourquoi les résultats diffèrent")
elif k1 == k2:
    st.caption("Les deux scénarios donnent le même résultat.")
etapes.append(("7. Comparaison des scénarios", "expliquée", f"{len(expl)} élément(s) d'explication", 0.0))

# synthèse pour la décision (scénario 1) : plan, contraintes respectées, alertes, alternative la plus proche
s1 = T1["duree_min"]
if s1.get("faisable"):
    alertes = []
    if s1["deficit"]:
        alertes.append(f"{s1['deficit']} jour(s) de marche sans eau")
    if s1["attente"] >= 15:
        alertes.append(f"attente longue ({s1['attente']} j)")
    if s1.get("jours_neige"):
        alertes.append(f"{s1['jours_neige']} jour(s) de marche sous la neige")
    rj = (T1.get("rejeu") or {}).get("duree_min")
    if rj and not rj["realisable"]:
        alertes.append("plan IRRÉALISABLE sous les vraies contraintes")
    alt = next((f for f in T1["front"] if (f["arrivee"], f["deficit"]) != (s1["arrivee"], s1["deficit"])), None)
    txt = (f"**Plan conseillé (priorité à la durée)** : {' → '.join(s1['arcs'])}, arrivée jour {s1['arrivee']}, "
           f"{s1['deficit']} j sans eau, {s1['attente']} j d'attente. ")
    txt += ("**Contraintes respectées** : " + ("fermetures et neige du graphe (transmises au solveur), " if c1 else
                                               "AUCUNE contrainte saisonnière transmise (scénario A), ")
            + "autonomie en vivres" + (f", budget ε = {dict(p1)['epsilon']:g} j" if dict(p1)["epsilon"] != math.inf else "") + ". ")
    txt += "**Alertes** : " + ("; ".join(alertes) if alertes else "aucune") + ". "
    if alt:
        gain, cout = s1["deficit"] - alt["deficit"], alt["arrivee"] - s1["arrivee"]
        txt += (f"**Alternative efficace la plus proche** : {' → '.join(alt['arcs'])}, jour {alt['arrivee']}, {alt['deficit']} j "
                f"sans eau : {gain} jour(s) sans eau évité(s) pour {cout} jour(s) de plus.")
    else:
        txt += "**Alternative** : aucune ; le front n'a qu'un point (la solution la plus rapide est aussi la moins pénible)."
    L.note(txt, title="Synthèse pour la décision (scénario 1)")

g1, g2 = st.columns(2)
with g1:
    st.plotly_chart(C.fig_reseau(d, T1, None, ("duree",), hauteur=360, titre=f"Scénario 1 : {lm.MOIS_FR[mois1 - 1]}"),
                    width="stretch", key="sc1")
with g2:
    st.plotly_chart(C.fig_reseau(d, T2, None, ("duree",), hauteur=360, titre=f"Scénario 2 : {lm.MOIS_FR[mois2 - 1]}"),
                    width="stretch", key="sc2")
L.source("Graphe abstrait (pas une carte). Rouge : itinéraire calculé (durée minimale) ; pointillés rouge foncé : arcs "
         "fermés au mois de départ (contrainte lue dans Neo4j) ; cases de couleur : zones climatiques fictives. Même "
         "palette que la page Cartographie.")

# contrôle indépendant par la PLNE, sur demande (correctif D-13)
st.markdown("**Contrôle indépendant par la PLNE (SCIP)**")
cle = "plne16_" + hashlib.sha1(f"{djson}|{p1}|{c1}|{p2}|{c2}".encode()).hexdigest()[:16]
if st.button(f"Contrôler les deux scénarios par la PLNE (limite interactive {resolution.LIMITE_INTERACTIVE_S:.0f} s chacun)",
             key=f"btn_{cle}"):
    with st.status("Résolution de la PLNE espace-temps en cours (SCIP)…", expanded=False) as stt:
        st.session_state[cle] = [K.controle_plne(djson, p, cpl) for p, cpl in ((p1, c1), (p2, c2))]
        stt.update(label="PLNE terminée pour les deux scénarios", state="complete")
if st.session_state.get(cle):
    rows = []
    for k, ct in enumerate(st.session_state[cle], start=1):
        ref = ct["reference"]
        rows.append({"scénario": k, "statut de la PLNE": ct["libelle"],
                     "solution PLNE": (f"jour {ct['arrivee']}, {ct['deficit']} j sans eau" if ct["arrivee"] is not None else "aucune"),
                     "référence (étiquetage)": (f"jour {ref['arrivee']}, {ref['deficit']} j sans eau" if ref["arrivee"] is not None
                                                else ref["libelle"]),
                     "accord": {True: "oui", False: "NON", None: "non comparable (la PLNE n'a pas conclu)"}[ct["accord"]],
                     "durée (s)": f"{ct['secondes']:.1f}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    for ct in st.session_state[cle]:
        if ct["statut"] not in (statuts.OPTIMAL, statuts.INFAISABLE):
            L.statut(ct["statut"], f"{ct['explication']} La solution affichée plus haut vient de l'étiquetage, exact.")
            break
else:
    st.caption(f"L'étiquetage est exact et rapide ; la PLNE (même problème, formulation espace-temps) le confirme sur demande. "
               f"Limite interactive : {resolution.LIMITE_INTERACTIVE_S:.0f} s (protocole expérimental : 120 s, résultats "
               "gelés, page « Valeur ajoutée du couplage »). Une limite atteinte n'est jamais une preuve d'infaisabilité.")
with st.expander("Étapes réellement exécutées (chaîne Neo4j → Cypher → modèle → solveur → résultats)", expanded=False):
    st.dataframe(pd.DataFrame([dict(étape=e, état=s_, détail=dt, durée_ms=round(1000 * t, 1)) for e, s_, dt, t in etapes]),
                 hide_index=True, width="stretch")

# ------------------------------------------------------------------------------------------ 3. compromis et front
st.markdown("#### 3. Compromis multicritères (scénario 1, information complète)")
p1_sans_eps = tuple((k, v_) for k, v_ in p1 if k != "epsilon")
Tf = T1 if c1 else K.trajectoires(djson, p1, "etiquetage", True)
if Tf["front"]:
    L.md_table([dict(point=i + 1, arrivée=f"jour {f['arrivee']}", **{"jours sans eau": f["deficit"]},
                     attente=(", ".join(f"{j} j en {n}" for n, j in f.get("attentes", [])) or "aucune"),
                     itinéraire=" → ".join(f["arcs"])) for i, f in enumerate(Tf["front"])])
    if len(Tf["front"]) > 1:
        f0, fn = Tf["front"][0], Tf["front"][-1]
        st.caption(f"Front exact (arrivée, jours sans eau) par ε-contrainte (ε ← déficit − 1), avec attente. Lecture : "
                   f"passer du point 1 au point {len(Tf['front'])} évite {f0['deficit'] - fn['deficit']} jour(s) sans eau pour "
                   f"{fn['arrivee'] - f0['arrivee']} jour(s) de plus. Tous ces points sont efficaces ; le choix dépend de la "
                   "priorité du décideur (budget ε).")
    else:
        st.caption("Front exact d'un seul point : la solution la plus rapide est aussi celle qui a le moins de jours sans eau.")
else:
    diag = sorted(Tf.get("diagnostic") or [], key=lambda r: (len(r["causes"]), r["duree"]))
    cause = (f" Itinéraire le moins bloqué : {diag[0]['itineraire']}, bloqué par : {' ; '.join(diag[0]['causes'])}."
             if diag and statuts.infaisabilite_prouvee(Tf.get("statut")) else "")
    L.statut(Tf.get("statut"), "Aucun front : le scénario 1 n'a pas de solution admissible." + cause)
rows = S.compromis(djson, p1_sans_eps)
if rows:
    df = pd.DataFrame(rows)
    fig = go.Figure()
    for cls, nom, mk in (("efficace", "admissible et efficace (Pareto, 5 critères)", dict(size=14, color=theme.VERT, symbol="circle")),
                         ("dominé", "admissible mais dominé", dict(size=10, color=theme.GRIS, symbol="circle-open")),
                         ("inadmissible", "INADMISSIBLE (arc fermé, vivres ou horizon)", dict(size=11, color=C.FERME, symbol="x"))):
        sub = df[df.classe == cls]
        if len(sub):
            etiquettes = len(df) <= 12               # étiquettes directes tant qu'elles restent lisibles
            fig.add_trace(go.Scatter(x=sub.duree, y=sub.deficit_eau, mode="markers+text" if etiquettes else "markers",
                                     name=nom, marker=mk, textposition="top center", showlegend=True,
                                     textfont=dict(size=12, color=theme.TEXTE2),
                                     text=[r.itineraire for r in sub.itertuples()] if etiquettes else None,
                                     customdata=[f"{r.itineraire}" + (f"<br>inadmissible : {r.motif}" if r.motif else "")
                                                 for r in sub.itertuples()],
                                     hovertemplate="%{customdata}<br>%{x} j ; %{y} j sans eau<extra></extra>"))
    xmin, xmax, ymax = df.duree.min(), df.duree.max(), df.deficit_eau.max()
    pad = max(1.0, 0.08 * (xmax - xmin))
    fig.update_layout(height=340, title=dict(text="Itinéraires élémentaires : durée et jours sans eau (sans attente)"),
                      xaxis_title="durée de marche sans attente (jours)", yaxis_title="jours sans eau",
                      margin=dict(t=64), legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, xanchor="left"))
    fig.update_xaxes(dtick=1 if xmax - xmin <= 15 else None, range=[xmin - pad, xmax + pad])
    fig.update_yaxes(dtick=1 if ymax <= 12 else None, range=[-0.6, ymax + max(1.0, 0.18 * ymax)])
    st.plotly_chart(fig, width="stretch")
    adm = int(df.admissible.sum())
    L.source(f"{len(df)} itinéraires élémentaires évalués SANS attente (un autre problème que le front ci-dessus, qui "
             f"autorise l'attente) ; {adm} admissible(s) ; efficacité de Pareto calculée sur les seuls admissibles, sur 5 "
             f"critères (durée, jours sans eau, ressources hommes et animaux, difficulté) : {int(df.efficace.sum())} efficace(s), "
             f"dont {int(df.supportee.sum())} supporté(s) (optimal pour une somme pondérée). Un itinéraire inadmissible n'est "
             "jamais classé efficace.")

# ------------------------------------------------------------------------------------------ 4. sensibilité
with st.expander("Sensibilité au mois de départ (scénario 1)", expanded=False):
    sa = pd.DataFrame(S.saisonnalite(djson, tuple((k, v_) for k, v_ in p1 if k != "mois")))
    # mois infaisable : pas de case vide, la cause démontrée prend la place de l'itinéraire
    st.dataframe(pd.DataFrame([dict(mois=lm.MOIS_FR[r.mois - 1], statut="solution optimale" if r.faisable else "infaisabilité démontrée",
                                    arrivée=f"jour {int(r.arrivee)}" if r.faisable else "aucune",
                                    **{"jours sans eau": L.jours(r.deficit) if r.faisable else "sans objet",
                                       "attente": f"{int(r.attente)} j" if r.faisable else "sans objet",
                                       "itinéraire (ou cause de l'infaisabilité)": r.arcs.replace(" ; ", " → ") if r.faisable
                                       else r.cause}) for r in sa.itertuples()]),
                 hide_index=True, width="stretch")
    if not sa.faisable.any():
        st.caption("Aucun mois de départ ne rend ce scénario faisable : la cause ne dépend pas de la saison. "
                   "La section « Ravitaillement » ci-dessous calcule les dépôts qui lèveraient le blocage, s'il porte "
                   "sur les vivres.")

# ------------------------------------------------------------------------------------------ 5. ravitaillement (M2, M3)
if not T1["duree_min"].get("faisable") and statuts.infaisabilite_prouvee(T1.get("statut")):
    st.markdown("#### 4. Ravitaillement : modèles M2 (PL et dual) et M3 (grand M)")
    rv = S.ravitaillement(djson, p1)
    L.md_table([dict(itinéraire=x["itineraire"], cause=x["causes"], **{"modèle des dépôts": x["decision"]}) for x in rv["lignes"]])
    res = rv["resultat"]
    if res is None:
        L.statut(statuts.INDETERMINE, "Aucun itinéraire ne relève du modèle des dépôts : il suppose un itinéraire fixé que "
                 "seule l'autonomie en vivres rend infaisable. Résultat : **non applicable** (aucun coût n'est calculé).",
                 titre="Modèle des dépôts non applicable")
    elif res["pl"]["statut"] != "optimal":
        pl = res["pl"]
        L.statut(pl["statut"], f"Modèle de stock · {pl.get('raison', pl.get('code_natif'))}")
    else:
        pl = res["pl"]
        st.markdown(f"**Trajet fixé sans attente · {' → '.join(rv['arcs'])}**")
        st.write(f"Coût minimal de livraison · {L.fr(pl['cout'], 0)} jour·km. "
                 "Le plafond de M3 compte les visites avec livraison hors origine.")
        L.md_table([dict(visite=v["index"]+1, lieu=v["noeud"], départ=v["depart"], arrivée=v["arrivee"],
                         livraison=L.fr(v["livraison"], 2), stock=L.fr(v["stock"], 2),
                         coût=L.fr(v["cout"], 2)) for v in pl["visites"]])
        L.md_table([dict(arc=a, **{"coût marginal d'un jour de besoin en plus (jour·km)": L.fr(x, 0)}) for a, x in pl["duaux_besoin"].items()])
        st.caption("Valeurs duales : de combien augmente le coût minimal si l'arc demande un jour de vivres de plus "
                   "(confirmé par différences finies). Elles disent où un jour de marche coûte le plus cher en ravitaillement.")
        L.md_table([dict(**{"dépôts autorisés (M3, grand M)": x["max_depots"]},
                         **{"coût minimal (jour·km)": L.fr(x["cout"], 0) if x["statut"] == "optimal" else x["statut"]}) for x in res["front"]])

# ------------------------------------------------------------------------------------------ 6. enregistrer la route
if mode == "neo4j" and T1["duree_min"].get("faisable") and L.exploring():
    st.caption("La sauvegarde crée une nouvelle route dans la base connectée. Le scénario précédent reste disponible.")
    if st.button("Enregistrer l'itinéraire du scénario 1 comme NetRoute dans Neo4j"):
        uid = f"{net_id}:DASH:{uuid4().hex}"
        sol = S.resoudre(djson, p1, "étiquetage", c1)
        S.enregistrer(net_id, uid, sol, {k: (str(v_) if isinstance(v_, float) and math.isinf(v_) else v_) for k, v_ in p1})
        st.success(f"Route {uid} enregistrée (NetRoute -HAS_LEG-> NetLeg) ; requête Q35 de la page Neo4j.")
