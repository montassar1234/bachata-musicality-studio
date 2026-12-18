# Runbook incident - Bachata Musicality Studio

## Symptôme : `/healthz` répond mais `/readyz` vaut 503

1. Vérifier `http://127.0.0.1:8000/healthz`.
2. Vérifier que Ollama répond sur `http://127.0.0.1:11434/api/tags`.
3. Vérifier que `qwen3:0.6b` et `qwen3:1.7b` sont installés avec `ollama list`.
4. Relancer Ollama si nécessaire.
5. Rejouer `/readyz`, puis un appel `/multi-llm`.

## Symptôme : timeout Multi-LLM

1. Conserver le `X-Trace-Id`, l’heure et le modèle appelé.
2. Vérifier la charge et la mémoire de la machine.
3. Rejouer d’abord avec `comparison=false` pour activer la cascade.
4. Si le premier modèle est indisponible, afficher une réponse indicative ou refuser proprement ; ne pas transférer automatiquement une musique vers un service cloud sans autorisation.

## Symptôme : erreur d’extraction MP3/WAV

1. Vérifier le format et la durée du fichier.
2. Rejouer `/extract-segment` avec un segment de 16 secondes.
3. Vérifier l’espace disque dans `experiments/results_multi/`.
4. Pour le `struct.error` historique, vérifier que le WAV de sortie ne recopie pas le nombre de frames de la source MP3 ; le correctif reconstruit l’en-tête avec les frames réellement écrites.

## Reprise et preuve

Après correction, conserver : statut `/healthz`, statut `/readyz`, `X-Trace-Id`, commande, modèle, latence et résultat. Le test contrôlé du 18 décembre 2026 a arrêté Ollama (PID documentés), conservé `/healthz=200` et `/readyz=503`, puis relancé Ollama avec retour de `/readyz=200`. Les preuves sont `evidence/resilience_before.json`, `evidence/resilience_during_outage.json` et `evidence/resilience_after.json`.
