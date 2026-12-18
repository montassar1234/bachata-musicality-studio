"""Interface Streamlit du prototype Bachata J&J Practice.

La logique Multi-LLM reste dans ``experiments`` afin qu'une future interface
Lovable puisse appeler le même moteur via une API sans le réécrire.
"""

from pathlib import Path
import random
import subprocess
import tempfile
import wave

import streamlit as st

from experiments.comparer_tempo import CAS, MODELES, controle_reponse
from experiments.expliquer_guira import expliquer
from experiments.analyser_audio import analyser_audio
from generate_baseline import render_clip


ROOT = Path(__file__).resolve().parent
AUDIO = ROOT / "guira_baseline_v2.wav"
GENERATED_AUDIO = ROOT / "experiments" / "results_multi" / "interface_generated.wav"


def analyser(cas: dict, modeles: tuple[str, str], clip_context: str | None = None) -> dict:
    """Exécuter la cascade locale et retourner un objet sérialisable."""
    appels = []
    for modele in modeles:
        try:
            reponse = expliquer(cas["question"], modele, clip_context)
            valide = controle_reponse(reponse, cas["validation"])
            erreur = None
        except (RuntimeError, ValueError) as exc:
            reponse, valide, erreur = None, False, str(exc)
        appels.append({"modele": modele, "reponse": reponse,
                       "valide": valide, "erreur": erreur})
        if valide:
            break
    retenu = next((appel for appel in appels if appel["valide"]), None)
    return {"appels": appels, "retenu": retenu,
            "statut": "Réponse validée" if retenu else "Aucune réponse validée"}


def evaluer_observation(motif: str, marqueur: float, transition: float, attendu: str) -> tuple[str, str]:
    """Évaluation transparente de l’observation sur un extrait généré."""
    motif_ok = motif.lower() == attendu.lower()
    temps_ok = abs(marqueur - transition) <= 1.5
    if motif_ok and temps_ok:
        return "Correcte", "Le motif et le moment indiqué correspondent à la vérité terrain."
    if motif_ok or temps_ok:
        return "Partiellement correcte", "Un seul des deux éléments correspond à la vérité terrain."
    return "À corriger", "Le motif et le moment indiqué ne correspondent pas à la vérité terrain."


st.set_page_config(page_title="Bachata J&J Practice", page_icon="🎵", layout="wide")
st.title("🎵 Bachata J&J Practice")
st.caption("Prototype GenAI + Multi-LLM pour travailler la musicalité.")

with st.sidebar:
    st.header("Configuration")
    st.write("Choisis l’ordre de la cascade :")
    modele_principal = st.selectbox("Modèle principal", MODELES, index=0)
    modele_secours = st.selectbox("Modèle de secours", MODELES, index=1)
    if modele_principal == modele_secours:
        st.warning("Choisis deux modèles différents pour démontrer le Multi-LLM.")
    st.info("Le modèle de secours est appelé uniquement si le premier échoue au contrôle.")

col_audio, col_info = st.columns([1, 1])
with col_audio:
    st.subheader("Clip de référence")
    if AUDIO.exists():
        st.audio(str(AUDIO), format="audio/wav")
    else:
        st.warning("Clip audio introuvable.")
with col_info:
    st.subheader("Contexte contrôlé")
    st.write("16 secondes · tempo stable · transition de motif programmée")

tab_audio, tab_analysis, tab_real = st.tabs(["🎧 Expérience danseur", "🤖 Analyse Multi-LLM", "🎼 Real Music Lab"])

