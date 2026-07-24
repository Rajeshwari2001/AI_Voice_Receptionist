export type RealtimeSessionResponse = {
  call_id: string | null;
  sdp: string;
  provider: "openai_realtime";
};

export type ConversationToolEvent = {
  name: string;
  ok: boolean;
  error: string | null;
};

export type ConversationResponse = {
  reply: string;
  intent: string;
  pending_booking: Record<string, string> | null;
  tool_events: ConversationToolEvent[];
};

export type ToolExecuteResponse = {
  ok: boolean;
  result: Record<string, unknown>;
};

export type ToolExecuteError = {
  ok: false;
  error: string;
  message: string;
};

export type Appointment = {
  id: string;
  customer_name: string;
  contact_detail: string;
  start_at: string;
  service: string;
};

function apiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
}

export async function createRealtimeSession(offerSdp: string): Promise<RealtimeSessionResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/realtime/session`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sdp: offerSdp })
  });

  if (!response.ok) {
    throw new Error("Unable to start realtime voice session.");
  }

  return (await response.json()) as RealtimeSessionResponse;
}

export async function sendConversationMessage(
  message: string,
  pendingBooking: Record<string, string> | null
): Promise<ConversationResponse> {
  const response = await fetch(`${apiBaseUrl()}/api/conversation/respond`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, pending_booking: pendingBooking })
  });

  if (!response.ok) {
    throw new Error("Unable to process the conversation message.");
  }

  return (await response.json()) as ConversationResponse;
}

export async function listAppointments(): Promise<Appointment[]> {
  const response = await fetch(`${apiBaseUrl()}/api/appointments`, { cache: "no-store" });

  if (!response.ok) {
    throw new Error("Unable to load appointments.");
  }

  return (await response.json()) as Appointment[];
}

export async function executeToolCall(
  name: string,
  argumentsValue: Record<string, unknown>
): Promise<ToolExecuteResponse | ToolExecuteError> {
  const response = await fetch(`${apiBaseUrl()}/api/tools/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name, arguments: argumentsValue })
  });
  const body = (await response.json()) as ToolExecuteResponse | ToolExecuteError;

  if (!response.ok) {
    return "error" in body
      ? body
      : {
          ok: false,
          error: "tool_execution_failed",
          message: "The scheduling system could not complete the request."
        };
  }

  return body as ToolExecuteResponse;
}