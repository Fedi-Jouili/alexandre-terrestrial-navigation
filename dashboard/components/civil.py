"""Comparateur de simulations civiles et couches cartographiques indépendantes."""
from __future__ import annotations

from html import escape
import gzip
import json
from pathlib import Path
import base64

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.services import graph
from dashboard.components.preuve_civile import afficher_preuve
from dashboard.services.provenance_civile import Q_ETAPES
from src.graphs import civil
from src.graphs.temps_civil import bilan
from src.geonet.modele import STATUTS
from src.logistics.model import MOIS_FR
from src.maps import carte_historique as fond, fond_relief

ROOT = Path(__file__).resolve().parents[2]
CONF = ROOT / "results/geo/confirmatoire"
NOMS = {"S1": "Sardes → Suse", "S2": "Suse → Persépolis", "S3": "Éphèse → Sardes",
        "X1": "Hécatompylos ? → Alexandrie d’Arie · exploratoire"}
CLASSES = ("Période compatible", "Non datée", "Postérieure", "Antérieure ou mixte", "Hypothétique")
COULEURS = ("#075B42", "#785218", "#7B4396", "#5B6778", "#B85432")
OPTIONS = ("Relief", "Épisodes d’Alexandre", "Lieux Pleiades", "Neige POWER", *CLASSES, "Parcours A", "Parcours B")


def categorie(lien):
    statut = lien["statut_liaison"]
    if statut == STATUTS[2]:
        return CLASSES[3] if "A" in lien["code_periode"] else CLASSES[2]
    return CLASSES[4] if statut == STATUTS[3] else CLASSES[STATUTS.index(statut)]


@st.cache_data(show_spinner=False, max_entries=4)
def contexte(code, version):
    with gzip.open(CONF/code/"reseau.json.gz", "rt", encoding="utf-8") as f:
        r = json.load(f)
    lignes = {k: [] for k in CLASSES}
    for x in r["liens"][::2]:
        lignes[categorie(x)].append(x["coords"])
    lieux = [(x["lon"], x["lat"], x["nom"]) for x in r["noeuds"] if x["type"] == "lieu"]
    return lignes, lieux


@st.cache_data(show_spinner=False)
def horaires_reference():
    path = ROOT / "dashboard" / "horaires_reference.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def horaire_reference(code, p, gel):
    ref = horaires_reference().get(code, {})
    if ref.get("gel") == gel and gel:
        return bilan(p, ref["etapes"], 7)
    return None


def enregistre(code, mois):
    d = CONF / code
    r = json.loads((d/"resultats.json").read_text(encoding="utf-8"))
    traces = json.loads((d/"itineraires.geojson").read_text(encoding="utf-8"))["features"]
    data = r["base"]["mois"][str(mois)]
    points = []
    for i, p in enumerate(data["points"]):
        f = next(f for f in traces if f["properties"]["mois"] == mois and f["properties"]["rang"] == i)
        if f["properties"]["T"] != p["T"] or f["properties"]["E_jours"] != p["E"]/100:
            raise ValueError("les chiffres et les tracés divergent")
        points.append(dict(**p, horaire=horaire_reference(code, p, r["gel"]), coords=f["geometry"]["coordinates"], composition=p["km_par_statut"]))
    return dict(code=code, mois=mois, points=points, choix=points[0] if points else None, dijkstra=data["plus_tot"],
                statut="optimal" if points else "infaisable", col=2200, facteur=0.5, seuil=1, budget=None,
                param=r, arcs=r["base"]["arcs_apres_elagage"], calcul=data["secondes_pd"])


