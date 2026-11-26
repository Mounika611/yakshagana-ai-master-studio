# Yakshagana AI Master Studio

Interactive cultural forensics and storytelling web app built with **Streamlit**, **Pillow**, and **Google Gemini (google-genai)** to analyze Yakshagana stage photographs, identify *Vesha* and *Thittu* (*Tenkuthittu* / *Badaguthittu*), generate *Raga-Tala* & *Arthagarike* insights, and compare two stage frames side by side.

## Key Features
- **Cultural Dossier & Life History:** Identifies character persona, *Vesha* class, *Thittu* (*Tenkuthittu* / *Badaguthittu*), *Navarasa* scores, full mythological/stage life history, and key allies/teammates, with **ROI Crop Inspector** (Full Frame, Upper Crown / Kireeta Zoom, Facial Mukhavarnike Zoom).
- **Tala-Raga & Choreography:** Generates *Raga*, *Tala*, *Chande* & *Maddale* dynamics, *Kunitha* movement cues, and *Arthagarike* dramatic framing.
- **Multi-Frame Comparator:** Side-by-side comparison of Frame 1 and Frame 2 with structured contrast tables.
- **Scholar Q&A & Multilingual Narration:** Context-aware Q&A and multilingual voice narration.
- **Resilient Inference Pipeline:** Exponential backoff retries, primary-to-failover model switching (gemini-3.8-flash / gemini-3.5-flash-lite), and presentation fallback mode.

## Technical Architecture
- **Frontend & State:** Streamlit (st.session_state)
- **Image Preprocessing:** Pillow (PIL.Image) ROI cropping
- **Multimodal Reasoning:** Zero-shot visual-textual inference via google-genai with structured Markdown + JSON output parsing

## Run Locally
1. `python -m venv .venv` and `.\.venv\Scripts\Activate.ps1`
2. `pip install -r requirements.txt`
3. Create `.env` with `GEMINI_API_KEY=your_api_key_here`
4. `python -m streamlit run app.py`
