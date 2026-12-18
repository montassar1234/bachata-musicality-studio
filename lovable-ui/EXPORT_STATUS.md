# Export de l’interface Lovable

Cette archive contient les fichiers source récupérés depuis l’éditeur Lovable (composants Bachata, couche API typée et composants UI). Le téléchargement « Download » de Lovable exporte un fichier à la fois dans l’espace gratuit ; l’export complet nécessite la synchronisation GitHub/GitLab ou un téléchargement de codebase disponible dans le compte.

Le projet Lovable reste disponible ici :
`https://lovable.dev/projects/7474c6ca-2954-49e0-b38c-ac255e0c1908`

## Utilisation

1. Copier les fichiers dans un projet React/Vite Lovable ou dans un nouveau projet.
2. Installer les dépendances indiquées dans `package.json`.
3. Créer `.env` à partir de `.env.example` :

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_USE_MOCKS=false
```

4. Lancer l’API Python du projet Bachata : `python -m uvicorn api:app --reload --port 8000`.

L’interface est prête à appeler l’API locale, mais le dépôt Python Streamlit reste le livrable principal et entièrement vérifié.

## Transition locale terminée

Le dossier `local-demo/` est une version légère et directement exécutable de l’interface :

```powershell
cd local-demo
python -m http.server 5173
```

Lancer l’API Python sur le port 8000, puis ouvrir `http://127.0.0.1:5173`. Cette version permet de montrer les onglets Exercice, Musique réelle et Multi-modèles sans consommer de crédits Lovable.
