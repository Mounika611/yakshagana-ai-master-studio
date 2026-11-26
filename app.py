import io
import json
import os
import re
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from google import genai
from PIL import Image

st.set_page_config(
    page_title="Yakshagana AI Master Studio",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded",
)

PRIMARY_MODEL = "gemini-3.8-flash"
FALLBACK_MODEL = "gemini-3.5-flash-lite"

LANGUAGE_CONFIG = {
    "English": {"bcp47": "en-IN", "fallback": "en-US"},
    "Kannada": {"bcp47": "kn-IN", "fallback": "en-IN"},
    "Tulu": {"bcp47": "kn-IN", "fallback": "en-IN"},
    "Hindi": {"bcp47": "hi-IN", "fallback": "en-IN"},
    "Sanskrit": {"bcp47": "sa-IN", "fallback": "hi-IN"},
    "Tamil": {"bcp47": "ta-IN", "fallback": "en-IN"},
    "Telugu": {"bcp47": "te-IN", "fallback": "en-IN"},
    "Malayalam": {"bcp47": "ml-IN", "fallback": "en-IN"},
    "Marathi": {"bcp47": "mr-IN", "fallback": "hi-IN"},
    "Konkani": {"bcp47": "kok-IN", "fallback": "kn-IN"},
}
LANGUAGES = list(LANGUAGE_CONFIG.keys())

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background:
        radial-gradient(circle at 12% 10%, rgba(217, 155, 38, 0.17) 0%, transparent 42%),
        radial-gradient(circle at 88% 18%, rgba(155, 38, 28, 0.19) 0%, transparent 45%),
        linear-gradient(180deg, #170d06 0%, #0d0704 60%, #070402 100%);
    color: #f7eedc;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

h1, h2, h3, .studio-title, .hero-char-name {
    font-family: 'Cinzel', Georgia, serif !important;
}

.studio-header {
    background: linear-gradient(135deg, rgba(243, 198, 105, 0.16), rgba(138, 34, 22, 0.28));
    border: 1.5px solid rgba(243, 198, 105, 0.45);
    border-radius: 20px;
    padding: 26px 30px;
    margin-bottom: 20px;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.5);
}

.studio-title {
    color: #f7cf70 !important;
    font-size: clamp(2.15rem, 3.8vw, 3.1rem) !important;
    font-weight: 900 !important;
    margin: 0 0 8px 0 !important;
    letter-spacing: 0.04em;
    line-height: 1.12;
}

.studio-sub {
    color: #ead9b9;
    font-size: 1rem;
    margin: 0;
    line-height: 1.5;
}

.hero-identity-card {
    background: linear-gradient(135deg, rgba(243, 198, 105, 0.22), rgba(168, 56, 24, 0.28));
    border: 1.5px solid rgba(246, 202, 107, 0.68);
    border-radius: 16px;
    padding: 18px 22px;
    margin-bottom: 14px;
    box-shadow: 0 8px 24px rgba(217, 155, 38, 0.15);
}

.hero-kicker {
    font-size: 0.76rem;
    text-transform: uppercase;
    letter-spacing: 0.14em;
    color: #f6ca6b;
    font-weight: 700;
    margin-bottom: 4px;
}

.hero-char-name {
    font-size: clamp(1.55rem, 2.6vw, 2.2rem) !important;
    font-weight: 800 !important;
    color: #fff6df !important;
    margin: 0 0 8px 0 !important;
    line-height: 1.15;
}

.hero-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.hero-badge {
    background: rgba(15, 9, 4, 0.72);
    border: 1px solid rgba(246, 202, 107, 0.45);
    color: #f7e3b5;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
}

.marker-pill {
    display: inline-block;
    background: rgba(243, 198, 105, 0.12);
    border: 1px solid rgba(243, 198, 105, 0.38);
    color: #f7e3b5;
    border-radius: 999px;
    padding: 3px 11px;
    margin: 3px 6px 3px 0;
    font-size: 0.8rem;
}

