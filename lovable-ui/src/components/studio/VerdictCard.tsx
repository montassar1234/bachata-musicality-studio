import type { Verdict } from "@/lib/rhythm";
import { CheckCircle2, CircleAlert, XCircle } from "lucide-react";

const MAP = {
  correct: { label: "Correct", cls: "border-success/50 bg-success/10 text-success", Icon: CheckCircle2 },
  partial: { label: "Partiellement correct", cls: "border-warning/50 bg-warning/10 text-warning", Icon: CircleAlert },
  needs_correction: { label: "À corriger", cls: "border-destructive/50 bg-destructive/10 text-destructive", Icon: XCircle },
} as const;

export function VerdictCard({ verdict, detail }: { verdict: Verdict; detail: string }) {
  const m = MAP[verdict];
  return (
    <div className={`flex items-start gap-3 rounded-lg border p-4 ${m.cls}`} role="status">
      <m.Icon className="mt-0.5 size-5 shrink-0" />
      <div className="min-w-0">
        <p className="font-semibold">{m.label}</p>
        <p className="text-sm text-foreground/80">{detail}</p>
      </div>
    </div>
  );
}
