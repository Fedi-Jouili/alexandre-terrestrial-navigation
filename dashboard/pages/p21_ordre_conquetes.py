"""Étude complémentaire : l'ordre des conquêtes et le prix du détour côtier (334–330), conditionnels au modèle."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L  # noqa: E402
from dashboard.components.alexandre import COUL, carte  # noqa: E402
from dashboard.services import conquetes as S  # noqa: E402
from src.retro import conquetes as C  # noqa: E402

L.page_header("L'ordre des conquêtes et le prix du détour côtier",
              "Étude complémentaire : ce que les choix d'Alexandre ont coûté en jours de marche, de 334 à 330",
              natures=("historique", "exploratoire"),
              question="Les villes prises l'ont-elles été dans le meilleur ordre ? Que coûtait le détour par Tyr et "
                       "l'Égypte ?")
L.reading("Le modèle **ne dit pas si Alexandre a choisi les bonnes villes** : il faudrait connaître la valeur de chaque "
          "ville (richesse, position, symbole), que les sources ne donnent pas ; l'étude de testabilité du projet la "
          "classe « non identifiable ». Il mesure en revanche **ce que les choix documentés ont coûté en jours de "
          "marche**, sur le réseau géographique reconstitué (relief, fleuves, liaisons attestées), au rythme de base de "
          "30 km/j. Deux questions : (1) les villes prises étant fixées, l'ordre suivi était-il le plus court ? (2) "
          "combien de jours la campagne côtière (Tyr, Gaza, Égypte) a-t-elle ajoutés à une marche directe vers "
          "Gaugamèles ? Tous les verdicts valent sous ces hypothèses.", title="Ce que cette page mesure, et ce qu'elle ne "
          "mesure pas")


def nom(i: str) -> str:
    return C.VILLES.get(i, i)


def fr(x, nd=1):
    return L.fr(x, nd)


try:
    with st.spinner("Lecture des réseaux dans Neo4j et calcul des ordres (premier affichage : environ 15 s)…"):
        phases = {code: S.phase(code) for code in C.PHASES}
        det = S.detour()
except RuntimeError as e:
    L.unavailable("Étude de l'ordre des conquêtes", e)
    st.stop()

# ---------------------------------------------------------------------------------------------- 1. ordre
st.markdown("### 1. Les villes prises l'ont-elles été dans le meilleur ordre ?")
st.markdown("Pour chaque phase, le point de départ et le point d'arrivée sont imposés (débarquement, batailles choisies "
            "par Darius) ; on compare l'ordre documenté des villes prises à **tous les ordres possibles des mêmes "
            "villes** (énumération exacte), et, pour l'ensemble 334–330, au meilleur ordre calculé par programmation "
            "dynamique (Held et Karp).")
lignes = []
for code, r in phases.items():
    lignes.append({
        "phase": r["nom"],
        "villes (ordre documenté)": " → ".join(nom(i) for i in r["documente"]["sequence"]),
        "ordre documenté": f"{fr(r['documente']['jours'])} j",
        "meilleur ordre": f"{fr(r['optimum']['jours'])} j",
        "écart": (f"{fr(r['ecart_jours'])}\u00a0j ({fr(r['ecart_pct'])}\u00a0%)" if r["ecart_pct"] >= 0.1
                  else "<\u00a00,1\u00a0%"),                      # espaces insécables : pas de « % » orphelin
        # écart inférieur à 0,1 % : plusieurs ordres à égalité pratique, le rang seul serait trompeur
        "rang": ("—" if not r["rang"] else f"{r['rang']} sur {r['n_ordres']}" if r["ecart_pct"] >= 0.1
                 else f"{r['rang']} sur {r['n_ordres']} (à égalité)"),
        "pire ordre": f"{fr(r['pire_jours'])} j" if r["pire_jours"] else "—"})
L.md_table(lignes)
st.caption("Jours de marche au rythme de base de 30 km/j sur le réseau reconstitué ; les sièges et les séjours ne "
           "dépendent pas de l'ordre et ne sont pas comptés ici. Rang : place de l'ordre documenté parmi tous les "
           "ordres possibles, du plus court au plus long. Portée de la phase Asie Mineure : seules les villes du "
           "réseau d'épisodes sont ordonnées ; Éphèse (Arr. 1.17) et la campagne d'hiver en Lycie et en Pamphylie, "
           f"puis en Pisidie (Arr. 1.24–1.28), en sont absentes : les {fr(phases['P1']['documente']['jours'])} j ne sont pas la durée de "
           "toute la marche de 334–333.")

ens, p1 = phases["ENS"], phases["P1"]
max_ecart = max(r["ecart_pct"] for c, r in phases.items() if c != "ENS")
L.note(f"Sous les hypothèses du modèle, l'ordre suivi est **à {fr(max_ecart)} % au plus du meilleur ordre** dans chaque "
       f"phase. Sur l'ensemble 334–330, choisir librement l'ordre des {len(C.PHASES['ENS']['villes'])} villes ne ferait "
       f"gagner que **{fr(ens['ecart_jours'])} jour** de marche sur {fr(ens['documente']['jours'], 0)}. À titre de "
       f"comparaison, le pire ordre des villes d'Asie Mineure aurait demandé {fr(p1['pire_jours'], 0)} jours au lieu de "
       f"{fr(p1['documente']['jours'], 0)}. Sur le réseau reconstitué et pour les villes étudiées, le modèle ne trouve "
       f"donc **pas de gaspillage notable de marche dans l'ordre des conquêtes** (écart de {fr(max_ecart)} % au plus) ; "
       f"il ne juge pas le choix des villes elles-mêmes.", title="Verdict, conditionnel au modèle")

code = st.radio("Phase à afficher sur la carte", list(phases), format_func=lambda c: phases[c]["nom"],
                horizontal=True, key="ordre_phase")
r = phases[code]
lieux = [(f"étape {k}", f"{k} · {nom(i)}", r["episodes"][i]["lon"], r["episodes"][i]["lat"])
         for k, i in enumerate(r["documente"]["sequence"])]
traces = [("meilleur ordre (modèle)", r["optimum"]["coords"], COUL["a"], 6),
          ("ordre documenté", r["documente"]["coords"], COUL["c"], 3)]
fig_phase = carte(traces, lieux, hauteur=520, largeur_min=3, marge=0.1, nom_lieux="villes, dans l'ordre documenté")
fig_phase.update_layout(legend=dict(orientation="h", x=0, xanchor="left", y=0, yanchor="top"),  # sous la carte
                        margin=dict(b=40))
st.plotly_chart(fig_phase, width="stretch", key="ordre_carte")
st.caption(("L'ordre documenté est aussi le meilleur ordre : les deux tracés se confondent." if r["meme_ordre"] else
            "Meilleur ordre : " + " → ".join(nom(i) for i in r["optimum"]["sequence"]) + ".") + " " + r["note"])

# ---------------------------------------------------------------------------------------------- 2. détour
st.markdown("### 2. Le prix du détour côtier (333–331)")
st.markdown("Après Issos, Alexandre ne marche pas sur Babylone : il prend Tyr, Gaza et l'Égypte, puis revient par Tyr "
            "vers Gaugamèles. Le modèle compare cette campagne à la marche directe d'Issos à Gaugamèles.")
k = st.columns(4)
L.kpi(k[0], f"{fr(det['direct']['jours'])} j", f"marche directe Issos → Gaugamèles ({fr(det['direct']['km'], 0)} km)")
L.kpi(k[1], f"{fr(det['documente']['jours'])} j",
      f"marche documentée par Tyr, Gaza, Memphis ({fr(det['documente']['km'], 0)} km)")
L.kpi(k[2], f"+{fr(det['supplement_jours'])} j", "jours de marche ajoutés par le détour")
L.kpi(k[3], f"{det['mois_sieges']} mois", "de sièges documentés (Tyr 7, Gaza 2)")

g1, g2 = st.columns([1.15, 1])
with g1:
    total = det["duree_documentee_mois"] * 30
    marche, sieges = det["documente"]["jours"], det["mois_sieges"] * 30
    reste = max(total - marche - sieges, 0)
    f = go.Figure()
    f.add_trace(go.Bar(y=["marche directe<br>(modèle)"], x=[det["direct"]["jours"]], orientation="h",
                       marker_color=COUL["a"], name="marche", showlegend=False,
                       hovertemplate="marche directe : %{x:.0f} jours<extra></extra>"))
    for lib, val, coul in (("marche (modèle)", marche, COUL["a"]), ("sièges (sources)", sieges, COUL["c"]),
                           ("séjours, Siwa, attente (non modélisés)", reste, "#AAB4BE")):
        f.add_trace(go.Bar(y=["campagne côtière<br>(documentée)"], x=[val], orientation="h", name=lib,
                           marker=dict(color=coul, line=dict(color="white", width=2)),
                           text=[f"{val:.0f} j"], textposition="inside", insidetextfont=dict(color="white"),
                           hovertemplate=f"{lib} : %{{x:.0f}} jours<extra></extra>"))
    f.update_layout(barmode="stack", height=300, plot_bgcolor="white", margin=dict(t=40, b=95, l=10, r=10),
                    title=dict(text=f"Où sont passés les ≈ {det['duree_documentee_mois']} mois d'Issos à Gaugamèles ?",
                               font=dict(size=15)),
                    xaxis=dict(title="jours (mois de 30 jours)", gridcolor="#E6E9ED"),
                    legend=dict(orientation="h", y=-0.42, x=0, yanchor="top"))
    st.plotly_chart(f, width="stretch", key="detour_barres")
    st.caption(f"Durée documentée : Issos au mois de Maimaktérion 333 (Arr. 2.11) → Gaugamèles au mois de Pyanepsion 331 "
               f"(Arr. 3.15), soit ≈ {det['duree_documentee_mois']} mois (± 1 : correspondance approximative des mois "
               "attiques). Le reste est une différence arithmétique, pas un résultat du modèle.")
with g2:
    det_lieux = [("étape", nom(i), det["episodes"][i]["lon"], det["episodes"][i]["lat"])
                 for i in dict.fromkeys(C.DETOUR["documente"])]
    st.plotly_chart(carte([("campagne côtière documentée", det["documente"]["coords"], COUL["c"], 4),
                           ("marche directe (modèle)", det["direct"]["coords"], COUL["a"], 5)], det_lieux,
                          hauteur=330, largeur_min=3, marge=0.08, nom_lieux="villes et batailles",
                          largeur_px=600), width="stretch", key="detour_carte")

raison = C.EXTRAITS["raison"]
L.note(f"« {raison[2]} » ({raison[0]}). Alexandre veut d'abord priver la flotte perse de ses bases (Phénicie, "
       f"Égypte, Chypre) avant de marcher sur Babylone. Ce que le détour a rapporté selon Arrien : « "
       f"{C.EXTRAITS['flotte'][2]} », puis « {C.EXTRAITS['chypre'][2]} » ({C.EXTRAITS['flotte'][0]}).",
       title="La raison donnée par Alexandre lui-même")
L.reading(f"Sous les hypothèses du modèle, la campagne côtière a coûté **≈ {fr(det['supplement_jours'], 0)} jours de "
          f"marche** et **{det['mois_sieges']} mois de sièges** de plus qu'une marche directe vers la bataille "
          "décisive. Le modèle mesure ce **prix** ; il ne mesure pas la **valeur** de ce qui a été obtenu (une flotte, "
          "la mer, la sécurité de la Grèce), qui ne se convertit pas en jours. Le choix ne peut donc être déclaré "
          "« bon » ou « mauvais » : il est chiffré.", title="Verdict, conditionnel au modèle")

ok = S.extraits_verifies()
try:
    from dashboard.services import alexandre as AXS
    ed = AXS.oeuvres(("arrian_gutenberg", "diodorus_thayer", "curtius_thayer"))
except RuntimeError:
    ed = {}
L.source("épisodes, lieux, réseaux GEO-S1 et GEO-S2 (heures de marche), facteur de marche et durée du siège de Tyr "
         "(Curt. 4.4.19) lus dans Neo4j ; siège de Gaza : observation vérifiée (Diod. XVII.48.7). Extraits vérifiés "
         f"mot pour mot dans les textes téléchargés : {sum(ok.values())} sur {len(ok)}."
         + (" Éditions : " + " ; ".join(ed.values()) + "." if ed else ""))
L.limits("Géographie et réseau modernes reconstitués ; heures de marche des réseaux civils converties en jours d'armée "
         "(le temps des gués est rééchelonné avec la marche) ; ordre étudié sans saison ni chronologie imposée ; Siwa, "
         "les Portes persiques et le Granique sont hors réseau ; batailles et sièges imposés par l'adversaire ; aucun "
         "jugement sur la valeur des villes.", title="Limites")
st.caption(f"Calcul : plus courts chemins exacts (Dijkstra) sur {L.fr(phases['ENS']['etapes_reseau'], 0)} étapes, "
           f"puis ordres exacts (énumération, Held et Karp). Facteur de marche des réseaux : "
           f"{fr(phases['ENS']['kappa_reseau'], 2)} ; rythme de l'armée : 30 km/j (ORBIS).")
