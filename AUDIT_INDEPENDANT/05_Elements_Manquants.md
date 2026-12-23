# Ce qui manque pour consolider la décision

Chaque ligne décrit un manque utile et le moyen de le lever. La priorité renvoie au [registre](04_Registre_Problemes.csv). Les durées sont des estimations de travail pour une personne familière du dépôt, sur une base de sept heures par jour. Les délais de réponse de tiers et de calcul machine sont exclus. Plusieurs lignes partagent le même chantier. Les additionner surestimerait le coût.

## 1. Données manquantes

| Besoin | Pourquoi il subsiste et apport attendu | Faisabilité et ressources | Priorité | Charge |
|---|---|---|---|---|
| Filiation des trois bruts hors journal | CRC et empreinte locale ne disent pas d’où vient l’archive GIS. Ses parents et ceux des deux listes locales rendraient le contrôle reconstructible | Bonne pour les listes, incertaine pour l’archive. Journal, versions fournisseur et script de génération | P1 · D01 | 4–8 h |
| Attestations civiles dans les zones de coupure | Les deux grands groupes de S2 ont zéro liaison candidate entre eux. Une halte datée ou une preuve de franchissement permettrait de vérifier une connexion plausible | Moyenne. Répertoire archéologique, atlas, coordonnées incertaines et avis d’un historien. Accepter une recherche négative | P1 · G02, D02 | 2–5 j |
| Référence indépendante réservée | S1 est connu du pilote, S2 compare une largeur et S3 partage sa source avec S1. Un cas inédit mesurerait l’erreur hors conception | Moyenne. Un texte indépendant, une conversion documentée, deux extrémités et un codeur extérieur | P1 · G06 | 2–4 j |
| Incertitude locale de neige et d’altitude | Le voisin complet le plus proche peut être éloigné. L’écart sur une crête dépasse l’incertitude explorée | Bonne sur points ciblés. Distances aux cellules, tuiles déjà disponibles et profils de cols proches du seuil | P1 · D03 | 1–2 j |
| Statut d’usage par fichier distribué | Le catalogue par fournisseur ne tranche pas chaque traduction, extraction ou base dérivée | Bonne pour les objets ouverts. Autorisation tierce pour certains autres ou retrait du lot public envisagé | P1 · R02 | 1–3 j |
| Vérification des originaux absents | Quatre références ne bénéficient que du contrôle de traduction. Une édition autorisée réduirait l’incertitude de lecture | Variable. Édition critique, bibliographie et compétence linguistique | P2 · D05 | 4–8 h |

Une série historique inconnue ne doit pas être reconstituée par simple interpolation du climat récent. Ajouter des milliers de points modernes, une nouvelle couche routière romaine ou des volumes de trafic sans référence n’aiderait pas à valider le cas antique.

## 2. Modèles ou analyses manquants

| Besoin | Pourquoi et gain attendu | Faisabilité et ressources | Priorité | Charge |
|---|---|---|---|---|
| Certificat de complétude par méthode | Deux procédures qualifiées d’exactes peuvent tronquer le front ou sacrifier le premier objectif. Une borne et un état par budget rendraient la preuve vérifiable | Haute. SCIP ou HiGHS, énumération sur les contre-exemples M01 et M04 | P0 | 1–2 j |
| Rejeu d’un plan daté commun à M1–M3 | Les contrôles de stock ne connaissent pas les fermetures du plan transmis. Le bilan de chaque visite permettrait de justifier le coût | Haute. Contrat de données par position et identifiant de transition | P0 · M02–M03, M09 | 1–2 j |
| Erreur de discrétisation à trajet fixé | Arrondir chaque étape peut cumuler une sous-estimation. Mesurer heures, reports, arrondis et traversées de mois sépare effet du calendrier et du tracé | Haute. Durées continues et témoins existants | P1 · G01, G07 | 1–2 j |
| Décomposition du gain multicritère | Le test H2 compare des chemins différents de ceux du front. Une comparaison à calendrier fixé puis variable donnerait le gain propre au changement de route | Haute. Protocole indépendant, budgets préfixés, essais avec et sans attente, contrôle des cycles | P1 · G04–G05 | 2–3 j |
| Diagnostic de connexion par couche | L’arbre couvrant est construit avant les rejets. Suivre les composantes sur le masque et les étapes localiserait l’origine d’une coupure | Haute. Graphe de composantes, registre des rejets et cas S2 et X1 | P1 · G02–G03 | 1–2 j |
| Concordance et stabilité des décisions | Une forte corrélation peut masquer des inversions près de P=2T. Mesurer le désaccord sec/humide puis le changement de choix par blocs donne une conséquence concrète | Bonne. Couches communes, regroupement spatial, validation hors région | P2 · D03 | 1–2 j |
| Robustesse des classements et des inférences | Les rangs dépendent des lois choisies et l’effet de ρ change avec la structure de corrélation | Bonne. Comparaison de lois, critères communs, GEE à poids par méthode et analyses par réseau | P2 · E02–E03 | 1–2 j |

