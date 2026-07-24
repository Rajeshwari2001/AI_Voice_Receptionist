# Architecture

## System overview

```text
Browser
  ├── microphone capture
  ├── audio playback
  ├── connection controls
  ├── transcript UI
  └── dashboard
          │
          ▼
Next.js frontend
          │
          ├── HTTP
          └── WebRTC / realtime session
          │
          ▼
FastAPI backend
  ├── configuration
  ├── health API
  ├── realtime session API
  ├── tool execution API
  ├── domain services
  ├── in-memory stores
  └── structured logging
          │
          ▼
OpenAI Realtime API
```

## Security boundary

The browser must never receive the long-lived `OPENAI_API_KEY`.

The backend creates the short-lived credential or session configuration required by the current official OpenAI Realtime API workflow.

## Backend structure

Recommended structure:

```text
backend/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── errors.py
│   │   └── logging.py
│   ├── domain/
│   │   ├── appointments.py
│   │   ├── business.py
│   │   └── tools.py
│   ├── services/
│   │   ├── appointment_service.py
│   │   ├── availability_service.py
│   │   ├── business_service.py
│   │   └── escalation_service.py
│   ├── stores/
│   │   ├── protocols.py
│   │   └── memory.py
│   ├── providers/
│   │   ├── voice.py
│   │   └── openai_realtime.py
│   ├── tools/
│   │   ├── registry.py
│   │   ├── schemas.py
│   │   └── handlers.py
│   └── main.py
├── tests/
├── pyproject.toml
└── uv.lock
```

## Frontend structure

```text
frontend/
├── app/
├── components/
├── hooks/
├── lib/
├── tests/
├── package.json
└── tsconfig.json
```

## Python interfaces

Prefer `typing.Protocol` for abstractions such as:

```python
class AppointmentStore(Protocol):
    async def create(self, appointment: Appointment) -> Appointment: ...
    async def list(self) -> list[Appointment]: ...
```

Recommended abstractions:

- `VoiceSessionProvider`
- `AppointmentStore`
- `BusinessInformationService`
- `AvailabilityService`
- `EscalationService`
- `ToolExecutor`

## Design principles

- Route handlers should remain thin.
- Domain logic must not depend on FastAPI.
- OpenAI-specific code must stay inside the provider layer.
- Tool schemas and handlers must be separate.
- All external input must be validated.
- In-memory stores must be replaceable.
- Paid API calls must be mocked in automated tests.