def carte(vues, historiques, afficher):
    f = go.Figure()
    layers = []
    cadre = [xy for v in vues if v["choix"] for xy in v["choix"]["coords"]]
    replis = []
    def points(items, label, color, size=7):
        if items:
            lon, lat, nom = zip(*items)
            f.add_trace(go.Scattermap(lon=lon, lat=lat, text=nom, mode="markers", name=label,
                                     marker=dict(size=size, color=color), hovertemplate="%{text}<extra></extra>"))
    if "Épisodes d’Alexandre" in afficher:
        points([(e["lon"], e["lat"], e["libelle"]) for e in historiques["evenements"]
                if e["lat"] is not None and e["lon"] is not None], "Contexte historique", "#4D2462", 11)
    for code in dict.fromkeys(v["code"] for v in vues):
        path = CONF/code/"reseau.json.gz"
        if not path.exists():
            continue
        lines, lieux = contexte(code, path.stat().st_mtime_ns)
        replis.extend((a,b) for a,b,_ in lieux)
        for i, k in enumerate(CLASSES):
            if k not in afficher or not lines[k]:
                continue
            style = dict(width=1.7)
            if i:
                style["dash"] = [[3, 2], [2, 2], [4, 1], [1, 3]][i-1]
            layers.append(dict(sourcetype="geojson", type="line", below="traces", color=COULEURS[i],
                               line=style, opacity=0.76, source={"type": "MultiLineString", "coordinates": lines[k]}))
        if "Lieux Pleiades" in afficher:
            points(lieux, code + " · lieux", "#384858", 6)
    if "Neige POWER" in afficher:
        df = pd.read_parquet(ROOT/"Data/processed/geo/climat_power_grille.parquet")
        df = df[(df.variable == "PRECSNOLAND") & (df.mois == vues[0]["mois"])].dropna(subset=["valeur"])
        points([(x.lon, x.lat, f"{x.valeur:.2f} mm/j") for x in df.itertuples()], "Neige · mois A", "#226FA4", 12)
    for tag, color, width, v in zip("AB", ["#034DBC", "#C33321"], [7, 3], vues):
        p = v["choix"]
        if not p or "Parcours "+tag not in afficher:
            continue
        lon, lat = zip(*p["coords"])
        f.add_trace(go.Scattermap(lon=lon, lat=lat, name=tag+" · "+v["code"], mode="lines",
                                  line=dict(width=width, color=color), hoverinfo="name"))
        noms = NOMS[v["code"]].split(" · ")[0].split(" → ")
        points([(lon[i], lat[i], noms[i]) for i in (0, -1)], " → ".join(noms)+" · "+tag, color, 13)
    view = fond.cadrage(cadre or replis, largeur_min=1.4, marge=.14)
    if "Relief" in afficher:
        # fond haute résolution rendu pour la zone visible (le zoom de la carte montre ≈ 1,6 fois le cadre)
        haute = fond_relief.couche(fond_relief.elargir(view["bounds"], 1.8), 1150, "couleur", opacite=0.92)
        img = None if haute else fond.fond_image("relief_couleur")
        if img and len({v["code"] for v in vues}) == 1:
            path = CONF/vues[0]["code"]/"relief.jpg"
            if path.exists():
                img = dict(source="data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode(),
                           coordinates=json.loads(path.with_suffix(".json").read_text(encoding="utf-8")))
        if haute:
            layers.insert(0, haute)
        elif img:
            layers.insert(0, dict(sourcetype="image", type="raster", below="traces",
                                  source=img["source"], coordinates=img["coordinates"], opacity=0.87))
    if not cadre and not f.data:
        st.caption("Aucun parcours faisable à afficher.")
    if not f.data:
        f.add_trace(go.Scattermap(lon=[], lat=[], showlegend=False))
    f.update_layout(map=dict(style="white-bg", layers=layers, center=view["center"], zoom=view["zoom"]-0.66),
                    height=468, margin=dict(t=0,b=0,l=0,r=0), legend=dict(orientation="h", y=-.01))
    return f


MOTIFS = {
    "graphe": "Aucun chemin dans le graphe d’étapes. La couverture documentaire est incomplète.",
    "budget": "Le budget sec exclut les solutions trouvées dans l’horizon.",
    "calendrier": "Aucune marche admissible avec ces dates, fermetures et horizon.",
}


def resume_choix(tag, v):
    """Distinguer l'arrivée minimale sans plafond du témoin effectivement admissible."""
    p = v["choix"]
    plafond = "libre" if v["budget"] is None else f"{v['budget']:.2f} j"
    lignes = [f"{tag} · {v['code']} · {NOMS[v['code']]} · {MOIS_FR[v['mois']-1]}",
              f"Horizon {v['param']['horizon']} j · plafond sec {plafond}"]
    if not p:
        return lignes + [MOTIFS[v.get("motif", "graphe" if v["code"]=="S2" else "calendrier")]]
    if (p["T"] > v["param"]["horizon"] or v["budget"] is not None and p["E"]/100 > v["budget"]
            or v["dijkstra"] != v["points"][0]["T"]):
        raise ValueError("Le témoin et les bornes sont incohérents.")
    lignes.extend([f"Arrivée {p['T']} j · exposition {p['E']/100:.2f} j · attente {p['attente']} j",
                   f"{len(p['arcs'])} étapes · {p['km']:.1f} km · {len(v['points'])} option(s) efficaces",
                   f"Arrivée minimale sans plafond sec, vérifiée par Dijkstra, {v['dijkstra']} j"])
    return lignes


