# Screenshots

Capture these views for the portfolio README or GitHub repository images:

1. Start the backend: `uv run python -m uvicorn app.main:app --reload`.
2. Start the frontend: `cd frontend && npm run dev -- --hostname 127.0.0.1`.
3. Open `http://127.0.0.1:3000`.
4. Capture the dashboard empty state with no appointments.
5. Use the conversation input to book a demo appointment:
   - `Please book cleaning for Avery Patient on 2027-01-04 at 09:00 avery@example.com`
   - `confirm`
6. Capture the transcript, tool activity, and appointment dashboard after the appointment appears.

Suggested filenames:

- `docs/images/dashboard-empty.png`
- `docs/images/dashboard-booked.png`

Do not include `.env`, API keys, or private development prompts in screenshots.