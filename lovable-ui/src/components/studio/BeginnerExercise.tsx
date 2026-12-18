import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { api, type CompareAnswerResponse } from "@/lib/api";
import { ANSWER_OPTIONS, SCENARIO_LABELS, type Answer, type Scenario } from "@/lib/rhythm";
import { AudioTimeline } from "./AudioTimeline";
import { AnswerButtons } from "./AnswerButtons";
import { ErrorNotice } from "./ErrorNotice";
import { ResultBlock } from "./ResultBlock";
import type { AnalysisEntry } from "./shared";

const SCENARIOS: Scenario[] = ["derecho_majao", "majao_mambo", "stable"];

type Props = { comparison: boolean; onResult: (e: AnalysisEntry) => void };

export function BeginnerExercise({ comparison, onResult }: Props) {
  const [scenario, setScenario] = useState<Scenario>("derecho_majao");
  const [bongo, setBongo] = useState(true);
  const [bpm, setBpm] = useState(128);
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [result, setResult] = useState<CompareAnswerResponse | null>(null);

  const gen = useMutation({ mutationFn: api.generateExercise, onMutate: () => { setAnswer(null); setResult(null); } });
  const cmp = useMutation({ mutationFn: api.compareAnswer });

  const submit = (a: Answer) => {
    const ex = gen.data;
    if (!ex) return;
    setAnswer(a);
    setResult(null);
    cmp.mutate(
      { context: "beginner", exercise_id: ex.exercise_id, answer: a, comparison },
      {
        onSuccess: (r) => {
          setResult(r);
          onResult({
            context: "beginner",
            instrument: bongo ? "Güira + bongo" : "Güira",
            userAnswer: ANSWER_OPTIONS.find((o) => o.value === a)?.label ?? a,
            measurements: { scenario_choisi: SCENARIO_LABELS[scenario], bpm: ex.bpm, bongo: bongo ? "oui" : "non", marqueur_s: ex.marker_at },
            result: r,
          });
        },
      },
    );
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Exercice débutant</CardTitle>
        <CardDescription>Rythme contrôlé : güira, bongo en option. Écoutez, puis dites quel motif suit le marqueur.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="space-y-2">
          <Label>Scénario musical</Label>
          <div className="flex flex-wrap gap-2">
            {SCENARIOS.map((s) => (
              <Button key={s} variant={scenario === s ? "default" : "outline"} onClick={() => setScenario(s)} aria-pressed={scenario === s}>
                {SCENARIO_LABELS[s]}
              </Button>
            ))}
          </div>
          {scenario === "stable" && <p className="text-xs text-muted-foreground">Le motif reste le même des deux côtés du marqueur (ex. Majao → Majao).</p>}
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="flex items-center gap-3">
            <Switch id="bongo" checked={bongo} onCheckedChange={setBongo} />
            <Label htmlFor="bongo">Bongo</Label>
          </div>
          <div className="space-y-2">
            <Label>Tempo : <span className="font-mono">{bpm} BPM</span></Label>
            <Slider min={110} max={150} step={1} value={[bpm]} onValueChange={(v) => setBpm(v[0] ?? 128)} />
          </div>
        </div>
        <Button onClick={() => gen.mutate({ scenario, bongo, bpm })} disabled={gen.isPending} size="lg">
          {gen.isPending ? "Génération…" : gen.data ? "Générer un nouvel extrait" : "Générer l'audio"}
        </Button>
        <ErrorNotice error={gen.error} />

        {gen.data && (
          <>
            <AudioTimeline src={gen.data.audio_url} duration={gen.data.duration} markerAt={gen.data.marker_at} />
            <div className="space-y-2">
              <Label>Quel motif entendez-vous après le marqueur ?</Label>
              <AnswerButtons value={answer} onChange={submit} disabled={cmp.isPending} />
            </div>
          </>
        )}
        {cmp.isPending && <p className="text-sm text-muted-foreground">Vérification de la réponse…</p>}
        <ErrorNotice error={cmp.error} />
        {result && <ResultBlock result={result} />}
      </CardContent>
    </Card>
  );
}
