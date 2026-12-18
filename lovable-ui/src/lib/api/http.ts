import type { StudioApi, GenerateExerciseRequest, ExtractSegmentRequest, AnalyzeAudioRequest, CompareAnswerRequest, GenerateExerciseResponse, ExtractSegmentResponse, AnalyzeAudioResponse, CompareAnswerResponse } from "./types";
import { ApiError } from "./types";

export function createHttpApi(baseUrl?: string): StudioApi {
  const base = (baseUrl || "").replace(/\/$/, "");
  const mediaUrl = (value: string) => value.startsWith("http") ? value : `${base}${value.startsWith("/") ? value : `/${value}`}`;
  async function request<T>(path: string, init: RequestInit): Promise<T> {
    if (!base) throw new ApiError("VITE_API_BASE_URL n’est pas configurée.", "config");
    let response: Response;
    try { response = await fetch(`${base}${path}`, init); } catch { throw new ApiError("Backend inaccessible.", "network"); }
    if (!response.ok) throw new ApiError(`Backend: HTTP ${response.status}`, "http", response.status);
    return response.json() as Promise<T>;
  }
  return {
    mode: "real",
    generateExercise: async (req: GenerateExerciseRequest) => { const result = await request<GenerateExerciseResponse>("/generate-exercise", { method: "POST", body: new URLSearchParams({ scenario: req.scenario, bongo: String(req.bongo), bpm: String(req.bpm) }) }); return { ...result, audio_url: mediaUrl(result.audio_url) }; },
    extractSegment: async (req: ExtractSegmentRequest) => { const f = new FormData(); f.append("file", req.file); f.append("start_seconds", String(req.start)); f.append("excerpt", req.length); const result = await request<ExtractSegmentResponse>("/extract-segment", { method: "POST", body: f }); return { ...result, audio_url: mediaUrl(result.audio_url) }; },
    analyzeAudio: (req: AnalyzeAudioRequest) => request<AnalyzeAudioResponse>("/analyze-audio", { method: "POST", body: new URLSearchParams({ segment_id: req.segment_id, instrument: req.instrument, marker_at: String(req.marker_at) }) }),
    compareAnswer: (req: CompareAnswerRequest) => request<CompareAnswerResponse>("/compare-answer", { method: "POST", body: new URLSearchParams({ answer: req.answer, expected: "", markers: "", context: req.context, exercise_id: req.exercise_id || "", segment_id: req.segment_id || "", instrument: req.instrument || "guira", comparison: String(req.comparison) }) }),
  };
}

