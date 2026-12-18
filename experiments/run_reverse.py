"""Apprendre un reverse DDPM miniature sur les gains de güira."""

from __future__ import annotations

from array import array
import argparse
import csv
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import platform
import random
from statistics import linear_regression, mean
from tempfile import TemporaryDirectory
from time import perf_counter

from generate_baseline import (
    BARS_PER_PATTERN,
    BEATS_PER_BAR,
    MAX_GENERATED_GAIN,
    SAMPLE_RATE,
    SHORT_SCRAPES,
    cut_scrape,
    read_source_recording,
    render_clip,
)
from .run_diffusion import (
    Case,
    TEMPLATE_STRIDE,
    detect_transition,
    load_cases,
    offbeat_presence,
    q_sample,
    read_wave,
)


STEPS = 128
BETA_START = 0.0005
BETA_END = 0.12
TRAIN_SEED = 2301
TRAIN_SIZE = 384
SILENCE_GATE = 0.05
BEATS = 2 * BARS_PER_PATTERN * BEATS_PER_BAR

# Distributions synthétiques de gains (moyenne, écart-type), séparées en quatre rôles.
TRAINING = {
    "derecho_temps": (0.78, 0.10),
    "derecho_contretemps": (0.65, 0.12),
    "majao_temps": (0.81, 0.10),
    "majao_contretemps": (0.014, 0.010),
}
FIELDS = (
    "case", "method", "seed", "bpm", "change_bar", "status", "expected_s",
    "detected_s", "correct", "generation_ms", "between_seeds_rms", "wav",
)
Row = dict[str, str | int | float | bool | None]
GainGrid = list[tuple[float, float]]


@dataclass(frozen=True)
class Step:
    beta: float
    alpha_bar: float
    reverse_std: float
    coefficients: dict[str, tuple[float, float]]


def bounded_gain(value: float) -> float:
    return min(MAX_GENERATED_GAIN, max(0.0, value))


def synthetic_gain(role: str, rng: random.Random) -> float:
    center, spread = TRAINING[role]
    return bounded_gain(rng.gauss(center, spread))


def audible_gain(value: float) -> float:
    """Apply the same floor and ceiling to both renderers and all positions."""
    return bounded_gain(value) if value >= SILENCE_GATE else 0.0


def fit_reverse() -> list[Step]:
    """Fit ε ≈ slope × x_t + intercept for each step and each musical role."""
    rng = random.Random(TRAIN_SEED)
    examples = {
        role: array("d", (synthetic_gain(role, rng) for _ in range(TRAIN_SIZE)))
        for role in TRAINING
    }
    steps = []
    alpha_bar = 1.0
    for i in range(STEPS):
        beta = BETA_START + i * (BETA_END - BETA_START) / (STEPS - 1)
        previous_alpha_bar = alpha_bar
        alpha_bar *= 1 - beta
        coefficients = {}
        for role, clean in examples.items():
            noise = array("d", (rng.gauss(0, 1) for _ in clean))
            noisy = q_sample(clean, noise, alpha_bar)
            coefficients[role] = linear_regression(noisy, noise)
        reverse_std = math.sqrt(beta * (1 - previous_alpha_bar) / (1 - alpha_bar))
        steps.append(Step(beta, alpha_bar, reverse_std, coefficients))
    return steps


def roles_for(change_bar: int | None) -> list[str]:
    roles = []
    for beat in range(BEATS):
        section = (
            "derecho" if change_bar is None or beat < change_bar * BEATS_PER_BAR else "majao"
        )
        roles.extend((section + "_temps", section + "_contretemps"))
    return roles


def sample_reverse(roles: list[str], steps: list[Step], rng: random.Random) -> list[float]:
    """Start at x_T ~ N(0, I) and sample each posterior down to x_0."""
    samples = [rng.gauss(0, 1) for _ in roles]
    for step in reversed(steps):
        scale = math.sqrt(1 - step.beta)
        weight = step.beta / math.sqrt(1 - step.alpha_bar)
        updated = []
        for x, role in zip(samples, roles, strict=True):
            slope, intercept = step.coefficients[role]
            predicted_noise = slope * x + intercept
            noise = step.reverse_std * rng.gauss(0, 1) if step.reverse_std else 0.0
            updated.append((x - weight * predicted_noise) / scale + noise)
        samples = updated
    return samples


def to_grid(samples: list[float]) -> GainGrid:
    gains = [audible_gain(value) for value in samples]
    return list(zip(gains[::2], gains[1::2], strict=True))


def between_seeds(first: GainGrid, second: GainGrid) -> float:
    squares = [
        (a - b) ** 2
        for pair_a, pair_b in zip(first, second, strict=True)
        for a, b in zip(pair_a, pair_b, strict=True)
    ]
    return math.sqrt(mean(squares))


