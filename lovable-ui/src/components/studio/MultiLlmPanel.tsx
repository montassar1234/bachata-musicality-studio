import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Badge } from "@/components/ui/badge";
import { ModelResponses } from "./ModelResponses";
import { ResultBlock } from "./ResultBlock";
import type { AnalysisEntry } from "./shared";

type Props = { comparison: boolean; onComparison: (v: boolean) => void; entry: AnalysisEntry | null; demo: boolean };

export function MultiLlmPanel({ comparison, onComparison, entry, demo }: Props) {
  const model = (role: "primary" | "fallback") => entry?.result.explanations.find((e) => e.role === role)?.model;
  return (
    <Card>
      <CardHeader>
        <CardTitle>Analyse multi-modèles</CardTitle>
        <CardDescription>Les mesures audio et les explications des modèles sont présentées séparément.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="grid gap-3 sm:grid-cols-2">
          {(["primary", "fallback"] as const).map((r) => (
            <div key={r} className="rounded-lg border border-border p-3">
              <p className="text-xs text-muted-foreground">{r === "primary" ? "Modèle principal" : "Modèle de secours"}</p>
              <p className="font-mono text-sm">{model(r) ?? (demo ? "Aucun (mode démo)" : "Non communiqué par le backend")}</p>
            </div>
          ))}
        </div>
        <div className="flex items-center gap-3">
          <Switch id="cmp" checked={comparison} onCheckedChange={onComparison} />
          <Label htmlFor="cmp">Mode comparaison (demander les deux modèles au backend)</Label>
        </div>
        <p className="text-xs text-muted-foreground">
          Les modèles sont choisis et appelés par le backend. Aucune séquence n'est supposée : un motif peut rester stable (ex. Majao → Majao).
        </p>

        {!entry ? (
          <p className="rounded-lg border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
            Répondez à un exercice ou à un extrait réel pour voir l'analyse ici.
          </p>
        ) : (
          <div className="grid gap-6 lg:grid-cols-2">
            <section className="space-y-3">
              <h3 className="flex items-center gap-2 font-semibold">Mesures audio <Badge variant="outline">calcul</Badge></h3>
              <dl className="divide-y divide-border rounded-lg border border-border font-mono text-sm">
                {[["contexte", entry.context === "beginner" ? "exercice" : "musique réelle"], ["instrument", entry.instrument], ["réponse élève", entry.userAnswer], ...Object.entries(entry.measurements)].map(([k, v]) => (
                  <div key={k} className="grid grid-cols-[minmax(0,1fr)_auto] gap-3 px-3 py-2">
                    <dt className="truncate text-muted-foreground">{k}</dt>
                    <dd>{v === null || v === undefined ? "—" : String(v)}</dd>
                  </div>
                ))}
              </dl>
              <ResultBlock result={entry.result} />
            </section>
            <section className="space-y-3">
              <h3 className="flex items-center gap-2 font-semibold">Explications des modèles <Badge variant="outline">IA</Badge></h3>
              <ModelResponses explanations={entry.result.explanations} />
            </section>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
