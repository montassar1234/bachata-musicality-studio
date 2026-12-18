# Bachata J&J Practice

**Dépôt GitHub public :** https://github.com/montassar1234/bachata-musicality-studio

Projet GenAI et Multi-LLM de l’ECE. Le premier exercice apprend à reconnaître le passage du *derecho* au *majao* à l’écoute de la güira.

## Documents du projet

- [Guide de démonstration professeur](docs/DEMO_PROFESSEUR.md)
- [Rapport final GenAI / Multi-LLM / Green AI](docs/rapport_final.md)
- [One-pager](docs/one_pager.md)
- [Rapport final PDF](output/pdf/rapport_final_bachata_musicality_studio.pdf)
- [One-pager PDF](output/pdf/one_pager_bachata_musicality_studio.pdf)
- [Audit final de conformité et message professeur](docs/audit_final_validation.md)
- [Décision de déploiement](docs/deployment_decision.md)
- [Runbook incident](docs/incident_runbook.md)
- [Preuve smoke test](evidence/smoke.json)
- [Mesures de charge](outputs/load_bachata_api.csv)
- [Comparaison réelle des cinq modèles locaux](experiments/results_multi/benchmark_modeles_gratuits.json) et [script reproductible](experiments/benchmark_modeles_gratuits.py)
- [Mesure CodeCarbon énergie/CO2e](experiments/results_multi/energy_co2e.csv) et [plan du corpus réel](data/real_corpus_plan.md)
- [Cadrage du cours 2 — points 1 à 4 (Word)](docs/cadrage_cours2_points_1_a_4.docx)
- [Présentation de soutenance avec le clip de güira et les LLM locaux (PowerPoint)](presentations/Bachata_JJ_Practice_Soutenance_LLM_Locaux.pptx)
- [Première preuve GenAI et architecture Multi-LLM cible](docs/04_poc_v1_plan_v2.md)
- [Contrat d’intégration du frontend Lovable avec l’API Python](docs/lovable_integration.md)

## Progression par séance

- **Cours 2 — cadrage.** Le Word contient les points 1 à 4. Il reste à rédiger le business case et le protocole de validation.
- **Première preuve GenAI.** Dix cas ont été gelés. La diffusion avant a été évaluée à deux niveaux de bruit. Un petit modèle de diffusion inverse produit maintenant des variantes d’intensité de güira. L’intérêt de ces variantes pour les danseurs reste à évaluer.
- **TP04 — intégration Multi-LLM.** Reprendre la V1 et comparer les stratégies mono-modèle, routage et cascade sur les mêmes cas.
- **TP05 — FinOps, Green AI et éthique.** Auditer les coûts, l’impact environnemental et les risques de la solution testée au TP04.

## Prototype audio

