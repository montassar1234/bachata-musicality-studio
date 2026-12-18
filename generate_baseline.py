"""Build an original audio drill for hearing derecho change to majao.

Bachata Breakdown En Vivo documents the güira playing on and between
beats in derecho, then with longer scrapes on the main beats in majao:
https://iasorecords.com/release/bachata-breakdown-en-vivo

The scrapes are cut from Tim Ross's public-domain güira recording,
converted to mono PCM and filtered to reduce rumble and sharp treble:
https://commons.wikimedia.org/wiki/File:G%C3%BCira.ogg
"""

from array import array
from collections.abc import Sequence
import math
from pathlib import Path
import struct
import sys
import wave


BPM = 120
SAMPLE_RATE = 44_100
BEATS_PER_BAR = 4
BARS_PER_PATTERN = 4
SHORT_SCRAPES = ((0.556, 0.736), (0.816, 0.996))
LONG_SCRAPES = ((1.095, 1.440), (2.091, 2.436))
MAX_GENERATED_GAIN = 0.95
BeatGains = Sequence[tuple[float, float]]


def add_beat_click(samples, start):
    """Mix a soft tap under each main beat."""
    for index in range(round(0.06 * SAMPLE_RATE)):
        time = index / SAMPLE_RATE
        vibration = math.sin(math.tau * 145 * time)
        envelope = math.sin(math.pi * index / (0.06 * SAMPLE_RATE)) ** 2
        samples[start + index] += 0.07 * vibration * envelope * math.exp(-42 * time)


def cut_scrape(recording, start_seconds, end_seconds):
    """Extract one stroke and fade its edges to prevent clicks."""
    start = round(start_seconds * SAMPLE_RATE)
    end = round(end_seconds * SAMPLE_RATE)
    stroke = recording[start:end]
    fade_in = round(0.004 * SAMPLE_RATE)
    fade_out = round(0.025 * SAMPLE_RATE)
    level = 0.48 / max(abs(sample) for sample in stroke)
    return [
        level * sample * min(index / fade_in, 1, (len(stroke) - 1 - index) / fade_out)
        for index, sample in enumerate(stroke)
    ]


def add_scrape(samples, start, stroke, gain=1.0):
    for index, sample in enumerate(stroke):
        samples[start + index] += gain * sample


def add_bongo_hit(samples, start, gain=0.0, high=False):
    """Ajouter une frappe de bongo synthétique, courte et contrôlée."""
    if not gain:
        return
    duration = round(0.16 * SAMPLE_RATE)
    frequency = 210 if high else 145
    for index in range(duration):
        time = index / SAMPLE_RATE
        envelope = math.exp(-22 * time)
        tone = math.sin(math.tau * frequency * time)
        overtone = 0.35 * math.sin(math.tau * frequency * 1.8 * time)
        samples[start + index] += gain * 0.28 * envelope * (tone + overtone)


def read_source_recording() -> tuple[int, ...]:
    """Load the shared percussion recording as signed 16-bit samples."""
    project = Path(__file__).parent
    with wave.open(str(project / "guira_tim_ross.wav"), "rb") as source:
        if (source.getnchannels(), source.getsampwidth(), source.getframerate()) != (
            1, 2, SAMPLE_RATE
        ):
            raise ValueError("Expected a mono 16-bit recording at 44.1 kHz.")
        frame_count = source.getnframes()
        return struct.unpack(f"<{frame_count}h", source.readframes(frame_count))


