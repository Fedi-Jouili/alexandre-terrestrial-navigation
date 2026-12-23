"""Index des pièces, route vers les preuves et versions des données utiles."""
from collections import Counter
import csv, json, re
from zipfile import ZipFile
from etat_b import R,B,A,sha,ecrire,lire
from entrees import csv_ecrire

CORRIGE="corrigé et vérifié"
PARTIEL="partiellement corrigé"
LIMITE="limitation assumée"
# Le statut final de A et ses explications restent dans le CSV.
TRAVAUX={
'G01':('B1',LIMITE,'Étapes et témoins comparés au plafond de sept heures. Nouvelles arrivées contrôlées par Dijkstra.','etapes_v1.csv plafonds_dijkstra.csv','107 jours pour S1 juillet après réoptimisation, 114 sur le tracé initial. La convention de base reste nominale.'),
'G07':('B1',LIMITE,'Recalcul aux frontières de mois et contrôle indépendant par progression journalière.','synthese_temps.json comparaison_B1.csv','135 passages de mois. Le test de fermeture reste fondé sur une seule maille par étape.'),
'D03':('B1',LIMITE,'Reconstruction du voisinage de 241 positions et perturbations séparées des mailles et altitudes.','mailles_S1.csv synthese_temps.json','Des fermetures changent sans déplacer les couples retenus sur les budgets étudiés. Les altitudes fines restent incertaines.'),
'G04':('B2',LIMITE,'Mesure factorielle des libertés de tracé et de calendrier selon le protocole prospectif.','00_Protocole_B1_B2.md effets_B2.csv','Le gain du changement de tracé est conditionnel. H2 reste rejetée sous sa définition historique.'),
'G05':('B2',CORRIGE,'Contrôle des budgets absolus, du calendrier et de la monotonie des libertés. La correction du comptage H2 de A est conservée.','effets_B2.csv pytest.log','Aucune dégradation dans un domaine élargi.'),
'G09':('B2',LIMITE,'Production puis rejeu de deux témoins par vecteur. Distinction entre arcs et segments fins.','doubles_temoins.csv temoins_alternatifs.csv','87 ex æquo de parcours. 76 paires construites ont des séquences fines différentes. H4 reste tributaire du départage.'),
'N01':('B3',PARTIEL,'Mesure des deux plans, accès indexé sur S2, S3, X1 en base. Contrôle de tous les témoins.','profils.csv liens_clone.json','Baisse des lectures sur trois scénarios. S1 conserve le balayage moins coûteux. Aucun gain uniforme de latence.'),
'N02':('B3',CORRIGE,'Contrôle de chaque clé de climat, étape et segment, positions, listes ordonnées et dates des 87 solutions importées.','integrite_graphe.py liens_clone.json','Aucun écart sur la restauration. La vérification est rejouable pour les imports futurs.'),
'N03':('B3',LIMITE,'Explication par lieu et décompte des appartenances au socle et à l’extension.','motifs_isolement.csv liens_clone.json','629 lieux sans connexion historique listée, 44 avec extrémité hors socle. Aucun lien déduit.'),
'I01':('B4',CORRIGE,'Mesure du débordement de la vue civile à 320, 420 et 1 440 pixels, en complément des mesures A.','navigation.json validation_interface.json','Aucun débordement global mesuré.'),
'I02':('B4',PARTIEL,'Noms des deux graphiques, cinq tableaux natifs, export des coordonnées et essai de navigation au clavier.','navigation.json interface.py','Parcours vérifié sur Edge. Lecture vocale et autres pages non certifiées.'),
'I03':('B4',CORRIGE,'Accès direct depuis l’accueil, résumé du choix, des hypothèses, de l’attente et des contraintes.','navigation.json captures/calcul_clavier.png','Une activation ouvre le comparateur. Calcul direct et tableaux au clavier aboutis.'),
'T01':('B3',PARTIEL,'Contrôles exhaustifs de position des références, nouveau jeu de tests de calendrier et d’agrégation.','couverture.csv liens_clone.json pytest.log','La mesure des lignes reste partielle. Les essais d’intégration hors pytest sont distincts.'),
'T02':('B5',CORRIGE,'Racine par marqueurs pour les 17 carnets, chemins du triangle et de la référence corrigés, copie renommée vérifiée.','carnets.csv copie_renommee.json','Les 17 localisateurs ont été exécutés, les carnets 14 et 17 intégralement. Les résultats antérieurs restent nécessaires.'),
'T03':('B5',PARTIEL,'Extraction des dénominateurs ABC et des indicateurs de comparaisons documentaires, tests de contrat.','pytest.log ../tests/test_niveau_b.py','Indicateurs contrôlés sans réécriture. Les fonctions générales demeurent longues.'),
'T04':('B5',CORRIGE,'Le résumé civil distingue contraintes du calendrier et ressources absentes. Les limites des réseaux sont conservées.','navigation.json captures/calcul_clavier.png','Aucune promesse de franchissement garanti ni de stocks réels.'),
'R03':('B5',PARTIEL,'Profils par usage et identifiants d’images relevés. Essai hors ligne sur profil de calcul alternatif.','profils_env.json cache_independant.json','La version locale de wrapt manque au cache. La variante de l’audit fonctionne. Les images Compose restent nommées par version.'),
'R04':('B5',PARTIEL,'Index des chemins, copie temporaire, sauvegardes et preuves locales séparées. Repérage sans reproduction des chemins absolus.','index_versions.csv chemins_carnets.csv','Les sorties archivées ne sont pas nettoyées rétroactivement. Publication du dépôt entier non qualifiée.'),
'R05':('B5',CORRIGE,'Versions canoniques, archives et dérivés identifiés par rôle et empreinte, sans suppression.','index_versions.csv 06_Reproduction.md','Les copies antérieures sont conservées, les sources à consulter sont explicites.'),
'D04':('B6',CORRIGE,'Reconstruction à partir de connects_with, clé de fait orientée et clé d’occurrence par position, contrôle des extrémités.','occurrences.csv stabilite.json','19 répétitions et quatre boucles conservées en tant qu’observations documentaires.'),
'D05':('B6',LIMITE,'Vérification des quatre traductions par empreinte et marquage explicite des originaux absents.','traductions.csv stabilite.json','Aucun original ajouté sans provenance vérifiable.'),
'E02':('B6',CORRIGE,'Comparaison par graine et réseau, séparation des réseaux pédagogiques, mesure après retrait d’un réseau.','ABC_par_reseau.csv succes_par_graine.csv stabilite.json','Les écarts E1 restent orientés. Les 11 échecs ABC sur 72 annonces dépendent de la composition du lot.'),
'E03':('B6',LIMITE,'Contrôle de transitivité sur six variantes, test des bornes et de la stabilité des rangs avec tirages communs.','dominance.csv bornes_rangs.csv','Aucun défaut de transitivité observé. Le premier rang change dans neuf tests de sensibilité.'),
}


