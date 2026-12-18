"""Mesure locale indicative de l'énergie et du CO2e avec CodeCarbon.

Les mesures sont enregistrées comme observations de cette machine et ne sont
pas extrapolées à un autre poste. Si CodeCarbon ne peut pas mesurer un
composant, la valeur est conservée comme ND.
"""

import csv
import time
from pathlib import Path

from codecarbon import EmissionsTracker

from .expliquer_guira import expliquer
from generate_baseline import render_clip, BPM

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results_multi" / "energy_co2e.csv"
MODELS = ("qwen3:0.6b", "gemma3:1b", "deepseek-r1:1.5b", "llama3.2:1b", "qwen3:1.7b")


def measured(operation, fn):
    tracker = EmissionsTracker(
        project_name="bachata-musicality-studio",
        measure_power_secs=1,
        save_to_file=False,
        log_level="error",
    )
    start = time.perf_counter()
    tracker.start()
    error = None
    result = None
    try:
        result = fn()
    except Exception as exc:  # conserver une trace plutôt que fabriquer une mesure
        error = str(exc)
    emissions = tracker.stop()
    duration = time.perf_counter() - start
    data = tracker.final_emissions_data
    return {
        "operation": operation,
        "duration_s": round(duration, 3),
        "energy_kwh": getattr(data, "energy_consumed", None),
        "co2e_kg": emissions,
        "error": error,
        "result_preview": str(result)[:80] if result is not None else None,
        "method": "CodeCarbon offline, one local run; carbon intensity resolved by CodeCarbon",
    }


def main():
    rows = [measured("audio_generation", lambda: render_clip(BPM, ROOT / "experiments" / "results_multi" / "energy_probe.wav"))]
    question = "Le tempo reste stable et le motif change à 8 secondes. Explique la différence entre motif et tempo."
    for model in MODELS:
        rows.append(measured(f"llm_{model}", lambda model=model: expliquer(question, model, "tempo stable ; transition de motif à 8 secondes")))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(OUT)
    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
