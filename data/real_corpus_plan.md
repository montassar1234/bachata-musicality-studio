# Plan de constitution d’un corpus bachata réel

Le dépôt ne contient pas actuellement un corpus bachata réel annoté par plusieurs experts. Les fichiers synthétiques de `experiments/test_cases.jsonl` ne doivent pas être présentés comme des enregistrements réels.

## Données acceptées

- extraits courts fournis par le propriétaire ou enregistrés par l’auteur ;
- autorisation écrite de chaque personne identifiable dans une vidéo ;
- droit d’utilisation de l’audio ou enregistrement original ;
- conservation locale et durée de rétention documentée.

## Schéma d’annotation

Chaque extrait devra contenir :

`clip_id`, `source`, `rights_status`, `annotateur`, `avant`, `après`, `type_de_motif`, `moment_de_transition`, `tempo_stable`, `commentaire`.

## Procédure

1. Découper un extrait de 16 à 32 temps maximum.
2. Faire annoter chaque extrait indépendamment par au moins deux personnes connaissant la bachata.
3. Ne révéler la première annotation à la seconde personne.
4. Calculer l’accord sur le type de motif et le moment de transition.
5. Conserver les désaccords et les arbitrages dans un fichier séparé.
6. Ne publier aucun extrait sans preuve de droit.

Tant que ces conditions ne sont pas remplies, la validation sur musique réelle reste `ND` et le prototype ne fournit qu’un résultat indicatif.