- [Clip de référence](guira_baseline_v2.wav) — 16 secondes à 120 BPM, avec un changement de motif à 8 secondes.
- [Script de génération](generate_baseline.py) — à lancer depuis ce dossier avec `python generate_baseline.py`.
- [Enregistrement source de Tim Ross](https://commons.wikimedia.org/wiki/File:G%C3%BCira.ogg) — güira publiée dans le domaine public.

## Interface de démonstration

Installer les dépendances puis lancer l’interface :

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

L’interface permet d’écouter le clip de référence, de générer un nouvel exercice avec un tempo, une mesure de transition et une variation contrôlés, puis de lancer l’analyse Multi-LLM. Le générateur audio est volontairement contrôlé et reproductible ; il constitue la démonstration GenAI audio du prototype, tandis que la cascade Qwen démontre le Multi-LLM.

## API locale pour Lovable

```powershell
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

L’API expose `/health`, `/generate-exercise`, `/extract-segment`, `/analyze-audio`, `/compare-answer` et `/multi-llm`. Le détail du contrat et les limites de `localhost` sont documentés dans [docs/lovable_integration.md](docs/lovable_integration.md).

## Reproduire la première expérience

Depuis ce dossier, avec Python 3.10 ou une version ultérieure.

```powershell
python -m experiments.run_diffusion
```

- [Cas utilisés](experiments/test_cases.jsonl) et [origine des données](data/manifest.md).
- [Résultats par cas](experiments/results/results.csv), [paramètres et trace](experiments/results/trace.json).
- WAV du cas à 120 BPM à écouter dans cet ordre. [Montage de référence](experiments/results/C01-B0.wav) · [Bruit au pas 15](experiments/results/C01-G1-A.wav) · [Bruit au pas 200](experiments/results/C01-G1-B.wav).

## Reproduire la diffusion inverse

```powershell
python -m experiments.run_reverse
```

Le script apprend à estimer le bruit sur des gains synthétiques, génère une nouvelle grille depuis du bruit pur et la rend en WAV avec les mêmes sons de güira. Il compare cette grille au montage fixe et à des règles qui tirent directement les gains au hasard.

- [Comparaison avec les références](experiments/results_reverse/results.csv) · [Paramètres du test](experiments/results_reverse/trace.json) · [Modèle ajusté](experiments/results_reverse/model.json).
- Deux sorties pour les mêmes tempo et repère. [Graine 41](experiments/results_reverse/C01-G2-s41.wav) · [Graine 42](experiments/results_reverse/C01-G2-s42.wav).

## Première explication avec un modèle local

La [fiche musicale](data/fiche_guira.json) résume les motifs décrits par Joan Soriano et ses musiciens. Le script ajoute les données du clip de référence et envoie l’ensemble avec la question à un modèle local. La fiche est fournie directement à ce stade.

Après installation d’Ollama et téléchargement de `qwen3:0.6b`, lancer depuis ce dossier :

```powershell
python -m experiments.expliquer_guira
```

Premier test local avec `qwen3:0.6b` et la question « Est-ce que la musique a accéléré ? » : le modèle a répondu « Oui » tout en mentionnant le tempo constant. Cette réponse contradictoire montre qu’un contrôle de qualité et d’autres essais sont nécessaires avant d’utiliser ses explications.

## Comparaison de deux modèles locaux

```powershell
python -m experiments.comparer_tempo
```

Le programme pose trois questions contrôlées à `qwen3:0.6b` et `qwen3:1.7b` : le changement de motif, le moment de la transition et l’élément rythmique modifié. Le [résultat](experiments/results_multi/questions.json) inclut les réponses, les contrôles et les durées.

Les contrôles sont des règles conservatrices propres à chaque question. Ils peuvent rejeter une réponse correcte et ne remplacent pas une évaluation générale. Une citation affichée ne prouve pas que le texte est fidèle à la source. La cascade appelle maintenant `qwen3:1.7b` uniquement après l’échec de `qwen3:0.6b`; cette optimisation réduit les appels lorsque le premier modèle est suffisant.

## Comparaison avec un autre modèle gratuit

Après `ollama pull gemma3:1b`, lancer :

```powershell
python -m experiments.benchmark_modeles_gratuits
```

Le protocole compare Qwen3 0.6B, Gemma 3 1B, DeepSeek-R1 1.5B, Llama 3.2 1B et Qwen3 1.7B sur 12 contextes musicaux structurés identiques. Les cinq modèles échouent à produire une réponse intégralement conforme au JSON attendu (0/12 chacun). Qwen3 0.6B est le plus rapide sur ce portable avec une latence médiane de 4,569 s, contre 5,028 s pour Gemma, 6,641 s pour Llama, 8,630 s pour DeepSeek et 8,491 s pour Qwen3 1.7B. Le test porte sur l'explication de faits fournis, et non sur une écoute directe de l'audio. Grok est documenté comme option cloud séparée, car son API nécessite une clé et une facturation à l'usage. Voir les réponses brutes et les limites dans le rapport.

Les modèles commerciaux plus puissants (Grok, GPT, Claude, Gemini) ne sont pas inclus dans le POC principal : leur usage implique généralement une API distante, une clé, un coût par token, une dépendance réseau et une gouvernance spécifique des données. Ils pourront faire l'objet d'une extension cloud séparée si un budget et une autorisation sont disponibles.

## Livrable final

- [Rapport de validation](docs/test_report.md)
- [Contrat API pour Lovable](docs/lovable_integration.md)
- [Résultats Multi-LLM](experiments/results_multi/questions.json)

Le frontend Lovable est API-ready. Le backend local est lancé avec `python -m uvicorn api:app --host 127.0.0.1 --port 8000`.
## Vidéo explicative

Une vidéo académique de 2 min 30 s présente le problème, l’architecture GenAI/Multi-LLM, les contraintes matérielles, Green AI et la résilience :

- [Vidéo explicative MP4](output/video/bachata_musicality_studio_explainer.mp4)
- [Script de voix off](output/video/voiceover_script_fr.txt)
- Génération reproductible : `python scripts/create_project_video.py`

## Interface Lovable intégrée

Le code frontend exporté de Lovable est intégré dans [`lovable-ui`](lovable-ui/). La démo locale utilise cette interface, un proxy HTTP et l’API FastAPI :

```powershell
cd lovable-ui/local-demo
python server.py
```

Puis ouvrir `http://127.0.0.1:5173`.

- [Vidéo de l’interface Lovable intégrée](output/video/bachata_musicality_studio_lovable_local_demo.mp4)

