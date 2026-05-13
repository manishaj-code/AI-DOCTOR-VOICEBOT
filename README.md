Demo URL: https://mjtest1-ai-doctor-voicebot.hf.space/
---
title: AI Doctor Voicebot
emoji: 🩺
colorFrom: blue
colorTo: purple
sdk: gradio
app_file: app.py
pinned: false
---

# AI Doctor Voicebot

A small **learning demo** that combines **voice input**, **image understanding**, and **spoken output** in a single [Gradio](https://www.gradio.app/) web UI. You speak (or upload audio), attach a medical-style photo, and the app transcribes your question, analyzes the image with a multimodal model, and reads the answer back as speech.

**This is not a medical device and not a substitute for professional care.** Use only for education and experimentation.

## Features

- **Speech-to-text** via [Groq](https://groq.com/) (`whisper-large-v3`).
- **Vision + language** via Groq chat completions (`meta-llama/llama-4-scout-17b-16e-instruct`) with your image encoded as base64.
- **Text-to-speech** via [gTTS](https://pypi.org/project/gTTS/) by default in `gradio_app.py` (no paid TTS quota for basic demos).
- **Optional ElevenLabs TTS** — implemented in `voice_of_the_doctor.py`; switch the call in `gradio_app.py` to `text_to_speech_with_elevenlabs` if you add an API key.

## Project layout

| File | Role |
|------|------|
| `gradio_app.py` | Gradio UI: wires audio + image → STT → doctor reply → TTS. |
| `brain_of_the_doctor.py` | Image encoding and Groq vision/chat completion. |
| `voice_of_the_patient.py` | Optional local mic recording helpers; Groq transcription. |
| `voice_of_the_doctor.py` | gTTS and ElevenLabs TTS helpers (and optional local playback via `ffplay` / `afplay`). |
| `app.py` | Host entry point: exposes Gradio `demo` and listens on `PORT` (used by Hugging Face Spaces). |
| `packages.txt` | **Leave empty** (zero lines). The Space Dockerfile always runs `xargs apt-get install` from this file; any typo or Windows **CRLF** can turn a valid name into one apt cannot find (`ca-certificates^M`, etc.). An empty file makes `xargs -r` skip that install. **ffmpeg** is already installed in the base image—do not list it here. |
| `requirements.txt` | Python dependencies. |

## Prerequisites

- **Python 3.10+** (3.11+ recommended).
- **FFmpeg** on your PATH (used by **pydub** and by optional `ffplay` playback in `voice_of_the_doctor.py`). [Download FFmpeg](https://ffmpeg.org/download.html) or install via your OS package manager.
- For **local microphone** recording in `voice_of_the_patient.py` (`record_audio` with `sr.Microphone`), install **PyAudio** yourself (it is omitted from `requirements.txt` so **Hugging Face Spaces** can build on Linux): `pip install PyAudio`, plus system audio libraries (e.g. PortAudio) as needed on your OS.

## Setup

1. **Clone or copy** this repository.

2. **Create a virtual environment** (recommended):

   ```bash
   python -m venv venv
   ```

   Activate it:

   - Windows: `venv\Scripts\activate`
   - macOS / Linux: `source venv/bin/activate`

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Environment variables** — create a `.env` file in the project root (do not commit it):

   ```env
   GROQ_API_KEY=your_groq_api_key
   ```

   If you use **ElevenLabs** TTS from `voice_of_the_doctor.py`, also set:

   ```env
   ELEVENLABS_API_KEY=your_elevenlabs_api_key
   ```

   Obtain keys from [Groq Console](https://console.groq.com/) and [ElevenLabs](https://elevenlabs.io/).

## Run the app

From the project root, with the virtual environment activated:

```bash
python gradio_app.py
```

Or (same app, host-friendly binding):

```bash
python app.py
```

Open the URL shown in the terminal (by default Gradio serves at `http://127.0.0.1:7860`). Use the microphone (or audio input), upload an image, and submit.

## Configuration notes

- **TTS engine**: In `gradio_app.py`, the active line uses `text_to_speech_with_gtts`. To use ElevenLabs instead, call `text_to_speech_with_elevenlabs` and ensure `ELEVENLABS_API_KEY` is set.
- **Vision model**: The model name is passed in `gradio_app.py` inside `analyze_image_with_query(...)`; you can change it if your Groq account supports other models.
- **Groq client**: `brain_of_the_doctor.py` uses `Groq()`; ensure `GROQ_API_KEY` is in the environment (via `.env` and `load_dotenv()` in the imported modules).

## Deploy so anyone can try it (browser, no install)

Easiest path for a Gradio app is **[Hugging Face Spaces](https://huggingface.co/spaces)** (free tier, public URL). This repo includes `app.py` (Gradio object exposed as `demo`) and an **empty** `packages.txt` so the Space `xargs apt-get install` step does nothing (the base image already has **ffmpeg** and other tools). Do **not** add package names to `packages.txt` unless you must—Windows **CRLF** in that file commonly causes bogus errors like “Unable to locate package ca-certificates”. Commit with **LF** endings (this repo’s `.gitattributes` helps). After changing line endings on Windows, run: `git add --renormalize .` then commit.

### Hugging Face Spaces — steps

1. Push this project to a **GitHub** repository (without `.env`, without `venv/`).
2. Sign in at [huggingface.co](https://huggingface.co), then **Spaces → Create new Space**.
3. Set **SDK** to **Gradio**, link your **GitHub** repo (or upload files). The default command runs `app.py`, which matches this project.
4. Under **Space Settings → Repository secrets** (or **Variables and secrets**), add:
   - `GROQ_API_KEY` — your Groq API key (required for STT and vision).
   - Optionally `ELEVENLABS_API_KEY` if you switch TTS to ElevenLabs in `gradio_app.py`.
5. Wait for the build to finish, then open the Space URL and share it.

**Cost note:** Visitors use **your** Groq (and ElevenLabs, if enabled) quotas via the secrets you configured.

**Hardware:** If the Space is slow or runs out of memory, try a larger CPU tier in Space settings.

**Build failures on Spaces:** **`PyAudio` is intentionally not listed** in `requirements.txt`—it frequently breaks Linux builds. The hosted Gradio UI does not need it (browser audio is uploaded as a file). If the log shows a different package failing, copy the last error block when asking for help.

### Other hosts (Railway, Render, Fly.io, etc.)

- Run the same command Spaces uses: `python app.py` (or `python gradio_app.py` locally).
- Set environment variables in the provider’s dashboard instead of `.env`.
- Ensure **ffmpeg** is available in the image or install it in your Dockerfile.
- Bind to `0.0.0.0` and the port the platform sets (this project reads **`PORT`** in `app.py` and `gradio_app.py`).

### Local vs cloud

- **`python gradio_app.py`** — same UI; debug mode only if you set environment variable `GRADIO_DEBUG=1`.
- **`python app.py`** — same UI, intended for hosting (listens on `0.0.0.0` and `PORT`).

## License

Add a `LICENSE` file if you plan to distribute this repository publicly.
