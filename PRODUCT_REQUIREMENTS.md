# Product Requirements

## Product summary

A browser-based AI voice receptionist for a fictional dental clinic.

The user opens the web app, starts a voice session, talks naturally, hears spoken responses, and can ask questions or book an appointment.

## Primary user flows

### Ask a business question

The user may ask about:

- opening hours
- available services
- address
- contact details
- appointment duration
- basic policies

The assistant must answer from configured business information.

### Check availability

The assistant must:

1. collect missing date or time-preference details;
2. invoke the availability tool;
3. present available slots clearly.

### Book an appointment

The assistant must collect:

- customer name
- contact detail
- requested date and time
- service or reason

Before creating the appointment, it must:

1. summarize the details;
2. ask for explicit confirmation;
3. create the appointment only after confirmation.

### Escalate

The assistant must escalate when:

- the request is outside scope;
- the user asks for a human;
- repeated tool or voice-session errors occur;
- the assistant cannot safely proceed.

For the MVP, escalation is simulated with a clear handoff message.

## Non-functional requirements

- Voice sessions start and end reliably.
- The long-lived OpenAI API key stays on the backend.
- Tool inputs are validated with Pydantic.
- Duplicate bookings are rejected.
- Unavailable slots are rejected.
- Errors are structured and understandable.
- The application remains testable without paid API calls.
- Backend and frontend checks pass in CI.

## MVP data behavior

Business information and appointments are held in memory.

State may reset when the backend restarts.

All state access must be behind interfaces so persistence can be added later without changing domain logic.