def tableau(caption, colonnes, lignes, *, largeur_min=0):
    """Table HTML native, nommée et défilable au clavier, y compris sur petit écran."""
    if not lignes:
        return
    def cellule(x):
        return escape(str(x))
    titre = cellule(caption)
    entete = ''.join(f'<th scope="col">{cellule(x)}</th>' for x in colonnes)
    contenu = ''.join('<tr>'+''.join(f'<td>{cellule(x)}</td>' for x in r)+'</tr>' for r in lignes)
    st.html(f'<div role="region" aria-label="{titre}" tabindex="0" style="overflow:auto;max-height:21rem">'
            f'<table style="width:100%;min-width:{int(largeur_min)}rem;border-collapse:separate;border-spacing:.55rem .35rem">'
            f'<caption style="caption-side:top;text-align:left;font-weight:600">{titre}</caption>'
            f'<thead><tr>{entete}</tr></thead><tbody>{contenu}</tbody></table></div>')


def comparaison_accessible(vues):
    st.markdown("#### Choix et vérification")
    for tag, v, col in zip("AB", vues, st.columns(2)):
        with col:
            titre, *details = resume_choix(tag, v)
            st.markdown(f"**{titre}**")
            st.markdown("  \n".join(details))
    st.caption("Le calcul respecte le calendrier, les fermetures au départ et le plafond sec choisi. "
               "L’attente compte dans le temps, sans exposition. Les stocks d’eau et de vivres sont hors modèle. "
               "Le climat moderne et les liaisons hypothétiques laissent la praticabilité réelle inconnue.")
    with st.expander("Lire les parcours et les fronts sans la carte"):
        options, etapes, coords = [], [], []
        for tag,v in zip("AB",vues):
            for i,x in enumerate(v["points"],1):
                options.append((tag,i,x["T"],f"{x['E']/100:.2f}",x["attente"],f"{x['km']:.1f}",
                                "Oui" if x == v["choix"] else ""))
            p = v["choix"]
            if p:
                etapes.extend((tag,i,k,t) for i,(k,t) in enumerate(zip(p["arcs"],p["departs"],strict=True),1))
                coords.extend((tag,i,x,y) for i,(x,y) in enumerate(p["coords"],1))
                tableau(f"{tag} · Composition du parcours", ("Statut de la liaison", "Kilomètres"),
                        [(k,f"{x:.2f}") for k,x in p["composition"].items()])
        tableau("Compromis de durée et d’exposition", ("Trajet","Rang","Durée (j)","Exposition (j)",
                "Attente (j)","km","Choix"), options)
        tableau("Étapes retenues dans l’ordre", ("Trajet","Ordre","Étape","Départ (j)"), etapes)
        if coords:
            tableau("Extrémités des tracés", ("Trajet","Position","Longitude","Latitude"),
                    [r for i,r in enumerate(coords) if r[1]==1 or i==len(coords)-1 or coords[i+1][0]!=r[0]])
            st.download_button("Télécharger les coordonnées ordonnées des deux tracés",
                pd.DataFrame(coords,columns=["trajet","position","longitude","latitude"]).to_csv(index=False).encode("utf-8-sig"),
                "traces_civils.csv",mime="text/csv",on_click="ignore")
        if not options:
            st.info("Aucun point à présenter pour ces réglages.")


def nommer_figures():
    # Les titres et les sélecteurs sont constants. Aucun contenu issu du formulaire dans ce script.
    st.html("""<script>
    (() => {
      const labels = {carte_civile: 'Carte des trajets civils A et B', pareto_civil: 'Fronts de durée et exposition'};
      let essais = 0;
      const nommer = () => {
        let n = 0;
        for (const [key, label] of Object.entries(labels)) {
          const zone = document.querySelector('.st-key-zone_' + key + ' .js-plotly-plot');
          if (zone) {
            zone.setAttribute('role', 'group');
            zone.setAttribute('aria-label', label);
            n++;
          }
        }
        if (n < 2 && ++essais < 40) setTimeout(nommer, 250);
      };
      nommer();
    })();
    </script>""", unsafe_allow_javascript=True)


