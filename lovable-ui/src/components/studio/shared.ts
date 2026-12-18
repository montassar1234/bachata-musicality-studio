import type { CompareAnswerResponse, Instrument } from "@/lib/api";

export type Measurements = Record<string, string | number | null>;
export type AnalysisEntry = {
  context: "beginner" | "real";
  instrument: string;
  userAnswer: string;
  measurements: Measurements;
  result: CompareAnswerResponse;
};

export const INSTRUMENTS: { value: Instrument; label: string }[] = [
  { value: "guira", label: "Güira" },
  { value: "bongo", label: "Bongo" },
  { value: "bass", label: "Basse" },
  { value: "guitar", label: "Guitare" },
  { value: "voice", label: "Voix" },
  { value: "percussion", label: "Percussions" },
];

export function errorMessage(e: unknown): string {
  return e instanceof Error ? e.message : "Erreur inconnue.";
}
