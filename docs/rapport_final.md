# Rapport final - Bachata Musicality Studio

**Modules :** Generative AI and Diffusion Models ; Multi-LLM Architectures and Eco-Responsible AI  
**Auteur :** Montassar ZOUAGHI (travail individuel)  
**Date de validation locale :** 18 décembre 2026  
**Dépôt GitHub :** https://github.com/montassar1234/bachata-musicality-studio

## Résumé exécutif

Bachata Musicality Studio est un outil d’entraînement auditif pour les danseurs de bachata, en particulier pour un contexte Jack & Jill. L’utilisateur écoute un extrait, choisit le motif rythmique de la güira après un repère, puis reçoit une correction et une explication produite par une orchestration de modèles locaux.

Le projet comporte deux niveaux :

- **J1 - GenAI :** génération contrôlée de grilles audio de güira et expérimentation de bruitage/débruitage inspirée DDPM, avec une baseline déterministe et des sorties conservées ;
- **J2 - Multi-LLM / Green AI :** cascade Qwen3 0.6B puis Qwen3 1.7B, avec contrôle de réponse, comparaison ponctuelle, mesure de latence et analyse des coûts et limites environnementales.

Le prototype local est fonctionnel : interface, API FastAPI, génération audio, extraction MP3/WAV/vidéo, analyse Librosa et appels Ollama ont été testés. Une comparaison additionnelle de 12 cas structurés avec cinq modèles locaux révèle cependant que **aucun des cinq modèles ne respecte intégralement le contrat JSON demandé**. Une mesure CodeCarbon courte est également archivée. La décision actuelle est **GO sous conditions pour une démonstration locale et un POC pédagogique**, mais **pas GO pour une mise en production publique** : le corpus bachata annoté, le monitoring permanent, la panne contrôlée et la validation indépendante des réponses restent à compléter.

## 1. Problème métier, utilisateurs et valeur

### Persona et problème

Le persona est un danseur débutant ou intermédiaire qui souhaite reconnaître les changements de musicalité sans avoir immédiatement un professeur disponible. Le besoin porte sur le motif de la güira - derecho, majao, mambo ou stabilité du motif - et non sur une simple variation de BPM.

Le processus actuel est principalement humain :

1. le danseur écoute la chanson ;
2. il compte les temps et les phrases ;
3. il cherche un changement d’instrument ou d’accent ;
4. il propose une interprétation ;
5. un professeur ou partenaire confirme, corrige et explique.

Les irritants sont l’absence de feedback immédiat, la difficulté à mémoriser le nom des morceaux, l’ambiguïté des transitions et le risque de confondre changement de motif et changement de tempo. Ces irritants sont décrits qualitativement ; aucun volume d’utilisateurs ni gain de temps réel n’a encore été mesuré.

### Parcours cible

L’utilisateur importe un MP3/WAV ou une courte vidéo, ou génère un exercice contrôlé. L’API extrait un segment, mesure le signal, conserve le repère technique, appelle les modèles locaux pour l’explication, puis affiche la réponse avec une incertitude explicite. Pour un exercice généré, une référence connue permet une correction déterministe ; pour une musique réelle non annotée, le résultat reste indicatif.

### Alternatives comparées

| Approche | Avantage | Limite | Décision |
| --- | --- | --- | --- |
| Statu quo professeur/partenaire | Interprétation humaine riche | Feedback non disponible en permanence, coût de temps | Référence métier |
| Règles audio seules | Rapides, reproductibles, peu coûteuses | Dépendent du tempo et d’un timbre connu ; faible généralisation | Baseline B0 conservée |
| Classifieur discriminatif | Peut apprendre des classes sur un corpus annoté | Corpus bachata annoté absent ; ne génère pas d’exercices | Piste future |
| GenAI audio contrôlée | Produit des cas reproductibles et des variantes | Ne prouve pas l’utilité humaine ; diversité limitée | Retenue pour J1 |
| Multi-LLM local | Explications, cascade et fallback sans coût API direct | Latence et qualité variables ; le LLM n’écoute pas directement le fichier | Retenue pour J2 |

## 2. Données, droits et gouvernance

Le prototype utilise un enregistrement de güira attribué à Tim Ross et indiqué comme placé dans le domaine public sur Wikimedia Commons. Le montage `guira_baseline_v2.wav` est synthétique et produit à partir de ces grattements. Les dix cas de `experiments/test_cases.jsonl` sont écrits pour le projet ; ils ne représentent pas dix enregistrements réels indépendants.

