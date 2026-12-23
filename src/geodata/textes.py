"""Observations antiques de distances, de durées, d'unités et de relais, extraites des textes téléchargés.

Chaque observation garde : la référence exacte, le passage original (grec, édition TEI Perseus), la traduction
utilisée (traducteur, édition, fichier brut et son SHA-256), un extrait court qui DOIT figurer mot pour mot dans la
traduction (vérification automatique), la valeur, l'unité, la datation de la source par rapport à Alexandre, le
contexte (civil, administratif, militaire), l'usage prévu (calibration, validation, contexte) et les incertitudes.

Aucune conversion n'est faite quand la longueur de l'unité n'est pas établie par une source du projet : la valeur
reste dans l'unité antique (ex. schoenes d'Isidore de Charax, unité variable).
"""
from __future__ import annotations

import html as _html
import re
from functools import lru_cache
from pathlib import Path

from src.geodata.collecte import sha256

ROOT = Path(__file__).resolve().parents[2]
HT = ROOT / "Data" / "raw" / "historical_texts"
TEI = {
    ("hdt", "eng"): ("tlg0016.tlg001.perseus-eng2.xml", "A. D. Godley, Herodotus, Loeb Classical Library, 1920"),
    ("hdt", "grc"): ("tlg0016.tlg001.perseus-grc2.xml", "Herodotus, ed. A. D. Godley, 1920 (texte grec)"),
    ("xen_cyr", "eng"): ("tlg0032.tlg007.perseus-eng2.xml", "W. Miller, Xenophon, Cyropaedia, Loeb, 1914"),
    ("xen_cyr", "grc"): ("tlg0032.tlg007.perseus-grc2.xml", "Xenophontis opera omnia, ed. E. C. Marchant, 1910"),
}
ISIDORE = ("isidore_parthian_stations_schoff1914_ignca_djvu.txt",
           "W. H. Schoff, Parthian Stations by Isidore of Charax, Philadelphia, Commercial Museum, 1914 "
           "(OCR de l'exemplaire IGNCA, Internet Archive in.gov.ignca.21244)")


def norm(t: str) -> str:
    """Espaces normalisés, apostrophes et guillemets typographiques ramenés à leur forme simple."""
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", t).strip()


@lru_cache(maxsize=8)
def _arbre(fichier: str):
    from lxml import etree
    arbre = etree.parse(str(HT / fichier))
    for el in arbre.xpath("//*[local-name()='note' or local-name()='reg' or local-name()='bibl']"):
        queue = el.tail
        parent = el.getparent()
        parent.remove(el)
        if queue:                                   # conserver le texte qui suit l'élément retiré
            prev = el.getprevious() if el.getprevious() is not None else None
            if prev is not None:
                prev.tail = (prev.tail or "") + queue
            else:
                parent.text = (parent.text or "") + queue
    return arbre


def passage_tei(oeuvre: str, langue: str, livre: int | str, chapitre: int | str,
                sections: tuple = ()) -> str:
    """Texte d'un chapitre (ou de sections choisies) d'un fichier TEI Perseus, sans notes ni régularisations."""
    fichier = TEI[(oeuvre, langue)][0]
    a = _arbre(fichier)
    xp = (f"//*[local-name()='div'][translate(@subtype,'B','b')='book'][@n='{livre}']"
          f"/*[local-name()='div'][@subtype='chapter'][@n='{chapitre}']")
    ch = a.xpath(xp)
    if not ch:
        raise KeyError(f"{oeuvre} {livre}.{chapitre} absent de {fichier}")
    if sections:
        secs = [s for s in ch[0].xpath("./*[local-name()='div'][@subtype='section']") if s.get("n") in
                {str(x) for x in sections}]
        if not secs:                                # traduction non découpée en sections : chapitre entier
            secs = [ch[0]]
        return norm(" ".join("".join(s.itertext()) for s in secs))
    return norm("".join(ch[0].itertext()))


def texte_isidore() -> str:
    return norm((HT / ISIDORE[0]).read_text(encoding="utf-8", errors="replace"))


def _html_texte(fichier: str) -> str:
    t = (HT / fichier).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return norm(_html.unescape(re.sub(r"<[^>]+>", " ", t)))


