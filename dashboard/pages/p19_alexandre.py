"""Les choix d'Alexandre face au modèle : quatre tronçons documentés, solutions (a), (b), (c) et simulateur « Et si ? ».

Chaîne : Neo4j (tronçons, étapes du réseau, solutions précalculées) → Cypher → solveur exact (programmation dynamique
sur le réseau espace-temps) → Neo4j → cette page. Aucune entrée du solveur ne vient d'un fichier.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import html  # noqa: E402

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.components.alexandre import COUL, carte as carte_base, lieux_documentes  # noqa: E402
from dashboard.services import alexandre as S  # noqa: E402
from src.retro import alexandre as A  # noqa: E402

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]
MOIS_COURT = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
LIBELLES = {
    "A1": "A1 · Pella → Sestos (printemps 334)",
    "A2": "A2 · Babylone → Suse (fin 331)",
    "A3P": "A3 · Hindou Kouch, aller (printemps 329)",
    "A3E": "A3 · Hindou Kouch, retour (fin du printemps 327)",
    "A4": "A4 · Gédrosie (automne 325)",
}
STATUTS = [("km_epoque", "attestée à l'époque"), ("km_non_datee", "attestée non datée"),
           ("km_autre", "attestée à une autre époque"), ("km_hyp", "hypothétique")]
NEIGE = dict(seuil=1.0, col=2200.0, s=0.5)
COLS_TESTES = ("A3P",)      # tronçon sur lequel la règle stricte des cols a été testée (constat i)
GLOSES = {"Curt. 7.3.22": "traduction libre : en 17 jours, l'armée franchit le Caucase"}
PRESETS = {
    "neige": dict(titre="Hindou Kouch en avril : cols fermés par la neige", code="A3P", mois=4, rythme=30,
                  fermetures=True, etapes=True, plafond=None,
                  texte="Règle stricte : un col enneigé au-dessus de 2 200 m est fermé. Par défaut, la neige ralentit "
                        "seulement la marche. Comparez la durée et le détour au tracé de référence (a)."),
    "saison": dict(titre="Hindou Kouch : partir en juin plutôt qu'en avril", code="A3P", mois=6, rythme=30,
                   fermetures=False, etapes=True, plafond=None,
                   texte="Même traversée, deux mois plus tard : sans neige, la durée minimale chute."),
    "survie": dict(titre="Babylone → Suse : la survie avant la vitesse", code="A2", mois=11, rythme=30,
                   fermetures=False, etapes=True, plafond=0.5,
                   texte="Plafond d'un demi-jour de marche en mois sec : le modèle attend les pluies et change de "
                         "route (plus longue, moins exposée). Comparez au trajet le plus rapide (a), qui marche "
                         "surtout en mois sec. Ouvrez le front de Pareto pour voir tous les compromis. L'indicateur "
                         "mesure l'aridité climatique (hors accès aux fleuves) et l'attente est sans coût : ce "
                         "préréglage illustre la méthode ε-contrainte, pas un conseil tactique."),
}

L.page_header("Les choix d'Alexandre face au modèle",
              "Toute la campagne, puis quatre tronçons documentés, comparés à l'optimum calculé par le modèle de "
              "recherche opérationnelle", natures=("historique", "exploratoire"),
              question="Alexandre a-t-il choisi le meilleur ordre des villes et le meilleur trajet, selon le modèle ?")

# où se trouve chaque phase de la campagne, pour les phrases (« 4,8 au Levant et en Égypte (333–331) »)
LIEU_PHASE = {"P1": "en Asie Mineure", "P2": "au Levant et en Égypte", "P3": "au cœur de l'Empire",
              "P4": "en Haute-Asie", "P5": "au Pendjab", "P6": "au retour"}


def _campagne() -> None:
    """Toute la campagne en résumé : ordre suivi contre meilleur ordre des mêmes villes (analyse complète sur la page
    « Toute la campagne »). Lecture Cypher des solutions précalculées."""
    from dashboard.components.alexandre import carte_campagne, traits_compares
    from dashboard.services import campagne as SC
    from src.retro import campagne as K
    try:
        lx, sol = SC.ordre(), SC.solutions(A.RYTHME_REFERENCE)
    except RuntimeError as e:
        L.unavailable("Toute la campagne", e)
        return
    traj, opt = sol[("trajectoire", "documente")], sol[("phases", "optimum")]
    lib_doc, lib = sol[("libre", "documente")], sol[("libre", "optimum")]
    p4 = sol[("P4", "optimum")]
    # phases où l'ordre suivi coûte au moins un jour de plus que le meilleur ordre, de la plus coûteuse à la moins coûteuse
    ecarts = sorted(((k, sol[(k, "optimum")].get("gap_days") or 0.0) for k in K.PHASES), key=lambda x: -x[1])
    ecarts = [(k, e) for k, e in ecarts if e >= 1]
    st.markdown("### Toute la campagne : l'ordre des villes")
    st.markdown("Les tronçons, plus bas, valident le modèle là où une source antique donne la durée. Pour toute la "
                "campagne, la question est l'**ordre des villes** : les mêmes villes, prises dans un autre ordre, "
                "auraient-elles demandé moins de marche ? Les batailles restent là où l'adversaire les a imposées.")
    k = st.columns(3)
    L.kpi(k[0], f"{L.fr(traj['days'], 0)} j",
          f"trajectoire documentée d'Ilion à Babylone, 334–323 ({L.fr(traj['km'], 0)} km, 30 km/j)")
    L.kpi(k[1], f"{L.fr(opt['days'], 0)} j", "meilleur ordre des mêmes villes, batailles imposées respectées")
    L.kpi(k[2], f"{L.fr(lib['days'], 0)} j", "meilleur ordre sans aucune contrainte (borne théorique)")
    pts = [dict(ordre=i + 1, nom=r["nom"], role=r["role"], annee=r["annee"], lon=r["lon"], lat=r["lat"],
                approximatif=r.get("approximatif")) for i, r in enumerate(lx)]
    l_doc, l_opt = traj["legs"], opt["legs"]
    traits = traits_compares(SC.troncons(tuple(dict.fromkeys([*l_doc, *l_opt]))), l_doc, l_opt)
    # le résultat écrit sur la carte, juste à l'ouest des villes de la Haute-Asie (désert du Karakoum, sans tracé),
    # seulement si l'écart compte
    etiq = []
    if p4["gap_days"] >= 1:
        haute = [r for r in lx if r["code"] in K.PHASES["P4"]["villes"]]
        ouest = min(haute, key=lambda r: r["lon"])
        etiq.append((ouest["lon"] - 0.4, (ouest["lat"] + max(r["lat"] for r in haute)) / 2,
                     f"Hindou Kouch franchi deux fois par l'ordre suivi : +{L.fr(p4['gap_days'], 1)}\u00a0j"))
    p2 = sol[("P2", "optimum")]
    if (p2.get("gap_days") or 0) >= 1:      # Levant et Égypte : sous les villes d'Égypte, dans le désert occidental
        eg = [r for r in lx if r["code"] in K.PHASES["P2"]["villes"] and r["lat"] < 32]
        etiq.append((max(r["lon"] for r in eg) + 0.3, min(r["lat"] for r in eg) - 1.9,
                     f"Levant et Égypte : +{L.fr(p2['gap_days'], 1)}\u00a0j pour l'ordre suivi"))
    st.plotly_chart(carte_campagne(pts, traits, hauteur=500, numeros=False, etiquettes=tuple(etiq)),
                    width="stretch", key="alx_campagne")
    ecart = traj["days"] - opt["days"]

    def ou_phase(k: str) -> str:
        nom, dates = K.PHASES[k]["nom"].rstrip(")").rsplit(" (", 1)
        return (f"{LIEU_PHASE.get(k, 'en ' + nom)} ({dates}"
                + (" : Hindou Kouch franchi deux fois" if k == "P4" else "") + ")")
    if ecarts and ecarts[0][1] >= 0.9 * ecart:
        ou = f", presque tout {ou_phase(ecarts[0][0])}"
    elif ecarts:
        ou = ", dont " + " et ".join(f"{L.fr(e, 1)} {ou_phase(k)}" for k, e in ecarts)
    else:
        ou = ""
    st.caption(f"Sous les hypothèses du modèle (relief continu, hors route, sans saison ni ennemi), l'ordre suivi "
               f"coûte {L.fr(ecart, 0)} jours de marche de plus que le meilleur ordre qui respecte les batailles "
               f"imposées (+{L.fr(100 * ecart / opt['days'], 1)} %){ou}. Sans aucune contrainte, l'écart pour les mêmes "
               f"villes monte à {L.fr(lib_doc['days'] - lib['days'], 0)} jours ({L.fr(lib['gap_pct'], 1)} %). "
               "Gris : chemin commun aux deux ordres ; rouge : ordre suivi, là où il diffère ; bleu : meilleur ordre, là "
               "où il diffère. Survoler un lieu pour son nom et sa date. Analyse complète, phase par phase : "
               "[toute la campagne](/ordre-conquetes).")


L.reading(
    "En haut, **toute la campagne** : l'ordre dans lequel Alexandre a pris les villes, comparé au meilleur ordre des "
    "mêmes villes. Plus bas, **quatre tronçons** dont une source antique donne la durée, avec trois solutions. "
    "**(a) Optimum physique** : le trajet le plus rapide entre les deux lieux, calculé sur le réseau (relief, "
    "fleuves, neige, mois secs). **(b) Optimum par les étapes documentées** : le même calcul, en passant "
    "obligatoirement par les lieux que la source nomme. **(c) Trajet documenté** : la durée rapportée par la source "
    "antique ; son tracé exact n'est pas connu. Le verdict vaut **sous les hypothèses du modèle** : rythme de "
    "référence de 30 km/j (Scheidel 2015), climat moderne, réseau reconstitué. Il ne juge pas les objectifs "
    "militaires ou politiques, que le modèle ignore.", title="Comment lire cette page")
_campagne()
st.markdown("### Quatre tronçons documentés : le trajet et la durée")

try:
    sc = S.scenarios()
except RuntimeError as e:
    L.unavailable("Comparaison des tronçons", e)
    st.stop()
if not sc:
    L.unavailable("Comparaison des tronçons", "aucun tronçon dans Neo4j : lancer tools/build_alexandre.py")
    st.stop()


def _reglages(code: str, mois: int, rythme=30, fermetures=A.FERMETURES_PAR_DEFAUT, etapes=True, plafond=None,
              **neige) -> None:
    """Valeurs du formulaire « Et si ? » (écrites avant la création des widgets, jamais en même temps qu'une valeur
    par défaut, pour éviter l'avertissement de Streamlit)."""
    n = {**NEIGE, **neige}
    st.session_state.update(alx_mois=mois, alx_rythme=int(rythme), alx_ferm=fermetures, alx_etapes=etapes,
                            alx_plaf_on=plafond is not None, alx_plafond=float(plafond if plafond is not None else 5.0),
                            alx_seuil=n["seuil"], alx_col=n["col"], alx_s=n["s"], alx_form_code=code)


def _preset(nom: str) -> None:
    p = PRESETS[nom]
    st.session_state["alx_code"] = p["code"]
    _reglages(p["code"], p["mois"], p["rythme"], p["fermetures"], p["etapes"], p["plafond"])
    st.session_state["alx_run"] = dict(code=p["code"], mois=p["mois"], rythme=float(p["rythme"]),
                                       fermetures=p["fermetures"], etapes=p["etapes"], plafond=p["plafond"], **NEIGE)
    st.session_state["alx_preset"] = nom


codes = list(sc)
if st.session_state.get("alx_code") not in codes:
    st.session_state["alx_code"] = codes[0]
code = st.radio("Tronçon", codes, format_func=lambda c: LIBELLES.get(c, c), horizontal=True, key="alx_code")
t = sc[code]
if st.session_state.get("alx_form_code") != code:          # nouveau tronçon : formulaire au mois documenté
    _reglages(code, t["mois"])
sols = S.solutions(code)
a, b = S.reference(code, "a", t["mois"]), S.reference(code, "b", t["mois"])
c = next((x for x in sols if x["kind"] == "c"), None)
pstar = c["rythme_explicatif"] if c else None
coords = {k: (S.geometrie(t["reseau"], tuple(x["legs"])) if x else []) for k, x in (("a", a), ("b", b))}

# ---------------------------------------------------------------------------------------------- verdict
st.markdown(f"### {html.escape(t['nom'])}")
k1, k2, k3, k4, k5 = st.columns(5)
L.kpi(k1, f"{t['jours']} j" + (f" (ou {t['jours_variante']})" if t.get("jours_variante") else ""),
      "(c) durée documentée")
L.kpi(k2, f"{a['jours']} j" if a else "aucun trajet", f"(a) optimum du modèle ({MOIS[t['mois'] - 1]}, 30 km/j)")
gap = 100 * (t["jours"] - a["jours"]) / a["jours"] if a else None
L.kpi(k3, f"{gap:+.0f} %".replace("-", "−") if gap is not None else "—", "écart de durée de (c) par rapport à (a)")
sol = S.vitesse_sol(t, a)
L.kpi(k4, f"{L.fr(sol, 1)} km/j" if sol else "non comparable", "vitesse au sol (tracé du modèle)")
L.kpi(k5, "aucun" if pstar is None else (f"≥ {pstar:.0f} km/j" if pstar >= 40 else f"≈ {pstar:.0f} km/j"),
      "rythme de base équivalent (route plate)")
st.caption(S.LEGENDE)


def verdict() -> str:
    if not a:
        return "Le modèle ne trouve aucun trajet dans l'horizon pour ce mois : aucun verdict possible."
    opt = f"l'optimum physique à 30 km/j ({a['jours']} jours, {L.fr(a['km'], 0)} km)"
    if t["jours"] == a["jours"]:
        s = [f"Sous les hypothèses du modèle, le trajet documenté ({t['jours']} jours) a **la même durée** que {opt}."]
    else:
        sens = "plus lent" if gap > 0 else "plus rapide"
        s = [f"Sous les hypothèses du modèle, le trajet documenté ({t['jours']} jours) est **{abs(gap):.0f} % {sens}** "
             f"que {opt}."]
    if b and t["distance_mesurable"]:
        dk = 100 * (b["km"] - a["km"]) / a["km"]
        noms = ", ".join(e["nom"] for e in t["etapes"])
        if abs(dk) < 5:
            s.append(f"Imposer les étapes documentées ({noms}) donne {L.fr(b['km'], 0)} km en {b['jours']} jours : "
                     f"le tracé reste presque celui de l'optimum (écart de longueur {L.fr(dk, 1)} %). **Le choix de "
                     f"la route n'explique pas l'écart de durée.**")
        else:
            s.append(f"Imposer les étapes documentées ({noms}) allonge le tracé de {L.fr(dk, 1)} % "
                     f"({L.fr(b['km'], 0)} km, {b['jours']} jours).")
    elif not t["distance_mesurable"]:
        s.append("L'arrivée est un point de région, pas une ville : la distance n'est pas comparable et le verdict "
                 "porte sur la durée et les jours de marche en mois sec.")
    else:
        s.append("La source ne nomme aucune étape intermédiaire : l'écart de tracé n'est pas mesurable.")
    if pstar is None:
        s.append("**Aucun rythme entre 6 et 40 km/j ne reproduit la durée documentée** sur l'itinéraire du modèle : "
                 "l'écart tient à des facteurs que le modèle ne représente pas (séjours, combats, ravitaillement, "
                 "pertes).")
    elif pstar >= 40:
        s.append("Il faudrait plus de 40 km/j sur l'itinéraire du modèle : le trajet réel était plus court que "
                 "celui du modèle, ou la durée rapportée ne couvre qu'une partie du trajet.")
    else:
        s.append(f"La durée documentée correspond à un **rythme de base d'environ {pstar:.0f} km/j sur route plate** "
                 f"le long de l'itinéraire optimal (références ORBIS : 30 km/j pour une troupe en marche, 20 km/j pour "
                 f"une armée chargée, 12 km/j pour un convoi lourd)"
                 + (f", soit **{L.fr(sol, 1)} km/j au sol** sur ce tracé une fois la pente, les gués et la neige pris "
                    f"en compte." if sol else "."))
    return " ".join(s)


def regle_cols() -> str:
    """Constat (i), affiché sous le verdict du tronçon qui a servi à tester la règle de neige (décision du projet)."""
    rc = S.regle_cols(code)
    if not rc or not rc["refutee"]:
        return ""
    x, d = rc["strict"], rc["defaut"]
    duree = (f"**{x['T']} j** ({L.fr(x['km'], 0)} km, dont {x['attente']} j d'attente)" if x else
             "**aucun trajet** dans l'horizon")
    return (f"</p><p><b>Règle stricte des cols testée</b> (col enneigé au-dessus de {L.fr(rc['col'], 0)} m = fermé) : "
            f"{duree} contre **{rc['rapporte']} rapportés** → **règle réfutée** (encore "
            + (f"{rc['strict_max']['T']} j" if rc["strict_max"] else "aucun trajet")
            + f" au rythme de {rc['rythme_max']:.0f} km/j). Le modèle retient donc, **par hypothèse**, une neige qui "
            f"ralentit la marche sans fermer les cols" + (f" ({d['jours']} j)." if d else "."))


L.note(verdict() + (regle_cols() if code in COLS_TESTES else ""), title="Verdict, conditionnel au modèle")
L.limits(t["reserve"].rstrip(".") + "." + (f" Variante déclarée : {t['variante']}." if t.get("variante") else "") +
         f" Saison retenue : {t['saison']}.", title="Réserves propres à ce tronçon")
try:
    obs = S.observations(code)
except RuntimeError:
    obs = []
if obs:     # une référence par extrait (Neo4j : TravelObservation → Source), avec l'œuvre et sa traduction
    L.source(" ; ".join(f"{o['citation']} ({o['auteur']}) : « {o['extrait']} »"
                        + (f" [{GLOSES[o['citation']]}]" if o["citation"] in GLOSES else "") for o in obs)
             + ". Éditions : " + " ; ".join(dict.fromkeys(f"{o['auteur']}, {o['oeuvre']}" for o in obs))
             + ". Extraits vérifiés mot pour mot dans les textes téléchargés.")
else:
    L.source(f"{t['citation']} : « {t['extrait']} » (extrait vérifié mot pour mot dans le texte téléchargé).")


# ---------------------------------------------------------------------------------------------- carte
def carte(traces: list, hauteur: int = 520) -> go.Figure:
    return carte_base(traces, lieux_documentes(t), hauteur=hauteur)


traces = [("(a) optimum physique", coords["a"], COUL["a"], 6)]
if b:
    traces.append(("(b) par les étapes documentées", coords["b"], COUL["b"], 3))
st.plotly_chart(carte(traces), width="stretch", key="alx_carte")
L.source("itinéraires calculés à partir de Neo4j (GEO_STEP, GeoSegment) ; lieux Pleiades ; relief GMTED2010, côtes "
         "et fleuves Natural Earth. Les tracés (a) et (b) sont des simulations du modèle, pas des routes attestées.")


def ligne(nom, x, jours_doc=None):
    if x is None:
        return {"solution": nom, "durée (j)": jours_doc, "distance (km)": "non documentée", "jours secs": "—",
                "attente (j)": "—", **{lib: "—" for _, lib in STATUTS}}
    tot = sum(x[k] or 0 for k, _ in STATUTS) or 1
    return {"solution": nom, "durée (j)": x["jours"], "distance (km)": L.fr(x["km"], 0),
            "jours secs": L.fr(x["secs"], 1), "attente (j)": x["attente"],
            **{lib: L.pct((x[k] or 0) / tot, 0) for k, lib in STATUTS}}


st.markdown("#### Comparaison des solutions")
L.md_table(([ligne("(a) optimum physique", a)] if a else []) +
           ([ligne("(b) par les étapes documentées", b)] if b else []) +
           [ligne("(c) trajet documenté", None, t["jours"])])
st.caption("Jours secs : jours de marche pendant un mois sec au sens de Bagnouls et Gaussen (précipitations < 2 × "
           "température, climat moderne). Attente : jours passés à attendre un meilleur moment pour repartir. Quatre "
           "dernières colonnes : part de la longueur du trajet selon le statut historique des liaisons.")

# ---------------------------------------------------------------------------------------------- graphiques
LEGENDE_HAUT = dict(orientation="h", x=0, xanchor="left", y=1.0, yanchor="bottom", font=dict(size=12))


def ligne_doc() -> go.Scatter:
    """Entrée de légende de la durée documentée (ligne tiretée tracée par add_hline)."""
    return go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=COUL["c"], width=2, dash="dash"),
                      name=f"(c) durée documentée : {t['jours']} j", hoverinfo="skip")


