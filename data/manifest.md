# Données de la première preuve GenAI

| Élément | Origine et droits | Usage |
| --- | --- | --- |
| `guira_tim_ross.wav` | Enregistrement de güira de Tim Ross, 30 juin 2008, mis dans le domaine public par son auteur. Copie convertie en WAV mono 16 bits à 44,1 kHz et filtrée. [Original sur Wikimedia Commons](https://commons.wikimedia.org/wiki/File:G%C3%BCira.ogg) | Grattements courts et longs du montage de référence. |
| `guira_baseline_v2.wav` | Montage du projet à partir des grattements de Tim Ross, à 120 BPM. | Référence à 16 secondes, transition programmée à 8 secondes. |
| `experiments/test_cases.jsonl` | Dix entrées synthétiques écrites pour le projet. Chaque entrée fixe un tempo, un repère ou son absence et une graine. | Cas gelés d’évaluation. Le montage et les deux variantes reçoivent les mêmes entrées. |
| `experiments/results/C01-*.wav` | Trois sorties du script, dérivées du cas C01 et du même enregistrement. | Écoute de comparaison entre le montage et deux niveaux de bruitage. |
| Gains synthétiques de `experiments/run_reverse.py` | Valeurs tirées par code pour quatre rôles rythmiques, avec une graine d’apprentissage distincte des graines de génération. | Ajuster les régressions de prédiction du bruit. Aucun WAV du jeu de test n’est utilisé pour cet ajustement. |
| `experiments/results_reverse/C01-*.wav` | Rendus de grilles obtenues par des règles stochastiques ou par diffusion inverse, à partir des mêmes grattements de Tim Ross. | Comparaison à tempo et position de transition constants. |

L’expérience de diffusion avant utilise une formule de bruitage sans entraînement. Les dix cas constituent un jeu de test technique des deux expériences. Ils partagent le même timbre et ne représentent pas dix enregistrements indépendants. Le détecteur utilise également un grattement de cet enregistrement comme gabarit. Une mesure sur des prises inédites serait nécessaire pour estimer la généralisation.

Les motifs rythmiques sont régis par le montage décrit dans le projet. [Démonstration de Joan Soriano et La Familia Soriano](https://iasorecords.com/release/bachata-breakdown-en-vivo)