# ------------------------------------------------------------------------------------------------------------------
# Catalogue. `extrait` doit figurer mot pour mot (après normalisation) dans la traduction ; `extrait_grc` dans le grec.
# datation : rédaction de la source ; relation à Alexandre (334–323 av. J.-C.).
OBSERVATIONS = [
    dict(obs_id="GA01", auteur="Hérodote", oeuvre="hdt", ref=(2, 6, (3,)), citation="Hdt. 2.6.3",
         type="unité", valeur="1 parasange = 30 stades ; 1 schène = 60 stades", unite="stade",
         extrait="The parasang is three and three quarters miles, and the schoenus, which is an Egyptian measure, "
                 "is twice that",
         extrait_grc="δύναται δὲ ὁ παρασάγγης τριήκοντα στάδια, ὁ δὲ σχοῖνος, μέτρον ἐὸν Αἰγύπτιον, ἑξήκοντα στάδια", datation="v. 430 av. J.-C.", relation="antérieure (≈ 100 ans)",
         contexte="métrologie", usage="conversion d'unités",
         incertitude="historique : équivalence énoncée pour l'Égypte (schène) et la Perse (parasange) au Ve siècle ; "
                     "mesure : longueur du stade non fixée par le texte ; traduction : Godley convertit en milles, "
                     "les valeurs (30 et 60 stades) sont celles du grec"),
    dict(obs_id="GA02", auteur="Hérodote", oeuvre="hdt", ref=(4, 101, ()), citation="Hdt. 4.101",
         type="unité de durée", valeur="1 journée de marche = 200 stades", unite="stade/jour",
         extrait="as I reckon a day's journey at two hundred stades",
         extrait_grc="ἡ δὲ ὁδὸς ἡ ἡμερησίη ἀνὰ διηκόσια στάδια συμβέβληταί μοι",
         datation="v. 430 av. J.-C.", relation="antérieure (≈ 100 ans)", contexte="géographie (Scythie)",
         usage="ordre de grandeur de la journée de marche",
         incertitude="historique : convention de l'auteur pour mesurer la Scythie, pas une observation de voyage ; "
                     "mesure : stade non fixé"),
    dict(obs_id="GA03", auteur="Hérodote", oeuvre="hdt", ref=(1, 72, (3,)), citation="Hdt. 1.72.3",
         type="durée", valeur="5 jours pour un homme sans bagage (euzonos), de la mer de Cilicie au Pont-Euxin",
         unite="jour", extrait="the length of the journey across for a man traveling unencumbered is five days",
         extrait_grc="μῆκος ὁδοῦ εὐζώνῳ ἀνδρὶ πέντε ἡμέραι ἀναισιμοῦνται",
         datation="v. 430 av. J.-C.", relation="antérieure (≈ 100 ans)", contexte="géographie (isthme anatolien)",
         usage="contexte (la largeur réelle de l'isthme, ≈ 500 km, rend la donnée invraisemblable à la lettre)",
         incertitude="géographique : extrémités non précisées ; historique : erreur reconnue par les commentateurs "
                     "modernes (non citée ici) ; non utilisable en calibration"),
    dict(obs_id="GA04", auteur="Hérodote", oeuvre="hdt", ref=(5, 52, ()), citation="Hdt. 5.52",
         type="itinéraire", valeur="Route royale Sardes → Suse : relais royaux (stathmoi) et auberges tout du long",
         unite="—", extrait="All along it are the king's road stations and very good resting places",
         extrait_grc="σταθμοί τε πανταχῇ εἰσι βασιλήιοι καὶ καταλύσιες κάλλισται",
         datation="v. 430 av. J.-C.", relation="antérieure (≈ 100 ans)", contexte="route administrative",
         usage="nature du réseau (relais civils)", incertitude="géographique : tracé exact débattu"),
    dict(obs_id="GA05", auteur="Hérodote", oeuvre="hdt", ref=(5, 53, ()), citation="Hdt. 5.53",
         type="distance et durée", valeur="111 relais ; 450 parasanges = 13 500 stades ; 150 stades par jour : 90 jours",
         unite="stade, jour",
         extrait="If each day's journey is one hundred and fifty furlongs, then the sum of days spent is ninety",
         extrait_grc="πεντήκοντα δὲ καὶ ἑκατὸν στάδια ἐπʼ ἡμέρῃ ἑκάστῃ διεξιοῦσι ἀναισιμοῦνται ἡμέραι ἀπαρτὶ "
                     "ἐνενήκοντα", datation="v. 430 av. J.-C.", relation="antérieure (≈ 100 ans)",
         contexte="route administrative (Sardes–Suse)", usage="VALIDATION (jamais calibration) du scénario S1",
         incertitude="mesure : longueur du stade ; historique : la durée est calculée par l'auteur à 150 stades/jour, "
                     "pas observée ; géographique : tracé"),
    dict(obs_id="GA06", auteur="Hérodote", oeuvre="hdt", ref=(5, 54, ()), citation="Hdt. 5.54",
         type="distance", valeur="Éphèse → Sardes : 540 stades ; total 14 040 stades ; 3 jours de plus",
         unite="stade, jour", extrait="for there are five hundred and forty furlongs from Ephesus to Sardis",
         extrait_grc="οἱ γὰρ ἐξ Ἑφέσου ἐς Σάρδις εἰσὶ τεσσεράκοντα καὶ πεντακόσιοι στάδιοι",
         datation="v. 430 av. J.-C.", relation="antérieure (≈ 100 ans)", contexte="route administrative",
         usage="validation", incertitude="mesure : stade ; traduction : Godley écrit « fourteen thousand and forty "
                                         "stages » là où le grec dit stades (σταδίους)"),
    dict(obs_id="GA07", auteur="Hérodote", oeuvre="hdt", ref=(8, 98, ()), citation="Hdt. 8.98",
         type="relais", valeur="un homme et un cheval par journée de route (courriers royaux, angareion)",
         unite="—", extrait="each horse and man at the interval of a day's journey",
         extrait_grc="κατὰ ἡμερησίην ὁδὸν ἑκάστην ἵππος τε καὶ ἀνὴρ τεταγμένος",
         datation="v. 430 av. J.-C.", relation="antérieure (≈ 150 ans, guerres médiques)",
         contexte="poste royale (administratif)", usage="contexte (vitesse des courriers ≠ vitesse d'une caravane)",
         incertitude="historique : récit de l'auteur ; ne donne pas de distance"),
    dict(obs_id="GA08", auteur="Xénophon", oeuvre="xen_cyr", ref=(8, 6, (17, 18)), citation="Xen. Cyr. 8.6.17–18",
         type="relais", valeur="relais espacés d'une journée de cheval ; courriers de jour et de nuit",
         unite="—", extrait="how great a distance a horse could cover in a day",
         extrait_grc="πόσην ἂν ὁδὸν ἵππος καθανύτοι τῆς ἡμέρας",
         datation="v. 370 av. J.-C.", relation="antérieure (≈ 40 ans)", contexte="poste royale (administratif)",
         usage="contexte", incertitude="historique : la Cyropédie est une œuvre en partie romancée"),
]
# Isidore de Charax : totaux par section (OCR vérifié : la chaîne doit figurer dans le fichier brut)
ISIDORE_SECTIONS = [
    ("GA20", "Isid. Char. 1", "Scleuda there arc 171 schoeni", 171,
     "Mésopotamie et Babylonie (Zeugma → Séleucie du Tigre)"),
    ("GA21", "Isid. Char. 1 (résumé)", "858 Schoeni", 858, "itinéraire complet, Zeugma → Alexandrie d'Arachosie"),
]


