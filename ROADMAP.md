# Roadmap

## Phase 0 — Repository Foundation

Backend:

- Python 3.12+
- FastAPI application shell
- `uv` project
- `pyproject.toml`
- Pydantic settings
- health endpoint
- Ruff
- MyPy
- Pytest
- sample backend test

Frontend:

- Next.js
- strict TypeScript
- Tailwind CSS
- Vitest
- Playwright setup
- sample frontend test

Repository:

- root README
- root task scripts or Makefile
- GitHub Actions
- `.env.example`
- no OpenAI implementation
- no business logic
- no database
- no Twilio

## Phase 1 — Backend Domain and Tool Framework

- domain models
- business information service
- availability service
- appointment-store protocol
- in-memory appointment store
- tool schemas
- tool registry
- tool executor
- API routes
- structured errors
- unit and integration tests

## Phase 2 — OpenAI Realtime Voice

- backend realtime session endpoint
- OpenAI provider abstraction
- browser microphone capture
- browser audio playback
- realtime connection lifecycle
- transcript events
- interruption handling
- safe short-lived credential flow
- mocked provider tests

## Phase 3 — Conversation and Tool Integration

- receptionist system instructions
- tool-call bridge
- business-question flow
- availability flow
- booking detail collection
- explicit booking confirmation
- appointment creation
- duplicate prevention
- simulated escalation
- end-to-end flow tests

## Phase 4 — Dashboard and Portfolio Polish

- refined voice interface
- appointment dashboard
- transcript and tool-status UI
- responsive and accessible states
- demo business configuration
- screenshots
- architecture diagram
- deployment guidance
- final public README
- final E2E tests

## Future enhancements

- PostgreSQL or another persistent store
- authentication
- real calendar integration
- Twilio or another telephony provider
- multi-tenant businesses
- analytics