def effet_saison(ma: list) -> str:
    """Phrase de lecture tirée des solutions (a) mois par mois : ce que la saison change, et ce qu'elle ne change pas."""
    def ecart(vals, nd, unite):
        lo, hi = min(vals), max(vals)
        n = lambda v: L.fr(v, 0 if round(v, nd) == int(round(v, nd)) else nd)  # noqa: E731   (17 et non 17,0)
        return None if round(lo, nd) == round(hi, nd) else f"de {n(lo)} à {n(hi)} {unite}"
    jours = [x["jours"] for x in ma]
    km = ecart([x["km"] for x in ma], 0, "km")
    secs = ecart([x["secs"] or 0 for x in ma], 1, "jours secs")
    att = ecart([x["attente"] or 0 for x in ma], 0, "jours d'attente")
    change = [c for c in (f"l'itinéraire ({km})" if km else None, f"l'exposition aux mois secs ({secs})" if secs else None,
                          f"l'attente ({att})" if att else None) if c]
    liste = (", ".join(change[:-1]) + " et " if len(change) > 1 else "") + (change[-1] if change else "")
    if min(jours) == max(jours):
        tete = f"**Sur ce tronçon, la durée minimale est la même quel que soit le mois de départ : {jours[0]} jours.**"
        if change:
            return (f"{tete} La saison change {liste}, mais pas le nombre de jours de marche (compté en jours entiers).")
        return f"{tete} Ni l'itinéraire, ni l'exposition aux mois secs, ni l'attente ne changent avec la saison."
    def quand(j):                  # mois de départ donnant j jours : « de mai à décembre » ou « en janvier, mars »
        m = [x["mois"] for x in ma if x["jours"] == j]
        if len(m) == 1:
            return f"départ en {MOIS[m[0] - 1]}"
        suite = m == list(range(m[0], m[-1] + 1))
        return (f"départ de {MOIS[m[0] - 1]} à {MOIS[m[-1] - 1]}" if suite else
                "départ en " + ", ".join(MOIS[k - 1] for k in m))
    txt = (f"**La durée minimale varie de {min(jours)} jours ({quand(min(jours))}) à {max(jours)} jours "
           f"({quand(max(jours))}).**")
    return txt + (f" La saison change aussi {liste}." if change else "")


