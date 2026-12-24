"""Éléments de mise en page communs : en-tête, nature du résultat, encadrés, mode présentation / exploration."""
from __future__ import annotations

import html
import re

import streamlit as st

from . import theme

MODES = ("Présentation", "Exploration")


def mode() -> str:
    return st.session_state.get("mode", MODES[0])


def exploring() -> bool:
    return mode() == "Exploration"


def page_header(title: str, subtitle: str = "", natures: tuple = (), question: str = "") -> None:
    st.title(title)
    if subtitle:
        st.markdown(f'<div class="ro-sub">{html.escape(subtitle)}</div>', unsafe_allow_html=True)
    badges = "".join(nature_badge(n) for n in natures)
    if question:
        badges += f'<span class="ro-badge" style="background:{theme.OR};color:{theme.NUIT}">{html.escape(question)}</span>'
    if badges:
        st.markdown(badges, unsafe_allow_html=True)


def nature_badge(key: str) -> str:
    label, color = theme.NATURES[key]
    texte = theme.NUIT if color == theme.OR else "white"          # blanc sur or : 2,9:1 → bleu nuit : 5,0:1 (D-36)
    return f'<span class="ro-badge" style="background:{color};color:{texte}">{html.escape(label)}</span>'


_BOLD = re.compile(r"\*\*(.+?)\*\*")
_CODE = re.compile(r"`([^`]+)`")


def inline_md(text: str) -> str:
    """**gras** et `code` → HTML : le texte des encadrés est inséré dans un bloc HTML, où Markdown n'est pas lu."""
    return _BOLD.sub(r"<b>\1</b>", _CODE.sub(r"<code>\1</code>", text))


def _box(kind: str, title: str, text: str) -> None:
    st.markdown(f'<div class="ro-box {kind}"><p><b>{html.escape(title)}</b></p><p>{inline_md(text)}</p></div>',
                unsafe_allow_html=True)


def reading(text: str, title: str = "Lecture") -> None:
    """Interprétation d'un résultat (le texte peut contenir du HTML simple déjà échappé par l'appelant)."""
    _box("lecture", title, text)


def limits(text: str, title: str = "Limites") -> None:
    _box("limite", title, text)


def note(text: str, title: str = "À retenir") -> None:
    _box("", title, text)


def md_table(rows: list[dict]) -> None:
    """Petit tableau explicatif en Markdown : le texte des cellules passe à la ligne (st.dataframe le tronque)."""
    if not rows:
        return
    cols = list(rows[0])
    cell = lambda v: str(v).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(cell(r.get(c, "")) for c in cols) + " |" for r in rows]
    st.markdown("\n".join(lines))


def source(text: str) -> None:
    st.markdown(f'<div class="ro-source">Source : {html.escape(sans_chemin(text))}</div>', unsafe_allow_html=True)


def kpi(col, value, label: str) -> None:
    col.markdown(f'<div class="ro-kpi"><div class="v">{html.escape(str(value))}</div>'
                 f'<div class="l">{html.escape(label)}</div></div>', unsafe_allow_html=True)


# Chemins et noms de fichiers du projet : jamais montrés à l'utilisateur (un message d'erreur peut en contenir).
_CHEMIN = re.compile(r"(?<![\w@])(?:(?:Data|results|tools|src|experiments|references|neo4j|documentation|notebooks|"
                     r"reports|suivi|dashboard)/[\w./-]+|[\w-]+\.(?:md|py|json|csv|bib|txt|parquet|gpkg|geojson|tex|log|"
                     r"jsonl|gz|npz|tif|ipynb)\b)")


def sans_chemin(texte: str) -> str:
    """Remplace les chemins de fichiers par une mention neutre (messages d'erreur, provenance)."""
    return _CHEMIN.sub("données du projet", str(texte))


def unavailable(what: str, err: Exception | str) -> None:
    st.warning(f"{what} : indisponible. {sans_chemin(err)}")


def statut(code: str, texte: str = "", titre: str = "") -> None:
    """Message coloré d'un statut de résolution (taxonomie unique de src/logistics/statuts.py, correctif D-03)."""
    from src.logistics import statuts as S
    i = S.info(code)
    msg = f"**{titre or i.libelle}.** {texte or i.explication}"
    {"success": st.success, "info": st.info, "warning": st.warning, "error": st.error}[i.niveau](msg)


def jours(x) -> str:
    """Nombre de jours affiché sans décimale ; valeur absente → « — » (jamais 0)."""
    if x is None or (isinstance(x, float) and x != x):
        return "—"
    return f"{int(round(float(x)))}"


def tonnes(x) -> str:
    return "—" if x is None or (isinstance(x, float) and x != x) else fr(float(x), 1)


def fr(x, nd: int = 1) -> str:
    """Nombre au format français (virgule décimale, espace des milliers)."""
    if x is None:
        return "—"
    if isinstance(x, int) or (isinstance(x, float) and x.is_integer() and nd == 0):
        return f"{int(x):,}".replace(",", " ")
    return f"{x:,.{nd}f}".replace(",", " ").replace(".", ",")


def pct(x, nd: int = 1) -> str:
    return "—" if x is None else fr(100 * x, nd) + " %"


# Portées des mentions chiffrées (codes des fichiers vérifiés → libellés lisibles).
PORTEE = {"segment_complet": "segment complet", "trajet_partiel": "portion de trajet", "dimension_locale":
          "dimension locale", "sejour": "séjour", "duree_evenement": "durée d'un événement", "pertes_propres":
          "pertes macédoniennes", "pertes_ennemies": "pertes adverses", "expedition_annexe": "expédition annexe",
          "butin": "butin", "divergence": "divergence", "conteste": "valeur contestée", "doublon": "doublon",
          "hors_sujet": "hors sujet", "hors_corpus": "hors corpus"}


def portee(code: str) -> str:
    return PORTEE.get(str(code), str(code).replace("_", " "))


def pval(p) -> str:
    """Valeur p affichée : « < 0,001 » pour les très petites valeurs, trois décimales sinon."""
    if p is None or p != p:
        return "—"
    return "< 0,001" if p < 0.001 else fr(p, 3)


def nombre(n: int, singulier: str, pluriel: str) -> str:
    """« 1 événement n'a » / « 2 événements n'ont » : accord du texte avec un effectif calculé."""
    return f"{fr(n, 0)} {singulier if abs(n) <= 1 else pluriel}"
