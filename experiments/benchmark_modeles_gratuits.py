"""Comparaison reproductible de modèles locaux sur un contexte musical structuré.

Le LLM ne reçoit pas le signal audio : ce test mesure seulement sa capacité à
expliquer correctement des faits fournis. Les cas sont synthétiques.
"""

import json
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results_multi" / "benchmark_modeles_gratuits.json"
MODELS = ("qwen3:0.6b", "gemma3:1b", "deepseek-r1:1.5b", "llama3.2:1b", "qwen3:1.7b")
CASES = (
    ("A01", "derecho", "majao", 8),
    ("A02", "majao", "derecho", 12),
    ("A03", "derecho", "derecho", None),
    ("A04", "majao", "majao", None),
    ("A05", "derecho", "mambo", 6),
    ("A06", "mambo", "derecho", 10),
    ("A07", "majao", "mambo", 8),
    ("A08", "mambo", "majao", 14),
    ("A09", None, None, None),
    ("A10", "derecho", "majao", 4),
    ("A11", "majao", "derecho", 16),
    ("A12", None, None, None),
)
SYSTEM = (
    "Tu expliques un exercice de bachata en français. Le signal audio a été analysé "
    "en amont ; tu ne l'écoutes pas. Utilise uniquement les faits donnés. "
    "Réponds uniquement en JSON avec ces clés : avant, apres, changement, moment_s, "
    "tempo_change, explication. Mets null pour une information inconnue. "
    "changement et tempo_change sont des booléens ou null. "
    "Si les motifs sont identiques, changement=false et moment_s=null. "
    "L'explication doit distinguer changement de motif et changement de tempo."
)


def call(model, prompt):
    payload = {"model": model, "stream": False, "think": False,
               "format": "json", "options": {"temperature": 0, "num_predict": 160, "num_ctx": 1024},
               "messages": [{"role": "system", "content": SYSTEM},
                            {"role": "user", "content": prompt}]}
    request = Request("http://127.0.0.1:11434/api/chat",
                      data=json.dumps(payload, ensure_ascii=False).encode(),
                      headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    with urlopen(request, timeout=90) as response:
        raw = json.load(response)
    return raw["message"]["content"], round(time.perf_counter() - start, 3), raw


def prompt_for(before, after, marker):
    if before is None:
        return ("Mesures du clip : tempo stable. Les motifs de güira avant et après "
                "le repère sont inconnus ; aucun changement n'a été validé. "
                "Que peux-tu conclure ?")
    if marker is None:
        return (f"Mesures du clip : tempo stable ; güira avant={before}, "
                f"güira après={after} ; aucun changement de motif détecté. "
                "Que peux-tu conclure ?")
    return (f"Mesures du clip : tempo stable ; güira avant={before}, "
            f"güira après={after} ; changement de motif à {marker} secondes. "
            "Que peux-tu conclure ?")


def judge(answer, before, after, marker):
    try:
        obj = json.loads(answer)
    except json.JSONDecodeError:
        return False, "JSON invalide"
    expected_change = None if before is None else before != after
    checks = {
        "avant": obj.get("avant") == before,
        "apres": obj.get("apres") == after,
        "changement": obj.get("changement") is expected_change,
        "moment_s": obj.get("moment_s") == marker,
        "tempo_change": obj.get("tempo_change") is False,
    }
    return all(checks.values()), ", ".join(k for k, ok in checks.items() if not ok)


def main():
    rows = []
    # Préchauffage documenté, exclu des mesures ; l'ordre de passage reste fixe.
    warmups = {}
    for model in MODELS:
        try:
            _, elapsed, _ = call(model, "Réponds en JSON : tempo stable, motifs inconnus.")
            warmups[model] = elapsed
        except Exception as exc:
            warmups[model] = str(exc)
        for case_id, before, after, marker in CASES:
            question = prompt_for(before, after, marker)
            try:
                answer, elapsed, raw = call(model, question)
                correct, reason = judge(answer, before, after, marker)
                row = {"case_id": case_id, "model": model, "expected":
                       {"avant": before, "apres": after,
                        "changement": None if before is None else before != after,
                        "moment_s": marker, "tempo_change": False},
                       "answer": answer, "correct": correct, "error": reason,
                       "latency_s": elapsed, "prompt_tokens": raw.get("prompt_eval_count"),
                       "output_tokens": raw.get("eval_count"),
                       "ollama_total_ns": raw.get("total_duration")}
            except Exception as exc:
                row = {"case_id": case_id, "model": model, "correct": False,
                       "error": str(exc), "latency_s": None}
            rows.append(row)
            print(case_id, model, "OK" if row["correct"] else "ECHEC", row["latency_s"], flush=True)
    summary = {}
    for model in MODELS:
        subset = [r for r in rows if r["model"] == model]
        lat = [r["latency_s"] for r in subset if r["latency_s"] is not None]
        summary[model] = {"correct": sum(r["correct"] for r in subset), "n": len(subset),
                          "mean_s": round(statistics.mean(lat), 3) if lat else None,
                          "median_s": round(statistics.median(lat), 3) if lat else None,
                          "p95_s": round(sorted(lat)[int(0.95 * (len(lat)-1))], 3) if lat else None,
                          "output_tokens": sum(r.get("output_tokens") or 0 for r in subset)}
    result = {"date_utc": datetime.now(timezone.utc).isoformat(),
              "protocol": "12 cas synthétiques ; contexte structuré ; mêmes prompts et paramètres ; passages groupés par modèle ; JSON exact ; préchauffage exclu",
              "models": MODELS, "warmups_s": warmups, "summary": summary, "rows": rows,
              "limits": ["Les modèles ne reçoivent aucun son.", "Les réponses sont évaluées sur des champs JSON exacts, pas par des experts.",
                         "Les cas sont synthétiques ; même prompt ; un seul passage ; ordre fixe.",
                         "La latence dépend de l'ordinateur et du chargement des modèles."]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(OUT)


if __name__ == "__main__":
    main()