g1, g2 = st.columns(2)
with g1:
    ma = sorted((x for x in sols if x["kind"] == "a" and x["rythme"] == A.RYTHME_REFERENCE), key=lambda x: x["mois"])
    f = go.Figure()
    f.add_trace(go.Scatter(x=[x["mois"] for x in ma], y=[x["jours"] for x in ma], mode="lines+markers",
                           name="(a) optimum du modèle", line=dict(color=COUL["a"], width=2), marker=dict(size=8),
                           customdata=[[MOIS[x["mois"] - 1], L.fr(x["km"], 0), L.fr(x["secs"] or 0, 1),
                                        x["attente"] or 0] for x in ma],
                           hovertemplate="départ en %{customdata[0]} : <b>%{y} jours</b><br>%{customdata[1]} km · "
                                         "%{customdata[2]} jours secs · attente %{customdata[3]} j<extra></extra>"))
    f.add_hline(y=t["jours"], line=dict(color=COUL["c"], width=2, dash="dash"))
    f.add_trace(ligne_doc())
    f.add_vline(x=t["mois"], line=dict(color=theme.GRIS, width=1, dash="dot"))
    f.update_layout(title=dict(text="Durée minimale selon le mois de départ (30 km/j)", font=dict(size=15)),
                    height=360, margin=dict(t=80, b=40, l=50, r=10), plot_bgcolor="white", legend=LEGENDE_HAUT,
                    xaxis=dict(title="mois de départ (pointillé : mois documenté)", tickvals=list(range(1, 13)),
                               ticktext=MOIS_COURT, range=[0.5, 12.5], gridcolor="#E6E9ED"),
                    yaxis=dict(title="jours", rangemode="tozero", gridcolor="#E6E9ED"))
    st.plotly_chart(f, width="stretch", key="alx_mois_graph")
    st.caption("Lecture : effet de la saison (neige, mois secs) sur le trajet le plus rapide. Un mois sans point : "
               "aucun trajet possible dans l'horizon du tronçon. Survoler un point : distance, jours secs, attente.")
    if ma:
        st.markdown(effet_saison(ma))
