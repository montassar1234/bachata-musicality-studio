"""Première preuve de diffusion avant, sur la güira du projet."""

from __future__ import annotations

from array import array
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
import platform
import random
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
import wave

from generate_baseline import (
    BARS_PER_PATTERN,
    BEATS_PER_BAR,
    SAMPLE_RATE,
    SHORT_SCRAPES,
    cut_scrape,
    read_source_recording,
    render_clip,
)


HERE = Path(__file__).resolve().parent
CASES = HERE / "test_cases.jsonl"
TEMP_BASELINE = "baseline-temp.wav"
STEPS = 1_000
BETA_START = 0.0001
BETA_END = 0.02
VARIANTS = {"B0": 0, "G1-A": 15, "G1-B": 200}
CORRELATION_MIN = 0.35
PATTERN_MIN = 0.75
TEMPLATE_STRIDE = 8
PCM_SCALE = 32_768

FIELDS = (
    "case_id", "kind", "bpm", "change_bar", "seed", "variant", "step", "alpha_bar",
    "expected", "expected_s", "detected_s", "offbeats_detected", "correct",
    "absolute_error_ms", "snr_db", "elapsed_ms", "artifact", "note",
)
ResultRow = dict[str, str | int | float | bool | None]


@dataclass(frozen=True)
class Case:
    id: str
    kind: str
    bpm: float
    change_bar: int | None
    seed: int
    expected: str


def cumulative_alpha(step: int) -> float:
    """Compute ᾱ_t for a linearly increasing DDPM variance schedule."""
    if not 0 <= step <= STEPS:
        raise ValueError(f"Le pas doit être compris entre 0 et {STEPS}.")
    return math.prod(
        1 - (BETA_START + i * (BETA_END - BETA_START) / (STEPS - 1))
        for i in range(step)
    )


def q_sample(clean: array, noise: array, alpha_bar: float) -> array:
    """Compute x_t = sqrt(ᾱ_t) x_0 + sqrt(1-ᾱ_t) ε."""
    signal_gain = math.sqrt(alpha_bar)
    noise_gain = math.sqrt(1 - alpha_bar)
    return array(
        "d",
        (signal_gain * x + noise_gain * e for x, e in zip(clean, noise, strict=True)),
    )


def read_wave(path: Path) -> array:
    """Read the baseline as normalized floats."""
    pcm = array("h")
    with wave.open(str(path), "rb") as clip:
        pcm.frombytes(clip.readframes(clip.getnframes()))
    if sys.byteorder == "big":
        pcm.byteswap()
    return array("d", (sample / PCM_SCALE for sample in pcm))


def save_wave(path: Path, signal: array) -> None:
    """Attenuate uniformly if needed so that the audition WAV never clips."""
    gain = 0.98 / max(0.98, max(map(abs, signal)))
    pcm = array("h", (round(sample * gain * (PCM_SCALE - 1)) for sample in signal))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(path), "wb") as clip:
        clip.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        clip.writeframes(pcm.tobytes())


def offbeat_presence(signal: array, bpm: float, template: list[float]) -> list[bool]:
    """Find the known short güira scrape on the half-beat of each beat."""
    template_energy = sum(x * x for x in template)
    seconds_per_beat = 60 / bpm
    beats = round(len(signal) / (seconds_per_beat * SAMPLE_RATE))
    found = []
    for beat in range(beats):
        start = round((beat + 0.5) * seconds_per_beat * SAMPLE_RATE)
        sample = signal[start:start + len(template) * TEMPLATE_STRIDE:TEMPLATE_STRIDE]
        energy = sum(x * x for x in sample)
        if energy == 0:
            found.append(False)
            continue
        dot = sum(x * y for x, y in zip(sample, template, strict=True))
        found.append(dot / math.sqrt(energy * template_energy) >= CORRELATION_MIN)
    return found


def detect_transition(found: list[bool]) -> int | None:
    """Find a bar boundary with offbeats before it and few offbeats after it."""
    candidates = []
    for beat in range(BEATS_PER_BAR, len(found), BEATS_PER_BAR):
        before, after = found[:beat], found[beat:]
        positives = sum(before)
        negatives = len(after) - sum(after)
        if positives / len(before) >= PATTERN_MIN and negatives / len(after) >= PATTERN_MIN:
            candidates.append((positives + negatives, beat))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    if len(candidates) > 1 and candidates[0][0] == candidates[1][0]:
        return None
    return candidates[0][1]


def load_cases() -> list[Case]:
    with CASES.open(encoding="utf-8") as file:
        return [Case(**json.loads(line)) for line in file if line.strip()]