Un modèle conjoint de trajet et d’approvisionnement n’est pertinent qu’après documentation des haltes et ressources civiles. Une extension stochastique sans modèle d’erreur identifiable ajouterait une précision artificielle.

## 3. Fonctionnalités manquantes

| Besoin | Motif et bénéfice | Faisabilité et ressources | Priorité | Charge |
|---|---|---|---|---|
| Statut de résolution commun | Différencier erreur, solution non prouvée, temps écoulé, impossibilité et front incomplet évite une décision injustifiée | Haute. Adaptateur de statuts, borne, temps et solution rejouée | P1 · M05 | 6–10 h |
| Justification d’un refus et du surcoût minimal | L’usager doit savoir si la coupure, le mois ou le plafond empêche l’arrivée et ce que coûte la limite choisie | Haute. Diagnostic calculé par couche et comparaison des extrêmes | P1 · G02–G04 | 1 j |
| Isolation des sauvegardes de démonstration | Une route persistée et les fermetures dynamiques peuvent modifier les exemples montrés ensuite | Bonne. Profil lecture, espace jetable dédié, nom unique et retour à l’état initial contrôlé | P1 · I04 | 5–8 h |
| Installation extérieure vérifiable | Une archive de sources seule ne suffit pas à refaire le calcul | Bonne. Échantillon réutilisable, manifeste, procédure d’import et diagnostic d’environnement | P1 · R01–R03 | 1–3 j |
| Entrée rapide, largeur réduite et accès aux données des cartes | La décision civile est enfouie parmi des démonstrations. Les débordements gênent la lecture | Bonne. Liens directs Streamlit, tableaux de remplacement, contrôle clavier et zoom | P1/P2 · I01–I03 | 1–2 j |
| Traçabilité de l’étape affichée | La maille et les segments sont des références par clés. Il faut pouvoir expliquer la source du coût d’une étape | Bonne. Requête ciblée et tableau de provenance à la demande | P2 · N02 | 4–8 h |

## 4. Vérifications et tests manquants

| Cas d’acceptation à intégrer | Pourquoi il mérite une place dans la suite | Ressources et faisabilité | Priorité | Charge |
|---|---|---|---|---|
| Générer 51 points et contrôler (162,0), puis demander une coupure explicite | Les tests actuels n’atteignent pas la limite silencieuse | Haute. Contre-exemple de contre_tests.py | P0 · M01 | 1–2 h |
| Refuser les attentes trop courtes, les arcs disjoints et la destination absente | La simple absence d’exception ne valide pas un témoin | Haute. Deux chemins de deux arcs et un plan valide témoin | P0 · M02 | 1–2 h |
| Recalculer les 12 jours livrés et le coût 54 avec deux visites en A | La fonction objectif peut être juste alors que le plan retourné est faux | Haute. PL et PLNE à quatre étapes | P0 · M03 | 2 h |
| Deux profits séparés de 0,0001 et contrôle par énumération | Un poids secondaire fixe ne protège pas la priorité principale | Haute. Quatre sommets et résolutions successives | P0 · M04 | 2 h |
| Interruption, incumbent, solveur absent, graphe vide, source égale au but, vitesse invalide et mois manquant | Les statuts actuels et les exceptions n’ont pas tous un sens exploitable | Haute. Doubles de solveur plus un essai borné réel, aucune assertion de temps exact | P1 · M05–M07 | 1 j |
| Franchissement de mois, voisin isolé, frontière de tuile, perte d’adjacence et égalité de chemins | Les régressions topologiques précèdent la résolution | Haute. Grille artificielle plus deux tests de données figées | P1 · G01–G09, T01 | 1–2 j |
| Démarrage vide, double import, redémarrage et restauration de sauvegarde | Une sonde réussie ne valide ni les volumes ni le schéma reconstruit | Bonne. Docker isolé, manifeste avant/après, sauvegarde de test uniquement | P1 · R01 | 1 j |
| Comparer accès direct et accueil, différencier dialogue et exception, vérifier clics successifs et export en mémoire | Les tests d’interface doivent contrôler le résultat après l’action et capturer toute erreur fugace | Bonne. Edge et AppTest, serveur jetable et capture des états | P1 · I01, I04–I05 | 1–2 j |
| Validité hors échantillon et analyse des refus | Les témoins de la PD déterminent le sous-graphe SCIP. Un échec documentaire ne devrait pas disparaître du bilan | Moyenne. Oracle indépendant, cas réservé et protocole prospectif | P2 · G06, G08 | 1–3 j |