La fiche musicale cite la page iASO Records consacrée à *Bachata Breakdown En Vivo* de Joan Soriano et ses musiciens. Cette fiche sert de contexte documentaire, pas de preuve automatique que le signal réel est un derecho ou un majao.

Limites de gouvernance : pas de corpus bachata annoté par plusieurs experts, pas de mesure inter-annotateur, pas de données personnelles nécessaires au POC et pas de stockage persistant utilisateur. Un fichier importé est temporairement converti et un extrait local est conservé dans `experiments/results_multi/` pour la session de démonstration ; une politique de rétention doit être ajoutée avant tout usage public.

## 3. Architecture

### V1 - baseline mono-modèle / règles

```mermaid
flowchart LR
  U[Danseur] --> UI[Interface locale Lovable-like]
  UI --> API[FastAPI]
  API --> LIB[Librosa : tempo, énergie, spectre]
  API --> GEN[Générateur audio contrôlé]
  GEN --> WAV[WAV de sortie]
  LIB --> RES[Mesures + correction]
  WAV --> UI
  RES --> UI
```

### V2 - Multi-LLM et contrôle

```mermaid
flowchart LR
  U[Danseur] --> UI[Interface Exercice / Musique réelle]
  UI --> API[FastAPI + proxy local]
  API --> PREP[Conversion et extraction segment]
  PREP --> MEAS[Librosa : mesures audio]
  MEAS --> CTX[Contexte structuré + fiche musicale]
  CTX --> L1[Qwen3 0.6B]
  L1 --> QC{Contrôle format / question}
  QC -->|valide| OUT[Réponse sourcée + incertitude]
  QC -->|échec| L2[Qwen3 1.7B]
  L2 --> OUT
  OUT --> LOG[Résultat, durée, statut, trace HTTP]
  OUT --> UI
```

Les modèles sont distincts et ont un rôle précis : Qwen3 0.6B est le modèle principal à faible coût de calcul ; Qwen3 1.7B est le fallback pour une réponse qui échoue au contrôle. La cascade n’est pas un MoE interne : il s’agit de deux appels explicites à deux modèles locaux Ollama.

### Justification du choix Qwen3 face à Gemma 3

La machine de validation est un portable Windows 11 avec Intel i5-1135G7 (4 cœurs, 8 threads), 7,75 Go de RAM et NVIDIA MX350 (2 Go de mémoire vidéo). Les modèles plus lourds ne sont pas exclus par principe, mais cette machine rend prioritaires la mémoire et le temps de réponse. Les tailles locales observées avec `ollama list` sont 522 Mo pour Qwen3 0.6B, 806 Mo pour Gemma 3 1B et 1,4 Go pour Qwen3 1.7B. Pendant le test, Ollama a indiqué une exécution 100 % GPU pour le 0.6B et 60 % CPU / 40 % GPU pour le 1.7B ; ces états sont ponctuels, pas un profilage matériel complet.