def registre():
    with (A/'04_Registre_Problemes.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==46 and set(TRAVAUX)<={r['ID'] for r in rows}
    for r in rows:
        lot,statut,traitement,preuves,impact=TRAVAUX.get(r['ID'],('Hors B',r['Statut final'],'État A conservé.','','Aucun changement de verdict.'))
        r.update({'Lot B':lot,'Traitement B':traitement,'Preuves B':preuves or 'Voir les preuves A',
                  'Impact ou réserve B':impact,'Statut final B':statut})
    csv_ecrire("04_Registre_Problemes.csv",rows)
    print('Registre',len(TRAVAUX),Counter(x['Statut final B'] for x in rows))
    print('Pour B',Counter(x[1] for x in TRAVAUX.values()))


def index():
    versions=[
        ('Audit','constats initiaux','AUDIT_INDEPENDANT/04_Registre_Problemes.csv'),
        ('V1','référence des calculs','results/benchmark_config.json'),
        ('V1','points historiques','results/front_points_raw.csv'),
        ('V1 après A','points révisés','NIVEAU_A/front_points_v1_A.csv'),
        ('V1 après A','indicateurs révisés','NIVEAU_A/front_quality_v1_A.csv'),
        ('V2','protocole initial','experiments/PROTOCOL_v2.md'),
        ('V2','journal des amendements','experiments/README_v2.md'),
        ('V2','sorties révisées E2','results/v2/e2/analysis/instances_flat.csv'),
        ('V2','écarts antérieurs et A','NIVEAU_A/filiation_v2.json'),
        ('V3','comparaison ABC historique','results/final/abc.csv'),
        ('Géographie','gel historique','experiments/PROTOCOL_geo_SHA256.txt'),
        ('Géographie','lecture après A','NIVEAU_A/transition_geo.json'),
        ('A','sauvegarde privée des sources antérieures','NIVEAU_A/sources_avant.zip'),
        ('A','registre de départ de B','NIVEAU_A/04_Registre_Problemes.csv'),
        ('A','contrôle avant B','NIVEAU_A/bilan_verifie.json'),
        ('B','archive privée de travail avant B','NIVEAU_B/sources_avant_B.zip')]
    for k in ('00_Protocole_B1_B2.md','etapes_v1.csv','comparaison_B1.csv','effets_B2.csv','doubles_temoins.csv',
              'profils.csv','liens_clone.json','navigation.json','stabilite.json','copie_renommee.json',
              'profils_env.json','pytest.log','04_Registre_Problemes.csv'):
        versions.append(('B','version de travail vérifiée','NIVEAU_B/'+k))
    csv_ecrire('index_versions.csv',[dict(version=v,usage=u,chemin=k,octets=(R/k).stat().st_size,
                              sha256=sha(R/k)) for v,u,k in versions])
    traces=[]
    with ZipFile(B/'sources_avant_B.zip') as z:
        for f in sorted((R/'notebooks').glob('*.ipynb')):
            actuel=lire(f)
            avant=json.loads(z.read('notebooks/'+f.name))
            nb=0
            def empreinte(x):
                return bool(re.search(r'(?i)[a-z]:[\\/]+Users[\\/]|/home/|/Users/',str(x)))
            for x,y in zip(actuel['cells'],avant['cells'],strict=True):
                assert x.get('outputs')==y.get('outputs') and x.get('execution_count')==y.get('execution_count')
                nb+=empreinte(x.get('outputs',[]))
            traces.append(dict(carnet=f.name,sorties_conservees=True,cellules_sorties_avec_chemin=nb,
                               sources_avec_chemin=sum(empreinte(c['source']) for c in actuel['cells'])))
    csv_ecrire('chemins_carnets.csv',traces)
    print('Cellules portant un chemin',sum(x['cellules_sorties_avec_chemin'] for x in traces),sum(x['sources_avec_chemin'] for x in traces))


if __name__=='__main__':
    registre()
    index()
    for ident, (_, _, _, preuves, _) in TRAVAUX.items():
        assert all((B/p).is_file() for p in preuves.split()),ident
