# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository status

This repo is currently **specification-only** — no source code has been written yet. It contains:

- `PRD_영수증_지출관리앱.md` — authoritative product requirements (v1.2, 2026-04-14)
- `프로그램개요서_영수증_지출관리앱.md` / `.pdf` — program overview (architecture, API, schema, schedule)
- `images/` — sample receipt images (emart, starbucks, cu, lotte, lotteria, ikea, uniqlo, cgv, megabox, medical, taxi, GS25 PDF) used as test inputs for OCR
- `images/ui/` — UI mockups and reference error-state screenshots (data exists/notfound/error, image broken, PDF read errors)
- `.env` — holds `UPSTAGE_API_KEY` (and currently a `GITHUB_API_KEY` that should not be committed)

When asked to "build the app," scaffold both `frontend/` and `backend/` per the structure in section 9.1 of the 개요서. The PRD is the single source of truth — if it conflicts with the 개요서, follow the PRD.

## Target architecture (from PRD / 개요서)

**Receipt Expense Tracker** — 1-day sprint MVP. User uploads a receipt image/PDF → Upstage Vision LLM parses it → structured JSON is appended to a local file → React UI lists/edits expenses. No database, no auth.

```
React (Vite + Tailwind + Axios)
        │  REST
        ▼
FastAPI  ──►  LangChain chain  ──►  ChatUpstage (Vision LLM)
        │                                  │
        │                                  ▼
        └───────► backend/data/expenses.json  (append-only JSON array)
```

Key constraints:

- **Storage is a flat JSON file**, not a DB. On Vercel serverless, the filesystem is ephemeral — the PRD/개요서 lists fallback options (localStorage mirror, Railway/Render, Vercel KV, Supabase). Pick one and document it; do not silently assume persistence works.
- **OCR provider is fixed**: Upstage Document AI (`document-digitization-vision`) via LangChain `ChatUpstage`. The system prompt must force JSON-only output; parse with a LangChain output parser.
- **Accepted uploads**: JPG, PNG, PDF, max 10MB. PDFs go through `pdf2image`; images through `Pillow` → base64.
- **Languages**: Korean + English receipts only. Multilingual is explicitly out of scope.
- **No login** in v1. Security relies on keeping the API URL private.

### API surface (target)

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/upload` | multipart file → OCR → parsed JSON (also appended to store) |
| GET | `/api/expenses` | list, supports `?from=&to=` |
| PUT | `/api/expenses/{id}` | edit a parsed entry |
| DELETE | `/api/expenses/{id}` | remove an entry |
| GET | `/api/summary` | totals, supports `?month=` |

### Expense JSON schema

See section 6.1 of the 개요서 for the canonical shape. Required fields: `id` (uuid v4), `created_at`, `store_name`, `receipt_date`, `category`, `items[]` (each with `name`, `quantity`, `unit_price`, `total_price`), `subtotal`, `discount`, `tax`, `total_amount`, `payment_method`, `raw_image_path`. Keep field names exactly as specified — the frontend mockups assume them.

### Planned directory layout

```
receipt-tracker/
├── frontend/   # Vite + React + Tailwind, pages/components/api
├── backend/    # FastAPI: main.py, routers/, services/ (LangChain+Upstage), data/expenses.json
└── vercel.json # routes /api/* → backend, /* → frontend/dist
```

## Environment variables

| Name | Where used | Notes |
|---|---|---|
| `UPSTAGE_API_KEY` | backend | Required for OCR. Already present in `.env`. |
| `VITE_API_BASE_URL` | frontend build | Backend base URL injected at build time. |
| `DATA_FILE_PATH` | backend | Override for `expenses.json` location (needed on Vercel). |

## Important: secrets in `.env`

`.env` currently contains a real `UPSTAGE_API_KEY` and a `GITHUB_API_KEY`. Before initializing git or pushing anywhere:

1. Add `.env` to `.gitignore` and commit only `.env.example`.
2. Treat the `GITHUB_API_KEY` in the file as **already exposed** — rotate it. It is unrelated to this app and should not be in `.env` at all.

## Working with the sample receipts

The `images/` folder is the de-facto test set. When implementing or debugging the OCR pipeline, run the parser against these files and verify:

- Korean store names (이마트, 스타벅스, CU, 롯데백화점, 롯데리아) parse without mojibake.
- Multi-page or rotated receipts (`02_2_starbucks.jpg`, GS25 PDF) round-trip through `pdf2image` / `Pillow` correctly.
- Medical and taxi receipts populate `category` sensibly even though their layouts differ from retail receipts.
- The error-state screenshots in `images/ui/` describe failure modes the UI must handle: PDF read errors, broken images, "data not found" empty state, year-filtered empty/error states, history print error. Build the UI to match these states explicitly.

## Build / run

No build system exists yet. Once scaffolded, the expected commands will be:

- Backend: `cd backend && pip install -r requirements.txt && uvicorn main:app --reload`
- Frontend: `cd frontend && npm install && npm run dev`
- Deploy: push to GitHub → Vercel auto-deploy via `vercel.json`

Update this section with the real commands as soon as the projects are initialized.