Nous avons ajouté trois alternatives gratuites exécutables localement : **Gemma 3 1B**, **DeepSeek-R1 1.5B** et **Llama 3.2 1B**. Les tags officiels sont [Qwen3](https://ollama.com/library/qwen3/tags), [Gemma 3 1B](https://ollama.com/library/gemma3:1b) et DeepSeek-R1. DeepSeek-R1 1.5B est une distillation basée sur Qwen-2.5 ; il est donc une alternative de modèle, mais pas une famille d’entraînement totalement indépendante. Les licences doivent être vérifiées séparément avant distribution ; gratuit en exécution locale ne signifie pas licence identique.

Le protocole reproductible est dans `experiments/benchmark_modeles_gratuits.py` et ses réponses brutes dans `experiments/results_multi/benchmark_modeles_gratuits.json` : 12 cas synthétiques comprenant transitions dans les deux sens, stabilité du motif et information inconnue. Chaque modèle reçoit les mêmes faits structurés, la même consigne française, `temperature=0`, `think=false` et une sortie JSON demandée. Un appel de préchauffage par modèle est exclu des durées. Les passages sont groupés par modèle ; il n'y a qu'un passage par cas. **Aucun modèle n'écoute le son dans ce test.** La correction exige les cinq champs de décision exacts, notamment `tempo_change=false` quand le tempo est stable et `changement=null` quand le motif est inconnu.

| Modèle local | Taille locale | Contrat entièrement correct | Latence médiane | p95 empirique | Lecture |
| --- | ---: | ---: | ---: | ---: | --- |
| Qwen3 0.6B | 522 Mo | 0/12 | 4,569 s | 5,025 s | Plus rapide, mais omet souvent les motifs |
| Gemma 3 1B | 806 Mo | 0/12 | 5,028 s | 8,752 s | Change parfois les clés et déduit un changement de tempo |
| Llama 3.2 1B | 1,3 Go | 0/12 | 6,641 s | 8,261 s | Sortie non conforme au contrat strict |
| DeepSeek-R1 1.5B | 1,1 Go | 0/12 | 8,630 s | 10,160 s | Plus lent et produit des champs non conformes |
| Qwen3 1.7B | 1,4 Go | 0/12 | 8,491 s | 12,396 s | Reprend mieux les motifs, mais met souvent `tempo_change=null` |

Ce résultat **ne prouve pas une meilleure qualité de Qwen3**. Il justifie uniquement Qwen3 0.6B comme **premier appel le plus rapide dans le prototype actuel**, sous contrôle déterministe ; aucun des modèles ne constitue encore un fallback fiable pour une réponse JSON stricte. La comparaison montre précisément pourquoi une réponse fluide en langage naturel ou une validation par mots clés ne suffit pas. Avant validation métier, il faut corriger le contrat de sortie, relancer les mêmes cas et faire vérifier un échantillon de réponses par un enseignant ou danseur expert. Les modèles gratuits exécutés localement évitent les frais d’API ; leur mesure énergétique reste limitée à un protocole CodeCarbon court.

**Grok** n’a pas été inclus dans le benchmark local : l’API officielle xAI nécessite une clé et une facturation à l’usage. Il peut constituer une comparaison cloud séparée, avec mesure du coût par token, de la latence réseau et des règles de confidentialité ; il ne doit pas être présenté comme un modèle local gratuit dans ce projet.

### Pourquoi les modèles commerciaux plus puissants ont été écartés

Des modèles commerciaux plus puissants, par exemple les offres payantes de Grok, GPT, Claude ou Gemini, auraient pu être étudiés dans une comparaison cloud. Ils ont été écartés du protocole principal pour quatre raisons :

- le projet doit rester exécutable sans abonnement ni clé API payante ;
- le coût par token peut varier selon le modèle, le volume et les appels de fallback ;
- l’appel distant ajoute une dépendance réseau et rend la reproductibilité plus difficile ;
- l’envoi d’extraits audio vers un service externe pose une question de confidentialité et de gouvernance des données.

Cette décision ne signifie pas que les modèles commerciaux sont moins performants. Elle signifie que leur coût et leurs contraintes ne correspondent pas à l’enveloppe de ce POC individuel. Une comparaison cloud pourrait être ajoutée dans une extension séparée, avec une clé autorisée, un budget plafonné et un tableau coût/latence/qualité distinct. Les modèles locaux gratuits retenus restent donc un compromis entre qualité observable, ressources matérielles, coût direct nul et contrôle des données.

Le frontend publié Lovable ne peut pas appeler le `localhost` de l’étudiant. Pour la démonstration, `local-demo/server.py` sert l’interface et proxyfie `/api/*` vers FastAPI sur le port 8000. Une publication réelle demanderait un backend HTTPS, une authentification, des quotas et des logs protégés.

## 4. Jalon J1 - GenAI et diffusion

### Hypothèses

- **H1 valeur technique :** sur le jeu synthétique gelé, un bruitage faible conserve le repère détectable, alors qu’un bruitage fort dégrade la détection ;
- **H1b génération :** une diffusion inverse sur une grille de gains peut produire plusieurs variantes tout en conservant le repère de transition.

### Protocole

Le jeu comporte dix cas : huit transitions annotées, un cas sans transition et un cas de tempo incompatible. Les mêmes entrées, graines et critères sont utilisés entre B0, G1-A et G1-B. La première expérience applique un bruitage avant à deux niveaux ; la seconde ajuste de petites régressions linéaires pour une diffusion inverse sur des gains de güira. Les sorties et traces sont conservées dans `experiments/results/` et `experiments/results_reverse/`.

### Résultats mesurés

| Variante | Cas corrects | Taux | Latence moyenne | Interprétation |
| --- | ---: | ---: | ---: | --- |
| B0 montage déterministe | 10/10 | 100 % | 209,3 ms | Référence contrôlée |
| G1-A bruitage faible, pas 15 | 10/10 | 100 % | 592,1 ms | Repères conservés, SNR médian autour de +1,33 dB sur les transitions |
| G1-B bruitage fort, pas 200 | 2/10 | 20 % | 594,5 ms | 0/8 transition retrouvée ; le cas stable et le refus restent corrects |
| B1 gains tirés par règles | 19/19 lignes évaluées | 100 % | 221,2 ms | Variété de gains, baseline stochastique |
| G2 diffusion inverse | 19/19 lignes évaluées | 100 % | 221,5 ms | Repère conservé, diversité RMS légèrement inférieure à B1 |

Sur C01, le repère attendu à 8 s est retrouvé par B0 et G1-A, mais pas par G1-B. Pour la diffusion inverse, l’écart RMS entre graines est de 0,1265 pour B1 et 0,1205 pour G2 sur C01. Ces résultats montrent une preuve technique de génération contrôlée, pas une preuve d’utilité pédagogique ni de généralisation à des enregistrements bachata réels.

### Limites J1

Le timbre et le gabarit sont partagés entre les cas. Le détecteur connaît le tempo et la position attendue sert à vérifier le résultat. Il n’existe pas encore de test d’écoute humain ni de corpus réel annoté ; le protocole prévu est décrit dans `data/real_corpus_plan.md`. La diffusion inverse est un prototype pédagogique sur grille de gains, pas un modèle audio génératif pré-entraîné.

## 5. Jalon J2 - Multi-LLM

### Baseline et stratégie

La baseline est Qwen3 0.6B seul. La V2 est une cascade : appel du 0.6B, contrôle spécifique de la question, puis appel du 1.7B uniquement en cas d’échec. Le mode comparaison appelle les deux modèles pour exposer le compromis qualité-latence.

### Résultats observés

Dans `experiments/results_multi/questions.json`, les trois questions contrôlées - rythme, moment de transition, motif - ont été validées par Qwen3 0.6B seul, avec des durées observées de 1,65 s, 0,61 s et 0,67 s. Dans `tempo.json`, Qwen3 0.6B échoue au contrôle après 44,91 s ; Qwen3 1.7B est ensuite validé après 28,50 s. Ce cas documente réellement le fallback, mais il est coûteux et la taille de l’échantillon est insuffisante pour conclure à un gain général.

La comparaison de modèles sur 12 cas structurés est désormais mesurée dans `benchmark_modeles_gratuits.json`, avec latences, réponses brutes et comptes de tokens Ollama. Elle met en échec le contrat JSON complet pour les cinq modèles. Cela ne remplace ni une comparaison **des stratégies** mono-modèle/cascade sur un corpus audio réel, ni une validation indépendante de la qualité musicale ; ces deux éléments restent **ND**. Les trois questions historiques de `questions.json` utilisaient un contrôle lexical plus permissif et ne doivent pas être interprétées comme une précision musicale de 100 %.

### Garde-fous

- contrôle de réponses adapté aux questions gelées ;
- distinction entre mesures audio et interprétation du LLM ;
- indication « résultat indicatif » en l’absence d’annotation experte ;
- fallback vers le modèle 1.7B ;
- trace HTTP `X-Trace-Id` ajoutée par l’API ;
- aucun secret ni appel cloud dans le dépôt.

## 6. Performance, FinOps et Green AI

### Charge API mesurée

Le 18 décembre 2026, sur la machine locale, quatre requêtes séquentielles de génération audio ont toutes réussi : moyenne 256,2 ms, p95 empirique 255,7 ms. À concurrence 3 sur six requêtes, les six ont réussi : moyenne 819,6 ms, p95 empirique 875,2 ms. N est petit, le matériel n’est pas caractérisé dans la trace et ces valeurs ne constituent pas un SLO de production.

### Coût

Le coût financier direct d’appel API observé est 0 EUR, car les modèles sont locaux. Cela ne signifie pas que le coût total est nul : électricité, matériel, maintenance, stockage, temps de contrôle et support restent à intégrer. Les tokens et tarifs cloud ne sont pas disponibles ; ils sont donc marqués ND.

### Energie et CO2e

Une première mesure locale a été réalisée avec CodeCarbon et conservée dans `experiments/results_multi/energy_co2e.csv`. Sur un passage par opération, les consommations observées sont : génération audio 0,001414 Wh ; Qwen3 0.6B 0,045645 Wh ; Gemma 3 1B 0,061275 Wh ; Llama 3.2 1B 0,076143 Wh ; DeepSeek-R1 1.5B 0,133312 Wh ; Qwen3 1.7B 0,121326 Wh. Les émissions correspondantes sont également conservées dans le CSV.

Ces valeurs sont **mesurées par CodeCarbon sur cette machine**, mais elles restent indicatives : un seul passage par opération, durée courte, mesure logicielle, puissance GPU partiellement observable et aucune extrapolation à un autre poste. L’énergie et le CO2e ne sont donc plus `ND` pour ce protocole précis, mais restent `ND` pour un usage général ou une production. Le cas DeepSeek-R1 a consommé 0,133312 Wh et n’a pas renvoyé d’explication ; cela doit être interprété comme le coût d’un appel échoué, pas comme une mesure de qualité.

### Optimisation

La cascade est le levier implémenté : elle évite le second appel lorsque le premier modèle passe le contrôle. Sur les trois questions de `questions.json`, le taux d’escalade observé est 0/3 ; sur la question tempo, il est 1/1. Le gain de coût/énergie n’est pas chiffrable sans mesure de ressources par appel.

## 7. Industrialisation et résilience

### Déploiement reproductible

```powershell
cd bachata-jj-practice
python -m pip install -r requirements.txt
python -m uvicorn api:app --host 127.0.0.1 --port 8000
cd ..\lovable-bachata-ui-export\local-demo
python server.py
```

L’interface est accessible sur `http://127.0.0.1:5173`. Les endpoints `/healthz` et `/readyz` distinguent l’API joignable du moteur Ollama réellement accessible. Un identifiant `X-Trace-Id` est ajouté à chaque réponse HTTP.

### Preuves disponibles

- compilation Python et import : OK ;
- smoke test réel : `evidence/smoke.json` ;
- charge à deux paliers : `outputs/load_bachata_api.csv` ;
- énergie et CO2e CodeCarbon : `experiments/results_multi/energy_co2e.csv` ;
- tests MP3/WAV et correction du `struct.error` : `docs/test_report.md` ;
- code, artefacts audio, CSV et traces dans le dépôt.

### Gaps d’industrialisation

Il n’y a pas encore de Docker Compose, de CI distante, de base de données persistante, de dashboard LLMOps ni d’alerte automatique déclenchée. Une panne Ollama a été simulée avec preuve avant/après dans `evidence/resilience_before.json`, `evidence/resilience_during_outage.json` et `evidence/resilience_after.json`. La décision est donc **GO sous conditions** pour un POC local et **NO-GO** pour une exposition publique.

## 8. Business case et ROI

Les chiffres ci-dessous sont des **estimations illustratives**, pas des résultats mesurés. Ils montrent la méthode demandée et doivent être remplacés par des données d’usage réelles.

Hypothèses centrales : 1 200 sessions/an, 10 minutes économisées par session, 2 minutes de revue supplémentaire, coût horaire chargé 30 EUR/h, investissement initial estimé 2 000 EUR, exploitation locale allouée 600 EUR/an.

| Scénario | Volume | Gain net opérationnel estimé | Coût année 1 estimé | ROI indicatif |
| --- | ---: | ---: | ---: | ---: |
| Pessimiste | 600 sessions, 5 min gagnées, 3 min revue | -300 EUR/an | 3 500 EUR | -108,6 % |
| Central | 1 200 sessions, 10 min gagnées, 2 min revue | 3 600 EUR/an | 2 600 EUR | 38,5 % |
| Optimiste | 3 000 sessions, 15 min gagnées, 1 min revue | 9 750 EUR/an | 2 900 EUR | 236,2 % |

Le ROI ne sera défendable qu’après mesure du volume réel, du temps réellement économisé, de la qualité de l’apprentissage et du coût de supervision. La valeur actuelle est donc une hypothèse de produit pédagogique, non un ROI démontré.

## 9. Risques, éthique et limites

| Risque | Effet | Réduction |
| --- | --- | --- |
| Hallucination du LLM | Explication musicale fausse | Source affichée, contrôle, fallback et incertitude |
| Généralisation faible | Mauvaise classe sur une chanson réelle | Corpus annoté, plusieurs experts, abstention |
| Droits musicaux | Usage non autorisé d’un morceau | Extraits autorisés, données publiques ou accord du propriétaire |
| Exposition backend | Accès direct à Ollama ou aux fichiers | Local uniquement, proxy, pas de port Ollama publié |
| Coût/latence | UX ou ROI négatif | Cascade, timeout, mesure p95, budget |
| Biais culturel | Motifs réduits à une fiche unique | Validation par danseurs et musiciens bachata |

## 10. Décision finale et prochaines actions

**Décision : GO sous conditions pour démonstration locale et poursuite académique.**

Conditions restantes :

1. ajouter un jeu réel annoté par des experts et au moins dix cas Multi-LLM indépendants ;
2. répéter énergie/CO2e sur plusieurs passages et compléter les tokens/coûts si une API distante est testée ;
3. ajouter CI, dashboard minimal et alertes permanentes ;
4. renseigner la contribution individuelle dans le mail final.

La solution est démontrable et reproductible sur poste local, mais les résultats actuels ne doivent pas être présentés comme une classification musicale générale ni comme un ROI observé.
