# Première preuve GenAI et architecture Multi-LLM cible

## Question et périmètre

Bachata J&J Practice entraîne des danseurs à repérer le passage entre deux motifs de güira. Le clip de référence à 120 battements par minute change de motif à 8 secondes. La première expérience vérifie à quel niveau de bruitage cet indice devient difficile à exploiter pour un détecteur automatique.

**Hypothèse de travail.** Sur les huit clips avec changement, un pas de diffusion avant (t=15) conserve au moins sept transitions détectables. Un pas (t=200) en conserve moins. Le seuil est une hypothèse technique pour ce petit jeu synthétique. La capacité d’un danseur à entendre le changement reste à évaluer.

## Système exécuté

- **B0** réutilise le montage Python à règles. Il produit un WAV et un repère programmé pour chaque cas valide. Le cas C01 reproduit le WAV de référence à l’octet près.
- **G1-A et G1-B** exécutent `q_sample` sur le même WAV. Le script combine le signal propre et un bruit gaussien selon le calendrier DDPM. Le pas (t) est le seul facteur modifié entre les deux configurations. La graine et le tirage du bruit sont communs pour un même cas.
- **Contrôle commun.** Pour chaque mi-temps, le détecteur cherche la forme d’un grattement court connu par corrélation. Il cherche ensuite une limite de mesure qui sépare les temps avec et sans grattement intermédiaire. Le tempo est fourni et la position réelle du changement est utilisée uniquement pour vérifier le résultat.

Le [jeu gelé](../experiments/test_cases.jsonl) comprend dix cas. Huit demandent un repère, dont un changement très précoce (C07) et un changement tardif (C08). Le cas C09 ne doit déclencher aucune alerte. C10 doit refuser le tempo incompatible, qui superposerait les grattements.

La [trace](../experiments/results/trace.json) contient le calendrier linéaire de bruit, les pas, les seuils, les paramètres du détecteur, les empreintes des entrées et le contexte d’exécution. Ce test de diffusion avant s’exécute sur CPU avec Python et la bibliothèque standard.

## Résultats de la première exécution

| Variante | Transitions retrouvées au bon repère (mesuré) | SNR médian sur les 8 clips annotés (calculé) |
| --- | ---: | ---: |
| B0 · montage Python | 8/8 | Sans ajout de bruit |
| G1-A · pas 15 | 8/8 | +1,33 dB |
| G1-B · pas 200 | 0/8 | −20,25 dB |

Le SNR compare l’énergie de la partie utile du signal à celle du bruit ajouté avant l’éventuelle atténuation du WAV exporté. Les temps par cas sont mesurés dans le [CSV](../experiments/results/results.csv).

**Échec reproductible.** C01, avec une graine de 41 et un pas de 200, donne zéro grattement intermédiaire reconnu. Le détecteur ne retrouve donc pas le changement pourtant placé à 8 secondes. C09 ne déclenche aucune alerte aux trois niveaux. Sous bruit fort, cette absence d’alerte correspond à une abstention, puisque le détecteur ne reconnaît plus de grattement. C10 est refusé avant le bruitage.

**Limite.** Le détecteur connaît le tempo et utilise une forme de grattement issue du même enregistrement que la baseline. La mesure évalue la résistance de cette règle sur un montage contrôlé. L’audibilité humaine et la détection dans un morceau inédit sont encore hypothétiques.

**Décision.** Garder B0 comme référence vérifiable et utiliser le même contrôle pour une expérience de diffusion inverse.

## Diffusion inverse sur une grille de güira

Le modèle produit une grille de 32 temps avec deux gains par temps. Chaque gain indique à quelle intensité jouer le grattement sur le temps ou entre deux temps. La consigne donne le tempo et la mesure où le motif doit changer. Le moteur de rendu utilise les mêmes grattements pour tous les essais.

Le script ajuste de petites régressions linéaires à partir de gains synthétiques bruités. Chaque régression apprend à prédire le bruit ajouté pour un pas et un rôle rythmique. À l’inférence, le script part d’un bruit gaussien pur et le réduit en 128 pas pour produire les gains. Il applique le même seuil de silence à toutes les valeurs. La position cible n’est pas fournie au détecteur du WAV. [Référence DDPM](https://arxiv.org/abs/2006.11239)

| Variante | Transitions retrouvées au bon repère (mesuré) | Écart RMS médian des gains entre deux graines (calculé) |
| --- | ---: | ---: |
| B0 · montage fixe | 8/8 | 0 |
| B1 · gains tirés directement par règles | 16/16 | 0,128 |
| G2 · diffusion inverse | 16/16 | 0,116 |

B1 et G2 ont deux sorties par cas pour mesurer la variation entre graines. L’écart RMS résume la distance entre les deux grilles de gains. Le détecteur ne signale aucun changement sur C09, où le motif est constant. Le rendu refuse le tempo incompatible de C10. Les temps par sortie sont dans le [CSV](../experiments/results_reverse/results.csv). Le modèle, les graines et les grilles du cas C01 sont archivés avec les résultats.

**Interprétation.** G2 génère plusieurs jeux d’intensités à partir de bruit et conserve le repère sur le jeu technique. B1 retrouve les mêmes repères et produit une diversité de gains légèrement supérieure. Les mesures ne montrent donc pas de gain du modèle pour cette tâche. La grille impose le tempo et le timbre vient de la même banque d’échantillons. Un test d’écoute pourra vérifier si les variantes sont perceptibles et utiles avant d’engager un modèle qui génère directement l’audio.

## Architecture V2 à évaluer

```mermaid
flowchart LR
    S[Score calculé et données du clip] --> A[Qwen3 0.6B rédige]
    R[RAG retrouve une fiche] --> A
    A --> C{Citation et format valides}
    C -->|Oui| E[Afficher le retour sourcé]
    C -->|Échec du contrôle| B[Qwen3 1.7B reprend le même contexte]
    B --> V[Valider le retour ou afficher la correction fixe]
```

Les deux modèles locaux via Ollama ont une fonction précise. Qwen3 0.6B tente le retour en premier. Qwen3 1.7B intervient si la réponse ne satisfait pas le contrôle du format ou de la citation. Quand la recherche ne retrouve aucune source pertinente, le score et la correction fixe suffisent.

**Hypothèse V2 proposée.** La cascade réduit d’au moins 10 points la proportion de réponses non étayées face à Qwen3 0.6B seul, avec une latence p95 majorée d’au plus 30 % sur les mêmes questions. Comparer aussi Qwen3 1.7B seul. Ces seuils et ces résultats restent à valider.

Sources — [Ho, Jain et Abbeel, DDPM, 2020](https://arxiv.org/abs/2006.11239) · [Bachata Breakdown En Vivo](https://iasorecords.com/release/bachata-breakdown-en-vivo) · [Stable Audio Open 1.0](https://huggingface.co/stabilityai/stable-audio-open-1.0)