with g2:
    pr = sorted((x for x in sols if x["kind"] == "a" and x["mois"] == t["mois"]), key=lambda x: x["rythme"])
    noms = {12: "convoi lourd", 20: "armée chargée", 30: "troupe en marche"}
    f = go.Figure(go.Bar(x=[f"{x['rythme']:.0f} km/j<br>{noms.get(int(x['rythme']), '')}" for x in pr],
                         y=[x["jours"] for x in pr], marker_color=COUL["a"], width=0.5, name="(a) optimum du modèle",
                         text=[f"{x['jours']} j" for x in pr], textposition="inside", insidetextanchor="end",
                         textfont=dict(color="white"),          # dans la barre : ne croise pas la ligne (c)
                         hovertemplate="%{x} : %{y} jours<extra></extra>"))
    f.add_hline(y=t["jours"], line=dict(color=COUL["c"], width=2, dash="dash"))
    f.add_trace(ligne_doc())
    f.update_layout(title=dict(text=f"Durée de l'optimum selon le rythme ({MOIS[t['mois'] - 1]})", font=dict(size=15)),
                    height=360, margin=dict(t=80, b=40, l=50, r=10), plot_bgcolor="white", legend=LEGENDE_HAUT,
                    xaxis=dict(title="rythme de marche sur route plate (références ORBIS)"),
                    yaxis=dict(title="jours", rangemode="tozero", gridcolor="#E6E9ED"))
    st.plotly_chart(f, width="stretch", key="alx_rythme_graph")
    st.caption("Lecture : le rythme change la durée, pas le tracé. C'est pourquoi le verdict sépare l'écart de tracé "
               "(géométrie) de l'écart de durée (rythme).")

