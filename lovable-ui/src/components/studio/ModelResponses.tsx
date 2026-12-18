import { Badge } from "@/components/ui/badge";
import type { LlmExplanation } from "@/lib/api";

export function ModelResponses({ explanations }: { explanations: LlmExplanation[] }) {
  if (explanations.length === 0) {
    return <p className="rounded-lg border border-dashed border-border p-4 text-sm text-muted-foreground">Aucune explication de modèle reçue du backend.</p>;
  }
  return (
    <div className="space-y-3">
      {explanations.map((r) => (
        <div key={`${r.role}-${r.model}`} className="rounded-lg border border-border bg-background/50 p-4">
          <div className="mb-2 flex flex-wrap items-center gap-2">
            <Badge variant="secondary">{r.role === "primary" ? "Modèle principal" : "Modèle de secours"}</Badge>
            <span className="font-mono text-xs text-muted-foreground">{r.model}</span>
          </div>
          {r.error ? <p className="text-sm text-destructive">{r.error}</p> : <p className="whitespace-pre-wrap text-sm leading-relaxed">{r.text ?? "Réponse vide."}</p>}
        </div>
      ))}
    </div>
  );
}
