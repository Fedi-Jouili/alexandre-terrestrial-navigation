"""Dériver le tableau des résultats, les cartes et les figures à partir des calculs civils."""
from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LightSource, LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
from PIL import Image
from scipy.ndimage import map_coordinates

from src.geonet import relief as R
from src.graphs.civil import CODES, MOIS
from src.maps.carte_historique import merc_deg, lat_de_merc_deg

D = ROOT/"results/geo/confirmatoire"
FIG = ROOT/"results/final/figures"
NUIT, OCRE, VERT, ROUGE = "#142C3D", "#B68B46", "#166456", "#AD4435"
PALETTE = LinearSegmentedColormap.from_list("relief_ro", ["#b3d3bc", "#dee4bd", "#f4dda7", "#deb387", "#b49378", "#faf7ea"])
plt.rcParams.update({"font.size": 10, "text.color": NUIT, "axes.labelcolor": NUIT, "axes.titleweight":"bold",
                     "axes.spines.top":False, "axes.spines.right":False, "axes.titlecolor":NUIT,
                     "axes.edgecolor":"#ACB9BD", "xtick.color":NUIT, "ytick.color":NUIT})


def lire(code):
    return json.loads((D/code/"resultats.json").read_text(encoding="utf-8"))


def fond(code):
    with gzip.open(D/code/"reseau.json.gz", "rt", encoding="utf-8") as h:
        o,e,s,n = json.load(h)["emprise"]
    cadre = tuple(f(x*60)/60 for f,x in zip((np.floor,np.ceil,np.floor,np.ceil), (o,e,s,n)))
    g = R.grille(*cadre)
    z = g["z"]
    masque = R.masques(cadre)
    # Éclairage du MNT exprimé en mètres. Reprojection sur les ordonnées de Web Mercator.
    rgb = LightSource(azdeg=315, altdeg=44).shade(z, cmap=PALETTE, vmin=0, vmax=3500, dx=1500,
                                                dy=1850, vert_exag=5, blend_mode="soft")[:,:,:3]
    rgb[~masque["terre"]] = (.67,.82,.88)
    rgb[masque["fleuve"]] = (.37,.64,.77)
    o,e,s,n = cadre
    ordonnees = np.linspace(merc_deg(n),merc_deg(s),int((merc_deg(n)-merc_deg(s))*60),endpoint=False)
    j = (n-np.array([lat_de_merc_deg(x-(1/120)) for x in ordonnees]))*60 - .5
    ij = np.broadcast_arrays(j[:,None], np.arange(z.shape[1])[None,:])
    image = np.stack([map_coordinates(channel, ij, order=1, mode="nearest") for channel in rgb.transpose(2,0,1)],axis=-1)
    Image.fromarray((image.clip(0,1)*255).astype("uint8")).save(D/code/"relief.jpg", quality=92)
    (D/code/"relief.json").write_text(json.dumps([[o,n],[e,n],[e,s],[o,s]]), encoding="utf-8")
    R.masques.cache_clear()
    R.grille.cache_clear()


def carte(ax, code, mois=7):
    r = lire(code)
    features = json.loads((D/code/"itineraires.geojson").read_text(encoding="utf-8"))["features"]
    f = [x for x in features if x["properties"]["mois"]==mois]
    img = plt.imread(D/code/"relief.jpg")
    (o,n),_,(e,s),_ = json.loads((D/code/"relief.json").read_text(encoding="utf-8"))
    ax.imshow(img, extent=(o,e,merc_deg(s),merc_deg(n)), interpolation="bilinear")
    ax.set_title(code + "   " + r["nom"], loc="left", pad=10)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}° E"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{lat_de_merc_deg(v):.1f}° N"))
    ax.tick_params(labelsize=8)
    if not f:
        ax.text(.5,.5,"Aucun itinéraire admissible", ha="center", transform=ax.transAxes, bbox=dict(fc="white"))
        return
    for i, feature in enumerate([f[0],f[-1]] if len(f)>1 else f):
        xy = np.asarray(feature["geometry"]["coordinates"])
        x,y = xy[:,0], np.array([merc_deg(lat) for lat in xy[:,1]])
        p = feature["properties"]
        col = (NUIT,ROUGE)[i]
        ax.plot(x,y,lw=2.6-i,color=col,ls=["-","--"][i],
                label=f"{p['T']} j  ·  {p['E_jours']:.2f} j exposés")
        if i==0:
            ax.set_xlim(x.min()-.13*np.ptp(x),x.max()+.13*np.ptp(x))
            dy = max(.36*np.ptp(x), .7*np.ptp(y))
            ax.set_ylim((y.min()+y.max())/2-dy,(y.min()+y.max())/2+dy)
            ax.scatter(x[[0,-1]], y[[0,-1]], color=ROUGE, edgecolor="white", zorder=4, s=47)
            for k, label in zip((0,-1),r["nom"].split(" → ")):
                ax.annotate(label,(x[k],y[k]),xytext=((-12,-18) if code=="S3" and k==-1 else (0,9)),textcoords="offset points",ha="center",
                            size=9,weight="bold",bbox=dict(boxstyle="round,pad=.15", fc="#fffdf4",ec="none",alpha=.9))
    ax.legend(loc="lower center",fontsize=8,framealpha=.95)


