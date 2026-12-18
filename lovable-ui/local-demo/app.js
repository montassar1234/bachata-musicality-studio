// Le serveur local proxyfie /api vers FastAPI : cela évite les blocages
// réseau/CORS lorsque l’interface est ouverte dans le navigateur intégré.
const API = "/api";
let scenario = "derecho_majao";
let exercise = null;
let segment = null;
let instrument = "guira";
let lastEntry = null;

const $ = (id) => document.getElementById(id);
const show = (id, value = true) => $(id).classList.toggle("hidden", !value);
const api = async (path, options = {}) => {
  const response = await fetch(`${API}${path}`, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `HTTP ${response.status}`);
  return data;
};
const form = (data) => new URLSearchParams(Object.entries(data).map(([k, v]) => [k, String(v)]));
const audioUrl = (p) => p?.startsWith("http") ? p : `${API}${p}`;

function setError(id, error) { $(id).textContent = error?.message || String(error); show(id, true); }
function clearError(id) { $(id).textContent = ""; show(id, false); }
function renderAnalysis(entry) { lastEntry = entry; $("analysis-output").textContent = JSON.stringify(entry, null, 2); }
function renderModels(data) {
  const calls = data?.calls || [];
  if (!calls.length) return `<div class="llm-card error">Aucune réponse de modèle local.</div>`;
  return calls.map((call) => `<article class="llm-card ${call.error ? "error" : ""}"><header><span>${call.model}</span><span>${call.valid ? "contrôle OK" : "à vérifier"}</span></header><p>${call.error || call.answer || "Réponse vide."}</p></article>`).join("");
}
function verdict(result) { const labels = {correct:"Correct", partial:"Partiellement correct", needs_correction:"À corriger"}; return `<div class="marker"><strong>${labels[result.verdict] || "Résultat indicatif"}</strong><br>${result.expected_sequence || result.uncertainty_note || ""}</div>`; }

document.querySelectorAll("[data-tab]").forEach((button) => button.addEventListener("click", () => {
  document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b === button));
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === button.dataset.tab));
}));
document.querySelectorAll("[data-scenario]").forEach((button) => button.addEventListener("click", () => {
  scenario = button.dataset.scenario;
  document.querySelectorAll("#scenario-choices .choice").forEach((b) => b.classList.toggle("selected", b === button));
}));
$("bpm").addEventListener("input", (event) => $("bpm-value").textContent = event.target.value);

$("generate").addEventListener("click", async () => {
  clearError("exercise-error");
  $("generate").disabled = true; $("generate").textContent = "Génération…";
  try {
    exercise = await api("/generate-exercise", {method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body:form({scenario, bongo:$("bongo").checked, bpm:$("bpm").value})});
    $("exercise-player").src = audioUrl(exercise.audio_url); $("marker-label").textContent = `${exercise.marker_at} s`; show("exercise-audio"); $("exercise-result").innerHTML = "";
  } catch (error) { setError("exercise-error", error); }
  finally { $("generate").disabled = false; $("generate").textContent = "Générer un nouvel extrait"; }
});

document.querySelectorAll("#exercise-answers .answer").forEach((button) => button.addEventListener("click", async () => {
  if (!exercise) return;
  clearError("exercise-error");
  try {
    const result = await api("/compare-answer", {method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body:form({answer:button.dataset.answer, context:"beginner", exercise_id:exercise.exercise_id, comparison:false})});
    $("exercise-result").innerHTML = verdict(result); renderAnalysis({context:"beginner", scenario:exercise.scenario, answer:button.dataset.answer, measurements:{bpm:exercise.bpm, marker_at:exercise.marker_at}, result});
  } catch (error) { setError("exercise-error", error); }
}));

$("media-file").addEventListener("change", (e) => { $("extract").disabled = !e.target.files?.[0]; });
$("extract").addEventListener("click", async () => {
  const file = $("media-file").files?.[0]; if (!file) return;
  clearError("real-error"); $("extract").disabled = true; $("extract").textContent = "Extraction…";
  try {
    const data = new FormData(); data.append("file", file); data.append("excerpt", $("excerpt").value); data.append("start_seconds", $("start").value);
    segment = await api("/extract-segment", {method:"POST", body:data});
    $("real-player").src = audioUrl(segment.audio_url); $("source-type").textContent = segment.source_type; $("bpm-estimate").textContent = segment.bpm_estimate ?? "—"; $("real-result").innerHTML = ""; show("real-audio");
  } catch (error) { setError("real-error", error); }
  finally { $("extract").disabled = false; $("extract").textContent = "Extraire l’extrait"; }
});
document.querySelectorAll("#instrument-choices .choice").forEach((button) => button.addEventListener("click", () => { instrument = button.dataset.instrument; document.querySelectorAll("#instrument-choices .choice").forEach((b) => b.classList.toggle("selected", b === button)); }));
document.querySelectorAll("#real-answers .answer").forEach((button) => button.addEventListener("click", async () => {
  if (!segment) return;
  clearError("real-error");
  try {
    const analysis = await api("/analyze-audio", {method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body:form({segment_id:segment.segment_id, instrument, marker_at:segment.marker_at})});
    const result = await api("/compare-answer", {method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body:form({answer:button.dataset.answer, context:"real", segment_id:segment.segment_id, instrument, comparison:false})});
    $("real-result").innerHTML = verdict(result);
    $("real-llm-content").innerHTML = "<div class=\"llm-card\">Analyse des deux modèles en cours…</div>";
    show("real-llm");
    const models = await api("/multi-llm", {method:"POST", headers:{"Content-Type":"application/x-www-form-urlencoded"}, body:form({question:`Quel motif musical est le plus probable dans cet extrait ? L'utilisateur a répondu : ${button.dataset.answer}.`, context:`Instrument : ${instrument}. Mesures audio : ${JSON.stringify(analysis.measurements)}.`, comparison:true})});
    $("real-llm-content").innerHTML = renderModels(models);
    renderAnalysis({context:"real", instrument, measurements:analysis.measurements, result, models});
  } catch (error) { setError("real-error", error); }
}));

api("/health").then((data) => { $("backend-status").textContent = `Backend connecté · ${data.models.join(", ")}`; }).catch(() => { $("backend-status").textContent = "Backend non connecté"; $("backend-status").classList.add("bad"); });
