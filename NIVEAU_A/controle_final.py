"""Contrôle croisé des pièces déjà produites. Aucune réexécution scientifique."""
from collections import Counter
import csv
from decimal import Decimal
import json
import re
from zipfile import ZipFile
from etat import A, E, R, sha


def lire(nom):
    return json.loads((A / nom).read_text(encoding="utf-8-sig"))


def table(nom):
    with (A / nom).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def couverture(nom):
    rows = table(nom)
    atteintes = sum(int(r['atteintes']) for r in rows)
    total = sum(int(r['lignes_code']) for r in rows)
    return [atteintes, total, round(100*atteintes/total, 2)]


def bareme(path):
    rows = [r.split('|')[1:-1] for r in path.read_text(encoding='utf-8-sig').splitlines()
            if r.startswith('|') and '%' in r and '**' not in r]
    return [[s.strip() for s in row] for row in rows]


def dec(s):
    return Decimal(s.strip().replace(',', '.'))


def verifier():
    if not __debug__:
        raise RuntimeError("Les assertions doivent être actives")
    init, etat = lire("initial.json"), lire("comparaison.json")
    assert len(init["sha256"]) == 2501 and not init["differences_audit"]
    assert sha(A/"sources_avant.zip") == init["sources_zip"] and not etat["ecarts_proteges"]
    assert all(sha(R/k) == v[1] and init["sha256"][k] == v[0] for k,v in etat["modifications"].items())
    rapport = dict(inventaire=len(init['sha256']), modifications=len(etat["modifications"]), ecarts_proteges=[])
    original = table(E.parent / "04_Registre_Problemes.csv")
    actuel = table("04_Registre_Problemes.csv")
    assert len(original) == len(actuel) == len(set(r["ID"] for r in actuel)) == 46
    assert len(original[0]) == 11 and len(actuel[0]) == 19
    for x,y in zip(original, actuel, strict=True):
        assert all(y[k] == v for k,v in x.items()), x['ID']
        assert all(v and v.strip() for v in list(y.values())[11:]), y['ID']
    inclus = [r for r in actuel if not r["Correction réalisée"].startswith("Hors niveau A")]
    def decompte(rows):
        return Counter(r['Statut final'] for r in rows)
    assert decompte(inclus) == {'corrigé et vérifié':17,'partiellement corrigé':7,'limitation assumée':6}
    par_priorite = {p: decompte(r for r in actuel if r["Priorité"] == p) for p in ("P0","P1","P2","P3")}
    assert par_priorite["P0"] == {"corrigé et vérifié":4}
    assert par_priorite["P1"] == {"corrigé et vérifié":9,"partiellement corrigé":6,"limitation assumée":8,"non résolu":1}
    assert decompte(actuel) == {'corrigé et vérifié':17,'partiellement corrigé':7,'limitation assumée':12,'non résolu':10}
    rapport.update(registre=par_priorite, niveau_A=decompte(inclus))
    assert lire("oracles.json") == dict(m1=dict(cas=100,sans_chemin=60,ecarts_pd=0,ecarts_plne=0),depots=dict(cas=324,ecarts=0))
    for nom, taille, champs in [("m1",100,["ok_front","ok_plne"]),("depots",324,["accord"]),
                                ("cellules_v1",1785,["accord"]),("references_v1",240,["meme_score","meme_vecteur"])]:
        lignes=table(nom+'.csv')
        assert len(lignes)==taille and all(r[k]=="True" for r in lignes for k in champs),nom
        rapport[nom] = taille
    assert all(r['statut']=='Optimal' for r in lignes)
    assert Counter(r["type"] for r in table("cellules_v1.csv")) == {"epsilon":960,"poids":825}
    fronts = table("fronts_v1.csv")
    assert len(fronts)==30 and [(r['n'],r["seed"]) for r in fronts if r['identique']=='False']==[('9','2'),('11','4')]
    assert len(table("indicateurs_revises.csv"))==4
    rapport["fronts_revises"]=2
    geo = [m for s in lire("civils.json").values() for m in s.values()]
    assert len(geo)==16 and sum(m["points"] for m in geo)==87
    rapport.update(scenarios_mois=len(geo),temoins_civils=87)
    orbis = lire("orbis.json")
    assert len(orbis["hors_jeu"])==23 and len(table('orbis_aretes_isolees.csv'))==102
    assert orbis["apres"]["noeuds"]==275 and orbis["apres"]["aretes"]==804
    v2 = lire("filiation_v2.json")
    assert len(v2["ecarts_initiaux"])==5 and sum(bool(x["candidats"]) for x in v2["ecarts_initiaux"])==1
    assert all(sha(R/r["fichier"])==r["actuel"]!=r["gel"] for r in v2["ecarts_initiaux"])
    assert sha(R/v2["evolution_A"]["fichier"])==v2["evolution_A"]["apres"]
    for nom, lot in lire("lots.json").items():
        chemin=A/(nom+".zip")
        assert sha(chemin)==lot["sha256"] and lot["code"]==0
        with ZipFile(chemin) as z:
            assert z.testzip() is None and z.namelist()==lot["fichiers"]
            assert all(z.read(k)==(R/k).read_bytes() for k in lot["fichiers"] if k.startswith(("src/", "NIVEAU_A/")))
    creation, chaine, final = lire("creation.json"), lire("chaine.json"), lire("validation_tests.json")
    assert creation["idempotent"] and creation["heures"]==149258 and creation["initial"]==creation["double"]
    assert final["sha_sauvegarde"]==sha(A/"sauvegarde/neo4j.dump")==lire("temoin_dump.json")["dump"]
    assert final["pytest"]==0 and all(final[k] for k in ("restaure","restauration_tests","clones_arretes"))
    assert final["contrainte_dynamique"]["tout_ok"] and [x["arrivee"] for x in final["contrainte_dynamique"]["journal"]]==[6,10,6]
    assert final['S3_juillet_horizon']==[[30,"optimal",5,1],[4,"infaisable",None,0],[30,"optimal",5,1]]
    assert chaine["interface"]==0 and chaine["reseaux_restaures"] and chaine["clones_arretes"]
    assert len({r["uid"] for r in chaine["routes"] if r["etapes"]==2})==2
    nav = lire("navigation.json")
    assert len(nav)==30 and len(set(x["url"] for x in nav))==18
    assert not any(x["exceptions"] or x["page_absente"] or x["erreur"] for x in nav)
    mobiles=[x for x in nav if x["fenetre"] in (320,420)]
    assert len(mobiles)==4 and not any(x["debord"] for x in mobiles)
    assert sum(x['calcul'] for x in nav)==sum(x['sauve'] for x in nav)==2
    rapport.update(neo4j=creation["double"][0],mesures_navigateur=len(nav),pages=18)
    log=(A/"pytest_complet.log").read_text(encoding="utf8", errors="replace")
    assert "439 passed, 3 warnings" in log and "Statut pytest 0" in log
    rapport.update(tests=439,couverture_avant=couverture(E/"couverture.csv"),couverture_apres=couverture("couverture.csv"))
    assert rapport["couverture_avant"][:2]==[9707,20874] and rapport["couverture_apres"]==[10700,21184,50.51]
    old,new=bareme(E.parent/"07_Evaluation_Academique.md"),bareme(A/"05_Evaluation_Academique.md")
    assert len(old)==len(new)==10
    for x,y in zip(old,new,strict=True):
        score,plafond=map(dec,x[2].split("/"))
        assert x[:2]==y[:2] and score==dec(y[2]) and plafond==dec(y[4]) and 0<=dec(y[3])<=plafond
        assert dec(y[1].strip("%"))/5==plafond
    notes=[sum(dec(y[i]) for y in new) for i in (2,3,4)]
    assert notes==[Decimal("15.80"),Decimal("17.10"),Decimal("20")]
    rapport.update(points_avant_apres_max=list(map(str,notes)))
    liens=0
    sortie=A/'bilan_verifie.json'
    for f in A.glob('*.md'):
        for lien in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding="utf-8")):
            if lien.startswith("http"):
                continue
            cible=f.parent/lien.split("#")[0]
            assert cible==sortie or cible.exists(), (f.name,lien)
            liens+=1
    rapport["liens_locaux"]=liens
    ajouts=["app_ro.py","dashboard/horaires_reference.json","src/graphs/temps_civil.py",
            "tools/reference_geo.py","tests/test_niveau_a.py"]
    pieces=[p for p in A.iterdir() if p.is_file() and p.name!="bilan_verifie.json"]
    pieces.extend(R/k for k in ajouts)
    rapport["empreintes_pieces"]={p.relative_to(R).as_posix():sha(p) for p in sorted(pieces)}
    (A/"bilan_verifie.json").write_text(json.dumps(rapport,ensure_ascii=False,indent=2),encoding="utf8")
    assert sortie.exists() and lire(sortie.name)==rapport
    print("Registre, résultats, tests, chaîne, provenance et notes vérifiés.", liens, "liens locaux.",len(pieces),"empreintes.")


if __name__=="__main__":
    verifier()