def tables(codes):
    rows = []
    for code in codes:
        r = lire(code)
        for run in [r["base"], *r["sensibilite"]]:
            for m, v in run["mois"].items():
                pts = v["points"]
                x = pts[0] if pts else {}
                rows.append(dict(code=code, trajet=r["nom"], type=r["type"], mois=int(m),
                                 parametre=run.get("parametre","base"), valeur=run.get("valeur",""),
                                 statut="optimal" if x else "infaisable", points=len(pts),
                                 T=x.get("T"), E_j=x["E"]/100 if x else None, km=x.get("km"),
                                 attente=x.get("attente"), dernier_T=pts[-1]["T"] if pts else None,
                                 min_E_j=pts[-1]["E"]/100 if pts else None, Dijkstra=v["plus_tot"],
                                 part_hyp=x.get("part_par_statut",{}).get("hypothétique"),
                                 sans_climat=run["exclus_sans_climat"]))
    tab = pd.DataFrame(rows)
    tab.to_csv(D/"comparaison.csv", index=False)
    return tab


def decisions():
    d = json.loads((D/"decisions.json").read_text(encoding="utf-8"))
    lignes = []
    for code in CODES:
        v = d[code]
        hypotheses = [v["H1_exactitude"], (v["H2_non_redondance"] or {}).get("accepte"),
                      (v["H3_longueurs"] or {}).get("principal"), v["H4_saisonnalite"],
                      (v["H5_statut_liaisons"] or {}).get("accepte")]
        mots = ["oui" if h else ("non" if h is False and i else "n.c.") for i,h in enumerate(hypotheses)]
        lignes.append([code, *mots])
    pd.DataFrame(lignes, columns=["code","H1","H2","H3","H4","H5"]).to_csv(D/"hypotheses.csv", index=False)


def enregistrer(fig, nom):
    for ext in ("png", "pdf"):
        fig.savefig(FIG/f"{nom}.{ext}", dpi=320, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    codes = sys.argv[1:] or list(CODES)
    for code in codes:
        fond(code)
    if set(codes) != set(CODES):
        return
    tab = tables(codes)
    decisions()
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,code in zip(axes, ("S1","S3")):
        carte(ax,code)
    fig.supxlabel("Départ en juillet   •   simulations civiles   •   GMTED2010, Natural Earth, Pleiades, AWMC/Barrington", fontsize=9)
    enregistrer(fig,"civil_cartes")
    fig, (a,b) = plt.subplots(1,2, figsize=(11,4), layout="constrained")
    for code, col in zip(codes,[NUIT,OCRE,VERT,ROUGE]):
        r=lire(code)
        for m,v in r["base"]["mois"].items():
            if v["points"]:
                pts=v["points"]
                a.plot([x["T"] for x in pts],[x["E"]/100 for x in pts],".-",color=col,alpha=.85)
        g=tab[tab.code==code]["T"].dropna()
        if len(g):
            b.plot([g.min(),g.max()],[code,code],"o-",lw=4,color=col)
            b.annotate(f" {g.min():.0f}–{g.max():.0f} j",(g.max(),code),xytext=(5,0),textcoords="offset points",va="center")
        else:
            b.scatter([0],[code],alpha=0)
            b.text(0,code,"Infaisable",va="center",color=ROUGE)
    a.set(xlabel="Durée avec attente (j)",ylabel="Exposition (j de marche)")
    a.set_title("Fronts par trajet et par mois",loc="left")
    from matplotlib.lines import Line2D
    a.legend(handles=[Line2D([0],[0],color=c,label=k) for k,c in zip(codes,[NUIT,OCRE,VERT,ROUGE])
                      if tab[tab.code==k].points.max()], frameon=False)
    b.set_title("Durée minimale sur les variantes",loc="left")
    b.set(xlabel="Jours · 16 réglages × 4 mois", xlim=(-3,tab["T"].max()*1.32))
    b.margins(y=.18)
    for ax in (a,b):
        ax.grid(alpha=.22)
    enregistrer(fig,"civil_sensibilite")


if __name__=="__main__":
    main()
