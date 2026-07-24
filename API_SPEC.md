# API Specification

## `GET /health`

Returns application health.

```json
{
  "status": "ok"
}
```

## `POST /api/realtime/session`

Creates the short-lived session credentials or configuration needed for a browser realtime voice session.

Security requirements:

- never return the long-lived OpenAI API key;
- validate request origin where appropriate;
- return structured errors.

## `GET /api/business`

Returns public demo-business information.

## `GET /api/appointments`

Returns appointments from the in-memory store.

## `POST /api/tools/execute`

Executes an approved tool.

Request:

```json
{
  "name": "check_availability",
  "arguments": {}
}
```

Response:

```json
{
  "ok": true,
  "result": {}
}
```

## Tool contracts

### `get_business_information`

Inputs:

- optional topic

Outputs:

- relevant business information

### `check_availability`

Inputs:

- date
- optional preferred time range
- optional service

Outputs:

- available slots

### `create_appointment`

Inputs:

- customer name
- contact detail
- date and time
- service
- explicit confirmation value or confirmation token

Rules:

- reject unconfirmed requests;
- reject unavailable slots;
- reject duplicates;
- return a stable appointment ID.

### `transfer_to_human`

Inputs:

- reason

Outputs:

- simulated handoff acknowledgement
- callback guidance if configured
