# Interface locale de transition

Cette version légère reprend le parcours de l’interface Lovable et appelle directement l’API FastAPI du projet Python. Elle ne demande ni crédits Lovable ni installation npm.

## Lancer

Terminal 1, dans `bachata-jj-practice` :

```powershell
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Terminal 2, dans ce dossier `local-demo` :

```powershell
python server.py
```

Ouvrir ensuite : <http://127.0.0.1:5173>

Les trois onglets sont disponibles : exercice généré, musique réelle et analyse multi-modèles. Le serveur proxy évite les problèmes de connexion du navigateur intégré ; le backend doit rester actif sur le port 8000.
