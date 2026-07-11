# AI Text Detection

A web-based AI text detection application with a Next.js frontend and FastAPI backend. Analyzes text for AI likelihood using dual RoBERTa classifiers, Binoculars cross-model scoring, burstiness metrics, and humanization bypass heuristics inspired by [blader/humanizer](https://github.com/blader/humanizer).

## Features

- **AI Likelihood Score** — weighted aggregate from dual classifiers, cross-model Binoculars, burstiness, and humanizer signals
- **Dual classifiers** — Fakespot + OpenAI RoBERTa ensemble (max per chunk) with p90 document aggregation
- **Cross-model (Binoculars)** — observer/performer LM ratio (replaces legacy GPT-2 perplexity)
- **Burstiness** — sentence length variation (uniform rhythm suggests AI)
- **Humanizer Detection** — flags all 33 blader/humanizer SKILL.md patterns with document-level breakdown by category
- **Confidence labels** — Low / Medium / High based on signal agreement, with a clear disclaimer
- **Configurable scoring** — blend weights tunable via env vars or `scripts/calibrate_weights.py`
- **Unified UI** — Text and Files modes on one page with SplashCursor ambient background

## Quick Start (Docker)

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Health check: http://localhost:8000/health

**Note:** First startup downloads ~2–2.5 GB of Hugging Face models (two RoBERTa detectors + SmolLM2 pair). The backend healthcheck waits until models are loaded.

## Local Development

### Backend

```bash
cd backend
pip install -r requirements.txt
python -c "import nltk; nltk.download('punkt_tab')"
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend proxies API calls through `/backend-api` to avoid CORS issues. Ensure the backend is running on port 8000. Copy `.env.local.example` to `.env.local` if needed.

## API

### `POST /api/detect`

**Request:**
```json
{ "text": "Your text here (minimum 150 words)..." }
```

**Response:**
```json
{
  "ai_likelihood": 85.2,
  "confidence": {
    "level": "medium",
    "label": "Medium confidence",
    "signal_spread": 22.5,
    "disclaimer": "Heuristic estimate based on statistical signals — not proof of authorship."
  },
  "score_breakdown": {
    "classifier": 78.0,
    "classifier_primary": 72.0,
    "classifier_secondary": 78.0,
    "classifier_aggregation": "p90",
    "perplexity": 68.0,
    "burstiness": 75.0,
    "humanizer": 42.0,
    "weights": { "classifier": 0.55, "perplexity": 0.20, "burstiness": 0.10, "humanizer": 0.15 }
  },
  "humanizer_summary": [
    { "pattern_id": "promotional_language", "pattern_number": 4, "name": "Promotional language", "category": "content", "count": 3 }
  ],
  "perplexity": { "score": 0.88, "label": "low", "interpretation": "Cross-model ratio suggests machine-generated phrasing" },
  "burstiness": { "score": 0.18, "label": "low", "interpretation": "..." },
  "humanizer_flags": [3, 7],
  "sentences": [...],
  "word_count": 162,
  "processing_ms": 1240
}
```

Note: the `perplexity` field in the API now carries the **cross-model Binoculars metric** (score = Binoculars ratio; lower ratio = more AI-like). The breakdown key `perplexity` is the 0–100 AI signal derived from that ratio.

### `POST /api/detect/file`

Multipart upload for document analysis. Supported types: `.txt`, `.md`, `.pdf`, `.docx` (max 10 MB).

**Request:** `multipart/form-data` with field `file`

**Response:** Same as `/api/detect`, plus:
```json
{
  "filename": "report.pdf",
  "file_type": "pdf",
  "extracted_preview": "First 300 characters of extracted text..."
}
```

## Architecture

```
frontend/          Next.js 15 + Tailwind + shadcn/ui
backend/           FastAPI + Transformers + PyTorch
  app/
    chunking.py            Token-aware document chunks
    humanizer_matcher.py   Rule-based pattern engine (33 patterns)
    humanizer_patterns.py  Pattern registry from blader/humanizer SKILL.md
    scoring_config.py      Env-configurable blend weights
    services/
      model_loader.py      Dual RoBERTa detectors + SmolLM2 Binoculars pair
      binoculars.py        Cross-model PPL / X-PPL ratio
      confidence.py        Signal-agreement confidence
      humanizer_summary.py Document-level pattern aggregation
      perplexity.py        Facade over Binoculars (API compatibility)
      burstiness.py        Sentence length variance
      scorer.py            Ensemble + weighted aggregation
      file_parser.py       txt/md/pdf/docx text extraction
  scripts/
    calibrate_weights.py   Optional weight tuning from labeled CSV
```

## Scoring Formula

```
ai_likelihood = WEIGHT_CLASSIFIER × classifier_p90_chunks
              + WEIGHT_PERPLEXITY × cross_model_ai_signal
              + WEIGHT_BURSTINESS × burstiness_ai_signal
              + WEIGHT_HUMANIZER × humanizer_score
```

Default weights: `0.55 / 0.20 / 0.10 / 0.15`. Override via environment variables or run:

```bash
cd backend
pip install scikit-learn   # optional, for calibration only
python scripts/calibrate_weights.py your_labeled_data.csv
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DETECTOR_MODEL` | `fakespot-ai/roberta-base-ai-text-detection-v1` | Primary classifier |
| `SECONDARY_DETECTOR_MODEL` | `openai-community/roberta-base-openai-detector` | Secondary classifier (empty to disable) |
| `BINOCULARS_OBSERVER` | `HuggingFaceTB/SmolLM2-360M-Instruct` | Observer LM for cross-model score |
| `BINOCULARS_PERFORMER` | `HuggingFaceTB/SmolLM2-360M` | Performer LM for cross-model score |
| `CLASSIFIER_ENSEMBLE` | `max` | `max` or `mean` when merging classifiers |
| `CLASSIFIER_AGGREGATION` | `p90` | Document chunk aggregation: `p90`, `max`, or `mean` |
| `BINOCULARS_AGGREGATION` | `p25` | Chunk aggregation for Binoculars: `p25`, `median`, `min`, `mean` |
| `WEIGHT_CLASSIFIER` | `0.55` | Classifier blend weight |
| `WEIGHT_PERPLEXITY` | `0.20` | Cross-model blend weight |
| `WEIGHT_BURSTINESS` | `0.10` | Burstiness blend weight |
| `WEIGHT_HUMANIZER` | `0.15` | Humanizer blend weight |
| `DEVICE` | `cpu` | Set to `cuda` for GPU inference |

## GPU Support

Set `DEVICE=cuda` in `docker-compose.yml` or your environment if you have a CUDA-capable GPU.

## Tests

```bash
cd backend
python -m pytest tests/ -v
```

## License

MIT
