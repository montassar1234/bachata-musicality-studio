# Intégration Lovable → API Python locale

Le frontend Lovable est le frontend de démonstration. Le moteur local reste Python, Librosa et Ollama.

## Lancer l’API

```powershell
python -m pip install -r requirements.txt
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Test de santé : `GET http://127.0.0.1:8000/health`.

Dans Lovable, définir :

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_USE_MOCKS=false
```

Une version Lovable publiée sur Internet ne peut pas accéder directement au `localhost` de l’étudiant. Pour une publication externe, il faudra déployer cette API Python sur un serveur HTTPS et remplacer `VITE_API_BASE_URL`.

## Endpoints

### `POST /generate-exercise`

Form-data : `bpm`, `scenario`, `bongo`, `variation`.

Scénarios : `Derecho → Majao`, `Majao → Mambo`, `Motif stable`.

### `POST /extract-segment`

Form-data : `file`, `excerpt` (`short` ou `long`), `start_seconds`.

Accepte les fichiers audio et vidéo. L’audio est converti en WAV puis mesuré.

### `POST /analyze-audio`

Form-data : `file`, `instrument`, `question`.

Retourne les mesures Librosa. Les appels Qwen sont séparés dans `/multi-llm` afin que le labo audio reste réactif ; la conclusion est indicative lorsqu’aucune annotation experte n’existe.

### `POST /compare-answer`

Form-data : `answer`, `expected`, `marker_seconds`, `expected_seconds`.

Retourne `Correcte`, `Partiellement correcte` ou `À corriger`.

### `POST /multi-llm`

Form-data : `question`, `context`, `comparison`.

`comparison=false` active la cascade ; `comparison=true` appelle les deux modèles.

## Limites assumées

- Ollama local n’est pas accessible depuis un Lovable publié sans déploiement backend.
- Librosa mesure le signal mais ne prouve pas seule qu’un motif est majao ou mambo.
- Le LLM explique les mesures ; il ne remplace pas une annotation musicale experte.
- Le frontend doit afficher une incertitude pour les morceaux réels non annotés.
## Transition locale

Une version locale légère de l’interface est fournie dans `lovable-bachata-ui-export/local-demo`. Elle ne dépend pas de Lovable ni de npm : elle est servie par `python server.py` et proxyfie l’API FastAPI sur `127.0.0.1:8000`.