# ---------------------------------------------------------------------------------------------- simulateur
st.markdown("---")
st.markdown("### Simulateur « Et si ? »")
st.markdown("Changez les conditions puis cliquez sur **Lancer la simulation** : le modèle reprend le tronçon "
            "(données en cache, lues initialement dans Neo4j), recalcule l'optimum et le trace en **violet** à côté de la solution de référence. Les trois "
            "boutons ci-dessous chargent un scénario prêt à l'emploi.")
for col, (nom, p) in zip(st.columns(3), PRESETS.items()):
    col.button(p["titre"], key=f"alx_p_{nom}", on_click=_preset, args=(nom,), width="stretch", help=p["texte"])

# Réglages hors formulaire : le curseur ε doit se griser dès que le plafond est désactivé (un formulaire ne réagit
# qu'à l'envoi). Le calcul ne part toujours qu'au clic sur « Lancer la simulation ».
if not t["etapes"]:
    st.session_state["alx_etapes"] = False          # aucune étape documentée : interrupteur affiché désactivé
with st.container(border=True):
    f1, f2 = st.columns(2)
    f1.select_slider("Mois de départ", options=list(range(1, 13)), format_func=lambda m: MOIS[m - 1], key="alx_mois")
    f2.select_slider("Rythme de marche sur route plate (km/j ; références ORBIS : 12, 20 et 30 ; autres valeurs : "
                     "paliers intermédiaires)", options=[12, 15, 18, 20, 22, 25, 28, 30], key="alx_rythme")
    f3, f4, f5 = st.columns(3)
    f3.toggle("Fermeture stricte des cols enneigés", key="alx_ferm",
              help="Désactivé (règle par défaut) : la neige ralentit la marche mais les cols restent ouverts. "
                   "Activé : un col enneigé situé au-dessus de l'altitude de fermeture est infranchissable.")
    f4.toggle("Imposer les étapes documentées" if t["etapes"] else "Aucune étape documentée sur ce tronçon",
              key="alx_etapes", disabled=not t["etapes"],
              help="Seul A1 a des étapes intermédiaires documentées (Arrien 1.11).")
    f5.toggle("Plafonner les jours de marche en mois sec", key="alx_plaf_on",
              help="Critère de survie : approvisionnement en eau plus difficile en mois sec.")
    st.select_slider("Plafond ε : jours de marche en mois sec, au plus", options=[k / 2 for k in range(121)],
                     format_func=lambda v: L.fr(v, 1), key="alx_plafond",
                     disabled=not st.session_state.get("alx_plaf_on"),
                     help="Actif seulement si « Plafonner les jours de marche en mois sec » est activé.")
    with st.expander("Réglages avancés de la neige"):
        e1, e2, e3 = st.columns(3)
        e1.select_slider("Seuil de neige (mm/j d'équivalent en eau)", options=[0.5, 1.0, 2.0],
                         format_func=lambda v: L.fr(v, 1), key="alx_seuil")
        e2.select_slider("Altitude de fermeture d'un col (m)", options=[1800.0, 2200.0, 2600.0],
                         format_func=lambda v: L.fr(v, 0), key="alx_col")
        e3.select_slider("Vitesse sous la neige (fraction de la vitesse normale)", options=[0.3, 0.5, 0.7],
                         format_func=lambda v: L.fr(v, 1), key="alx_s")
    if st.button("Lancer la simulation", type="primary", key="alx_lancer"):
        ss = st.session_state
        ss["alx_run"] = dict(code=code, mois=ss["alx_mois"], rythme=float(ss["alx_rythme"]), fermetures=ss["alx_ferm"],
                             etapes=ss["alx_etapes"], plafond=ss["alx_plafond"] if ss["alx_plaf_on"] else None,
                             seuil=ss["alx_seuil"], col=ss["alx_col"], s=ss["alx_s"])
        ss.pop("alx_preset", None)

