# AI Voice Receptionist

A browser-based AI voice receptionist MVP for a fictional dental clinic. The app demonstrates a FastAPI backend, a Next.js frontend, OpenAI Realtime WebRTC session brokering, validated backend tool execution, and an in-memory appointment dashboard.

## Features

- Realtime browser voice-session controls with microphone permission, mute, retry, disconnect, and accessible status states.
- Backend-brokered OpenAI Realtime setup so the long-lived API key stays on the server.
- Conversation flow for business questions, availability checks, booking detail collection, confirmation, appointment creation, duplicate rejection, unavailable-slot handling, and simulated escalation.
- Tool calls validated by Pydantic before execution.
- Appointment dashboard backed by an in-memory store.
- Automated backend, frontend, and E2E test coverage.

## Architecture

```mermaid
flowchart LR
    Browser[Browser dashboard] -->|HTTP| API[FastAPI API]
    Browser -->|WebRTC offer| Realtime[/Realtime session endpoint/]
    Realtime --> Provider[OpenAI provider]
    Provider -->|Server-side bearer token| OpenAI[OpenAI Realtime API]
    API --> Conversation[Conversation service]
    Conversation --> Tools[Tool executor]
    Tools --> Store[(In-memory appointments)]
```

More detail is in `docs/architecture.md`.

## Requirements

- Python 3.12+
- `uv`
- Node.js 20+
- npm

## Environment

Create `.env` from `.env.example` and keep real secrets out of Git.

```bash
cp .env.example .env
```

Important variables:

- `OPENAI_API_KEY`: server-side only, required for real realtime voice sessions.
- `OPENAI_REALTIME_MODEL`: defaults to `gpt-realtime`.
- `NEXT_PUBLIC_API_URL`: frontend API base URL, usually `http://localhost:8000`.

## Backend Setup

```bash
uv venv
uv sync
uv run python -m uvicorn app.main:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

## Frontend Setup

```bash
cd frontend
npm install
npm run dev -- --hostname 127.0.0.1
```

Open `http://127.0.0.1:3000`.

## Demo Flow

1. Start the backend and frontend.
2. Ask: `What are your hours?`
3. Ask: `Do you have availability for cleaning on 2027-01-04?`
4. Ask: `Please book cleaning for Avery Patient on 2027-01-04 at 09:00 avery@example.com`.
5. Confirm with: `confirm`.
6. The appointment appears in the dashboard.

## Testing

Backend:

```bash
uv sync
uv run python -m ruff check .
uv run python -m mypy app
uv run python -m pytest
```

Frontend:

```bash
cd frontend
npm install
npm run lint
npm run typecheck
npm run test
npm run build
```

E2E:

```bash
cd frontend
npx playwright install chromium
npm run test:e2e
```

On restricted Windows environments, set `PLAYWRIGHT_BROWSERS_PATH` to a writable project-local directory before installing/running Playwright.

## Deployment Guidance

- Deploy the FastAPI backend to a Python 3.12-capable host.
- Set `OPENAI_API_KEY` only in backend environment variables.
- Deploy the Next.js frontend separately or alongside the backend.
- Set `NEXT_PUBLIC_API_URL` to the public backend URL.
- Use HTTPS for browser microphone and WebRTC support.

## MVP Limitations

- Appointments are stored in memory and reset when the backend restarts.
- No authentication or multi-tenant support.
- No persistent database.
- No Twilio or phone-number calling.
- No real calendar integration.
- Voice sessions require a valid server-side OpenAI API key.

## Screenshots

Screenshot capture instructions are in `docs/screenshots.md`.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.