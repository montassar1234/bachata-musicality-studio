"""Mesures audio explicables pour guider l’analyse musicale."""

from pathlib import Path

import librosa
import numpy as np


def analyser_audio(path: str | Path, transition_connue: float | None = None) -> dict:
    """Extraire des indicateurs mesurables, sans prétendre classifier seul le style."""
    signal, sr = librosa.load(str(path), sr=None, mono=True)
    if signal.size == 0:
        raise ValueError("Le fichier audio est vide.")
    tempo, beats = librosa.beat.beat_track(y=signal, sr=sr, units="time")
    tempo_value = float(np.asarray(tempo).reshape(-1)[0])
    rms = librosa.feature.rms(y=signal, frame_length=2048, hop_length=512)[0]
    centroid = librosa.feature.spectral_centroid(y=signal, sr=sr, hop_length=512)[0]
    times = librosa.times_like(rms, sr=sr, hop_length=512)
    midpoint = len(rms) // 2
    energy_before = float(np.mean(rms[:midpoint]))
    energy_after = float(np.mean(rms[midpoint:]))
    centroid_before = float(np.mean(centroid[:midpoint]))
    centroid_after = float(np.mean(centroid[midpoint:]))
    transition = transition_connue
    if transition is None and len(times) > 4:
        changes = np.abs(np.diff(rms))
        transition = float(times[int(np.argmax(changes) + 1)])
    return {
        "tempo_bpm": round(tempo_value, 2),
        "nombre_temps_detectes": int(len(beats)),
        "duree_secondes": round(float(len(signal) / sr), 2),
        "transition_estimee_secondes": None if transition is None else round(float(transition), 2),
        "energie_avant": round(energy_before, 5),
        "energie_apres": round(energy_after, 5),
        "variation_energie": round(energy_after - energy_before, 5),
        "centre_spectral_avant_hz": round(centroid_before, 1),
        "centre_spectral_apres_hz": round(centroid_after, 1),
        "limite": "Ces mesures décrivent le signal ; elles ne suffisent pas seules à prouver majao ou mambo.",
    }
