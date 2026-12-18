"""Comparer deux modèles sur plusieurs questions musicales contrôlées."""

import json
import re
from pathlib import Path
from time import perf_counter

try:
    # Fonctionne avec `python -m experiments.comparer_tempo`.
    from .expliquer_guira import expliquer
except ImportError:
    # Fonctionne aussi avec le lancement direct utilisé dans PowerShell.
    from expliquer_guira import expliquer


MODELES = ("qwen3:0.6b", "qwen3:1.7b")
SORTIE = Path(__file__).with_name("results_multi") / "questions.json"

CAS = (
    {
        "id": "rythme",
        "question": "Compare le motif avant et après la transition. Y a-t-il un changement ?",
        "attendu": "Décrire le motif avant et après ; ils peuvent être différents ou rester identiques.",
        "validation": "rythme",
    },
    {
        "id": "transition",
        "question": "À quel moment le changement programmé se produit-il dans le clip ?",
        "attendu": "Le changement programmé se produit à 8 secondes.",
        "validation": "transition",
    },
    {
        "id": "motif",
        "question": "Quel élément rythmique change dans le clip ?",
        "attendu": "Le motif ou l'intensité de la güira change, pas le tempo.",
        "validation": "motif",
    },
)


def controle_reponse(reponse: str, validation: str) -> bool:
    """Contrôle conservateur adapté à une question connue."""
    texte = re.split(r"\n\n(?:Source consultée|Référence documentaire fournie) :", reponse, maxsplit=1)[0].strip().lower()
    if validation == "rythme":
        return bool(re.search(r"güira|guira|grattement|motif", texte)) and bool(
            re.search(r"derecho|majao|mambo|accent|long", texte)
        )
    if validation == "transition":
        return bool(re.search(r"\b8\s*secondes?\b|\bà\s*8\s*s\b", texte))
    if validation == "motif":
        return bool(re.search(r"güira|guira", texte)) and bool(
            re.search(r"motif|intensité|grattements|rythm", texte)
        )
    return False


def main() -> None:
    resultats = []
    for cas in CAS:
        appels = []
        for rang, modele in enumerate(MODELES, start=1):
            depart = perf_counter()
            try:
                contexte_test = "Clip de test contrôlé : transition programmée à 8 secondes." if cas["validation"] == "transition" else None
                reponse = expliquer(cas["question"], modele, contexte_test)
                valide = controle_reponse(reponse, cas["validation"])
                erreur = None
            except RuntimeError as exc:
                reponse, valide, erreur = None, False, str(exc)
            appels.append({"modele": modele, "reponse": reponse,
                           "controle_valide": valide, "erreur": erreur,
                           "duree_secondes": round(perf_counter() - depart, 2)})
            # Cascade : on arrête dès qu'une réponse passe le contrôle.
            if valide:
                break
        choisi = next((appel for appel in appels if appel["controle_valide"]), None)
        resultats.append({**cas, "appels": appels,
                          "modele_retenu": choisi["modele"] if choisi else None,
                          "appels_utilises": len(appels),
                          "cascade_statut": "réponse validée" if choisi else "aucune réponse validée"})
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    resultat = {"cas": resultats, "strategie": "Le modèle qwen3:1.7b est appelé uniquement si qwen3:0.6b échoue au contrôle.",
                "limite": "Les règles sont spécifiques à ces trois questions et ne remplacent pas une évaluation générale."}
    SORTIE.write_text(json.dumps(resultat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for cas in resultats:
        print(f"\n[{cas['id']}] modèle retenu : {cas['modele_retenu']}")
        for appel in cas["appels"]:
            print(f"{appel['modele']} — contrôle : {appel['controle_valide']}")
    print(f"\nRésultats sauvegardés dans {SORTIE}")


if __name__ == "__main__":
    main()
