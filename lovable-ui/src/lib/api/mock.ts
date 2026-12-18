import type { StudioApi, GenerateExerciseRequest, ExtractSegmentRequest, AnalyzeAudioRequest, CompareAnswerRequest } from "./types";

export function createMockApi(): StudioApi {
  return {
    mode: "demo",
    async generateExercise(req: GenerateExerciseRequest) { return { exercise_id: crypto.randomUUID(), audio_url: "", duration: 16, marker_at: 8, bpm: req.bpm }; },
    async extractSegment(req: ExtractSegmentRequest) { return { segment_id: crypto.randomUUID(), audio_url: URL.createObjectURL(req.file), duration: req.length === "short" ? 16 : 40, marker_at: req.length === "short" ? 8 : 20, source_type: req.file.type.startsWith("video/") ? "video" : "audio", bpm_estimate: null, bpm_confidence: null }; },
    async analyzeAudio(_req: AnalyzeAudioRequest) { return { measurements: { note: "Démo locale" }, change_detected: "inconnu", certainty: "faible" }; },
    async compareAnswer(req: CompareAnswerRequest) { return { reference_available: req.context === "beginner", verdict: req.context === "beginner" ? "partial" : null, expected_sequence: req.context === "beginner" ? "Réponse contrôlée dans le scénario" : null, uncertainty_note: "Résultat de démonstration.", explanations: [{ role: "primary", model: "Demo", text: "Réponse simulée pour le prototypage.", error: null }] }; },
  };
}

