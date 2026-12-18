# Audit final de conformité

**Projet :** Bachata Musicality Studio  
**Auteur :** Montassar ZOUAGHI — travail individuel  
**Date de l’audit :** 18 décembre 2026  
**Conclusion :** **GO sous conditions** pour une démonstration locale ; **NO-GO** pour une publication publique.

## 1. Tableau de conformité

| Exigence du professeur | Fichier ou preuve | Statut | Correction nécessaire |
|---|---|---|---|
| Dépôt GitHub accessible | `README.md`, rapport, one-pager, dépôt public | **OK** | URL vérifiée : https://github.com/montassar1234/bachata-musicality-studio |
| Rapport argumenté | `docs/rapport_final.md`, `output/pdf/rapport_final_bachata_musicality_studio.pdf` | **OK** | Remplacer le placeholder GitHub |
| One-pager d’une page | `docs/one_pager.md`, PDF associé | **OK** | Remplacer le placeholder GitHub |
| Problématique et hypothèses | Sections 1 et 4 du rapport | **OK** | Ajouter une validation utilisateur si disponible |
| Architecture GenAI | V1, V2, `docs/04_poc_v1_plan_v2.md` | **OK** | Rappeler que la diffusion audio est un prototype pédagogique |
| Architecture Multi-LLM | `api.py`, `experiments/benchmark_modeles_gratuits.py` | **OK** | La cascade de démonstration utilise Qwen ; le benchmark compare cinq modèles |
| Baseline | Résultats B0, B1 et `questions.json` | **OK** | Ne pas présenter le contrôle lexical comme une précision musicale générale |
| Protocole expérimental | `test_cases.jsonl`, scripts et traces | **OK** | Corpus synthétique, petit échantillon et limites explicitement indiqués |
| Comparaison qualité/latence | `benchmark_modeles_gratuits.json` | **OK sous conditions** | Les cinq modèles font 0/12 au contrat JSON strict ; corriger le contrat avant usage métier |
| Coûts directs | `outputs/finops_green.csv` | **OK** | 0 EUR est uniquement le coût API local observé |
| Tokens | Benchmark JSON, `outputs/finops_green.csv` | **PARTIEL** | Les compteurs Ollama sont présents dans le benchmark ; le coût par token cloud reste ND |
| Énergie et CO2e | `outputs/finops_green.csv`, `experiments/results_multi/energy_co2e.csv`, rapport | **OK sous conditions** | Mesure CodeCarbon locale réalisée ; répéter plusieurs passages ou utiliser un wattmètre pour une mesure production |
| Business case et ROI | Section 8 du rapport | **OK sous conditions** | Les scénarios sont explicitement illustratifs, pas un ROI observé |
| Déploiement et tests | `README.md`, `docs/test_report.md`, `evidence/smoke.json` | **OK** | Rejouer les commandes sur le poste de remise si nécessaire |
| Charge | `outputs/load_bachata_api.csv` | **OK sous conditions** | Petit N ; ne constitue pas un SLO de production |
| Monitoring et traçabilité | `X-Trace-Id`, `/healthz`, `/readyz` | **PARTIEL** | Pas encore de dashboard ni d’alerte permanente |
| Résilience | `docs/incident_runbook.md`, `docs/deployment_decision.md`, `evidence/resilience_*.json` | **OK sous conditions** | Panne et reprise Ollama prouvées localement ; ajouter des alertes permanentes pour la production |
| Modèles payants écartés | Section dédiée du rapport et du one-pager | **OK** | Grok/GPT/Claude/Gemini sont identifiés comme options cloud payantes |
| Limites matérielles | Section choix des modèles | **OK** | 7,75 Go RAM, i5-1135G7, MX350 2 Go documentés |
| Contributions individuelles | Rapport et one-pager | **OK** | Travail individuel indiqué |
| Secrets et variables | Dépôt local inspecté ; aucun secret archivé | **OK** | Ajouter `.env.example` si une intégration cloud est ajoutée |

## 2. Décision

Le projet est présentable pour une démonstration académique locale. Les résultats sont reproductibles sur l’environnement documenté et les limites sont signalées. La mise en production publique n’est pas validée à ce stade, car il manque un monitoring permanent et un corpus réel annoté. Une mesure CodeCarbon locale et une panne Ollama contrôlée existent, mais la mesure énergétique reste courte et indicative.

## 3. Actions prioritaires avant l’envoi

### Bloquant

1. Vérifier que le professeur peut accéder au dépôt.

### Important

1. Corriger le contrat JSON ou assouplir le validateur après revue humaine.
2. Répéter la mesure d’énergie sur plusieurs passages ou avec un wattmètre si une décision production est nécessaire.
3. Ajouter un monitoring permanent et des alertes avant toute exposition publique.

### Facultatif

1. Comparer un modèle cloud payant avec un budget plafonné.
2. Ajouter un dashboard de latence et d’erreurs.
3. Constituer un corpus bachata réel annoté par plusieurs experts.

## 4. Message prêt à envoyer

Bonjour Monsieur,

Veuillez trouver ci-joint les éléments de validation de mon projet individuel **Bachata Musicality Studio** :

- dépôt GitHub : https://github.com/montassar1234/bachata-musicality-studio ;
- rapport final : problématique, architecture GenAI/Multi-LLM, protocole, résultats, limites, business case et industrialisation ;
- one-pager : synthèse du projet et de ma contribution individuelle.

Le prototype est validé pour une démonstration locale. Les modèles locaux Qwen3, Gemma 3, DeepSeek-R1 et Llama ont été comparés sur un protocole identique. Les coûts API directs sont nuls dans le parcours local testé. Une mesure CodeCarbon courte et une preuve de panne/reprise Ollama sont fournies ; la validation sur un corpus bachata réel et le monitoring permanent restent des limites et travaux futurs.

Cordialement,  
Montassar ZOUAGHI
