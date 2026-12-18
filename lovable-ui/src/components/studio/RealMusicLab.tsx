import { useEffect, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { api, type CompareAnswerResponse, type Instrument } from "@/lib/api";
import { ANSWER_OPTIONS, type Answer } from "@/lib/rhythm";
import { AudioTimeline } from "./AudioTimeline";
import { AnswerButtons } from "./AnswerButtons";
import { ErrorNotice } from "./ErrorNotice";
import { ResultBlock } from "./ResultBlock";
import { ModelResponses } from "./ModelResponses";
import { INSTRUMENTS, type AnalysisEntry, type Measurements } from "./shared";

const ACCEPT = ".mp3,.wav,.mp4,.mov,.m4v,audio/mpeg,audio/wav,video/mp4,video/quicktime,video/x-m4v";

type Props = { comparison: boolean; onResult: (e: AnalysisEntry) => void };

function probeDuration(file: File): Promise<number | null> {
  return new Promise((resolve) => {
    const url = URL.createObjectURL(file);
    const el = document.createElement(file.type.startsWith("video") ? "video" : "audio");
    el.preload = "metadata";
    el.onloadedmetadata = () => { URL.revokeObjectURL(url); resolve(Number.isFinite(el.duration) ? el.duration : null); };
    el.onerror = () => { URL.revokeObjectURL(url); resolve(null); };
    el.src = url;
  });
}

export function RealMusicLab({ comparison, onResult }: Props) {
  const [file, setFile] = useState<File | null>(null);
  const [fileDuration, setFileDuration] = useState<number | null>(null);
  const [length, setLength] = useState<"short" | "long">("short");
  const [start, setStart] = useState(0);
  const [instrument, setInstrument] = useState<Instrument>("guira");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [result, setResult] = useState<CompareAnswerResponse | null>(null);
  const [measurements, setMeasurements] = useState<Measurements | null>(null);

  const extract = useMutation({ mutationFn: api.extractSegment, onMutate: () => { setAnswer(null); setResult(null); setMeasurements(null); } });
  const evaluate = useMutation({
    mutationFn: async (a: Answer) => {
      const seg = extract.data;
      if (!seg) throw new Error("Aucun extrait.");
      const analysis = await api.analyzeAudio({ segment_id: seg.segment_id, instrument, marker_at: seg.marker_at });
      const cmp = await api.compareAnswer({ context: "real", segment_id: seg.segment_id, instrument, answer: a, comparison });
      return { analysis, cmp };
    },
  });

  useEffect(() => {
    if (!file) return;
    let alive = true;
    probeDuration(file).then((d) => { if (alive) setFileDuration(d); }).catch(() => setFileDuration(null));
    return () => { alive = false; };
  }, [file]);

  const excerptLen = length === "short" ? 16 : 40;
  const maxStart = fileDuration ? Math.max(0, fileDuration - excerptLen) : 0;
  const seg = extract.data;
  const instrumentLabel = INSTRUMENTS.find((i) => i.value === instrument)?.label ?? instrument;

  const submit = (a: Answer) => {
    if (!seg) return;
    setAnswer(a);
    setResult(null);
    evaluate.mutate(a, {
      onSuccess: ({ analysis, cmp }) => {
        const m: Measurements = {
          ...analysis.measurements,
          bpm_estime: seg.bpm_estimate,
          confiance_bpm: seg.bpm_confidence,
          changement_detecte: analysis.change_detected,
          certitude: analysis.certainty,
        };
        setMeasurements(m);
        setResult(cmp);
        onResult({ context: "real", instrument: instrumentLabel, userAnswer: ANSWER_OPTIONS.find((o) => o.value === a)?.label ?? a, measurements: m, result: cmp });
      },
    });
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Labo musique réelle</CardTitle>
        <CardDescription>Importez un morceau (MP3, WAV) ou une vidéo (MP4, MOV, M4V). L'extrait est envoyé au backend pour extraction et analyse.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="space-y-2">
          <Label htmlFor="file">Fichier</Label>
          <input
            id="file"
            type="file"
            accept={ACCEPT}
            className="block w-full text-sm file:mr-3 file:rounded-md file:border-0 file:bg-primary file:px-3 file:py-2 file:font-medium file:text-primary-foreground"
            onChange={(e) => { const f = e.target.files?.[0]; if (f) { setFile(f); setStart(0); setFileDuration(null); extract.reset(); } }}
          />
        </div>

        {file && (
          <>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label>Extrait</Label>
                <div className="flex gap-2">
                  <Button variant={length === "short" ? "default" : "outline"} onClick={() => setLength("short")} aria-pressed={length === "short"}>Court (16 s)</Button>
                  <Button variant={length === "long" ? "default" : "outline"} onClick={() => setLength("long")} aria-pressed={length === "long"}>Long (40 s)</Button>
                </div>
              </div>
              <div className="space-y-2">
                <Label>Début : <span className="font-mono">{start.toFixed(1)} s</span></Label>
                <Slider min={0} max={Math.max(0.1, maxStart)} step={0.5} value={[Math.min(start, maxStart)]} onValueChange={(v) => setStart(v[0] ?? 0)} disabled={maxStart === 0} />
              </div>
            </div>
            <Button onClick={() => extract.mutate({ file, start, length })} disabled={extract.isPending}>
              {extract.isPending ? "Extraction…" : "Extraire l'extrait"}
            </Button>
            <ErrorNotice error={extract.error} />
          </>
        )}

        {seg && (
          <>
            <div className="grid gap-3 sm:grid-cols-3">
              <Stat label="Source" value={seg.source_type === "video" ? "Vidéo → audio extrait" : "Audio"} />
              <Stat label="BPM estimé" value={seg.bpm_estimate === null ? "—" : String(seg.bpm_estimate)} />
              <Stat label="Confiance BPM" value={seg.bpm_confidence === null ? "—" : `${Math.round(seg.bpm_confidence * 100)} %`} />
            </div>
            <div className="space-y-2">
              <Label>Instrument à écouter</Label>
              <div className="flex flex-wrap gap-2">
                {INSTRUMENTS.map((i) => (
                  <Button key={i.value} size="sm" variant={instrument === i.value ? "default" : "outline"} onClick={() => setInstrument(i.value)} aria-pressed={instrument === i.value}>
                    {i.label}
                  </Button>
                ))}
              </div>
            </div>
            <AudioTimeline src={seg.audio_url} duration={seg.duration} markerAt={seg.marker_at} />
            <div className="space-y-2">
              <Label>Motif après le marqueur ({instrumentLabel})</Label>
              <AnswerButtons value={answer} onChange={submit} disabled={evaluate.isPending} />
            </div>
          </>
        )}

        {evaluate.isPending && <p className="text-sm text-muted-foreground">Analyse de l'extrait…</p>}
        <ErrorNotice error={evaluate.error} />
        {result && measurements && (
          <div className="space-y-4">
            <ResultBlock result={result} />
            <ModelResponses explanations={result.explanations} />
          </div>
        )}
      </CardContent>
    </Card>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-border bg-muted/50 p-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="font-mono text-lg font-semibold">{value}</p>
    </div>
  );
}