def measured_row(
    case: Case, method: str, seed: int, expected: float | None,
    wav: Path, template: list[float], elapsed_ms: float, evidence: str = "",
) -> Row:
    detected_beat = detect_transition(offbeat_presence(read_wave(wav), case.bpm, template))
    detected_s = None
    if detected_beat is not None:
        detected_s = round(detected_beat * (60 / case.bpm) * SAMPLE_RATE) / SAMPLE_RATE
    return {
        "case": case.id, "method": method, "seed": seed, "bpm": case.bpm,
        "change_bar": case.change_bar, "status": case.expected, "expected_s": expected,
        "detected_s": detected_s, "correct": detected_s == expected,
        "generation_ms": round(elapsed_ms, 1), "wav": evidence,
    }


def evaluate(
    case: Case, work: Path, template: list[float], steps: list[Step],
    evidence_grids: dict[str, GainGrid],
) -> list[Row]:
    temporary_wav = work / "tmp.wav"
    clock = perf_counter()
    try:
        _, expected = render_clip(case.bpm, temporary_wav, change_bar=case.change_bar)
    except ValueError:
        if case.expected != "refus":
            raise
        elapsed_ms = round((perf_counter() - clock) * 1000, 1)
        return [
            {
                "case": case.id, "method": method, "seed": case.seed, "bpm": case.bpm,
                "change_bar": case.change_bar, "status": "refus", "correct": True,
                "generation_ms": elapsed_ms,
            }
            for method in ("B0", "B1", "G2")
        ]
    if case.expected == "refus":
        raise RuntimeError(f"{case.id} devait être refusé.")

    baseline_ms = (perf_counter() - clock) * 1000
    rows = [measured_row(case, "B0", case.seed, expected, temporary_wav, template, baseline_ms)]
    rows[0]["between_seeds_rms"] = 0.0
    roles = roles_for(case.change_bar)
    for method in ("B1", "G2"):
        generated = []
        grids = []
        for seed in (case.seed, case.seed + 1):
            clock = perf_counter()
            rng = random.Random(seed)
            if method == "B1":
                samples = [synthetic_gain(role, rng) for role in roles]
            else:
                samples = sample_reverse(roles, steps, rng)
            grid = to_grid(samples)
            filename = f"{case.id}-{method}-s{seed}.wav" if case.id == "C01" else ""
            wav = work / filename if filename else temporary_wav
            render_clip(case.bpm, wav, change_bar=case.change_bar, gains=grid)
            elapsed_ms = (perf_counter() - clock) * 1000
            generated.append(measured_row(case, method, seed, expected, wav, template, elapsed_ms, filename))
            grids.append(grid)
            if filename:
                evidence_grids[filename] = grid
        distance = round(between_seeds(*grids), 4)
        generated[0]["between_seeds_rms"] = distance
        rows.extend(generated)
    return rows


def run(output: Path) -> list[Row]:
    fit_start = perf_counter()
    model = fit_reverse()
    fit_ms = (perf_counter() - fit_start) * 1000
    template = cut_scrape(read_source_recording(), *SHORT_SCRAPES[1])[::TEMPLATE_STRIDE]
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temporary:
        work = Path(temporary)
        grids: dict[str, GainGrid] = {}
        rows = [
            row for case in load_cases() for row in evaluate(case, work, template, model, grids)
        ]
        with (work / "results.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        trace = {
            "model": "DDPM conditionnel à régressions linéaires v1",
            "representation": "Deux gains par temps. Rôle musical donné pour chaque gain.",
            "training_seed": TRAIN_SEED,
            "training_values_per_role": TRAIN_SIZE,
            "training_distributions": TRAINING,
            "reverse_steps": STEPS,
            "beta_start": BETA_START,
            "beta_end": BETA_END,
            "alpha_bar_T": model[-1].alpha_bar,
            "silence_gate": SILENCE_GATE,
            "fit_ms": round(fit_ms, 1),
            "python": platform.python_version(),
            "device": "CPU",
        }
        for name, payload in (
            ("trace.json", trace), ("model.json", [asdict(step) for step in model]),
            ("grids_c01.json", grids),
        ):
            (work / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for file in work.iterdir():
            if file.name != "tmp.wav":
                file.replace(output / file.name)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results_reverse"))
    arguments = parser.parse_args()
    rows = run(arguments.output)
    for method in ("B0", "B1", "G2"):
        selected = [row for row in rows if row["method"] == method and row["status"] == "transition"]
        correct = sum(row["correct"] is True for row in selected)
        print(f"{method}: {correct}/{len(selected)} transitions retrouvées.")
    print(f"Preuves: {arguments.output}")


if __name__ == "__main__":
    main()