with tab_audio:
    st.subheader("Génération d’un nouvel exercice audio")
    st.write("L’utilisateur règle le son, génère un exercice et l’écoute avant toute analyse.")
    gen_col1, gen_col2, gen_col3 = st.columns(3)
    with gen_col1:
        bpm = st.slider("Tempo (BPM)", min_value=100, max_value=140, value=120, step=5)
    with gen_col2:
        scenario = st.selectbox("Scénario musical", ["Derecho → Majao", "Majao → Mambo", "Motif stable"])
        change_bar = None if scenario == "Motif stable" else 4
    with gen_col3:
        variation = st.slider("Variation du motif", min_value=0, max_value=100, value=35, step=5)
    bongo_on = st.checkbox("Ajouter une couche de bongo", value=False)
    bongo_gain = st.slider("Intensité du bongo", 0.0, 1.0, 0.35, 0.05, disabled=not bongo_on)

    if st.button("Générer un nouvel extrait", type="secondary"):
        # Variation contrôlée : même source libre, gains différents à chaque temps.
        rng = random.Random(variation + bpm * 100 + (change_bar or 0))
        gains = tuple((rng.uniform(0.65, 0.95), rng.uniform(0.0, variation / 100 * 0.7))
                      for _ in range(32))
        GENERATED_AUDIO.parent.mkdir(parents=True, exist_ok=True)
        before_pattern, after_pattern = {
            "Derecho → Majao": ("derecho", "majao"),
            "Majao → Mambo": ("majao", "mambo"),
            "Motif stable": ("majao", "majao"),
        }[scenario]
        duree, transition = render_clip(
            bpm, GENERATED_AUDIO, change_bar=change_bar, gains=gains,
            bongo_gain=bongo_gain if bongo_on else 0.0,
            pattern_before=before_pattern, pattern_after=after_pattern,
        )
        st.session_state["generated_audio"] = {"path": str(GENERATED_AUDIO),
                                                "duree": duree, "transition": transition,
                                                "bpm": bpm, "bongo": bongo_on,
                                                "bongo_gain": bongo_gain if bongo_on else 0.0,
                                                "scenario": scenario, "before_pattern": before_pattern,
                                                "after_pattern": after_pattern}

    gen_result = st.session_state.get("generated_audio")
    if gen_result:
        st.success(f"Extrait généré : {gen_result['duree']:.1f} s à {gen_result['bpm']} BPM.")
        st.audio(gen_result["path"], format="audio/wav")
        instrument = "güira + bongo" if gen_result.get("bongo") else "güira seule"
        transition_text = f"{gen_result['transition']:.1f} s" if gen_result['transition'] is not None else "aucune (motif stable)"
        st.caption(f"Instrumentation : {instrument} · transition de motif : {transition_text}.")

with tab_analysis:
    st.subheader("Analyse et orchestration Multi-LLM")
    st.write("Cette section est séparée de l’expérience audio : elle compare et contrôle les réponses des modèles.")
    options = {cas["id"]: cas for cas in CAS}
    choix = st.selectbox("Question musicale", list(options), format_func=lambda i: options[i]["question"])
    cas = options[choix]

    gen_result = st.session_state.get("generated_audio")
    if not gen_result:
        st.info("Génère d’abord un extrait dans l’onglet Expérience danseur.")
    else:
        st.success("L’analyse portera sur le dernier extrait généré.")
        st.subheader("Observation du danseur")
        pattern_answer = st.radio("Quel motif entends-tu après le repère ?", ["Derecho", "Majao", "Mambo", "Aucun changement", "Je ne sais pas"], horizontal=True)
        marker = st.slider("Marque le moment où le rythme change (seconde)", 0.0, float(gen_result["duree"]), min(8.0, float(gen_result["duree"])), 0.1)
        transition_label = f"{gen_result['transition']:.1f} s" if gen_result["transition"] is not None else "aucune"
        st.caption(f"Ton repère : {marker:.1f} s · transition programmée : {transition_label}")
    if st.button("Analyser l’extrait généré", type="primary"):
        if not gen_result:
            st.error("Génère un extrait avant de lancer l’analyse.")
            st.stop()
        if modele_principal == modele_secours:
            st.error("Les deux modèles doivent être différents.")
            st.stop()
        with st.spinner("Interrogation de la cascade Multi-LLM…"):
            transition_text = f"{gen_result['transition']:.1f} secondes" if gen_result['transition'] is not None else "aucune, motif stable"
            contexte = (f"tempo {gen_result['bpm']} BPM, durée {gen_result['duree']:.1f} secondes, "
                        f"scénario {gen_result['scenario']}, transition programmée : {transition_text}.")
            mesures = analyser_audio(gen_result["path"], gen_result["transition"])
            contexte += f" Mesures extraites du signal : {mesures}."
            resultat = analyser(cas, (modele_principal, modele_secours), contexte)
        resultat["mesures_audio"] = mesures
        resultat["observation_utilisateur"] = {
            "motif": pattern_answer, "marqueur_seconde": marker,
            "ecart_secondes": round(abs(marker - gen_result["transition"]), 1),
        }
        expected_after = gen_result["after_pattern"] if gen_result["transition"] is not None else "Aucun changement"
        verdict, explication = evaluer_observation(pattern_answer, marker, gen_result["transition"] or marker, expected_after)
        resultat["evaluation"] = {"verdict": verdict, "explication": explication}
        st.session_state["dernier_resultat"] = resultat

    resultat = st.session_state.get("dernier_resultat")
    if resultat:
        st.subheader("Résultat")
        if resultat["retenu"]:
            st.success(f"{resultat['statut']} — modèle retenu : {resultat['retenu']['modele']}")
        else:
            st.warning(resultat["statut"])
        st.caption(f"Réponse attendue : {cas['attendu']}")
        if "observation_utilisateur" in resultat:
            obs = resultat["observation_utilisateur"]
            st.info(f"Observation utilisateur : motif = {obs['motif']} · écart du marqueur = {obs['ecart_secondes']:.1f} s")
            evaluation = resultat["evaluation"]
            if evaluation["verdict"] == "Correcte":
                st.success(f"Évaluation : {evaluation['verdict']} — {evaluation['explication']}")
            elif evaluation["verdict"] == "Partiellement correcte":
                st.warning(f"Évaluation : {evaluation['verdict']} — {evaluation['explication']}")
            else:
                st.error(f"Évaluation : {evaluation['verdict']} — {evaluation['explication']}")
        if "mesures_audio" in resultat:
            with st.expander("Mesures extraites réellement du signal", expanded=False):
                st.json(resultat["mesures_audio"])
        for appel in resultat["appels"]:
            with st.expander(f"{appel['modele']} — contrôle : {appel['valide']}", expanded=True):
                st.write(appel["reponse"] or appel["erreur"])

