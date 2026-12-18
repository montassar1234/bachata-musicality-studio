# Cadrage de Bachata J&J Practice

Brouillon du cours 2. Blocs 1 et 2.

## 1. Métier aujourd’hui

Le projet vise un danseur amateur de bachata qui sait déjà tenir son pas de base et souhaite travailler sa musicalité avant un Jack & Jill. Le déclencheur retenu est une séance d’entraînement individuelle avant l’événement. La première compétence travaillée est de repérer le passage du *derecho* au *majao* en écoutant le changement de motif de la güira.

Dans les compétitions reconnues par le Bachata Dance Council, la musicalité comprend la capacité à percevoir les changements de rythme et de structure et à y répondre en dansant. Il existe déjà des supports d’entraînement. Carlos Cinta explique les motifs de bachata instrument par instrument dans *Bachata Breakdown*. BachataOn1 propose des vidéos annotées pour travailler le repérage du 1 et du 5. [Critères du Bachata Dance Council](https://bachatadancecouncil.com/judging-criteria-2/) · [Bachata Breakdown, iASO Records](https://iasorecords.com/release/bachata-breakdown) · [BachataOn1](https://bachataon1.com/en)

**Problématique.** Comment aider ce danseur à repérer un changement rythmique dans des extraits qu’il ne connaît pas encore, avec une correction dont la référence est vérifiable ?

### Parcours actuel à vérifier

| Étape | Acteur, outils et données | Mesure par séance et difficulté possible |
| --- | --- | --- |
| 1. Choisir ce qu’il veut travailler | Le danseur choisit un repère dans ses notes de cours, un tutoriel ou une analyse musicale. | Temps pour formuler un objectif observable. Un objectif général comme « améliorer ma musicalité » donne peu d’indications sur ce qu’il faut écouter. |
| 2. Trouver un extrait | Le danseur cherche un morceau ou un exemple dans une playlist, une vidéo ou une leçon spécialisée. | Temps de recherche et nombre de ressources ouvertes. Une ressource peut expliquer le rythme sans fournir un exemple de transition facile à isoler. |
| 3. Repérer un passage | Le danseur utilise les commandes du lecteur ou un minutage publié pour trouver le changement. | Nombre d’allers-retours dans le lecteur. Une entrée de voix ou un changement de volume peut attirer l’attention à la place du motif de percussion. |
| 4. S’entraîner | Il réécoute le passage, suit la pulsation et essaie de repérer à quel moment le motif change. | Nombre de réécoutes et nombre d’extraits distincts. À force de répétition, il peut mémoriser le moment sans reconnaître le motif sur un autre extrait. |
| 5. Vérifier son repère | Il compare ce qu’il a entendu à une analyse professionnelle ou sollicite un professeur s’il en a l’occasion. | Part des essais avec une correction vérifiable et délai d’obtention. L’annotation peut manquer sur certains morceaux. |
| 6. Décider de la suite | Le danseur répète l’exercice, change de morceau ou essaie de marquer la transition en dansant. | Temps total de séance et résultat sur un extrait inédit. Le danseur choisit la manière de traduire le changement dans son mouvement. |

### Trois irritants à mesurer

1. **Temps de préparation.** Mesurer les minutes entre le choix du repère et le début du premier exercice exploitable.
2. **Accès à une correction.** Calculer la proportion de tentatives pour lesquelles le danseur dispose d’un repère documenté ou d’un retour de professeur.
3. **Variété des exemples.** Compter les transitions distinctes travaillées par séance et vérifier si le repère est reconnu sur un extrait inédit.

Le goulot d’étranglement pressenti est la recherche d’extraits variés accompagnés d’une correction fiable. Les étapes et difficultés ci-dessus sont des hypothèses de terrain. Pour une observation exploratoire, relever les mesures sur quelques séances d’amateurs, la fréquence déclarée des séances par mois et les éventuels coûts de cours ou de ressources payantes.

## 2. Gen AI vs alternatives

**Sortie envisagée.** Générer par diffusion audio de courts extraits de percussion originaux autour d’une transition *derecho → majao*. Le premier exercice cible un indice précis, la güira qui passe des temps et contretemps aux temps principaux. Cette transition est décrite sur « Héroe Favorito » de Romeo Santos autour de 0:47 dans l’analyse de Leila Abdul-Rauf. [Analyse de la percussion publiée par Rocksmith](https://www.ubisoft.com/en-gb/game/rocksmith/plus/news-updates/3DgS3IltlNGQk5RL2CvHgZ/breaking-down-bachata-part-2-percussion)

| Approche | Apport pour le danseur | Limite ou question à vérifier |
| --- | --- | --- |
| Processus actuel | Écouter des morceaux existants et se guider avec une leçon, une annotation ou un professeur. Les titres publiés offrent de vrais contextes musicaux. | La disponibilité de corrections et le temps de préparation dépendent des ressources utilisées. Ces deux points sont à mesurer. |
| Règles et automatisation | Assembler des frappes courtes et longues sur une grille rythmique avec un tempo et une transition connus. Le [premier clip de référence](../guira_baseline_v2.wav) dure 16 s à 120 BPM, avec une transition programmée à 8 s. | La variété dépend du nombre de sons et de motifs disponibles ainsi que des règles de montage. Cette méthode est la référence sans IA générative. |
| ML/DL discriminatif | Entraîner un classifieur à repérer les passages *derecho* et *majao* dans des enregistrements existants pour aider à les indexer. | Il faut des exemples annotés. Le classifieur produit une étiquette ou un repère temporel à partir d’un extrait existant. |
| Gen AI et diffusion audio | Produire de nouveaux extraits d’entraînement avec des variations de timbre ou d’accompagnement tout en visant la même transition. | Vérifier que la pulsation est stable, que les motifs sont audibles et que la transition se situe au bon endroit avant d’utiliser un extrait dans l’exercice. |

**Décision de cadrage.** Conserver le montage à règles comme référence et tester la diffusion comme méthode de génération de variantes. Comparer les deux méthodes sur la même tâche d’écoute, avec des durées et tempos comparables. La question est de savoir si les extraits générés offrent une variété utile tout en gardant la transition aussi identifiable que dans les extraits programmés. Le moment exact où le rythme change dans chaque extrait généré devra être contrôlé avant de servir de correction.
