# Décision de déploiement et readiness

Date : 18 décembre 2026  
Périmètre : poste local Windows, FastAPI + Ollama + interface `local-demo`.

## Flux

```mermaid
flowchart LR
  Browser[Browser local :5173] --> Proxy[server.py proxy]
  Proxy --> API[FastAPI :8000]
  API --> Audio[Librosa / génération WAV]
  API --> Ollama[Ollama :11434 non publié]
  API --> Media[Stockage temporaire d’extraits]
```

## Matrice readiness

| Critère | Seuil | Résultat observé | Provenance | Décision |
| --- | --- | --- | --- | --- |
| Fonctionnel | vraie génération + modèle déclaré | `/healthz` 200, génération 16 s, trace HTTP | `evidence/smoke.json` | OK |
| Readiness LLM | Ollama joignable | `/readyz` 200, `llm_check=reachable` lors du test | commande du 18/12/2026 | OK local |
| Capacité | deux paliers sans erreur | 4/4 puis 6/6, p95 255,7 puis 875,2 ms | `outputs/load_bachata_api.csv` | GO sous conditions |
| Fiabilité | panne et reprise prouvées | `/healthz=200`, `/readyz=503` pendant l’arrêt, puis `/readyz=200` après relance | `evidence/resilience_*.json` | OK local |
| Qualité Multi-LLM | au moins 10 cas communs | 3 questions + 1 cascade tempo archivées | `experiments/results_multi/` | À compléter |
| Green AI | énergie et CO2e sourcés | CodeCarbon local sur six opérations, un passage par opération | `experiments/results_multi/energy_co2e.csv` | GO sous conditions |
| Sécurité | Ollama non exposé, pas de secret | écoute locale et dépôt sans clé | configuration locale | OK POC |
| Reproductibilité | README + dépendances | commandes locales disponibles | `README.md` | OK POC |

## Décision

**GO sous conditions** pour démonstration et expérimentation académique locale.  
**NO-GO** pour publication Internet ou usage décisionnel tant que l’authentification, les quotas, le stockage, l’observabilité permanente et le benchmark indépendant ne sont pas ajoutés.

## Trois actions restantes

1. ajouter 10 cas réels annotés et comparer mono-0.6B, mono-1.7B, cascade ;
2. compléter les compteurs tokens/coûts cloud si une API distante est testée ;
3. ajouter CI, dashboard et alertes permanentes ; la reprise Ollama est désormais prouvée localement.
