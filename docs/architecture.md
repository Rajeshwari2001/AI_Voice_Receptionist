# Architecture

```mermaid
flowchart LR
    Browser[Browser UI\nVoice controls, transcript, dashboard] -->|HTTP| FastAPI[FastAPI backend]
    Browser -->|WebRTC SDP offer| RealtimeRoute[/POST /api/realtime/session/]
    RealtimeRoute --> Provider[VoiceSessionProvider]
    Provider -->|Async HTTPS\nserver-side API key| OpenAI[OpenAI Realtime API]
    FastAPI --> Conversation[ConversationService]
    Conversation --> Tools[ToolExecutor]
    Tools --> Business[BusinessInformationService]
    Tools --> Availability[AvailabilityService]
    Tools --> Appointment[AppointmentService]
    Appointment --> Memory[(In-memory appointment store)]
```

The browser never receives the long-lived OpenAI API key. Realtime setup is brokered by the backend, and all tool calls are validated with Pydantic before execution.

Appointments are stored in memory for the MVP. Restarting the backend clears booked appointments.