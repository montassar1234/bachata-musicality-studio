export type Scenario = "derecho_majao" | "majao_mambo" | "stable";
export type Answer = "derecho" | "majao" | "mambo" | "no_change" | "unknown";
export type Verdict = "correct" | "partial" | "needs_correction";

export const SCENARIO_LABELS: Record<Scenario, string> = {
  derecho_majao: "Derecho → Majao",
  majao_mambo: "Majao → Mambo",
  stable: "Motif stable",
};

export const ANSWER_OPTIONS: { value: Answer; label: string }[] = [
  { value: "derecho", label: "Derecho" },
  { value: "majao", label: "Majao" },
  { value: "mambo", label: "Mambo" },
  { value: "no_change", label: "Pas de changement" },
  { value: "unknown", label: "Je ne sais pas" },
];

