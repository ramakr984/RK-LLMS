# RK-LLMS — Multi-Provider LLM Chat Hub

Two related tools around one idea — talk to an LLM by voice, text, or image, without being locked into one provider: a standalone voice+vision CLI chatbot (Gemini-only), and a Flask web server that can route the same request to Gemini, OpenAI, or Anthropic depending on what's configured.

## What It Does

### `Gemini_chat_bot.py` — Voice + Vision CLI
- Multimodal chat loop in the terminal: press Enter to speak, or type text directly.
- Speech is captured via the microphone and transcribed with Google's free speech recognizer.
- Type `image: path/to/file.jpg` to have Gemini describe or answer a question about an image.
- Every reply is spoken back out loud (`pyttsx3`), with markdown symbols stripped first so it doesn't read `**bold**` literally.

### `server.py` + `llm_wrapper.py` — Multi-LLM Web Server
- A Flask backend (`/chat` endpoint) that accepts text and/or an uploaded image, and generates a response.
- **Provider-agnostic by design**: `llm_wrapper.py` defines a common `LLMHandler` interface with `GeminiHandler`, `OpenAIHandler`, and `AnthropicHandler` implementations, selected per-request by a `provider` field — switching providers is a client-side setting, not a code change.
- API keys can be supplied per-request from the client, or fall back to environment variables (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).
- Responses are spoken aloud server-side via a background thread, so the HTTP response returns immediately without waiting for TTS to finish.
- `/generate-audio` and `/generate-video` endpoints exist as documented placeholders for future provider integrations (e.g. ElevenLabs, Replicate/Luma) — not yet implemented.

## ⚠️ Repository Status

`server.py` serves `index.html` from a `web/` folder (`template_folder='web'`) — **that folder was never committed to this repo.** The Flask server as-is will raise `TemplateNotFound` on any request to `/`. The backend logic (`llm_wrapper.py`'s multi-provider routing, the `/chat` endpoint) is complete and functional; what's missing is the frontend (`web/index.html` + any JS/CSS) that would call it.

## End-to-End Flow (Web Server)

```
 Browser: user submits text and/or an image, picks a provider
        │
        ▼
 POST /chat  (multipart form: text, provider, model, api_key, image)
        │
        ▼
 API key resolution
   - use api_key from the request if provided
   - else fall back to {PROVIDER}_API_KEY environment variable
   - else return an error telling the client which env var to set
        │
        ▼
 get_llm_handler(provider, api_key)
   - returns GeminiHandler / OpenAIHandler / AnthropicHandler
        │
        ▼
 handler.generate_content(prompt, image_data=<PIL image or None>, model_name=...)
   - Gemini: supports text + image in one call
   - OpenAI / Anthropic: text-only in the current implementation
        │
        ▼
 Response text cleaned of markdown symbols
        │
        ├── spoken aloud server-side via pyttsx3 (background thread,
        │   doesn't block the HTTP response)
        │
        └── returned as JSON: { "response": "..." }
```

## Tech Stack

| Layer | Technology |
|---|---|
| Web backend | Flask |
| CLI | Plain Python REPL loop |
| LLM providers | Google Gemini, OpenAI, Anthropic (`llm_wrapper.py` abstracts over all three) |
| Speech-to-text | `SpeechRecognition` (Google Web Speech API) |
| Text-to-speech | `pyttsx3` (offline, system TTS) |
| Image handling | Pillow |

## Setup

```bash
pip install -r requirements.txt
```

Set whichever provider's key you plan to use as an environment variable (`GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY`), or supply it per-request if you build a client for `/chat`.

## Running

### Voice/vision CLI
Edit the placeholder in `Gemini_chat_bot.py` (`os.environ["GEMINI_API_KEY"] = "YOUR_API_KEY_HERE"`) or export the variable before running, then:
```bash
python Gemini_chat_bot.py
```

### Web server
```bash
python server.py
```
or, on Windows, `run.bat` (installs dependencies and launches the server + opens the browser in one step). Serves at `http://localhost:5000` — but see **Repository Status** above; the `/chat` API works, the page itself needs `web/index.html` added before it will load in a browser.

## Project Layout

```
Gemini_chat_bot.py       Standalone voice+vision CLI chatbot (Gemini only)
server.py                 Flask web server: /chat, /generate-audio, /generate-video
llm_wrapper.py             Provider-agnostic LLM handler abstraction (Gemini/OpenAI/Anthropic)
run.bat                   Windows one-click installer + launcher for server.py
requirements.txt          Dependencies
```