def render_clip(
    bpm: float,
    output: Path,
    *,
    change_bar: int | None = BARS_PER_PATTERN,
    gains: BeatGains | None = None,
    bongo_gain: float = 0.0,
    pattern_before: str = "derecho",
    pattern_after: str = "majao",
) -> tuple[float, float | None]:
    """Render eight bars, with optional on-beat and offbeat gains for every beat."""
    if not math.isfinite(bpm) or bpm <= 0:
        raise ValueError("Le tempo doit être un nombre positif et fini.")
    if not 0 <= bongo_gain <= 1:
        raise ValueError("L’intensité du bongo doit être comprise entre 0 et 1.")
    valid_patterns = {"derecho", "majao", "mambo"}
    if pattern_before not in valid_patterns or pattern_after not in valid_patterns:
        raise ValueError("Motif inconnu : utiliser derecho, majao ou mambo.")
    if change_bar is not None and (
        type(change_bar) is not int or not 1 <= change_bar < 2 * BARS_PER_PATTERN
    ):
        raise ValueError("Le changement doit suivre une mesure comprise entre 1 et 7.")

    total_beats = 2 * BARS_PER_PATTERN * BEATS_PER_BAR
    if gains is not None and (
        len(gains) != total_beats
        or any(
            len(pair) != 2 or any(not 0 <= gain <= MAX_GENERATED_GAIN for gain in pair)
            for pair in gains
        )
    ):
        raise ValueError("La grille doit fournir deux gains bornés par temps.")

    recording = read_source_recording()
    short_scrapes = [cut_scrape(recording, *interval) for interval in SHORT_SCRAPES]
    long_scrapes = [cut_scrape(recording, *interval) for interval in LONG_SCRAPES]
    seconds_per_beat = 60 / bpm
    half_beat_samples = math.floor(seconds_per_beat * SAMPLE_RATE / 2)
    if (
        max(map(len, short_scrapes)) > half_beat_samples
        or max(map(len, long_scrapes)) > 2 * half_beat_samples
    ):
        raise ValueError("Le tempo choisi ferait se chevaucher les frappes.")

    change_beat = None if change_bar is None else BEATS_PER_BAR * change_bar
    samples = [0.0] * round(total_beats * seconds_per_beat * SAMPLE_RATE)
    for beat in range(total_beats):
        beat_start = round(beat * seconds_per_beat * SAMPLE_RATE)
        add_beat_click(samples, beat_start)

        before_transition = change_beat is None or beat < change_beat
        active_pattern = pattern_before if before_transition else pattern_after
        short_pattern = active_pattern == "derecho"
        stroke = short_scrapes[0] if short_pattern else long_scrapes[beat % len(long_scrapes)]
        main_gain, offbeat_gain = (
            (1.0, float(before_transition)) if gains is None else gains[beat]
        )
        add_scrape(samples, beat_start, stroke, main_gain)
        # Couche bongo : frappes sur 1 et 3, puis réponse légère après la transition.
        if bongo_gain:
            if beat % 4 in (0, 2):
                add_bongo_hit(samples, beat_start, bongo_gain, high=beat % 4 == 2)
            if active_pattern == "mambo" and beat % 4 == 3:
                add_bongo_hit(samples, beat_start, bongo_gain * 0.55, high=True)
        if offbeat_gain:
            offbeat = round((beat + 0.5) * seconds_per_beat * SAMPLE_RATE)
            add_scrape(samples, offbeat, short_scrapes[1], offbeat_gain)

    pcm = array("h", (round(sample * 32_767) for sample in samples))
    if sys.byteorder == "big":
        pcm.byteswap()

    with wave.open(str(output), "wb") as file:
        file.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        file.writeframes(pcm.tobytes())

    if change_beat is None:
        return len(samples) / SAMPLE_RATE, None
    transition_sample = round(change_beat * seconds_per_beat * SAMPLE_RATE)
    return len(samples) / SAMPLE_RATE, transition_sample / SAMPLE_RATE


def main():
    output = Path(__file__).with_name("guira_baseline_v2.wav")
    duration, transition = render_clip(BPM, output)
    assert transition is not None
    print(f"Saved {output.name} ({duration:g} seconds).")
    print(f"Answer key: the pattern changes at {transition:g} seconds.")


if __name__ == "__main__":
    main()
