"""Render a short French explainer video for Bachata Musicality Studio."""

from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "video"
OUT.mkdir(parents=True, exist_ok=True)
VOICE = "fr-FR-DeniseNeural"
FPS = 25
WIDTH, HEIGHT = 1280, 720

SCENES = [
    (15, "Bachata Musicality Studio", "Un outil pour mieux entendre la musicalité", "Bachata Musicality Studio est un projet qui combine la danse et l’intelligence artificielle pour aider les danseurs à reconnaître les changements de musicalité."),
    (20, "Le problème", "Le tempo peut rester stable\npendant que le motif change", "En bachata, le tempo peut rester stable alors que le motif de güira change. Une simple mesure du BPM ne suffit donc pas pour reconnaître la musicalité."),
    (20, "Le parcours utilisateur", "Importer → analyser → répondre → comprendre", "L’utilisateur importe un extrait ou génère un exercice de 16 secondes. Le système analyse le signal, indique un repère de transition et demande au danseur d’identifier le motif."),
    (25, "Architecture GenAI", "Interface → FastAPI → Librosa\n→ contexte structuré → Multi-LLM", "L’audio est d’abord analysé par Librosa. Les mesures sont ensuite transmises aux modèles de langage sous forme de contexte structuré. Les modèles expliquent les résultats, mais ne prétendent pas écouter directement le fichier."),
    (25, "Multi-LLM local", "Qwen3 0.6B → contrôle → Qwen3 1.7B\nGemma 3 · DeepSeek-R1 · Llama comparés", "Plusieurs modèles locaux ont été comparés. Qwen3 0.6B est utilisé en premier car il est le plus rapide sur le matériel disponible. Un modèle plus grand peut être appelé en secours, mais la qualité doit encore être améliorée."),
    (20, "Green AI et matériel", "7,75 Go RAM · MX350 2 Go\nCodeCarbon : mesures locales", "Le projet fonctionne sur un ordinateur personnel limité. Les mesures CodeCarbon permettent d’observer la consommation énergétique de chaque modèle. Les résultats restent locaux et ne sont pas extrapolés à une infrastructure de production."),
    (15, "Résilience", "Ollama actif → panne → /readyz 503\n→ redémarrage → /readyz 200", "Une panne contrôlée d’Ollama a été testée. L’API reste joignable, mais le système indique correctement que le moteur LLM n’est plus prêt. Après redémarrage, le service redevient disponible."),
    (10, "Conclusion", "GO sous conditions\nCorpus réel annoté : prochaine étape", "Le projet est prêt pour une démonstration académique locale. Les prochaines étapes sont la constitution d’un corpus bachata réel annoté, la validation humaine et l’ajout d’un monitoring permanent."),
]


def font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def draw_scene(title: str, subtitle: str, index: int) -> np.ndarray:
    image = Image.new("RGB", (WIDTH, HEIGHT), (13, 24, 43))
    draw = ImageDraw.Draw(image)
    terracotta = (211, 105, 78)
    gold = (232, 184, 92)
    cream = (245, 239, 225)
    draw.rectangle((0, HEIGHT - 18, WIDTH, HEIGHT), fill=terracotta)
    draw.ellipse((970, -170, 1430, 290), fill=(24, 48, 73))
    draw.ellipse((-180, 500, 300, 980), fill=(19, 38, 63))
    draw.text((80, 68), f"{index:02d} / 08", font=font(24, True), fill=gold)
    draw.text((80, 145), title, font=font(62, True), fill=cream)
    y = 260
    for line in subtitle.split("\n"):
        draw.text((82, y), line, font=font(38), fill=gold)
        y += 58
    # Minimal güira / waveform visual, intentionally illustrative.
    x0, y0 = 110, 560
    draw.rounded_rectangle((x0, y0, x0 + 300, y0 + 54), radius=27, outline=terracotta, width=5)
    for x in range(x0 + 25, x0 + 275, 24):
        draw.line((x, y0 + 15, x + 12, y0 + 39), fill=gold, width=3)
    points = []
    for x in range(500, 1160, 8):
        amp = 34 if (x // 32) % 3 else 14
        points.append((x, 560 + int(amp * np.sin(x / 14))))
    draw.line(points, fill=terracotta, width=4)
    return np.asarray(image)


async def make_voice(script: str, path: Path) -> None:
    communicate = edge_tts.Communicate(script, VOICE, rate="-5%", volume="+0%")
    await communicate.save(str(path))


def run_ffmpeg(args: list[str]) -> None:
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def main() -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    video_no_audio = OUT / "bachata_musicality_studio_silent.mp4"
    voice = OUT / "voiceover_fr.mp3"
    narration = OUT / "voiceover_script_fr.txt"
    final = OUT / "bachata_musicality_studio_explainer.mp4"
    narration.write_text("\n\n".join(scene[3] for scene in SCENES) + "\n", encoding="utf-8")
    asyncio.run(make_voice(" ".join(scene[3] for scene in SCENES), voice))

    writer = imageio_ffmpeg.write_frames(
        str(video_no_audio), (WIDTH, HEIGHT), fps=FPS,
        codec="libx264", pix_fmt_in="rgb24", pix_fmt_out="yuv420p",
        output_params=["-crf", "21", "-movflags", "+faststart"],
    )
    writer.send(None)
    for index, (duration, title, subtitle, _) in enumerate(SCENES, start=1):
        frame = draw_scene(title, subtitle, index)
        for _ in range(duration * FPS):
            writer.send(frame)
    writer.close()

    # Mix the generated voice with a short, low-volume güira excerpt.
    run_ffmpeg([
        ffmpeg, "-y", "-i", str(video_no_audio), "-i", str(voice),
        "-i", str(ROOT / "guira_baseline_v2.wav"),
        "-filter_complex", "[1:a]apad,atrim=0:150[voice];[2:a]atrim=0:8,volume=0.10,adelay=3000|3000[g];[voice][g]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-t", "150", str(final),
    ])
    print(final)
    print(narration)


if __name__ == "__main__":
    main()
