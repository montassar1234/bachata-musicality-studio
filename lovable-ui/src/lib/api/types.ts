// Backend API contract (runtime-validated). Mirrors the future Python backend.
import { z } from "zod";

export const ScenarioSchema = z.enum(["derecho_majao", "majao_mambo", "stable"]);
export const AnswerSchema = z.enum(["derecho", "majao", "mambo", "no_change", "unknown"]);
export const VerdictSchema = z.enum(["correct", "partial", "needs_correction"]);
export type Instrument = "guira" | "bongo" | "bass" | "guitar" | "voice" | "percussion";

export type GenerateExerciseRequest = { scenario: z.infer<typeof ScenarioSchema>; bongo: boolean; bpm: number };
export const GenerateExerciseResponse = z.object({
  exercise_id: z.string(),
  audio_url: z.string(),
  duration: z.number(),
  marker_at: z.number(),
  bpm: z.number(),
});
export type GenerateExerciseResponse = z.infer<typeof GenerateExerciseResponse>;

export type ExtractSegmentRequest = { file: File; start: number; length: "short" | "long" };
export const ExtractSegmentResponse = z.object({
  segment_id: z.string(),
  audio_url: z.string(),
  duration: z.number(),
  marker_at: z.number(),
  source_type: z.enum(["audio", "video"]),
  bpm_estimate: z.number().nullable(),
  bpm_confidence: z.number().nullable(),
});
export type ExtractSegmentResponse = z.infer<typeof ExtractSegmentResponse>;

export type AnalyzeAudioRequest = { segment_id: string; instrument: Instrument; marker_at: number };
export const AnalyzeAudioResponse = z.object({
  measurements: z.record(z.string(), z.union([z.string(), z.number(), z.null()])),
  change_detected: z.enum(["probable", "possible", "faible", "inconnu"]),
  certainty: z.enum(["élevée", "modérée", "faible"]),
});
export type AnalyzeAudioResponse = z.infer<typeof AnalyzeAudioResponse>;

export type CompareAnswerRequest = {
  context: "beginner" | "real";
  exercise_id?: string;
  segment_id?: string;
  instrument?: Instrument;
  answer: z.infer<typeof AnswerSchema>;
  comparison: boolean;
};
export const LlmExplanation = z.object({
  role: z.enum(["primary", "fallback"]),
  model: z.string(),
  text: z.string().nullable(),
  error: z.string().nullable(),
});
export type LlmExplanation = z.infer<typeof LlmExplanation>;
export const CompareAnswerResponse = z.object({
  reference_available: z.boolean(),
  verdict: VerdictSchema.nullable(),
  expected_sequence: z.string().nullable(),
  uncertainty_note: z.string().nullable(),
  explanations: z.array(LlmExplanation),
});
export type CompareAnswerResponse = z.infer<typeof CompareAnswerResponse>;

export interface StudioApi {
  readonly mode: "demo" | "real";
  generateExercise(req: GenerateExerciseRequest): Promise<GenerateExerciseResponse>;
  extractSegment(req: ExtractSegmentRequest): Promise<ExtractSegmentResponse>;
  analyzeAudio(req: AnalyzeAudioRequest): Promise<AnalyzeAudioResponse>;
  compareAnswer(req: CompareAnswerRequest): Promise<CompareAnswerResponse>;
}

export class ApiError extends Error {
  constructor(
    message: string,
    readonly kind: "config" | "network" | "http" | "invalid_response",
    readonly status?: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}
