import React from "react";
import { render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { AppShell } from "../components/app-shell";

vi.mock("../hooks/use-voice-session", () => ({
  useVoiceSession: () => ({
    connectionState: "idle",
    isMuted: false,
    errorMessage: null,
    transcriptEvents: [],
    startSession: vi.fn(),
    endSession: vi.fn(),
    retrySession: vi.fn(),
    toggleMute: vi.fn()
  })
}));

vi.mock("../lib/api", () => ({
  listAppointments: vi.fn().mockResolvedValue([
    {
      id: "appointment-1",
      customer_name: "Avery Patient",
      contact_detail: "avery@example.com",
      start_at: "2027-01-04T09:00:00",
      service: "cleaning"
    }
  ]),
  sendConversationMessage: vi.fn().mockResolvedValue({
    reply: "I found availability at 09:00.",
    intent: "availability",
    pending_booking: null,
    tool_events: [{ name: "check_availability", ok: true, error: null }]
  })
}));

describe("AppShell", () => {
  it("renders the dashboard, voice controls, and appointments", async () => {
    render(React.createElement(AppShell));

    expect(screen.getByRole("heading", { level: 1, name: "AI Voice Receptionist" })).toBeVisible();
    expect(screen.getByRole("button", { name: "Start" })).toBeEnabled();
    expect(screen.getByLabelText("Conversation message")).toBeVisible();
    expect(screen.getByText("State")).toBeVisible();
    await waitFor(() => expect(screen.getByText("Avery Patient")).toBeVisible());
    expect(screen.getByText("No tool calls yet.")).toBeVisible();
  });
});