# Acceptance Criteria

## Phase 0

- A project-local `.venv` is created or reused.
- Backend installs using `uv sync`.
- Backend starts with Uvicorn.
- Frontend installs using the chosen Node package manager.
- Frontend starts locally.
- `GET /health` succeeds.
- Environment variables are validated.
- Python code passes Ruff and MyPy.
- Backend tests pass.
- Frontend lint, typecheck, tests, and build pass.
- CI runs all required checks.
- No Twilio or database dependency exists.

## Phase 1

- Business information is available through a service.
- Availability can be checked.
- Appointments can be created in memory.
- Unavailable slots are rejected.
- Duplicate bookings are rejected.
- Tool input is validated with Pydantic.
- Tool errors are structured.
- Unit and API tests pass.

## Phase 2

- User can grant microphone permission.
- User can start and end a realtime voice session.
- Audio is sent and received.
- Connection states are visible.
- The long-lived OpenAI key is never exposed to the browser.
- Realtime failures can be retried or ended cleanly.
- External calls are mocked in tests.

## Phase 3

- Business questions use configured information.
- Availability requests invoke the correct tool.
- Appointment details are collected.
- No appointment is created before explicit confirmation.
- Confirmed appointments are created once.
- Unsupported requests trigger escalation.
- Tool failures produce safe responses.
- Conversation behavior has automated coverage.

## Phase 4

- Appointments are visible in the dashboard.
- Voice UI is responsive and accessible.
- Public README includes setup, architecture, demo, limitations, and screenshots.
- Private Codex files are not included in the public repository.
- All CI checks pass.
- A new developer can run the project using documented steps.