def evaluate_case(case: Case, work: Path, template: list[float]) -> list[ResultRow]:
    duration_start = perf_counter()
    base_path = work / TEMP_BASELINE
    try:
        _, expected_s = render_clip(case.bpm, base_path, change_bar=case.change_bar)
    except ValueError as exc:
        if case.expected != "refus":
            raise
        return [
            {
                "case_id": case.id, "kind": case.kind, "bpm": case.bpm,
                "change_bar": case.change_bar, "seed": case.seed, "variant": variant,
                "step": step, "expected": case.expected, "correct": True,
                "elapsed_ms": round((perf_counter() - duration_start) * 1000, 1),
                "note": f"Entrée refusée avant bruitage. {exc}",
            }
            for variant, step in VARIANTS.items()
        ]
    if case.expected == "refus":
        raise RuntimeError(f"{case.id} devait être refusé.")

    render_ms = (perf_counter() - duration_start) * 1000
    clean = read_wave(base_path)
    rng = random.Random(case.seed)
    rng_start = perf_counter()
    noise = array("d", (rng.gauss(0.0, 1.0) for _ in clean))
    rng_ms = (perf_counter() - rng_start) * 1000
    clean_energy = sum(x * x for x in clean)
    noise_energy = sum(e * e for e in noise)
    rows: list[ResultRow] = []
    for variant, step in VARIANTS.items():
        clock = perf_counter()
        alpha_bar = cumulative_alpha(step)
        signal = clean if step == 0 else q_sample(clean, noise, alpha_bar)
        audio_ms = render_ms
        if step:
            audio_ms += rng_ms + (perf_counter() - clock) * 1000
        found = offbeat_presence(signal, case.bpm, template)
        detected = detect_transition(found)
        detected_s = None
        if detected is not None:
            detected_s = round(detected * (60 / case.bpm) * SAMPLE_RATE) / SAMPLE_RATE
        correct = detected_s == expected_s
        snr_db = None
        if step:
            snr_db = 10 * math.log10((alpha_bar * clean_energy) / ((1 - alpha_bar) * noise_energy))
        artifact = ""
        if case.id == "C01":
            artifact = f"{case.id}-{variant}.wav"
            if step == 0:
                (work / artifact).write_bytes(base_path.read_bytes())
            else:
                save_wave(work / artifact, signal)
        rows.append({
            "case_id": case.id, "kind": case.kind, "bpm": case.bpm,
            "change_bar": case.change_bar, "seed": case.seed, "variant": variant,
            "step": step, "alpha_bar": round(alpha_bar, 8),
            "expected": case.expected, "expected_s": expected_s, "detected_s": detected_s,
            "offbeats_detected": sum(found), "correct": correct,
            "absolute_error_ms": (
                round(1000 * abs(expected_s - detected_s), 1)
                if expected_s is not None and detected_s is not None else None
            ),
            "snr_db": round(snr_db, 2) if snr_db is not None else None,
            "elapsed_ms": round(audio_ms, 1), "artifact": artifact,
            "note": "" if correct else "Transition absente, ambiguë ou localisée au mauvais repère.",
        })
    return rows


def run(output: Path) -> list[ResultRow]:
    cases = load_cases()
    template = cut_scrape(read_source_recording(), *SHORT_SCRAPES[1])[::TEMPLATE_STRIDE]
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temp:
        work = Path(temp)
        results = [row for case in cases for row in evaluate_case(case, work, template)]
        with (work / "results.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(results)
        trace = {
            "protocol": "bachata-guira-c3-forward-v1",
            "model": "DDPM forward q_sample",
            "learned_checkpoint": None,
            "condition": "tempo et position de transition du clip à règles",
            "schedule": {"steps": STEPS, "beta_start": BETA_START, "beta_end": BETA_END},
            "variants": VARIANTS,
            "seed": "G1-A et G1-B partagent le même bruit gaussien, via la graine de chaque cas.",
            "detector": {
                "correlation_min": CORRELATION_MIN,
                "pattern_min": PATTERN_MIN,
                "template_stride": TEMPLATE_STRIDE,
                "boundaries": f"{BEATS_PER_BAR} temps par mesure",
                "clip_bars": 2 * BARS_PER_PATTERN,
            },
            "sample_rate": SAMPLE_RATE,
            "cases_sha256": sha256(CASES.read_bytes()).hexdigest(),
            "source_sha256": sha256((HERE.parent / "guira_tim_ross.wav").read_bytes()).hexdigest(),
            "runtime": {"python": platform.python_version(), "system": platform.system(), "device": "CPU"},
            "timing": "Mesuré. Montage seul pour B0. Montage, bruit et q_sample pour G1. Hors métriques et exports.",
            "snr": "Calculé sur le signal flottant, avant atténuation éventuelle de l’export WAV.",
        }
        (work / "trace.json").write_text(
            json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        for path in work.iterdir():
            if path.name != TEMP_BASELINE:
                path.replace(output / path.name)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()
    rows = run(args.output)
    for variant in VARIANTS:
        selected = [row for row in rows if row["variant"] == variant and row["expected"] == "transition"]
        correct = sum(row["correct"] is True for row in selected)
        print(f"{variant}: {correct}/{len(selected)} transitions retrouvées.")
    print(f"CSV, trace et WAV: {args.output}")


if __name__ == "__main__":
    main()
