"""API locale de transition entre le frontend Lovable et le moteur Python.

Lancer avec : ``python -m uvicorn api:app --reload --port 8000``.
"""

import io
import os
import subprocess
import tempfile
import uuid
import wave
from pathlib import Path
from urllib.request import urlopen

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from experiments.analyser_audio import analyser_audio
from experiments.comparer_tempo import controle_reponse
from experiments.expliquer_guira import expliquer
from generate_baseline import render_clip


ROOT = Path(__file__).resolve().parent
MEDIA_DIR = ROOT / "experiments" / "results_multi"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
EXERCISES: dict[str, dict] = {}
SEGMENTS: dict[str, dict] = {}
app = FastAPI(title="Bachata Musicality Studio API", version="1.0.0")
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def correlation_trace(request, call_next):
    """Ajouter un identifiant corrélable sans exposer de donnée utilisateur."""
    trace_id = request.headers.get("X-Trace-Id") or uuid.uuid4().hex
    response = await call_next(request)
    response.headers["X-Trace-Id"] = trace_id
    return response


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "bachata-musicality-api", "models": ["qwen3:0.6b", "qwen3:1.7b"]}


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok", "service": "bachata-musicality-api"}


@app.get("/readyz")
def readyz() -> dict:
    """Readiness : distinguer API joignable et moteur Ollama réellement prêt."""
    try:
        # Ollama peut mettre plus d'une seconde à répondre après le chargement
        # d'un modèle sur une machine disposant de peu de VRAM.
        with urlopen("http://127.0.0.1:11434/api/tags", timeout=5) as response:
            if response.status != 200:
                raise RuntimeError(f"Ollama HTTP {response.status}")
        return {"status": "ready", "models": ["qwen3:0.6b", "qwen3:1.7b"], "llm_check": "reachable"}
    except Exception as exc:
        return JSONResponse(status_code=503, content={"status": "not_ready", "llm_check": str(exc)})


@app.post("/generate-exercise")
def generate_exercise(
    bpm: int = Form(120),
    scenario: str = Form("Derecho → Majao"),
    bongo: bool = Form(False),
    variation: int = Form(35),
) -> dict:
    scenarios = {
        "Derecho → Majao": (4, "derecho", "majao"),
        "Majao → Mambo": (4, "majao", "mambo"),
        "Motif stable": (None, "majao", "majao"),
        "derecho_majao": (4, "derecho", "majao"),
        "majao_mambo": (4, "majao", "mambo"),
        "stable": (None, "majao", "majao"),
    }
    if scenario not in scenarios:
        raise HTTPException(400, "Scénario inconnu.")
    change_bar, before, after = scenarios[scenario]
    exercise_id = uuid.uuid4().hex
    output = MEDIA_DIR / "api_generated.wav"
    duration, transition = render_clip(
        bpm, output, change_bar=change_bar, bongo_gain=0.35 if bongo else 0.0,
        pattern_before=before, pattern_after=after,
    )
    EXERCISES[exercise_id] = {"expected": after, "scenario": scenario, "transition": transition}
    return {"audio_path": str(output), "audio_url": f"/media/{output.name}",
            "exercise_id": exercise_id, "duration": duration, "marker_at": transition,
            "transition": transition, "scenario": scenario, "before_pattern": before,
            "after_pattern": after, "bpm": bpm, "bongo": bongo, "variation": variation}


def _write_segment(raw_wav: bytes, start_seconds: float, duration_seconds: float, output: Path) -> float:
    """Découper un court extrait WAV sans dépendre d'un chemin temporaire externe."""
    with wave.open(io.BytesIO(raw_wav), "rb") as source:
        params = source.getparams()
        start_frame = max(0, int(start_seconds * params.framerate))
        source.setpos(min(start_frame, params.nframes))
        frames = source.readframes(max(1, int(duration_seconds * params.framerate)))
        actual_duration = len(frames) / max(1, params.framerate * params.nchannels * params.sampwidth)
    with wave.open(str(output), "wb") as target:
        # Ne pas recopier ``nframes`` de la source : il peut être incohérent
        # pour un MP3 converti et provoquer le struct.error du module wave.
        target.setnchannels(params.nchannels)
        target.setsampwidth(params.sampwidth)
        target.setframerate(params.framerate)
        target.setcomptype(params.comptype, params.compname)
        target.writeframes(frames)
    return round(actual_duration, 2)


def _to_wav(raw: bytes, filename: str) -> bytes:
    suffix = Path(filename).suffix.lower()
    if suffix == ".wav":
        return raw
    try:
        import imageio_ffmpeg
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / f"input{suffix or '.bin'}"
            source.write_bytes(raw)
            command = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", str(source), "-vn",
                       "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", "-f", "wav", "-"]
            result = subprocess.run(command, capture_output=True, check=False)
            if result.returncode:
                raise RuntimeError(result.stderr.decode("utf-8", errors="replace")[-500:])
            return result.stdout
    except Exception as exc:
        raise HTTPException(400, f"Conversion audio impossible : {exc}") from exc