def afficher(h):
    st.subheader("Trajets de caravane : durée et exposition au climat sec")
    st.caption("Simulations de caravane dans l’espace d’Alexandre. Les sources motivent les extrémités. "
               "Le climat est moderne et la proximité des fleuves ne renseigne pas la disponibilité d’eau.")
    st.caption("Les jours de marche sont arrondis par étape. Sept heures servent de conversion et ne constituent "
               "pas un plafond journalier garanti. La neige est évaluée au départ de chaque étape.")
    with st.expander("Portée des scénarios et validation"):
        st.write("S1 et S3 ne satisfont pas le test général de non-redondance H2. En juillet, les distances rapides "
                 "s’écartent des intervalles textuels de −55,7 km sur S1 et de +4,3 km sur S3. S3 prend cinq jours "
                 "nominaux contre trois dans la source. S1 avait déjà servi au pilote.")
        st.write("Sur S2 les groupes de 55 et 93 sommets restent séparés. Sur X1, à vitesse hors route réduite "
                 "à 0,6, la limite de 20 jours pour joindre une halte adjacente coupe le graphe. Les 1 064 routes "
                 "AWMC de l’emprise sont à l’ouest ou au centre. Une lacune à l’est ne démontre aucune absence de route.")
    if not (CONF/"S3/resultats.json").exists():
        st.info("Calculs civils en attente. Voir le protocole géographique.")
        return
    with st.form("comparaison_civile"):
        params = []
        for i, col in enumerate(st.columns(2)):
            with col:
                tag = "AB"[i]
                c = st.selectbox("Trajet "+tag, civil.CODES, index=2, key="trajet"+tag,
                                 format_func=lambda k: k+" · "+NOMS[k])
                a, b = st.columns(2)
                m = a.selectbox("Départ "+tag, civil.MOIS, index=i*2, format_func=lambda j: MOIS_FR[j-1])
                z = b.selectbox("Col fermé dès (m) · "+tag, [1800, 2200, 2600], index=1)
                a, b = st.columns(2)
                s = a.selectbox("Vitesse sous neige · "+tag, [0.3, 0.5, 0.7], index=1)
                e = b.number_input("Plafond sec (j) · "+tag, min_value=0., value=None, step=0.01, placeholder="Sans plafond")
                params.append((c, m, z, 1, s, e))
        lancer = st.form_submit_button("Calculer A et B depuis Neo4j", type="primary")
    if lancer:
        st.session_state.pop("civil_calc", None)
        g = graph.client()
        if g is None:
            st.error("Neo4j indisponible. Aucun nouveau calcul.")
        else:
            try:
                with st.spinner("Lecture Cypher, calcul des fronts et contrôle de l’arrivée…"):
                    st.session_state["civil_calc"] = [civil.resoudre(g, *arg) for arg in params]
            except Exception as exc:
                st.error(f"Comparaison non conclue ({type(exc).__name__}). Vérifier l’import civil.")
    vues = st.session_state.get("civil_calc")
    if vues is not None and any((v["code"],v["mois"],v["col"],v["seuil"],v["facteur"],v["budget"]) != t for v,t in zip(vues, params)):
        st.info("Les résultats ci-dessous conservent les paramètres du dernier calcul.")
    if vues is None:
        st.info("Résultats enregistrés du solveur · S3 en janvier et juillet. Le bouton lance une nouvelle comparaison.")
        vues = [enregistre("S3", m) for m in (1, 7)]
    else:
        st.success("Dernier calcul direct · Neo4j → Cypher → programmation dynamique et Dijkstra")
    comparaison_accessible(vues)
    afficher_preuve(vues, tableau)
    aff = st.multiselect("Couches cartographiques", OPTIONS, default=["Relief", "Lieux Pleiades", "Parcours A", "Parcours B"])
    with st.container(key="zone_carte_civile"):
        st.plotly_chart(carte(vues, h, aff), width="stretch", key="carte_civile")
    st.markdown("  ·  ".join(f'<span style="color:{col}">● {lab}</span>'
                             for col, lab in zip(COULEURS, CLASSES)), unsafe_allow_html=True)
    st.caption("Bleu A · rouge B. Un filet bleu autour du rouge signale une superposition. "
               "Les tirets distinguent les statuts des liaisons. Période compatible signifie un recouvrement "
               "chronologique possible. Relief moderne GMTED2010 / Natural Earth, AWMC/Barrington, Pleiades et NASA POWER.")
    f = go.Figure()
    for i, col in enumerate(st.columns(2)):
        v = vues[i]
        p = v["choix"]
        with col:
            st.markdown(f"**{'AB'[i]} · {v['code']} · {NOMS[v['code']]} · {MOIS_FR[v['mois']-1]}**")
            st.caption(f"Seuil {v['col']:g} m · neige ≥ {v['seuil']:g} mm/j · vitesse × {v['facteur']:g} · "
                       f"plafond sec {str(v['budget'])+' j' if v['budget'] is not None else 'libre'}")
            if p:
                a,b = st.columns(2)
                a.metric("Durée nominale", f"{p['T']} j")
                b.metric("Exposition", f"{p['E']/100:.2f} j")
                part = 100*p["composition"]["hypothétique"]/max(.001, sum(p["composition"].values()))
                st.write(f"{p['km']:,.1f} km · {p['attente']} j d’attente · {part:.1f} % hypothétiques")
                h = p.get("horaire") or horaire_reference(v["code"], p, v["param"].get("gel"))
                if h:
                    st.caption(f"Hors neige et attente · {h['heures']:.2f} h de marche pour {h['capacite']:.0f} h "
                               f"nominales · écart {h['ecart']:+.2f} h · {h['depassements']} étape(s) au-dessus "
                               f"du budget. Un plafond strict par étape donnerait {h['plafond_etapes']} jours "
                               "de marche sur ce tracé, avant réoptimisation.")
                else:
                    st.caption("Détail horaire indisponible pour cette version du réseau.")
            else:
                motif = v.get("motif", "graphe" if v["code"] == "S2" else "calendrier")
                st.warning(MOTIFS[motif])
                st.caption("Cette conclusion ne démontre aucune impossibilité physique.")
            st.caption(f"{v['arcs']:,} étapes dirigées · PD {v['calcul']:.3f} s · arrivée minimale sans plafond "
                       f"{str(v['dijkstra'])+' j' if v['dijkstra'] is not None else 'impossible'}")
            f.add_trace(go.Scatter(x=[x["T"] for x in v["points"]], y=[x["E"]/100 for x in v["points"]],
                                   name="AB"[i]+" · "+v["code"], mode="lines+markers",
                                   line_color=["#034DBC", "#C33321"][i], marker_size=12-4*i))
    a, b = [v["choix"] for v in vues]
    if a and b and vues[0]["code"] == vues[1]["code"]:
        st.write(f"Écart B − A sur le même trajet · {b['T']-a['T']:+d} j · {(b['E']-a['E'])/100:+.2f} j exposés "
                 f"· {b['km']-a['km']:+.1f} km")
    f.update_layout(title="Fronts de Pareto · chaque point est un itinéraire calculé", height=310,
                    xaxis_title="Durée totale (j)", yaxis_title="Marche en mois sec (j)", margin=dict(t=55,b=5))
    with st.container(key="zone_pareto_civil"):
        st.plotly_chart(f, width="stretch", key="pareto_civil")
    nommer_figures()
    st.caption("Lecture vers le bas et la gauche. Une solution isolée ne révèle aucun compromis. "
               "L’attente n’expose pas. Le plafond sélectionne l’arrivée la plus rapide admissible.")
    with st.expander("Provenance des étapes, paramètres et requêtes Cypher"):
        st.write("Marche 7 h/j · facteur de caravane 0,75 · N1 · 3 h par entrée en maille fluviale. "
                 "Sec si P < 2T, normales WorldClim 1970–2000. Neige POWER 2001–2025. "
                 "Les variantes interactives restent exploratoires.")
        for tag,v in zip("AB", vues):
            if v["choix"]:
                st.write(tag, " · ", v["choix"]["composition"])
                st.dataframe(pd.DataFrame({"étape": v["choix"]["arcs"], "départ (j)": v["choix"]["departs"]}))
                if "segments" in v["choix"]:
                    st.dataframe([{k:x[k] for k in ("source","statut","periode","trace","km","alt")}
                                  for x in v["choix"]["segments"]], hide_index=True)
        for q in (civil.Q_PARAM, civil.Q_ARCS, civil.Q_ARCS_INDEX, civil.Q_GEOMETRIE, Q_ETAPES):
            st.code(q, language="cypher")
