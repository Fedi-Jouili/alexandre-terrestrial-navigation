"""Toute la campagne (334–323) : meilleur ordre des villes et meilleur chemin, conditionnels au modèle ; prix du détour
côtier (333–331). Chaîne : Neo4j → Cypher → solveur exact → Neo4j → cette page ; aucune entrée lue dans un fichier."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L  # noqa: E402
from dashboard.components.alexandre import COUL, carte, carte_campagne, cle_troncon, traits_compares  # noqa: E402
from dashboard.services import campagne as SC, conquetes as S  # noqa: E402
from src.logistics import unites as U  # noqa: E402
from src.retro import campagne as K, conquetes as C  # noqa: E402

L.page_header("Toute la campagne : le meilleur ordre des villes",
              "D'Ilion (334) à Babylone (323) : l'ordre suivi par Alexandre comparé au meilleur ordre des mêmes "
              "villes, sur le relief de toute la campagne",
              natures=("historique", "exploratoire"),
              question="Dans quel ordre fallait-il prendre les villes pour marcher le moins, et combien de jours "
                       "l'ordre suivi a-t-il coûté ?")
L.reading("Le modèle **ne dit pas si Alexandre a choisi les bonnes villes** : il faudrait connaître la valeur de chaque "
          "ville (richesse, position, symbole), que les sources ne donnent pas. Il prend les lieux de la campagne tels "
          "que les sources les nomment, de la traversée de l'Hellespont au retour à Babylone, et cherche **l'ordre qui "
          "demande le moins de jours de marche**. Entre deux lieux, le chemin est le plus rapide sur le relief (pente, "
          "grands fleuves à passer à gué, mers infranchissables), hors route, sans saison ni armée ennemie. Les sièges "
          "et les séjours ne dépendent pas de l'ordre : ils ne sont pas comptés. Tous les verdicts valent **sous ces "
          "hypothèses**.", title="Ce que cette page mesure, et ce qu'elle ne mesure pas")


def fr(x, nd=1):
    return L.fr(x, nd)


def jours(x):
    return f"{fr(x, 0)}\u00a0j"


cle = st.selectbox("Unité en marche", list(U.UNITES), format_func=U.libelle, key="unite21",
                   help="Rythme de base sur terrain plat ; la pente, les gués et l'absence de route ralentissent la "
                        "marche réelle. Sources : " + " ; ".join(f"{U.UNITES[k][0]} : {U.source(k)}" for k in U.UNITES))
rythme = U.rythme(cle)
if cle == "cavalerie":
    st.caption("Marche forcée exceptionnelle : un plafond pour la cavalerie seule, pas un rythme tenable sur toute une "
               "campagne ni pour une armée qui assiège des villes.")

try:
    with st.spinner("Lecture de la campagne dans Neo4j…"):
        lieux = SC.ordre()
        sol = SC.solutions(rythme)
        par = SC.parametres()
except RuntimeError as e:
    L.unavailable("Étude de toute la campagne", e)
    st.stop()

NOM = {r["code"]: r["nom"] for r in lieux}
POUR_CARTE = [dict(ordre=k + 1, nom=r["nom"], role=r["role"], annee=r["annee"], lon=r["lon"], lat=r["lat"],
                   approximatif=r.get("approximatif")) for k, r in enumerate(lieux)]
# ordre libre : batailles et Hyphase retirés ; Ecbatane y redevient une ville comme les autres
POUR_CARTE_LIBRE = [dict(l, role="ville" if l["role"] == "poursuite" else l["role"]) for l in POUR_CARTE
                    if l["role"] not in ("bataille", "demi-tour")]


def suite(codes) -> str:
    return " → ".join(NOM[c].split(" (")[0] for c in codes)


def factorielle(n: int) -> str:
    """n! en notation scientifique française, exposant en exposant typographique (25! ≈ 1,6 × 10²⁵)."""
    import math
    m, e = f"{math.factorial(n):.1e}".split("e")
    return f"{m.replace('.', ',')} × 10{str(int(e)).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))}"


traj, opt_ph = sol[("trajectoire", "documente")], sol[("phases", "optimum")]
lib_doc, lib_opt = sol[("libre", "documente")], sol[("libre", "optimum")]
PH = {k: (sol[(k, "documente")], sol[(k, "optimum")]) for k in K.PHASES}
egaux = [k for k, (d, o) in PH.items() if d["days"] - o["days"] <= max(0.001 * o["days"], 1e-9)]
# une phase à une seule ville n'a qu'un ordre possible : elle ne compte pas dans le verdict sur l'ordre
variables = [k for k, (d, _) in PH.items() if d["orders"] > 1]
uniques = [k for k in PH if k not in variables]
egaux_v = [k for k in egaux if k in variables]

# ---------------------------------------------------------------------------------------------- 1. pourquoi
st.markdown("### 1. Pourquoi l'optimum était calculé tronçon par tronçon")
st.markdown(
    "- **Les tronçons valident le modèle.** Comparer un trajet réel à l'optimum exige une durée donnée par une source "
    "antique (20 jours de Pella à Sestos, 16 jours pour franchir l'Hindou Kouch, 60 jours en Gédrosie). Ces durées "
    "n'existent que pour quelques tronçons : la page « Les choix d'Alexandre » les compare un par un.\n"
    "- **Les villes étant prises dans un ordre donné, découper ne perd rien.** Le meilleur chemin de toute la campagne "
    "est alors exactement la suite des meilleurs chemins d'une ville à la suivante (principe d'optimalité de Bellman : "
    "les durées s'ajoutent, la saison est fixée).\n"
    f"- **La vraie question d'ensemble est l'ordre des villes.** Pour les {len(K.LIBRE['villes'])} villes de la "
    f"campagne, il existe environ {factorielle(len(K.LIBRE['villes']))} ordres possibles : c'est un problème de "
    "voyageur de commerce, résolu ici exactement. Il fallait aussi un modèle de déplacement qui couvre toute la "
    "campagne : les réseaux de lieux attestés s'arrêtent à Ecbatane ; le relief continu va de la mer Égée à l'Indus.")

# ---------------------------------------------------------------------------------------------- 2. vue d'ensemble
st.markdown("### 2. Toute la campagne : l'ordre suivi et le meilleur ordre")
st.markdown("Les **bornes imposées** restent à leur rang : les batailles, dont l'adversaire a choisi le lieu (Issos, "
            "Gaugamèles, l'Hydaspe), Ecbatane, où Darius s'est replié, et l'Hyphase, où l'armée a refusé d'aller plus "
            "loin. **Entre deux bornes, l'ordre des villes est libre.**")
k = st.columns(4)
L.kpi(k[0], jours(traj["days"]), f"trajectoire documentée, villes et batailles dans l'ordre suivi ({fr(traj['km'], 0)} km)")
L.kpi(k[1], jours(opt_ph["days"]), f"meilleur ordre, bornes imposées respectées ({fr(opt_ph['km'], 0)} km)")
L.kpi(k[2], f"+{fr(traj['days'] - opt_ph['days'], 0)}\u00a0j",
      f"de marche pour l'ordre suivi, par rapport au meilleur ordre (+{fr(100 * (traj['days'] - opt_ph['days']) / opt_ph['days'], 1)} %)")
L.kpi(k[3], f"{len(egaux_v)} sur {len(variables)}",
      "phases où l'ordre pouvait varier et où l'ordre suivi est le meilleur (à 0,1 % près)")

vues = ["Toute la campagne", *[f"{c} · {ph['nom']}" for c, ph in K.PHASES.items()]]
lien = st.query_params.get("phase")                     # lien direct vers une phase : ?phase=P4
vue = st.radio("Cadrage de la carte", vues, horizontal=True, key="vue21",
               index=1 + list(K.PHASES).index(lien) if lien in K.PHASES else 0)
if vue == vues[0]:
    lx = POUR_CARTE
    t_doc, t_opt = traj["legs"], opt_ph["legs"]
    noms = False
else:
    code = vue.split(" · ")[0]
    ph = K.PHASES[code]
    i0, i1 = K.ORDRE_DOCUMENTE.index(ph["debut"]), K.ORDRE_DOCUMENTE.index(ph["fin"])
    lx = POUR_CARTE[i0:i1 + 1]
    t_doc, t_opt = PH[code][0]["legs"], PH[code][1]["legs"]
    noms = True
def categories(l_doc, l_opt, noms=None) -> list:
    """Chemin commun, ordre suivi et meilleur ordre, tracés séparément (corridors lus dans Neo4j)."""
    seg = SC.troncons(tuple(dict.fromkeys([*l_doc, *l_opt])))
    return traits_compares(seg, l_doc, l_opt, *([noms] if noms else []))


def lecture(codes) -> str:
    """Phrase de lecture tirée des solutions : où les deux ordres se séparent, et ce que cela coûte."""
    ecarts = []
    for c in codes:
        d, o = PH[c]
        if {cle_troncon(g) for g in d["legs"]} == {cle_troncon(g) for g in o["legs"]}:
            continue
        e, nom = d["days"] - o["days"], K.PHASES[c]["nom"]
        ecarts.append(f"**{nom}** : deux ordres presque équivalents (écart de {fr(e, 2)}\u00a0j)" if c in egaux else
                      f"**{nom}** : l'ordre suivi demande **{fr(e, 1)}\u00a0j** de plus que le meilleur")
    if not ecarts:
        return "Sur cette vue, l'ordre suivi par Alexandre et le meilleur ordre empruntent exactement le même chemin."
    return ("Les deux ordres suivent le même chemin (trait gris), sauf là où les traits rouge et bleu se séparent. "
            + " ; ".join(ecarts) + ".")


codes_vue = list(K.PHASES) if vue == vues[0] else [vue.split(" · ")[0]]
L.reading(lecture(codes_vue), title="Où les deux ordres diffèrent")
fig = carte_campagne(lx, categories(t_doc, t_opt), hauteur=560 if noms else 600, noms=noms)
st.plotly_chart(fig, width="stretch", key="campagne_carte")
st.caption("Traits : chemins les plus rapides du modèle entre deux lieux consécutifs, pas des routes attestées. Gris : "
           "tronçons communs aux deux ordres ; rouge : tronçons de l'ordre suivi que le meilleur ordre n'emprunte pas ; "
           "bleu : l'inverse (un trait rouge dans un trait bleu : les deux ordres longent la même vallée entre des "
           "lieux différents). Numéros : rang dans l'ordre suivi (Babylone porte deux rangs : prise en 331, retour en "
           "323). Choisir une phase dans « Cadrage de la carte » pour l'agrandir avec les noms.")
with st.expander("Les lieux numérotés de la carte", expanded=False):
    cols = st.columns(3)
    par_col = -(-len(lx) // 3)
    for j, col in enumerate(cols):
        col.markdown("\n".join(
            f"{x['ordre']}. {x['nom'].split(' (')[0]} ({x['annee']})"
            + (" · *borne imposée*" if x["role"] in ("bataille", "poursuite", "demi-tour") else "")
            for x in lx[j * par_col:(j + 1) * par_col]))

# ---------------------------------------------------------------------------------------------- 3. phases
st.markdown("### 3. Phase par phase")
lignes = []
for c, (d, o) in PH.items():
    ph = K.PHASES[c]
    ecart = d["days"] - o["days"]
    lignes.append({
        "phase": f"{c} · {ph['nom']}",
        "de → à (bornes)": f"{NOM[ph['debut']].split(' (')[0]} → {NOM[ph['fin']].split(' (')[0]}",
        "villes, dans l'ordre suivi": suite(ph["villes"]) or "—",
        "ordre suivi": jours(d["days"]),
        "meilleur ordre": jours(o["days"]),
        "écart": ("—" if c in egaux else f"{fr(ecart, 1)}\u00a0j ({fr(100 * ecart / o['days'], 1)}\u00a0%)"),
        "rang de l'ordre suivi": (f"{d['rank']} sur {L.fr(d['orders'], 0)}" + (" (à égalité)" if c in egaux and
                                                                              d["rank"] > 1 else "")),
        "pire ordre": jours(o["worst_days"])})
L.md_table(lignes)
st.caption(f"Jours de marche au rythme de base de {fr(rythme, 0)} km/j ; sièges et séjours non comptés. Rang : place de "
           "l'ordre suivi parmi tous les ordres possibles des mêmes villes (énumération exacte), du plus court au plus "
           "long ; un écart inférieur à 0,1 % est une égalité pratique.")
diff = [c for c in PH if c not in egaux]
for c in diff:
    d, o = PH[c]
    st.markdown(f"**{c} · {K.PHASES[c]['nom']}.** Ordre suivi : {suite(d['sequence'][1:-1])}. "
                f"Meilleur ordre : {suite(o['sequence'][1:-1])}.")
p4d, p4o = PH["P4"]
p2d, p2o = PH["P2"]
seule = (f" ({' et '.join(K.PHASES[c]['nom'].split(' (')[0] for c in uniques)} : une seule ville, donc un seul "
         "ordre possible)") if uniques else ""
L.note(f"Sous les hypothèses du modèle, l'ordre suivi est le meilleur, ou à moins de 0,1 % du meilleur, dans "
       f"**{len(egaux_v)} des {len(variables)} phases où l'ordre pouvait varier**{seule}. "
       + (f"**Haute-Asie (330–326)** : {jours(p4d['days'])} de marche contre {jours(p4o['days'])} pour le "
          f"meilleur ordre (rang {p4d['rank']} sur {L.fr(p4d['orders'], 0)} ordres possibles). Le meilleur ordre prend "
          "Bactres, Maracanda et Cyropolis avant de franchir l'Hindou Kouch vers l'Inde : il ne le franchit qu'une "
          "fois, quand l'ordre suivi le franchit deux fois (vers le nord en 329, vers le sud en 327). Le modèle ignore "
          "pourquoi : la poursuite de Bessus en Bactriane et le soulèvement de la Sogdiane, que raconte Arrien (livres "
          "III et IV), n'y figurent pas. " if "P4" in diff else "")
       + (f"**Levant et Égypte (333–331)** : {jours(p2d['days'])} contre {jours(p2o['days'])} (rang {p2d['rank']} sur "
          f"{L.fr(p2d['orders'], 0)}). Le meilleur ordre ({suite(p2o['sequence'][1:-1])}) ne voit pas d'adversaire : "
          "Gaza, qui refuse d'ouvrir ses portes sur la route de l'Égypte (Arr. 2.25) et résiste deux mois (Diod. "
          "17.48), n'y est qu'une ville comme une autre." if "P2" in diff else ""),
       title="Verdict, conditionnel au modèle")

# ---------------------------------------------------------------------------------------------- 4. ordre libre
st.markdown("### 4. Sans aucune contrainte : la borne théorique")
gain = lib_doc["days"] - lib_opt["days"]
st.markdown(f"Retirons toute contrainte : ni bataille imposée, ni chronologie. Restent les "
            f"{len(K.LIBRE['villes'])} villes, le départ (Ilion) et l'arrivée (Babylone, 323). Le meilleur ordre, "
            f"**prouvé optimal**, demande **{jours(lib_opt['days'])}** de marche, contre **{jours(lib_doc['days'])}** "
            f"pour les mêmes villes dans l'ordre suivi : **{fr(gain, 0)} jours de moins ({fr(lib_opt['gap_pct'], 1)} "
            "%)**.")
inv = lib_opt.get("reverse_loop_days")
g1, g2 = st.columns([1.35, 1])
with g1:
    st.plotly_chart(carte_campagne(POUR_CARTE_LIBRE, categories(
        lib_doc["legs"], lib_opt["legs"], ("ordre suivi des mêmes villes, là où il diffère",
                                           "meilleur ordre sans contrainte, là où il diffère")), hauteur=520),
        width="stretch", key="libre_carte")
    st.caption("Batailles et Hyphase retirés : ici, rien n'est imposé. Gris : tronçons communs ; rouge : ordre suivi ; "
               "bleu : meilleur ordre sans contrainte. Numéros : rang dans l'ordre documenté.")
with g2:
    puces = ["**Une grande boucle.** Le meilleur ordre traverse l'Asie Mineure, le Levant et l'Égypte, puis parcourt "
             "une seule boucle qui relie la Perse, l'Inde, la Bactriane et la Médie avant de revenir à Babylone."]
    if inv:
        puces.append(f"**Le sens de la boucle est indifférent.** Parcourue dans l'autre sens, elle demande "
                     f"{fr(inv - lib_opt['days'], 1)}\u00a0jour de plus : le sens suivi par Alexandre (le nord-est "
                     "d'abord, le retour par la Gédrosie) n'est pas en cause.")
    puces += ["**Une seule traversée de l'Hindou Kouch**, comme dans le meilleur ordre de la phase P4 ; l'ordre suivi "
              "la fait deux fois.",
              "**Un passage par le sud, l'autre par le nord.** La boucle relie Suse et Persépolis par le sud, Hérat et "
              "Ecbatane par le nord, sans aller-retour entre les deux. Alexandre, lui, monte de Persépolis à Ecbatane "
              "en 330 pour y poursuivre Darius : une borne imposée, que l'ordre libre ignore."]
    st.markdown("\n".join(f"- {p}" for p in puces))
with st.expander("Les deux ordres, ville par ville"):
    doc_v = [c for c in lib_doc["sequence"]]
    opt_v = list(lib_opt["sequence"])
    n = max(len(doc_v), len(opt_v))
    L.md_table([{"rang": i + 1, "ordre suivi": NOM[doc_v[i]] if i < len(doc_v) else "",
                 "meilleur ordre sans contrainte": NOM[opt_v[i]] if i < len(opt_v) else ""} for i in range(n)])
    st.caption("L'ordre suivi passe deux fois par Babylone (prise en 331, retour en 323) ; le meilleur ordre n'y passe "
               "qu'à la fin.")
L.note(f"Sans aucune contrainte, l'ordre suivi des mêmes villes coûte **{fr(gain, 0)} jours de marche** de plus que le "
       f"meilleur ordre ({fr(lib_opt['gap_pct'], 1)} %). Cette borne ignore tout ce qui a dicté l'ordre réel : Darius "
       "à vaincre, les trésors de Suse et de Persépolis, les révoltes, les saisons, le ravitaillement. Le modèle chiffre "
       "le **prix** de ces choix ; il n'en juge pas la **valeur**.", title="Verdict, conditionnel au modèle")

# ---------------------------------------------------------------------------------------------- 5. détour
st.markdown("### 5. Le prix du détour côtier (333–331)")
st.markdown("Après Issos, Alexandre ne marche pas sur Babylone : il prend Tyr, Gaza et l'Égypte, puis revient par Tyr "
            "vers Gaugamèles. Le modèle compare cette campagne à la marche directe d'Issos à Gaugamèles, sur le réseau "
            "de lieux et de routes attestés de l'ouest. Alexandrie et Siwa n'appartiennent pas à ce réseau : elles "
            "ne sont comptées que sur le relief continu, plus haut.")
try:
    with st.spinner("Lecture du réseau de l'ouest dans Neo4j (premier affichage : environ 15 s)…"):
        det = S.detour()
except RuntimeError as e:
    L.unavailable("Prix du détour côtier", e)
    det = None


def nom_ep(i: str) -> str:
    return C.VILLES.get(i, i)


if det:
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
                        title=dict(text=f"Où sont passés les ≈ {det['duree_documentee_mois']} mois d'Issos à "
                                        "Gaugamèles ?", font=dict(size=15)),
                        xaxis=dict(title="jours (mois de 30 jours)", gridcolor="#E6E9ED"),
                        legend=dict(orientation="h", y=-0.42, x=0, yanchor="top"))
        st.plotly_chart(f, width="stretch", key="detour_barres")
        st.caption(f"Durée documentée : Issos au mois de Maimaktérion 333 (Arr. 2.11) → Gaugamèles au mois de Pyanepsion "
                   f"331 (Arr. 3.15), soit ≈ {det['duree_documentee_mois']} mois (± 1 : correspondance approximative des "
                   "mois attiques). Le reste est une différence arithmétique, pas un résultat du modèle.")
    with g2:
        det_lieux = [("étape", nom_ep(i), det["episodes"][i]["lon"], det["episodes"][i]["lat"])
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
    L.reading(f"Sous les hypothèses du modèle, la campagne côtière a coûté **≈ {fr(det['supplement_jours'], 0)} jours "
              f"de marche** et **{det['mois_sieges']} mois de sièges** de plus qu'une marche directe vers la bataille "
              "décisive. Le modèle mesure ce **prix** ; il ne mesure pas la **valeur** de ce qui a été obtenu (une "
              "flotte, la mer, la sécurité de la Grèce), qui ne se convertit pas en jours. Le choix ne peut donc être "
              "déclaré « bon » ou « mauvais » : il est chiffré.", title="Verdict, conditionnel au modèle")

# ---------------------------------------------------------------------------------------------- 6. contrôles
with st.expander("Contrôles : exactitude du solveur, résolution du relief, accord avec les autres modèles"):
    st.markdown(f"**Exactitude.** Ordre libre : programme linéaire en nombres entiers (PuLP et HiGHS, écart "
                f"d'optimalité nul), {lib_opt.get('cuts', 0)} coupes d'élimination des sous-tours ajoutées en "
                f"{lib_opt.get('solves', 0)} résolutions ; aucune amélioration locale possible ensuite (déplacer une "
                "ville, en échanger deux, inverser un segment). Phases : énumération de tous les ordres. Les tests "
                "automatiques du projet vérifient que le solveur retrouve l'optimum de la force brute et de la "
                "programmation dynamique de Held et Karp sur des instances aléatoires.")
    if par.get("check_pairs"):
        st.markdown("**Résolution du relief.** Mêmes paires, mailles de 1′ (≈ 1,85 km) contre 2′ (≈ 3,7 km) :")
        # écart calculé sur les durées non arrondies (stocké par tools/build_campagne.py), comme le chiffre clé
        ecarts_res = par.get("check_gap_pct") or [100 * (b - a) / a for a, b in zip(par["check_days_1min"],
                                                                                    par["check_days_2min"])]
        L.md_table([{"paire": p, "mailles de 1′": f"{fr(a, 1)} j", "mailles de 2′": f"{fr(b, 1)} j",
                     "écart": f"{fr(e + 0.0, 1)} %"}       # + 0.0 : pas de « −0,0 »
                    for p, a, b, e in zip(par["check_pairs"], par["check_days_1min"], par["check_days_2min"],
                                          ecarts_res)])
    if par.get("desert_phase_rank"):
        memes = all(par["desert_phase_same_optimum"])
        s30 = SC.solutions(30.0)                                          # le test est fait à 30 km/j
        traj30 = s30[("trajectoire", "documente")]
        ref = {c: (s30[(c, "documente")]["rank"], s30[(c, "optimum")].get("gap_days") or 0.0) for c in K.PHASES}
        des = dict(zip(K.PHASES, zip(par["desert_phase_rank"], par["desert_phase_gap_days"])))
        changes = [c for c in K.PHASES if des[c][0] != ref[c][0] or abs(des[c][1] - ref[c][1]) >= 0.5]
        libre_ref = s30[("libre", "optimum")]["gap_pct"]
        libre_des = 100 * (par["desert_free_documented_days"] - par["desert_free_optimum_days"]) / par["desert_free_optimum_days"]
        st.markdown(f"**Déserts.** Le modèle ne voit que le relief : certains tracés traversent le désert de Syrie ou le "
                    f"Dasht-e Kavir, qu'une armée contournait faute d'eau. Test de sensibilité : vitesse × "
                    f"{fr(par['desert_factor'], 1)} dans les déserts de Natural Earth (le facteur de la neige). La "
                    f"trajectoire documentée passe de {jours(traj30['days'])} à {jours(par['desert_trajectory_days'])} "
                    f"au rythme de 30 km/j ; "
                    + ("**le meilleur ordre de chaque phase ne change pas**" if memes else
                       "le meilleur ordre change dans au moins une phase")
                    + (" ; " + " ; ".join(f"{K.PHASES[c]['nom'].split(' (')[0]} : rang {ref[c][0]} → {des[c][0]}, "
                                          f"écart {fr(ref[c][1], 1)} → {fr(des[c][1], 1)} j" for c in changes)
                       if changes else ", ni le rang de l'ordre suivi")
                    + f". Sans contrainte, l'écart est de {fr(libre_des, 1)} % (contre {fr(libre_ref, 1)} %). "
                    + ("Le verdict ne dépend donc pas des déserts ; seules les durées absolues en dépendent."
                       if memes and not changes else
                       "Le meilleur ordre ne dépend pas des déserts ; l'ampleur de certains écarts, si." if memes else
                       "Le verdict dépend donc en partie des déserts."))
        if rythme != 30.0:
            st.caption("Ce test est calculé au rythme de référence de 30 km/j.")
    try:
        ct = SC.controle_troncons()
    except RuntimeError:
        ct = []
    if ct:
        st.markdown("**Accord avec les réseaux des tronçons** (optimum (a) de la page « Les choix d'Alexandre », "
                    "30 km/j, un mois sans neige) :")
        noms_t = {"A2": "Babylone → Suse", "A3E": "Drapsaka → Alexandrie du Caucase", "A4": "Ora → Pura"}
        L.md_table([{"tronçon": f"{r['troncon']} · {noms_t.get(r['troncon'], '')}",
                     "réseau du tronçon": f"{L.jours(r['jours_reseau'])} j, {fr(r['km_reseau'], 0)} km",
                     "relief continu": f"{fr(r['jours_relief'], 1)} j, {fr(r['km_relief'], 0)} km"} for r in ct])
        st.caption("Le réseau du tronçon compte des étapes en jours entiers ; le relief continu compte aussi le gué du "
                   "Tigre entre Babylone et Suse.")
    if det:
        try:
            ouest = {c: S.phase(c) for c in ("P1", "P2", "P3")}
            st.markdown("**Même verdict sur le réseau de lieux et de routes attestés de l'ouest** (334–330, routes du "
                        "Barrington Atlas comprises) :")
            L.md_table([{"phase": r["nom"], "ordre suivi": f"{fr(r['documente']['jours'])} j",
                         "meilleur ordre": f"{fr(r['optimum']['jours'])} j",
                         "rang": f"{r['rang']} sur {r['n_ordres']}" if r["rang"] else "—"} for r in ouest.values()])
        except RuntimeError:
            pass

L.source(f"lieux et épisodes, ordre documenté, corridors du relief continu ({L.fr(par.get('cells', 0), 0)} mailles de "
         f"{fr(par.get('cell_arcmin', 2), 0)}′, relief GMTED2010, eau Natural Earth), solutions et contrôles lus dans "
         "Neo4j ; lieux nommés par Arrien vérifiés mot pour mot dans la traduction téléchargée (Arr. 3.1 à 7.8) ; "
         "rythmes : ORBIS (Scheidel 2015) et Plutarque, Alex. 42.")
L.limits("Relief et fleuves modernes ; marche hors route partout (aucune route datée de l'époque n'est numérisée à "
         "l'est) ; ni eau, ni désert (testés à part : le meilleur ordre de chaque phase n'en dépend pas), ni saison, ni "
         "neige, ni ennemi, ni ravitaillement ; sièges, séjours et marches secondaires (Lycie, Sogdiane) hors "
         "comparaison ; ordre des premières visites : les retours (de Siwa à Memphis, puis à Tyr) ne sont pas comptés ; "
         "Malles, l'Hyphase et Pura sont des points de peuple, de fleuve ou de "
         "région, Patala et Artacoana des identifications débattues ; la descente de l'Indus, en partie par bateau, est "
         "comptée à pied ; aucun jugement sur la valeur des villes.", title="Limites")