st.caption("Deux critères : la durée et les jours de marche en mois sec. Le modèle calcule le front de Pareto exact "
           "(tous les compromis non dominés), puis retient le trajet le plus rapide qui respecte le plafond ε "
           "(méthode ε-contrainte). Une somme pondérée des deux critères ne trouverait que les compromis « supportés » "
           "et en manquerait certains ; le plafond parcourt tout le front. L'attente est gratuite : le modèle peut "
           "retarder le départ jusqu'à une saison moins sèche.")

run = st.session_state.get("alx_run")
if run and run["code"] == code:
    with st.spinner("Lecture du tronçon dans Neo4j et calcul de l'optimum…"):
        r = S.et_si(**run)
    avec_etapes = run["etapes"] and r["b"] is not None
    x = r["b"] if avec_etapes else r["a"]
    choix = x["choix"] if x else None
    base, nom_base = (b, "(b) référence") if avec_etapes else (a, "(a) référence")
    if st.session_state.get("alx_preset"):
        st.info(PRESETS[st.session_state["alx_preset"]]["texte"])
    if not choix:
        st.warning("Aucun trajet ne respecte ces conditions dans l'horizon du tronçon (plafond trop bas, cols fermés "
                   "ou réseau coupé). Ce résultat vaut pour ce réseau et ces réglages.")
    else:
        ref_xy = coords["b"] if avec_etapes else coords["a"]
        st.plotly_chart(carte([(nom_base + f" ({MOIS[t['mois'] - 1]}, 30 km/j)", ref_xy,
                                COUL["b"] if avec_etapes else COUL["a"], 6),
                               ("Et si ?", choix["coords"], COUL["w"], 3)], hauteur=470),
                        width="stretch", key="alx_carte_etsi")
        legs_ref = set((base or {}).get("legs") or [])
        modif = 1 - len(legs_ref & set(choix["arcs"])) / max(1, len(legs_ref | set(choix["arcs"])))
        d1, d2, d3, d4 = st.columns(4)
        if base:
            L.kpi(d1, f"{choix['T']} j ({choix['T'] - base['jours']:+d})".replace("-", "−"),
                  "durée (écart à la référence)")
            L.kpi(d2, f"{L.fr(choix['km'], 0)} km ({choix['km'] - base['km']:+.0f})".replace("-", "−"),
                  "distance (écart à la référence)")
            L.kpi(d3, f"{L.fr(choix['E'] / 100, 1)} j ({choix['E'] / 100 - base['secs']:+.1f})"
                  .replace("-", "−").replace(".", ","), "jours de marche en mois sec (écart)")
            L.kpi(d4, f"{choix['attente']} j · {L.pct(modif, 0)}", "attente · part des étapes changées")
        else:
            L.kpi(d1, f"{choix['T']} j", "durée")
            L.kpi(d2, f"{L.fr(choix['km'], 0)} km", "distance")
            L.kpi(d3, f"{L.fr(choix['E'] / 100, 1)} j", "jours de marche en mois sec")
            L.kpi(d4, f"{choix['attente']} j", "attente")
        sup = A.supportes(x["front"])
        if len(sup) > 2 and not all(sup):
            st.info(f"**{sum(sup)} compromis sur {len(sup)}** de ce front sont « supportés » : une somme pondérée de la "
                    f"durée et des jours secs ne trouverait qu'eux. Les {len(sup) - sum(sup)} autres ne sont atteints que "
                    "par le plafond ε (méthode ε-contrainte).")
        with st.expander(f"Front de Pareto de cette simulation : {len(x['front'])} compromis durée × jours secs"):
            L.md_table([{"durée (j)": p["T"], "jours secs": L.fr(p["E"] / 100, 1), "attente (j)": p["attente"],
                         "distance (km)": L.fr(p["km"], 0),
                         "Supporté (somme pondérée)": "oui" if su else "non",
                         "retenu": "oui" if (p["T"], p["E"]) == (choix["T"], choix["E"]) else ""}
                        for p, su in zip(x["front"], sup)])
        L.source(f"calcul direct : données du tronçon en cache (lues initialement dans Neo4j) ; solveur "
                 f"{'< 0,01' if r['calcul_s'] < 0.01 else L.fr(r['calcul_s'], 2)} s, {r['arcs']} étapes ; départ en {MOIS[run['mois'] - 1]}, {run['rythme']:.0f} km/j, fermeture "
                 f"stricte {'oui' if run['fermetures'] else 'non'}, plafond "
                 f"{'aucun' if run['plafond'] is None else L.fr(run['plafond'], 1) + ' j'}.")
elif run:
    st.caption("La dernière simulation concerne un autre tronçon : relancez-la ici.")

st.markdown("---")
st.markdown("**Pour aller plus loin** : [toute la campagne, phase par phase, et le prix du détour côtier]"
            "(/ordre-conquetes). Dans quel ordre fallait-il prendre les villes pour marcher le moins ? Que coûtait la "
            "campagne par Tyr et l'Égypte ?")
