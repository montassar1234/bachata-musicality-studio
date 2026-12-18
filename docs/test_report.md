# Rapport de validation du livrable

## Tests exécutés

| Test | Résultat |
|---|---|
| Compilation `app.py`, `api.py`, générateur et analyseur | OK |
| Génération Derecho → Majao | OK, 16 s, transition 8 s |
| Génération Majao → Mambo | OK, 16 s, transition 8 s |
| Génération Motif stable | OK, 16 s, aucune transition |
| API `/health` | OK |
| API `/generate-exercise` | OK |
| API `/analyze-audio` sur WAV | OK |
| API `/compare-answer` | OK, verdict `Correcte` |
| Cascade `qwen3:0.6b` → `qwen3:1.7b` | OK |
| Analyse Librosa du signal | OK, tempo mesuré à 120.19 BPM sur le clip de référence |
| Import Python après intégration du guide de démonstration | OK |
| Interface Streamlit locale (`http://127.0.0.1:8501`) | OK, réponse HTTP 200 |
| API FastAPI `/health` | OK, modèles Qwen déclarés |
| API FastAPI `/generate-exercise` avec formulaire | OK, Derecho → Majao, 16 s, transition 8 s |
| Extraction d’un extrait MP3 après conversion WAV | OK, 16 s, sans erreur `struct.error` |
| API `/healthz` et en-tête `X-Trace-Id` | OK |
| API `/readyz` avec Ollama joignable | OK, `llm_check=reachable` |
| Charge `/generate-exercise`, concurrence 1 | 4/4, moyenne 256,2 ms, p95 empirique 255,7 ms |
| Charge `/generate-exercise`, concurrence 3 | 6/6, moyenne 819,6 ms, p95 empirique 875,2 ms |
| Export du rapport et du one-pager PDF | OK, rapport 5 pages, one-pager 1 page |
| Mesure CodeCarbon génération audio + cinq modèles | OK sous conditions, résultats dans `experiments/results_multi/energy_co2e.csv` |

## Limites assumées

- Les modèles locaux reçoivent les mesures audio et le contexte ; ils n’écoutent pas directement le fichier comme un humain.
- Une musique réelle sans annotation experte produit une analyse indicative, pas un verdict absolu.
- La classification automatique exacte de majao et mambo nécessite un corpus annoté d’extraits bachata.
- Le frontend Lovable est API-ready, mais `localhost` ne peut pas être appelé depuis une version publiée sans déployer l’API Python sur HTTPS.
- La mesure CodeCarbon est locale, courte et réalisée sur un seul passage ; elle ne doit pas être extrapolée à la production. Les tokens cloud, la CI, le dashboard et la panne contrôlée Ollama restent à compléter.
