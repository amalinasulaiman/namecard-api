# namecard-api

A FastAPI backend that extracts structured contact info from business card photos using a local vision LLM (Qwen2.5-VL via Ollama). No cloud calls, no API keys, no per-request cost.

Upload an image → get back JSON with `name`, `email`, `phone`, `company`, `title`, `social_media`.

## Stack

- **Python 3.12** (3.11+ also works)
- **FastAPI** + Uvicorn
- **SQLite** via SQLModel (single-file DB)
- **Ollama** running **Qwen2.5-VL 7B** locally — multimodal, reads the image directly (no separate OCR step)
- **Pillow** for EXIF rotation fixes

## Prerequisites (any OS)

- **16 GB+ RAM** (Qwen2.5-VL 7B needs ~7 GB working set with our settings)
- **~7 GB free disk** for the model
- **Python 3.11 or 3.12** (from https://python.org or via conda)
- **Ollama** — see install steps below

### Install Ollama

| OS | Command |
|---|---|
| macOS | `brew install ollama` or download from https://ollama.com/download |
| Linux | `curl -fsSL https://ollama.com/install.sh \| sh` |
| Windows | Download installer from https://ollama.com/download/windows |

After install, verify:

```
ollama list
```

(Should print a header without errors. The Ollama service auto-starts on macOS and Windows.)

### Pull the vision model (one-time, ~6 GB)

```
ollama pull qwen2.5vl:7b
```

## Setup — pick one path

### Path A: plain `python` + `venv` (works on macOS, Linux, **and Windows**)

**macOS / Linux:**

```bash
git clone <repo-url>
cd namecard-api
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**

```powershell
git clone <repo-url>
cd namecard-api
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks the activation script, run this once and retry:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**Windows (cmd.exe):**

```cmd
git clone <repo-url>
cd namecard-api
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

### Path B: conda (any OS)

```bash
git clone <repo-url>
cd namecard-api
conda env create -f environment.yml
conda activate namecard
```

## Run the server

With your env activated:

```
uvicorn app.main:app --reload
```

The first request takes ~15–20 s while Ollama loads the model into RAM. Subsequent requests are ~2–4 s.

## Try it

**Easiest — Swagger UI:**

Open http://127.0.0.1:8000/docs, click `POST /cards` → "Try it out" → choose a card photo → Execute.

**Or curl** (macOS / Linux / Windows PowerShell):

```bash
curl -X POST -F "file=@/path/to/card.jpg" http://127.0.0.1:8000/cards
```

Response:

```json
{
  "id": 1,
  "name": "Norashikin Bt Salleh",
  "email": "norashikin406@salam.uitm.edu.my",
  "phone": "03-6126 6509",
  "company": "Universiti Teknologi MARA (UiTM)",
  "title": "Deputy Science Officer (C48) Faculty Of Dentistry",
  "social_media": {"website": "www.dentistry.uitm.edu.my"},
  "notes": "",
  "image_path": "uploads/...",
  "created_at": "..."
}
```

The original image is saved to `uploads/{uuid}.jpg`; the record is saved to `namecards.db` (SQLite).

## Image quality matters

Vision LLMs need readable input. If extraction is wrong, check the photo:

- **Resolution**: at least 800×600 of the card itself (not the whole frame)
- **Focus**: text must be sharp, not pixelated when zoomed in
- **Lighting**: even lighting, no glare on the card
- **Framing**: card flat in frame, fills most of the image

A 245×206 thumbnail will not work — the model can't read 50px-wide text.

## Project layout

```
namecard-api/
├── README.md
├── environment.yml         # conda env definition (Path B)
├── requirements.txt        # pip deps (Path A)
├── .gitignore
├── app/
│   ├── main.py             # FastAPI app: GET /health, POST /cards
│   ├── db.py               # SQLite engine + session
│   ├── models.py           # Card SQLModel (DB table)
│   ├── schemas.py          # ExtractedCard Pydantic schema (LLM output shape)
│   └── extractor.py        # Ollama vision call → ExtractedCard
└── uploads/                # saved card images (gitignored)
```

## Configuration knobs

| Where | What |
|---|---|
| `app/extractor.py` → `model="qwen2.5vl:7b"` | Swap the LLM. Any Ollama vision model works (`gemma3:12b`, `llama3.2-vision`, etc.) |
| `app/extractor.py` → `num_ctx: 4096` | Context window. Lower = less RAM. 4096 is plenty for one card. |
| `app/extractor.py` → `PROMPT` | Tweak the extraction instructions |
| `app/schemas.py` → `ExtractedCard` | Add or rename fields. The schema is passed to the LLM as a JSON schema for structured output. |
| `DATABASE_URL` env var | Override SQLite location (default `sqlite:///./namecards.db`) |

## Troubleshooting

**`model failed to load … resource limitations`**
Qwen2.5-VL's default context window is 32K, which needs ~47 GB RAM. We override to 4096 in `extractor.py`. If you still hit this, drop further (e.g. `num_ctx: 2048`).

**Hallucinated "John Smith / Acme Corp" output**
The model couldn't read the image and fell back to placeholder text. Check the image quality (see "Image quality matters" above) — this is almost always low resolution or pixelation.

**`ollama: command not found`**
Install Ollama (see Prerequisites). On Linux make sure the daemon is running: `ollama serve` in another terminal, or `sudo systemctl start ollama`.

**Port 8000 already in use**
`uvicorn app.main:app --reload --port 8001`

**Windows: `'python3.12' is not recognized`**
Use `py -3.12` (the Python launcher) instead of `python3.12`. Make sure you ticked "Add Python to PATH" when installing from python.org.

## What's not built yet

Only `POST /cards` exists in v1. Easy to add:

- `GET /cards`, `GET /cards/{id}` — list and retrieve
- `PATCH /cards/{id}` — edit fields when extraction is wrong
- `POST /cards/{id}/reextract` — re-run extraction on the saved image (useful after model upgrades)

Open an issue or PR if you want to take any of these.