# Strabon (trad. H. L. Jones, LacusCurtius) : distances d'Ératosthène ; seule la traduction a été téléchargée.
STRABON_TRAD = "H. L. Jones, The Geography of Strabo, Loeb Classical Library, 1917–1932 (LacusCurtius, B. Thayer)"
STRABON = [
    ("GA30", "Strab. 15.3.1 (d'après Ératosthène)", "strabo_15C_jones_thayer.html",
     "from Susa to Persepolis, is four thousand two hundred stadia",
     "Suse → Persépolis : 4 200 stades ; puis 1 600 stades jusqu'aux confins de la Carmanie", "stade",
     "validation du scénario S2 (distance)", "centre (Élam, Perside)"),
    ("GA31", "Strab. 11.8.9 (d'après Ératosthène)", "strabo_11H_jones_thayer.html",
     "To Hecatompylus, they say one thousand nine hundred and sixty stadia; to Alexandreia in the country of the "
     "Arians, four thousand five hundred and thirty",
     "Portes Caspiennes → Hécatompylos : 1 960 stades ; → Alexandrie d'Arie : 4 530 stades", "stade",
     "validation exploratoire à l'est (distances)", "est (Parthie, Arie)"),
]


def observations() -> list[dict]:
    """Observations du catalogue, avec passage grec, traduction et vérification des extraits."""
    out = []
    for o in OBSERVATIONS:
        livre, chap, secs = o["ref"]
        eng, grc = passage_tei(o["oeuvre"], "eng", livre, chap, secs), passage_tei(o["oeuvre"], "grc", livre, chap,
                                                                                    secs)
        fe, te = TEI[(o["oeuvre"], "eng")]
        fg, tg = TEI[(o["oeuvre"], "grc")]
        out.append(dict({k: v for k, v in o.items() if k not in ("ref", "oeuvre")},
                        source_id={"hdt": "herodotus_perseus", "xen_cyr": "xenophon_perseus"}[o["oeuvre"]],
                        statut=1, passage_original=grc, traduction=eng, traducteur_edition=te, edition_originale=tg,
                        fichier_traduction=f"Data/raw/historical_texts/{fe}", sha256_traduction=sha256(HT / fe),
                        fichier_original=f"Data/raw/historical_texts/{fg}", sha256_original=sha256(HT / fg),
                        extrait_verifie=norm(o["extrait"]) in eng, extrait_grc_verifie=o["extrait_grc"] in grc))
    for oid, cit, fichier, ext, val, unite, usage, ou in STRABON:
        txt = _html_texte(fichier)
        out.append(dict(obs_id=oid, auteur="Strabon (Ératosthène)", citation=cit, type="distance",
                        source_id="strabo_thayer", statut=2, valeur=val, unite=unite, extrait=ext, extrait_grc="",
                        datation="Strabon v. 20 apr. J.-C. ; Ératosthène IIIe s. av. J.-C.",
                        relation="postérieure (transmission indirecte, ≈ 80 ans pour Ératosthène)",
                        contexte=f"géographie ; {ou}", usage=usage,
                        incertitude="mesure : longueur du stade ; historique : source des mesures (bématistes ?) non "
                                    "précisée par le passage ; géographique : tracé inconnu",
                        passage_original="(texte grec non téléchargé : seule la traduction de LacusCurtius est disponible)",
                        traduction=ext, traducteur_edition=STRABON_TRAD, edition_originale="",
                        fichier_traduction=f"Data/raw/historical_texts/{fichier}", sha256_traduction=sha256(HT / fichier),
                        fichier_original="", sha256_original="", extrait_verifie=norm(ext) in txt,
                        extrait_grc_verifie=None))
    txt = texte_isidore()
    for oid, cit, ext, val, quoi in ISIDORE_SECTIONS:
        out.append(dict(obs_id=oid, auteur="Isidore de Charax", citation=cit, type="distance",
                        source_id="isidore_schoff_1914", statut=2,
                        valeur=f"{val} schènes ({quoi})", unite="schène", extrait=ext, extrait_grc="",
                        datation="Ier s. av. J.-C. – Ier s. apr. J.-C.", relation="postérieure (≈ 300 ans)",
                        contexte="route commerciale parthe (civile)",
                        usage="validation exploratoire à l'est (rapports de distances seulement)",
                        incertitude="mesure : longueur du schène variable selon les régions (non convertie) ; "
                                    "historique : itinéraire parthe, postérieur ; OCR : extrait cité tel qu'il est "
                                    "lu par l'OCR",
                        passage_original="(texte grec de l'édition non extrait : OCR du grec inexploitable)",
                        traduction=ext, traducteur_edition=ISIDORE[1], edition_originale="C. Müller, GGM I (repris "
                        "par Schoff)", fichier_traduction=f"Data/raw/historical_texts/{ISIDORE[0]}",
                        sha256_traduction=sha256(HT / ISIDORE[0]), fichier_original="", sha256_original="",
                        extrait_verifie=norm(ext) in txt, extrait_grc_verifie=None))
    return out