with tab_real:
    st.subheader("Real Music Lab")
    st.write("Importe uniquement un extrait que tu as le droit d’utiliser. Le système travaille sur un segment court de 16 ou 32 temps.")
    uploaded = st.file_uploader("Vidéo de ta danse ou fichier audio", type=["mp4", "mov", "m4v", "mp3", "wav"])
    real_col1, real_col2 = st.columns(2)
    with real_col1:
        segment_label = st.radio("Taille de l’extrait", ["Extrait court", "Extrait long"], horizontal=True)
        real_beats = 16 if segment_label == "Extrait court" else 32
    with real_col2:
        real_instrument = st.selectbox("Instrument à observer", ["Güira", "Bongo", "Basse", "Guitare", "Voix", "Percussion"])
    with st.expander("Paramètres avancés", expanded=False):
        bpm_override = st.number_input("Forcer le BPM (facultatif, 0 = automatique)", min_value=0, max_value=220, value=0, step=1)
        skip_intro = st.number_input("Passer l’introduction (secondes)", min_value=0.0, max_value=120.0, value=10.0, step=1.0)
    if uploaded and st.button("Extraire et préparer le segment"):
        raw = uploaded.getvalue()
        try:
            audio_raw = raw
            if uploaded.name.lower().endswith((".mp4", ".mov", ".m4v", ".mp3")):
                import imageio_ffmpeg
                with tempfile.TemporaryDirectory() as temp_dir:
                    video_path = Path(temp_dir) / f"dance_video{Path(uploaded.name).suffix.lower()}"
                    video_path.write_bytes(raw)
                    command = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-i", str(video_path),
                               "-vn", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2",
                               "-f", "wav", "-"]
                    extraction = subprocess.run(command, capture_output=True, check=False)
                    if extraction.returncode != 0:
                        detail = extraction.stderr.decode("utf-8", errors="replace")[-600:]
                        raise RuntimeError(f"FFmpeg n’a pas pu lire cette vidéo : {detail}")
                    audio_raw = extraction.stdout
            detected_bpm = float(bpm_override)
            if not detected_bpm:
                import librosa
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
                    temp_audio.write(audio_raw)
                    audio_path = temp_audio.name
                audio_signal, sample_rate = librosa.load(audio_path, sr=None, mono=True)
                tempo, _ = librosa.beat.beat_track(y=audio_signal, sr=sample_rate)
                detected_bpm = float(tempo[0] if hasattr(tempo, "__len__") else tempo)
                Path(audio_path).unlink(missing_ok=True)
            with wave.open(__import__("io").BytesIO(audio_raw), "rb") as source:
                params = source.getparams()
                frames_needed = round(real_beats * 60 / detected_bpm * params.framerate)
                start_frame = min(round(skip_intro * params.framerate), max(0, params.nframes - frames_needed))
                source.setpos(start_frame)
                frames = source.readframes(frames_needed)
                # L’en-tête doit décrire le segment, pas le fichier original complet.
                params = params._replace(nframes=len(frames) // params.nchannels // params.sampwidth)
            out = ROOT / "experiments" / "results_multi" / "real_music_segment.wav"
            with wave.open(str(out), "wb") as target:
                target.setparams(params)
                target.writeframes(frames)
            st.session_state["real_segment"] = {"path": str(out), "beats": real_beats,
                                                 "bpm": detected_bpm, "instrument": real_instrument,
                                                 "duration": real_beats * 60 / detected_bpm,
                                                 "start": start_frame / params.framerate}
        except wave.Error:
            st.error("Le fichier n’est pas un WAV lisible.")
        except (RuntimeError, ImportError) as exc:
            st.error(str(exc))
    real_segment = st.session_state.get("real_segment")
    if real_segment:
        st.success(f"Segment prêt : {real_segment['beats']} temps · départ à {real_segment['start']:.1f} s · instrument : {real_segment['instrument']}.")
        st.audio(real_segment["path"], format="audio/wav")
        real_question = f"Quel motif musical entends-tu dans la {real_segment['instrument']} : derecho, majao, mambo, ou aucun changement ?"
        real_answer = st.segmented_control(
            "Ta réponse après écoute",
            ["Derecho", "Majao", "Mambo", "Aucun changement", "Je ne sais pas"],
            selection_mode="single",
        )
        real_marker = st.slider("Marque le moment d’un changement éventuel (seconde)", 0.0, float(real_segment["duration"]), 0.0, 0.1)
        if st.button("Interroger les LLM sur le segment réel"):
            mesures_reelles = analyser_audio(real_segment["path"])
            contexte = (f"Segment réel autorisé de {real_segment['beats']} temps. "
                        f"Instrument observé : {real_segment['instrument']}. "
                        f"Mesures extraites du signal : {mesures_reelles}. "
                        "Le tempo peut rester stable ; analyse surtout le motif, l’accent et l’énergie.")
            reponses_reelles = []
            with st.spinner("Analyse comparative des modèles…"):
                for modele in (modele_principal, modele_secours):
                    try:
                        st.markdown(f"**{modele}**")
                        reponse_reelle = expliquer(real_question, modele, contexte)
                        reponses_reelles.append(reponse_reelle)
                        st.write(reponse_reelle)
                    except RuntimeError as exc:
                        st.error(str(exc))
            labels = []
            for reponse_reelle in reponses_reelles:
                texte_reel = reponse_reelle.lower()
                trouves = [label for label in ("derecho", "majao", "mambo") if label in texte_reel]
                labels.append(trouves[-1].capitalize() if trouves else "Incertain")
            consensus = labels[0] if labels and len(set(labels)) == 1 else "Incertain"
            st.subheader("Retour sur ta réponse")
            if not real_answer or real_answer == "Je ne sais pas":
                st.info("Choisis un motif avant de demander le retour.")
            elif consensus == real_answer:
                st.success(f"Choix cohérent avec le consensus des modèles : {real_answer}.")
            elif consensus == "Incertain":
                st.warning("Les modèles ne sont pas d’accord ou ne donnent pas un motif exploitable : résultat incertain.")
            else:
                st.warning(f"Ton choix est « {real_answer} », tandis que le consensus indicatif est « {consensus} ». Ce n’est pas une vérité absolue pour un morceau réel.")
            st.caption(f"Repère utilisateur : {real_marker:.1f} s. Pour un morceau réel, cette comparaison reste indicative sans annotation experte.")
            with st.expander("Mesures audio utilisées", expanded=False):
                st.json(mesures_reelles)

st.divider()
st.caption("Architecture prête à être exposée plus tard par une API pour une interface Lovable.")
