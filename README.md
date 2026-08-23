# AI Video Assistant

AI Video Assistant is a Streamlit and CLI application that turns a YouTube video or local audio/video file into meeting intelligence. It extracts audio, transcribes the content, summarizes the transcript, identifies action items, decisions, and open questions, then builds a local RAG index so you can chat with the meeting transcript.

## Features

- Accepts a YouTube URL or local media file path.
- Downloads or converts media to WAV audio.
- Splits audio into chunks for long recordings.
- Transcribes English audio locally with OpenAI Whisper.
- Transcribes and translates Hinglish audio with Sarvam AI.
- Generates a short meeting title with Mistral.
- Produces a professional meeting summary.
- Extracts action items, key decisions, and unresolved questions.
- Stores transcript chunks in a local Chroma vector database.
- Provides a chat interface grounded only in the meeting transcript.
- Runs as either a polished Streamlit web app or an interactive CLI.

## Tech Stack

- Python
- Streamlit
- yt-dlp
- pydub and FFmpeg
- OpenAI Whisper
- Sarvam AI speech-to-text-translate API
- Mistral via LangChain
- ChromaDB
- HuggingFace sentence-transformer embeddings

## Project Structure

```text
.
├── app.py                    # Streamlit web UI
├── main.py                   # CLI pipeline entry point
├── test.py                   # Small hardcoded transcription smoke test
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── core/
│   ├── extractor.py          # Action items, decisions, and question extraction
│   ├── rag_engine.py         # RAG chain and meeting Q&A
│   ├── summarizer.py         # Title generation and summary generation
│   ├── transcriber.py        # Whisper and Sarvam transcription routing
│   └── vector_store.py       # Chroma vector store setup
└── utils/
    └── audio_processor.py    # YouTube download, WAV conversion, and audio chunking
```

The app also creates local runtime folders:

- `downloads/` stores downloaded, converted, and chunked audio files.
- `vector-db/` stores the local Chroma database.
- `.venv/`, `__pycache__/`, `.env`, and generated media files should not be committed.

## Prerequisites

- Python 3.10 or newer
- FFmpeg installed and available on your system path
- A Mistral API key
- A Sarvam API key if you want to use the Hinglish transcription mode

On macOS, FFmpeg can be installed with:

```bash
brew install ffmpeg
```

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create your environment file:

```bash
cp .env.example .env
```

4. Add your API keys to `.env`:

```bash
MISTRAL_API_KEY=your_mistral_api_key_here
SARVAM_API_KEY=your_sarvam_api_key_here
WHISPER_MODEL=small
SARVAM_STT_MODEL=saaras:v2.5
```

`MISTRAL_API_KEY` is required for title generation, summarization, extraction, and chat. `SARVAM_API_KEY` is required only when the language is set to `hinglish`. `WHISPER_MODEL` is optional and defaults to `small`.

## Run the Streamlit App

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

In the sidebar:

1. Paste a YouTube URL or local media file path.
2. Choose `english` or `hinglish`.
3. Click `Analyse`.
4. Review the title, summary, action items, decisions, open questions, and transcript.
5. Ask follow-up questions in the meeting chat section.

## Run the CLI

```bash
python main.py
```

The CLI asks for a YouTube URL or local file path, runs the same processing pipeline, prints the analysis, and then starts a terminal chat loop against the transcript.

## How It Works

1. `utils/audio_processor.py` detects whether the input is a URL or local file.
2. YouTube audio is downloaded with `yt-dlp`, while local files are converted to WAV with `pydub`.
3. Audio is split into 10-minute WAV chunks.
4. `core/transcriber.py` routes transcription:
   - `english` uses local Whisper.
   - `hinglish` splits audio into 25-second pieces and sends them to Sarvam AI.
5. `core/summarizer.py` uses Mistral and LangChain to generate a title and summary.
6. `core/extractor.py` extracts action items, key decisions, and open questions.
7. `core/vector_store.py` embeds transcript chunks with `all-MiniLM-L6-v2` and stores them in Chroma.
8. `core/rag_engine.py` builds a transcript-grounded RAG chain for Q&A.

## Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `MISTRAL_API_KEY` | Yes | API key used by LangChain's Mistral chat models. |
| `SARVAM_API_KEY` | Only for Hinglish | API key for Sarvam speech-to-text-translate. |
| `WHISPER_MODEL` | No | Whisper model name. Defaults to `small`. Examples: `tiny`, `base`, `small`, `medium`. |
| `SARVAM_STT_MODEL` | No | Sarvam STT model. Defaults to `saaras:v2.5`. |

## Notes and Limitations

- Whisper runs locally, so the first English transcription may take time while the model loads.
- Larger Whisper models are more accurate but slower and need more memory.
- Hinglish transcription uses Sarvam's API and requires network access.
- Sarvam's synchronous API has a short audio duration limit, so the app automatically slices chunks into 25-second pieces.
- Chroma data in `vector-db/` is local runtime state and can be deleted when you want to rebuild the meeting index.
- Downloaded media and generated WAV chunks can become large; clean `downloads/` periodically.

## Troubleshooting

### FFmpeg errors

If media conversion fails, confirm FFmpeg is installed:

```bash
ffmpeg -version
```

### Missing Mistral key

If summarization, extraction, title generation, or chat fails, check that `.env` contains:

```bash
MISTRAL_API_KEY=your_mistral_api_key_here
```

### Hinglish transcription fails

Confirm that `.env` contains `SARVAM_API_KEY` and that your audio input is reachable and valid.

### Chroma or LangChain import errors

Reinstall dependencies after pulling the latest `requirements.txt`:

```bash
pip install -r requirements.txt
```
