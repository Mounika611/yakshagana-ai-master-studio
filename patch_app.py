from pathlib import Path

target = Path(__file__).resolve().parent / "app.py"
text = target.read_text(encoding="utf-8")

marker = '"navarasa_scores": {{'
idx = text.find(marker)
if idx == -1:
    raise RuntimeError("Could not find 'navarasa_scores' in app.py.")

# Trim back to the start of build_dossier_prompt so we replace it cleanly
fn_start = text.rfind("def build_dossier_prompt(", 0, idx)
if fn_start == -1:
    raise RuntimeError("Could not find 'def build_dossier_prompt(' in app.py.")

clean_tail = '''def build_dossier_prompt(language: str, prasanga_hint: str, roi_mode: str) -> str:
    hint_line = (
        f"Prasanga context: '{prasanga_hint.strip()}'."
        if prasanga_hint and prasanga_hint.strip()
        else "Base analysis on visible costume, headgear/Kireeta/Mundasu, Mukhavarnike, posture, and stage cues."
    )
    roi_line = (
        f"Note: The image is cropped to '{roi_mode}' for high-detail forensic inspection."
        if roi_mode != "Full Frame"
        else ""
    )
    return f"""
Provide a crisp, authoritative Yakshagana cultural dossier strictly in **{language}**. {hint_line} {roi_line}
Distinguish Tenkuthittu (tall ornate Kireeta with Kedage side ornaments, vigorous footwork) vs. Badaguthittu (broad domed Kireeta for Raja Vesha or circular Mundasu for Pundu Vesha, measured Abhinaya), and note co-shared Raja Vesha figures (Devendra, Duryodhana, Karna, Keechaka, Dharmaraya) if applicable.

Use structured bullet points under these 5 headings:
### 1. Character & Vesha Classification
### 2. Tradition (Thittu) & Visual Evidence
### 3. Epic Lineage, Narrative Arc & Fate
### 4. Costume Symbolism, Rasa & Temperament
### 5. Key Prasangas & Dramatic Significance

At the very end, append a valid JSON block wrapped in ```json ... ``` using English keys with this exact structure:
```json
{{
  "character": "Primary Character Name",
  "vesha_class": "Raja Vesha / Pundu Vesha / Bannada Vesha / Stree Vesha / Hasya",
  "thittu": "Tenkuthittu or Badaguthittu",
  "confidence_pct": 88,
  "detected_markers": ["Kireeta", "Kedage", "Mukhavarnike", "Bhujakeerthi"],
  "navarasa_scores": {{
    "Veera": 85,
    "Raudra": 60,
    "Shringara": 25,
    "Adbhuta": 70,
    "Karuna": 20
  }}
}}