@app.post("/extract-segment")
async def extract_segment(
    file: UploadFile = File(...),
    excerpt: str = Form("short"),
    start_seconds: float = Form(10.0),
) -> dict:
    raw_wav = _to_wav(await file.read(), file.filename or "audio.wav")
    segment_id = uuid.uuid4().hex
    requested_duration = 16.0 if excerpt == "short" else 40.0
    output = MEDIA_DIR / f"segment_{segment_id}.wav"
    duration = _write_segment(raw_wav, start_seconds, requested_duration, output)
    measures = analyser_audio(output)
    SEGMENTS[segment_id] = {"path": output, "instrument": "guira", "measures": measures}
    source_type = "video" if Path(file.filename or "").suffix.lower() in {".mp4", ".mov", ".m4v"} else "audio"
    return {"filename": file.filename, "beats": 16 if excerpt == "short" else 32,
            "start_seconds": start_seconds, "duration_seconds": duration, "duration": duration,
            "marker_at": round(min(8.0, duration / 2), 2), "segment_id": segment_id,
            "audio_url": f"/media/{output.name}", "source_type": source_type,
            "bpm_estimate": measures.get("tempo_bpm"), "bpm_confidence": 0.6,
            "measures": measures,
            "note": "Extrait découpé localement par l’API Python."}


@app.post("/analyze-audio")
async def analyze_audio(file: UploadFile | None = File(None), segment_id: str | None = Form(None),
                        instrument: str = Form("Güira"), marker_at: float = Form(0.0),
                        question: str = Form("Quel motif entends-tu ?")) -> dict:
    if segment_id and segment_id in SEGMENTS:
        audio_path = Path(SEGMENTS[segment_id]["path"])
        measures = SEGMENTS[segment_id]["measures"]
    elif file is not None:
        raw_wav = _to_wav(await file.read(), file.filename or "audio.wav")
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temporary:
            temporary.write(raw_wav)
            audio_path = Path(temporary.name)
        measures = analyser_audio(audio_path)
    else:
        raise HTTPException(400, "Fichier ou segment_id requis.")
    # L’analyse audio reste rapide et déterministe. Les appels LLM sont réservés
    # à l’endpoint /multi-llm afin qu’un clic sur le labo ne bloque pas l’interface
    # pendant le chargement d’un modèle local.
    answers = []
    return {"instrument": instrument, "measures": measures, "measurements": measures,
            "answers": answers, "change_detected": "possible" if measures.get("transition_estimee_secondes") else "inconnu",
            "certainty": "modérée", "marker_at": marker_at,
            "reason": "Aucune annotation experte n’a été fournie pour ce morceau réel."}


@app.post("/compare-answer")
def compare_answer(answer: str = Form(...), expected: str = Form(""),
                   marker_seconds: float = Form(0.0), expected_seconds: float | None = Form(None),
                   markers: str = Form(""), context: str = Form(""),
                   exercise_id: str | None = Form(None), segment_id: str | None = Form(None),
                   instrument: str = Form("guira"), comparison: bool = Form(False)) -> dict:
    reference = EXERCISES.get(exercise_id or "")
    expected_value = (reference or {}).get("expected") or expected
    transition = (reference or {}).get("transition")
    if expected_value:
        motif_ok = answer.lower() == expected_value.lower()
        time_ok = expected_seconds is None or abs(marker_seconds - expected_seconds) <= 1.5
        old_verdict = "Correcte" if motif_ok and time_ok else "Partiellement correcte" if motif_ok or time_ok else "À corriger"
        verdict = "correct" if motif_ok and time_ok else "partial" if motif_ok or time_ok else "needs_correction"
        expected_sequence = expected_value if not transition else f"{expected_value} à {transition:.1f} s"
        result = {"reference_available": True, "verdict": verdict,
                  "expected_sequence": expected_sequence, "uncertainty_note": None,
                  "explanations": [], "answer": answer, "expected": expected_value,
                  "marker_seconds": marker_seconds, "expected_seconds": transition,
                  "old_verdict": old_verdict}
    else:
        result = {"reference_available": False, "verdict": None, "expected_sequence": None,
                  "uncertainty_note": "Extrait réel sans annotation experte : résultat indicatif.",
                  "explanations": [], "answer": answer, "expected": expected,
                  "marker_seconds": marker_seconds, "expected_seconds": expected_seconds,
                  "old_verdict": None}
    return result


@app.post("/multi-llm")
def multi_llm(question: str = Form(...), context: str = Form(""), comparison: bool = Form(False)) -> dict:
    calls = []
    for model in ("qwen3:0.6b", "qwen3:1.7b"):
        try:
            answer = expliquer(question, model, context)
            calls.append({"model": model, "answer": answer, "valid": controle_reponse(answer, "rythme")})
        except RuntimeError as exc:
            calls.append({"model": model, "error": str(exc), "valid": False})
        if not comparison and calls[-1].get("valid"):
            break
    return {"mode": "comparison" if comparison else "cascade", "calls": calls}