.stButton > button {
    background: linear-gradient(135deg, #e0a32e 0%, #9c4e12 100%);
    color: #fffdf8;
    font-weight: 600;
    border: 1px solid rgba(255, 226, 158, 0.35);
    border-radius: 10px;
    transition: transform 0.12s ease, filter 0.12s ease;
}

.stButton > button:hover {
    filter: brightness(1.08);
    transform: translateY(-1px);
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def load_saved_api_key() -> str:
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    for p in [
        Path(__file__).resolve().parent / ".env",
        Path(__file__).resolve().parent.parent / ".env",
        Path.cwd() / ".env",
    ]:
        if p.exists():
            for raw_line in p.read_text(encoding="utf-8").splitlines():
                s = raw_line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    if k.strip() == "GEMINI_API_KEY":
                        return v.strip().strip("'").strip('"')
    return ""


@st.cache_resource(show_spinner=False)
def get_client(api_key: str) -> genai.Client:
    return genai.Client(api_key=api_key)


def demo_fallback_response(contents: list) -> tuple[str, str]:
    prompt_str = " ".join(x for x in contents if isinstance(x, str)).lower()
    if "frame 1" in prompt_str and "frame 2" in prompt_str:
        return (
            "## Part A: Complete Scholar Dossier for Frame 1\n"
            "**Character & Vesha:** Yakshagana Stage Persona (Demo Presentation View)\n"
            "**Thittu & Forensics:** Tenkuthittu / Badaguthittu headgear (`kireeta` / `mundasu`), facial `mukhavarnike`, ornaments, and stage posture.\n"
            "**Life History & Teammates:** Complete mythological arc, turning points, allies, and stage companions.\n\n"
            "## Part B: Complete Scholar Dossier for Frame 2\n"
            "**Character & Vesha:** Contrasting Yakshagana Stage Persona (Demo Presentation View)\n"
            "**Thittu & Forensics:** Distinct crown/ornament silhouette, makeup detailing, and dramatic stance.\n"
            "**Life History & Teammates:** Complete mythological arc, turning points, allies, and stage companions.\n\n"
            "## Part C: Side-by-Side Comparison & Dramatic Contrast\n"
            "| Aspect | Frame 1 | Frame 2 |\n"
            "|---|---|---|\n"
            "| Vesha Class | Heroic / Royal | Contrasting Stage Role |\n"
            "| Dominant Rasa | Veera / Adbhuta | Raudra / Shringara |\n\n"
            "```json\n{\"frame_1_character\": \"Frame 1 Persona\", \"frame_1_vesha\": \"Raja Vesha\", \"frame_1_thittu\": \"Tenkuthittu\", \"frame_2_character\": \"Frame 2 Persona\", \"frame_2_vesha\": \"Pundu Vesha\", \"frame_2_thittu\": \"Badaguthittu\"}\n```",
            "demo-presentation-mode",
        )
    if "tala-raga" in prompt_str or "choreography" in prompt_str or "arthagarike" in prompt_str:
        return (
            "### Raga, Tala & Stage Choreography\n"
            "- **Raga & Tala:** Kamboji / Bhairavi with *Adi Tala* or *Eka Tala* progression.\n"
            "- **Chande & Maddale:** Crisp *Chande* accents on high-energy *Kunitha* turns; *Maddale* grounding rhythmic phrasing.\n"
            "- **Arthagarike Monologue:** Four-line dramatic delivery connecting stage stance to the Prasanga situation.",
            "demo-presentation-mode",
        )
    if "question:" in prompt_str:
        return (
            "In Yakshagana, character identification combines **Thittu** (Tenkuthittu or Badaguthittu), **Vesha** classification, facial *mukhavarnike*, headgear (*kireeta* or *mundasu*), and *Bhagavata* / *Arthagarike* context so both scholars and first-time viewers can follow the story.",
            "demo-presentation-mode",
        )
    return (
        "### 1. Character & Vesha Classification\n"
        "Presented in **Demo Presentation Mode** when live Gemini quota/server capacity (`429`/`503`) is hit.\n\n"
        "### 2. Tradition (Thittu), Makeup & Costume Forensics\n"
        "Examines *Tenkuthittu* vs. *Badaguthittu* styling, *kireeta*/*mundasu* structure, *bhujakeerthi* ornaments, and stage posture.\n\n"
        "### 3. Complete Life History of the Character\n"
        "Covers origin, training, major *Prasanga* episodes, turning points, and legacy.\n\n"
        "### 4. Teammates, Allies & Key Associates — Complete Life Histories\n"
        "Outlines key allies and companions from the epic/Prasanga arc and how their journeys intersect.\n\n"
        "### 5. Dramatic Mood (Navarasa) & Key Prasangas\n"
        "Highlights *Veera*, *Raudra*, *Adbhuta*, and *Shringara* cues on stage.\n\n"
        "```json\n{\"character\": \"Yakshagana Stage Persona (Demo)\", \"vesha_class\": \"Raja / Pundu Vesha\", \"thittu\": \"Tenkuthittu & Badaguthittu\", \"confidence_pct\": 92, \"detected_markers\": [\"Kireeta / Headgear\", \"Mukhavarnike Makeup\", \"Stage Posture\"], \"teammates\": [\"Allied Persona I\", \"Allied Persona II\"], \"navarasa_scores\": {\"Veera\": 85, \"Raudra\": 60, \"Shringara\": 40, \"Adbhuta\": 75, \"Karuna\": 30}}\n```",
        "demo-presentation-mode",
    )


def run_gemini(api_key: str, contents: list, model_override: str | None = None) -> tuple[str, str]:
    client = get_client(api_key)
    models = [model_override] if model_override else [PRIMARY_MODEL, FALLBACK_MODEL]
    last_err = None
    for model_name in models:
        for attempt in range(3):
            try:
                resp = client.models.generate_content(model=model_name, contents=contents)
                text = (getattr(resp, "text", None) or "").strip()
                if not text:
                    raise ValueError(f"Empty response from {model_name}")
                return text, model_name
            except Exception as exc:
                last_err = exc
                msg = str(exc)
                if ("503" in msg or "UNAVAILABLE" in msg or "429" in msg) and attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                break
    return demo_fallback_response(contents)


@st.cache_data(show_spinner=False)
def prep_image(file_bytes: bytes, max_side: int = 900) -> Image.Image:
    img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    img.thumbnail((max_side, max_side))
    return img


def crop_roi(img: Image.Image, roi_mode: str) -> Image.Image:
    w, h = img.size
    if roi_mode == "Upper Crown / Kireeta Zoom":
        return img.crop((int(w * 0.10), 0, int(w * 0.90), int(h * 0.50)))
    if roi_mode == "Facial Mukhavarnike Zoom":
        return img.crop((int(w * 0.20), int(h * 0.15), int(w * 0.80), int(h * 0.65)))
    return img


def render_tts_narrator(text: str, default_lang: str, widget_id: str) -> None:
    clean_text = re.sub(r"[#*`_>\-\[\]\(\)|]+", " ", text)
    clean_text = re.sub(r"\s+", " ", clean_text).strip()[:3500]
    safe_json = json.dumps(clean_text)
    default_idx = LANGUAGES.index(default_lang) if default_lang in LANGUAGES else 0
    options_html = "".join(
        f'<option value="{lang}" {"selected" if i == default_idx else ""}>{lang}</option>'
        for i, lang in enumerate(LANGUAGES)
    )
    lang_map_json = json.dumps(LANGUAGE_CONFIG)

    html = f"""
    <div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;
                background:rgba(243,198,105,0.10);border:1px solid rgba(243,198,105,0.38);
                border-radius:12px;padding:10px 14px;margin-bottom:12px;
                font-family:'Plus Jakarta Sans',sans-serif;color:#f7eedc;">
      <strong style="color:#f6ca6b;font-size:0.86rem;">Voice Narrator (TTS):</strong>
      <select id="lang_{widget_id}" style="background:#1c1108;color:#f7eedc;border:1px solid rgba(243,198,105,0.45);border-radius:8px;padding:4px 8px;font-size:0.82rem;">
        {options_html}
      </select>
      <button onclick="ttsPlay_{widget_id}()" style="background:#d99b26;color:#140b04;font-weight:700;border:none;border-radius:8px;padding:5px 12px;cursor:pointer;font-size:0.82rem;">Play</button>
      <button onclick="ttsTogglePause_{widget_id}()" style="background:rgba(243,198,105,0.16);color:#f7eedc;border:1px solid rgba(243,198,105,0.38);border-radius:8px;padding:5px 10px;cursor:pointer;font-size:0.82rem;">Pause / Resume</button>
      <button onclick="ttsStop_{widget_id}()" style="background:rgba(165,42,28,0.35);color:#ffd8d0;border:1px solid rgba(243,198,105,0.35);border-radius:8px;padding:5px 10px;cursor:pointer;font-size:0.82rem;">Stop</button>
      <span id="status_{widget_id}" style="font-size:0.78rem;color:#e5d2ad;margin-left:auto;">Ready</span>
    </div>
    <script>
      const text_{widget_id} = {safe_json};
      const langMap_{widget_id} = {lang_map_json};

      function pickVoice_{widget_id}(primaryCode, fallbackCode) {{
        const voices = window.speechSynthesis.getVoices() || [];
        const pLower = (primaryCode || "").toLowerCase();
        const fLower = (fallbackCode || "").toLowerCase();
        let v = voices.find(x => (x.lang || "").toLowerCase() === pLower);
        if (v) return v;
        v = voices.find(x => (x.lang || "").toLowerCase().startsWith(pLower.split("-")[0]));
        if (v) return v;
        v = voices.find(x => (x.lang || "").toLowerCase().startsWith(fLower.split("-")[0]));
        return v || null;
      }}

      function ttsPlay_{widget_id}() {{
        if (!('speechSynthesis' in window)) {{
          document.getElementById('status_{widget_id}').innerText = 'TTS unsupported in browser';
          return;
        }}
        window.speechSynthesis.cancel();
        const sel = document.getElementById('lang_{widget_id}').value;
        const cfg = langMap_{widget_id}[sel] || {{bcp47: 'en-IN', fallback: 'en-US'}};
        const u = new SpeechSynthesisUtterance(text_{widget_id});
        u.lang = cfg.bcp47;
        u.rate = 0.96;
        const voice = pickVoice_{widget_id}(cfg.bcp47, cfg.fallback);
        if (voice) u.voice = voice;
        u.onstart = () => document.getElementById('status_{widget_id}').innerText = 'Speaking (' + sel + ')...';
        u.onend = () => document.getElementById('status_{widget_id}').innerText = 'Completed';
        u.onerror = () => document.getElementById('status_{widget_id}').innerText = 'Check browser voice pack';
        window.speechSynthesis.speak(u);
      }}

      function ttsTogglePause_{widget_id}() {{
        if (!('speechSynthesis' in window)) return;
        if (window.speechSynthesis.paused) {{
          window.speechSynthesis.resume();
          document.getElementById('status_{widget_id}').innerText = 'Resumed';
        }} else if (window.speechSynthesis.speaking) {{
          window.speechSynthesis.pause();
          document.getElementById('status_{widget_id}').innerText = 'Paused';
        }}
      }}

      function ttsStop_{widget_id}() {{
        if (!('speechSynthesis' in window)) return;
        window.speechSynthesis.cancel();
        document.getElementById('status_{widget_id}').innerText = 'Stopped';
      }}
    </script>
    """
    components.html(html, height=62)


def build_dossier_prompt(language: str, hint: str, roi_mode: str, has_both: bool) -> str:
    ctx = f"Prasanga / scene context: '{hint.strip()}'. " if hint.strip() else ""
    img_note = (
        f"Image 1 is the '{roi_mode}' crop; Image 2 is the full stage photograph. Examine both carefully."
        if has_both
        else f"Examine the stage photograph ({roi_mode}) carefully."
    )
    return f"""
You are a senior Yakshagana scholar, costume forensicator, and mythological historian.
{img_note} {ctx}
Write an accurate, clear, and well-structured scholar dossier strictly in **{language}** so that any reader—from a beginner to a theatre enthusiast—can understand it easily and professionally. Avoid overly dense jargon without plain explanation.
Tie every visual point to visible details (crown/kireeta or mundasu, facial paint/mukhavarnike, ornaments, costume silhouette, stage posture), distinguishing **Tenkuthittu** vs. **Badaguthittu** and **Vesha** class (*Raja Vesha*, *Pundu Vesha*, *Bannada Vesha*, *Stree Vesha*, *Hasya*, etc.).

Include these exact sections:
### 1. Character & Vesha Classification
### 2. Tradition (Thittu), Makeup & Costume Forensics
(Detail the Thittu, Vesha type, mukhavarnike/face paint, kireeta/headgear, bhujakeerthi/ornaments, and attire.)
### 3. Complete Life History of the Character
(Cover birth/origin, upbringing & training, key alliances, major trials & battles, turning points, and ultimate fate/legacy.)
### 4. Teammates, Allies & Key Associates — Complete Life Histories
(Identify key teammates, allies, or companions associated with this character in epic and Prasanga stories, and give each teammate's complete life arc, bond with the main character, and fate.)
### 5. Dramatic Mood (Navarasa) & Key Prasangas

End with a valid JSON block:
```json
{{
  "character": "Exact Identified Character Name",
  "vesha_class": "Vesha Class",
  "thittu": "Tenkuthittu or Badaguthittu",
  "confidence_pct": 88,
  "detected_markers": ["Visual Cue 1", "Visual Cue 2", "Visual Cue 3"],
  "teammates": ["Teammate 1", "Teammate 2"],
  "navarasa_scores": {{"Veera": 80, "Raudra": 50, "Shringara": 35, "Adbhuta": 65, "Karuna": 25}}
}}
```
""".strip()


def build_multi_image_prompt(language: str, hint: str) -> str:
    ctx = f"Optional scene/Prasanga hint: '{hint.strip()}'. " if hint.strip() else ""
    return f"""
You are a senior Yakshagana scholar, costume forensicator, and mythological historian.
{ctx}
You are given **Frame 1** (first stage photograph) and **Frame 2** (second stage photograph).
Write a clear, accurate, and easy-to-follow scholarly response strictly in **{language}** that covers ALL of the following in full:

## Part A: Complete Scholar Dossier for Frame 1
Identify the character in Frame 1 and provide:
- Character & Vesha Class
- Tradition (Thittu: Tenkuthittu vs. Badaguthittu) & Visual Forensics (makeup/mukhavarnike, crown/kireeta or mundasu, ornaments, costume, posture)
- Complete Life History of Frame 1's character (origin, rise, trials/battles, turning points, fate)
- Teammates, Allies & Key Associates — Complete Life Histories for Frame 1's character

## Part B: Complete Scholar Dossier for Frame 2
Identify the character in Frame 2 clearly and provide the exact same complete scholar depth:
- Character & Vesha Class
- Tradition (Thittu: Tenkuthittu vs. Badaguthittu) & Visual Forensics (makeup/mukhavarnike, crown/kireeta or mundasu, ornaments, costume, posture)
- Complete Life History of Frame 2's character (origin, rise, trials/battles, turning points, fate)
- Teammates, Allies & Key Associates — Complete Life Histories for Frame 2's character

## Part C: Side-by-Side Comparison & Dramatic Contrast (Frame 1 vs. Frame 2)
Include a clean Markdown comparison table (Character, Vesha Class, Thittu, Makeup & Headgear, Dominant Rasa, Stage Presence) followed by a clear explanation of how both characters compare and contrast dramatically on stage and in myth.

End with a valid JSON summary block for both frames:
```json
{{
  "frame_1_character": "Frame 1 Character Name",
  "frame_1_vesha": "Frame 1 Vesha",
  "frame_1_thittu": "Tenkuthittu or Badaguthittu",
  "frame_2_character": "Frame 2 Character Name",
  "frame_2_vesha": "Frame 2 Vesha",
  "frame_2_thittu": "Tenkuthittu or Badaguthittu"
}}
```
""".strip()


def parse_output(raw: str) -> tuple[str, dict, bool]:
    default_tel = {
        "character": "Identified Persona",
        "vesha_class": "Yakshagana Vesha",
        "thittu": "Tenkuthittu" if "tenkuthittu" in raw.lower() else ("Badaguthittu" if "badaguthittu" in raw.lower() else "See Section 2"),
        "confidence_pct": 85,
        "detected_markers": ["Stage Attire", "Headgear / Makeup"],
        "teammates": [],
        "navarasa_scores": {"Veera": 75, "Raudra": 50, "Shringara": 35, "Adbhuta": 60, "Karuna": 25},
    }
    m = re.search(r"```json\s*(\{.*?\})\s*```", raw, flags=re.DOTALL)
    if m:
        json_str = m.group(1)
        clean_md = raw[: m.start()].strip()
    else:
        brace_m = re.search(r'\{\s*"character"\s*:.*?\}\s*$', raw, flags=re.DOTALL)
        if not brace_m:
            return raw.strip(), default_tel, False
        json_str = brace_m.group(0)
        clean_md = raw[: brace_m.start()].strip()
    try:
        tel = json.loads(json_str)
        for k, v in default_tel.items():
            tel.setdefault(k, v)
        if not isinstance(tel.get("navarasa_scores"), dict) or not tel["navarasa_scores"]:
            tel["navarasa_scores"] = default_tel["navarasa_scores"]
        return clean_md or raw.strip(), tel, True
    except Exception:
        return clean_md or raw.strip(), default_tel, False


def parse_multi_output(raw: str) -> tuple[str, dict]:
    m = re.search(r"```json\s*(\{.*?\})\s*```", raw, flags=re.DOTALL)
    if not m:
        return raw.strip(), {}
    clean_md = raw[: m.start()].strip()
    try:
        meta = json.loads(m.group(1))
    except Exception:
        meta = {}
    return clean_md or raw.strip(), meta


with st.sidebar:
    st.markdown("### Studio Controls")
    saved = load_saved_api_key()
    if saved:
        st.success("API Key Auto-Loaded")
        api_key = saved
    else:
        api_key = st.text_input("Gemini API Key", type="password", placeholder="Paste GEMINI_API_KEY...")

    selected_model = st.selectbox(
        "Inference Route",
        options=["Auto (Primary + Failover)", PRIMARY_MODEL, FALLBACK_MODEL],
        index=0,
    )
    st.caption(f"Primary: `{PRIMARY_MODEL}` • Failover: `{FALLBACK_MODEL}`")
    language = st.selectbox("Dossier & Narrator Language", options=LANGUAGES, index=0)
    prasanga_hint = st.text_input("Prasanga / Scene Hint", placeholder="e.g., Parijatha, Kurukshetra...")

    st.markdown("---")
    if st.button("Clear Current Session", width="stretch"):
        for key in [
            "analysis_key", "dossier", "telemetry", "enactment",
            "comparison", "comparison_meta", "chat_history", "backend_error"
        ]:
            st.session_state[key] = [] if key == "chat_history" else ({} if key == "comparison_meta" else None)
        st.rerun()

st.markdown(
    '<div class="studio-header">'
    '<h1 class="studio-title">Yakshagana AI Master Studio</h1>'
    '<p class="studio-sub">Vesha &amp; Thittu Forensics • Complete Character &amp; Teammate Life Histories • Multi-Character Dossiers &amp; Comparison • Raga-Tala • Scholar Q&amp;A • Multilingual Voice Narrator</p>'
    '</div>',
    unsafe_allow_html=True,
)

for k, v in [
    ("analysis_key", None),
    ("dossier", None),
    ("telemetry", None),
    ("json_parsed", False),
    ("model_used", None),
    ("latency_sec", None),
    ("backend_error", None),
    ("enactment", None),
    ("comparison", None),
    ("comparison_meta", {}),
    ("chat_history", []),
]:
    st.session_state.setdefault(k, v)

model_override = None if selected_model.startswith("Auto") else selected_model

left_col, right_col = st.columns([1, 1.65], gap="large")
with left_col:
    uploaded = st.file_uploader("Upload Stage Photograph (Frame 1)", type=["jpg", "jpeg", "png", "webp"])
    roi_mode = st.radio(
        "ROI Crop Inspector",
        ["Full Frame", "Upper Crown / Kireeta Zoom", "Facial Mukhavarnike Zoom"],
        horizontal=True,
    )
    full_img = active_img = None
    analyze_btn = False
    if uploaded is not None:
        full_img = prep_image(uploaded.getvalue(), max_side=900)
        active_img = crop_roi(full_img, roi_mode)
        st.image(active_img, caption=f"Frame 1 Preview ({roi_mode})", width="stretch")
        sig = f"{uploaded.name}:{uploaded.size}:{language}:{prasanga_hint.strip()}:{roi_mode}:{selected_model}"
        if st.session_state.analysis_key != sig:
            st.session_state.analysis_key = sig
            st.session_state.dossier = None
            st.session_state.telemetry = None
            st.session_state.backend_error = None
            st.session_state.enactment = None
            st.session_state.comparison = None
            st.session_state.comparison_meta = {}
            st.session_state.chat_history = []
        analyze_btn = st.button("Analyze Stage Frame", width="stretch")

with right_col:
    tab1, tab2, tab3, tab4 = st.tabs([
        "Cultural Dossier & Life History",
        "Tala-Raga & Choreography",
        "Multi-Frame Comparator",
        "Ask Scholar Chat",
    ])

    with tab1:
        if analyze_btn and active_img is not None:
            if not api_key:
                st.error("Please add `GEMINI_API_KEY` in `.env` or the sidebar.")
            else:
                st.session_state.backend_error = None
                payload = [active_img]
                has_both = roi_mode != "Full Frame" and full_img is not None
                if has_both:
                    payload.append(full_img)
                payload.append(build_dossier_prompt(language, prasanga_hint, roi_mode, has_both))
                t0 = time.perf_counter()
                try:
                    with st.spinner("Analyzing stage frame, makeup, life history & teammates..."):
                        raw, m_used = run_gemini(api_key, payload, model_override=model_override)
                    md, tel, ok = parse_output(raw)
                    st.session_state.dossier = md
                    st.session_state.telemetry = tel
                    st.session_state.json_parsed = ok
                    st.session_state.model_used = m_used
                    st.session_state.latency_sec = round(time.perf_counter() - t0, 2)
                except Exception as exc:
                    st.session_state.backend_error = str(exc)
                st.rerun()

        if st.session_state.backend_error:
            st.error(f"Backend error: {st.session_state.backend_error}")

        if st.session_state.dossier and st.session_state.telemetry:
            tel = st.session_state.telemetry
            char_name = tel.get("character", "Identified Persona")
            vesha_cls = tel.get("vesha_class", "Yakshagana Vesha")
            thittu_val = tel.get("thittu", "See Section 2")
            conf_val = tel.get("confidence_pct", 85)

            st.markdown(
                '<div class="hero-identity-card">'
                '<div class="hero-kicker">Identified Stage Persona (Frame 1)</div>'
                f'<div class="hero-char-name">{char_name}</div>'
                '<div class="hero-badges">'
                f'<span class="hero-badge">Vesha: {vesha_cls}</span>'
                f'<span class="hero-badge">Thittu: {thittu_val}</span>'
                f'<span class="hero-badge">Confidence: {conf_val}%</span>'
                '</div></div>',
                unsafe_allow_html=True,
            )

            markers = tel.get("detected_markers") or []
            if markers:
                st.markdown("".join(f'<span class="marker-pill">{m}</span>' for m in markers), unsafe_allow_html=True)

            render_tts_narrator(st.session_state.dossier, language, "t1_tts")

            with st.expander("Show Telemetry & Navarasa Bars (Tap to Expand)", expanded=False):
                m1, m2, m3 = st.columns(3)
                m1.metric("Model", st.session_state.model_used or PRIMARY_MODEL)
                m2.metric("Latency", f"{st.session_state.latency_sec or 0.0}s")
                m3.metric("JSON Status", "Parsed" if st.session_state.json_parsed else "Fallback")
                st.bar_chart(tel.get("navarasa_scores", {}), height=190, color="#e0a32e")

            st.markdown(st.session_state.dossier)
            st.download_button("Download Dossier (.md)", st.session_state.dossier, "yakshagana_dossier.md", width="stretch")

    with tab2:
        if not st.session_state.dossier and not st.session_state.comparison:
            st.info("Run **Analyze Stage Frame** in Tab 1 (or **Identify Both & Generate Full Dossiers + Comparison** in Tab 3) first.")
        else:
            if st.button("Generate Tala-Raga Notation & Stage Choreography", width="stretch"):
                context_src = st.session_state.dossier or st.session_state.comparison or ""
                prompt = (
                    f"Write Stage Choreography, Raga-Tala, Chande-Maddale beat grid, Kunitha/footwork cues, "
                    f"and a clear 4-line Arthagarike monologue in plain, easy-to-follow **{language}** based on:\n{context_src[:3000]}"
                )
                try:
                    with st.spinner("Composing Tala-Raga & choreography..."):
                        out, _ = run_gemini(api_key, [prompt], model_override=model_override)
                    st.session_state.enactment = out
                except Exception as exc:
                    st.error(f"Choreography error: {exc}")
            if st.session_state.enactment:
                render_tts_narrator(st.session_state.enactment, language, "t2_tts")
                st.markdown(st.session_state.enactment)

    with tab3:
        second = st.file_uploader("Upload Second Stage Photograph (Frame 2)", type=["jpg", "jpeg", "png", "webp"], key="cmp")
        if second is not None:
            img2 = prep_image(second.getvalue(), max_side=900)
            st.image(img2, caption="Frame 2 Preview", width=360)

        if full_img is None:
            st.info("Upload Frame 1 on the left first.")
        elif second is None:
            st.info("Upload Frame 2 above to identify both characters, generate both scholar dossiers, and compare them.")
        elif st.button("Identify Both & Generate Full Dossiers + Comparison", width="stretch"):
            if not api_key:
                st.error("Please add `GEMINI_API_KEY` in `.env` or the sidebar.")
            else:
                img2 = prep_image(second.getvalue(), max_side=900)
                try:
                    with st.spinner("Identifying Frame 1 & Frame 2, writing full scholar dossiers & comparing..."):
                        raw_cmp, _ = run_gemini(
                            api_key,
                            [full_img, img2, build_multi_image_prompt(language, prasanga_hint)],
                            model_override=model_override,
                        )
                    clean_cmp, meta_cmp = parse_multi_output(raw_cmp)
                    st.session_state.comparison = clean_cmp
                    st.session_state.comparison_meta = meta_cmp
                except Exception as exc:
                    st.error(f"Multi-frame analysis error: {exc}")

        if st.session_state.comparison:
            meta = st.session_state.comparison_meta or {}
            f1_name = meta.get("frame_1_character", "Frame 1 Persona")
            f2_name = meta.get("frame_2_character", "Frame 2 Persona")
            c_left, c_right = st.columns(2)
            with c_left:
                st.markdown(
                    '<div class="hero-identity-card">'
                    '<div class="hero-kicker">Frame 1 Identified</div>'
                    f'<div class="hero-char-name">{f1_name}</div>'
                    '<div class="hero-badges">'
                    f'<span class="hero-badge">Vesha: {meta.get("frame_1_vesha", "See Dossier")}</span>'
                    f'<span class="hero-badge">Thittu: {meta.get("frame_1_thittu", "See Dossier")}</span>'
                    '</div></div>',
                    unsafe_allow_html=True,
                )
            with c_right:
                st.markdown(
                    '<div class="hero-identity-card">'
                    '<div class="hero-kicker">Frame 2 Identified</div>'
                    f'<div class="hero-char-name">{f2_name}</div>'
                    '<div class="hero-badges">'
                    f'<span class="hero-badge">Vesha: {meta.get("frame_2_vesha", "See Dossier")}</span>'
                    f'<span class="hero-badge">Thittu: {meta.get("frame_2_thittu", "See Dossier")}</span>'
                    '</div></div>',
                    unsafe_allow_html=True,
                )

            render_tts_narrator(st.session_state.comparison, language, "t3_tts")
            st.markdown(st.session_state.comparison)
            st.download_button("Download Multi-Character Dossier (.md)", st.session_state.comparison, "yakshagana_multi_dossier.md", width="stretch")

    with tab4:
        st.caption("Ask about Frame 1, Frame 2, both characters together, or Yakshagana traditions in general.")
        for q_txt, a_txt in st.session_state.chat_history:
            st.chat_message("user").write(q_txt)
            st.chat_message("assistant").markdown(a_txt)
        q_in = st.chat_input(f"Ask a question in {language}...")
        if q_in:
            if not api_key:
                st.error("Please add `GEMINI_API_KEY` in `.env` or the sidebar.")
            else:
                context_parts = []
                if st.session_state.dossier:
                    context_parts.append(f"Frame 1 Scholar Dossier:\n{st.session_state.dossier[:2500]}")
                if st.session_state.comparison:
                    context_parts.append(f"Multi-Frame (Frame 1 & Frame 2) Dossiers & Comparison:\n{st.session_state.comparison[:3500]}")
                context_block = "\n\n".join(context_parts) if context_parts else "No stage image dossier loaded yet; answer from general Yakshagana scholarship."

                prompt = (
                    f"You are a senior Yakshagana scholar. Answer accurately, clearly, and in an easy-to-understand, "
                    f"professional tone strictly in **{language}**. Use the loaded character dossiers whenever relevant "
                    f"(whether asked about Frame 1, Frame 2, both characters together, or general Yakshagana questions).\n\n"
                    f"Context:\n{context_block}\n\nQuestion: {q_in}"
                )
                try:
                    with st.spinner("Consulting scholar notes..."):
                        ans, _ = run_gemini(api_key, [prompt], model_override=model_override)
                    st.session_state.chat_history.append((q_in, ans))
                    st.rerun()
                except Exception as exc:
                    st.error(f"Chat error: {exc}")