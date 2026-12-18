# One-pager - Bachata Musicality Studio

## Identité

**Projet :** Bachata Musicality Studio  
**Membre :** Montassar ZOUAGHI  
**Contribution :** travail individuel - cadrage, architecture, génération audio, API, interface, expérimentation, Multi-LLM, documentation et validation.  
**Dépôt GitHub :** https://github.com/montassar1234/bachata-musicality-studio

## Problématique

Les danseurs de bachata doivent reconnaître les motifs de güira et les changements de musicalité, mais ils disposent rarement d’un feedback immédiat. Le tempo peut rester stable tandis que le motif rythmique change ; une simple détection de BPM ne suffit donc pas.

## Solution

Une interface locale permet de :

- générer un exercice contrôlé de 16 secondes avec repère de transition ;
- importer MP3, WAV ou vidéo et extraire un segment ;
- mesurer le signal avec Librosa ;
- demander l’avis de Qwen3 0.6B puis de Qwen3 1.7B en cascade ;
- afficher une correction de référence pour les exercices générés et une incertitude pour la musique réelle non annotée.

## Architecture

`Interface local-demo -> proxy HTTP -> FastAPI -> conversion/extraction -> Librosa + générateur audio -> Ollama Qwen3 -> contrôle/fallback -> résultat et trace`

Qwen3 0.6B est le modèle principal. Qwen3 1.7B intervient lorsque le premier modèle échoue au contrôle. Les modèles sont exécutés localement pour éviter les coûts API et limiter l’exposition des données.

## Résultats principaux

- B0 : 10/10 cas techniques corrects ;
- diffusion avant faible bruitage : 10/10 ; bruitage fort : 2/10, avec 0/8 transitions retrouvées ;
- diffusion inverse G2 : 19/19 lignes évaluées correctes, mais diversité légèrement inférieure à la baseline stochastique B1 ;
- questions historiques : 3/3 passent le contrôle lexical du 0.6B ; un cas tempo déclenche le 1.7B ;
- comparaison stricte Qwen3 0.6B / Gemma 3 1B / DeepSeek-R1 1.5B / Llama 3.2 1B / Qwen3 1.7B sur 12 cas structurés : **0/12 réponses entièrement correctes pour chaque modèle** ; Qwen3 0.6B est le plus rapide avec une latence médiane de 4,569 s ;
- charge API locale : 4/4 succès en séquentiel, 6/6 à concurrence 3 ; p95 empirique 255,7 ms puis 875,2 ms.

## Limites et décision

Les résultats sont techniques et portent sur un petit jeu synthétique partageant le même timbre. Les modèles de langage interprètent des mesures et du contexte ; ils n’écoutent pas directement le fichier. Le contrôle lexical historique est insuffisant face au test JSON strict. Grok n’est pas benchmarké car son API est distante et facturée à l’usage. Une mesure CodeCarbon locale et une panne Ollama contrôlée sont archivées ; la CI, le dashboard et le monitoring permanent restent à compléter.

Les modèles commerciaux plus puissants (Grok, GPT, Claude, Gemini) ont été écartés du POC principal pour conserver un projet gratuit, local, reproductible et maîtrisé sur le plan des données.

**Décision : GO sous conditions pour une démonstration locale ; NO-GO pour une mise en production publique tant que les preuves manquantes ne sont pas produites.**
