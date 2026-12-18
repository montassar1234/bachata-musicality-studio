# Démonstration professeur — Bachata Musicality Studio

## Objectif en 30 secondes

Le projet entraîne un danseur à reconnaître un changement de motif rythmique de la güira dans la bachata. Il montre deux briques du cours :

- **GenAI audio contrôlée** : génération reproductible d’un exercice de 16 secondes, avec transition connue à 8 secondes ;
- **Multi-LLM** : deux modèles locaux Qwen répondent séparément, puis leurs réponses sont comparées par une couche de contrôle.

## Installation

Depuis le dossier du projet :

```powershell
python -m pip install -r requirements.txt
```

Pour la partie Multi-LLM locale, installer Ollama puis télécharger les modèles :

```powershell
ollama pull qwen3:0.6b
ollama pull qwen3:1.7b
```

## Démonstration conseillée

### 1. Interface utilisateur

```powershell
python -m streamlit run app.py
```

Dans le navigateur :

1. choisir **Derecho → Majao** ;
2. cliquer sur **Générer l’exercice** ;
3. écouter le clip et demander à l’étudiant d’identifier le moment du changement ;
4. afficher la réponse attendue : transition à 8 secondes ;
5. ouvrir l’onglet **Analyse Multi-LLM**.

Dans le labo **Musique réelle**, après avoir choisi un motif, le bloc **Avis des modèles locaux** affiche maintenant séparément la réponse de `qwen3:0.6b` et celle de `qwen3:1.7b`, avec le résultat du contrôle.

### 2. Montrer l’API utilisée par l’interface moderne

Dans un second terminal :

```powershell
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Puis vérifier :

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Résultat attendu : `status = ok`, avec `qwen3:0.6b` et `qwen3:1.7b`.

Exemple de génération :

```powershell
$body = 'scenario=Derecho%20%E2%86%92%20Majao&bongo=true&bpm=120'
Invoke-RestMethod http://127.0.0.1:8000/generate-exercise `
  -Method Post -ContentType 'application/x-www-form-urlencoded' -Body $body
```

### 3. Montrer le Multi-LLM

```powershell
python -m experiments.comparer_tempo
```

Le fichier `experiments/results_multi/questions.json` conserve les questions, les réponses des modèles, le contrôle et la durée. Le routage appelle d’abord `qwen3:0.6b`, puis `qwen3:1.7b` si le premier résultat échoue au contrôle.

## Message à dire au professeur

> « Je ne demande pas au LLM d’inventer une vérité musicale. Le signal audio est mesuré par Librosa et le modèle reçoit ces mesures ainsi qu’une fiche musicale contrôlée. Deux modèles locaux Qwen répondent indépendamment ; une règle de validation compare leurs réponses à l’attendu. La génération audio sert à produire des cas de test reproductibles, et le module musique réelle accepte ensuite un extrait MP3/WAV/MP4/MOV. »

## Limites à présenter honnêtement

- Les modèles Qwen locaux ne sont pas des systèmes audio natifs : ils interprètent des mesures et du contexte, pas le fichier comme une oreille humaine.
- La classification automatique de *derecho*, *majao* et *mambo* reste indicative sans corpus bachata annoté par des experts.
- L’interface Lovable est une couche frontend API-ready ; le backend Python local doit être lancé séparément.

## Fichiers importants

- `app.py` : interface Streamlit et parcours utilisateur ;
- `api.py` : API FastAPI ;
- `generate_baseline.py` : génération du clip de référence ;
- `experiments/comparer_tempo.py` : comparaison Multi-LLM ;
- `docs/test_report.md` : résultats et limites ;
- `presentations/Bachata_JJ_Practice_Soutenance_LLM_Locaux.pptx` : support de soutenance.
