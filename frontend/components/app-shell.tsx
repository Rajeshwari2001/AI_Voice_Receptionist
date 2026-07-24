"use client";

import React, { useEffect, useMemo, useState } from "react";

import { useVoiceSession } from "../hooks/use-voice-session";
import {
  type Appointment,
  type ConversationToolEvent,
  listAppointments,
  sendConversationMessage
} from "../lib/api";

type TranscriptItem = {
  id: number;
  speaker: "You" | "Receptionist" | "System";
  text: string;
};

function formatAppointmentTime(value: string): string {
  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short"
  }).format(new Date(value));
}

function statusText(state: string): string {
  if (state === "requesting-microphone") {
    return "Requesting microphone";
  }
  return state.charAt(0).toUpperCase() + state.slice(1);
}

export function AppShell() {
  const {
    connectionState,
    isMuted,
    errorMessage,
    transcriptEvents,
    startSession,
    endSession,
    retrySession,
    toggleMute
  } = useVoiceSession();
  const [message, setMessage] = useState("");
  const [pendingBooking, setPendingBooking] = useState<Record<string, string> | null>(null);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [appointmentsLoading, setAppointmentsLoading] = useState(true);
  const [appointmentsError, setAppointmentsError] = useState<string | null>(null);
  const [conversationLoading, setConversationLoading] = useState(false);
  const [conversationError, setConversationError] = useState<string | null>(null);
  const [toolEvents, setToolEvents] = useState<ConversationToolEvent[]>([]);
  const [conversationTranscript, setConversationTranscript] = useState<TranscriptItem[]>([]);

  const isConnected = connectionState === "connected";
  const isBusy = connectionState === "requesting-microphone" || connectionState === "connecting";
  const dashboardTranscript = useMemo(
    () => [
      ...conversationTranscript,
      ...transcriptEvents.map((event) => ({
        id: event.id + 1000,
        speaker: event.source === "assistant" ? "Receptionist" : "System",
        text: event.text
      }))
    ],
    [conversationTranscript, transcriptEvents]
  );

  async function refreshAppointments() {
    setAppointmentsLoading(true);
    setAppointmentsError(null);
    try {
      setAppointments(await listAppointments());
    } catch (error) {
      setAppointmentsError(error instanceof Error ? error.message : "Appointments unavailable.");
    } finally {
      setAppointmentsLoading(false);
    }
  }

  useEffect(() => {
    let isActive = true;

    listAppointments()
      .then((loadedAppointments) => {
        if (isActive) {
          setAppointments(loadedAppointments);
          setAppointmentsError(null);
        }
      })
      .catch((error: unknown) => {
        if (isActive) {
          setAppointmentsError(error instanceof Error ? error.message : "Appointments unavailable.");
        }
      })
      .finally(() => {
        if (isActive) {
          setAppointmentsLoading(false);
        }
      });

    const handleAppointmentsChanged = () => {
      void refreshAppointments();
    };
    window.addEventListener("appointments-changed", handleAppointmentsChanged);

    return () => {
      isActive = false;
      window.removeEventListener("appointments-changed", handleAppointmentsChanged);
    };
  }, []);

  async function submitConversation(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmedMessage = message.trim();
    if (!trimmedMessage) {
      return;
    }
    setConversationLoading(true);
    setConversationError(null);
    setConversationTranscript((items) => [
      ...items,
      { id: items.length + 1, speaker: "You", text: trimmedMessage }
    ]);

    try {
      const response = await sendConversationMessage(trimmedMessage, pendingBooking);
      setPendingBooking(response.pending_booking);
      setToolEvents(response.tool_events);
      setConversationTranscript((items) => [
        ...items,
        { id: items.length + 1, speaker: "Receptionist", text: response.reply }
      ]);
      setMessage("");
      if (response.intent === "appointment_created") {
        await refreshAppointments();
      }
    } catch (error) {
      setConversationError(error instanceof Error ? error.message : "Conversation failed.");
    } finally {
      setConversationLoading(false);
    }
  }

  return (
    <main className="min-h-screen bg-stone-50 text-zinc-950">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6 px-4 py-6 sm:px-6 lg:px-8">
        <header className="flex flex-col gap-4 border-b border-zinc-200 pb-5 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-sm font-medium uppercase tracking-wide text-teal-700">
              Bright Smile Dental
            </p>
            <h1 className="mt-2 text-3xl font-semibold tracking-normal sm:text-4xl">
              AI Voice Receptionist
            </h1>
            <p className="mt-3 max-w-3xl text-base leading-7 text-zinc-700">
              Browser voice, backend tool execution, appointment booking, and a live demo dashboard.
            </p>
          </div>
          <div className="rounded-lg border border-zinc-200 bg-white px-4 py-3" aria-live="polite">
            <p className="text-xs font-semibold uppercase tracking-wide text-zinc-500">Connection</p>
            <p className="mt-1 text-sm font-semibold text-zinc-900">{statusText(connectionState)}</p>
          </div>
        </header>

        <section className="grid gap-4 lg:grid-cols-[360px_1fr]">
          <aside className="space-y-4">
            <section className="rounded-lg border border-zinc-200 bg-white p-4">
              <h2 className="text-base font-semibold">Voice Controls</h2>
              <p className="mt-2 text-sm leading-6 text-zinc-600">
                Start a realtime browser session, mute your microphone, retry failures, or disconnect cleanly.
              </p>
              <div className="mt-4 grid grid-cols-2 gap-3" aria-label="Voice session controls">
                <button className="min-h-11 rounded-lg bg-teal-700 px-3 text-sm font-semibold text-white focus:outline-none focus:ring-2 focus:ring-teal-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-zinc-400" disabled={isBusy || isConnected} onClick={() => void startSession()} type="button">
                  Start
                </button>
                <button className="min-h-11 rounded-lg border border-zinc-300 bg-white px-3 text-sm font-semibold text-zinc-900 focus:outline-none focus:ring-2 focus:ring-teal-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:text-zinc-400" disabled={!isConnected} onClick={toggleMute} type="button">
                  {isMuted ? "Unmute" : "Mute"}
                </button>
                <button className="min-h-11 rounded-lg border border-zinc-300 bg-white px-3 text-sm font-semibold text-zinc-900 focus:outline-none focus:ring-2 focus:ring-teal-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:text-zinc-400" disabled={!isConnected && connectionState !== "error"} onClick={endSession} type="button">
                  End
                </button>
                <button className="min-h-11 rounded-lg border border-zinc-300 bg-white px-3 text-sm font-semibold text-zinc-900 focus:outline-none focus:ring-2 focus:ring-teal-700 focus:ring-offset-2 disabled:cursor-not-allowed disabled:text-zinc-400" disabled={connectionState !== "error"} onClick={() => void retrySession()} type="button">
                  Retry
                </button>
              </div>
              <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
                <div>
                  <dt className="text-zinc-500">Microphone</dt>
                  <dd className="font-medium text-zinc-900">{isMuted ? "Muted" : "Live"}</dd>
                </div>
                <div>
                  <dt className="text-zinc-500">State</dt>
                  <dd className="font-medium text-zinc-900">{statusText(connectionState)}</dd>
                </div>
              </dl>
              {errorMessage ? <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm leading-6 text-red-700">{errorMessage}</p> : null}
            </section>

            <section className="rounded-lg border border-zinc-200 bg-white p-4">
              <h2 className="text-base font-semibold">Tool Activity</h2>
              <div className="mt-3 space-y-2" aria-live="polite">
                {toolEvents.length === 0 ? (
                  <p className="text-sm leading-6 text-zinc-600">No tool calls yet.</p>
                ) : (
                  toolEvents.map((tool) => (
                    <div key={`${tool.name}-${tool.error ?? "ok"}`} className="flex items-center justify-between gap-3 rounded-lg border border-zinc-200 px-3 py-2 text-sm">
                      <span className="font-medium text-zinc-900">{tool.name}</span>
                      <span className={tool.ok ? "text-teal-700" : "text-red-700"}>{tool.ok ? "ok" : tool.error}</span>
                    </div>
                  ))
                )}
              </div>
            </section>
          </aside>

          <section className="grid gap-4 xl:grid-cols-[1fr_360px]">
            <section className="rounded-lg border border-zinc-200 bg-white p-4">
              <h2 className="text-base font-semibold">Conversation</h2>
              <form className="mt-4 flex flex-col gap-3 sm:flex-row" onSubmit={(event) => void submitConversation(event)}>
                <label className="sr-only" htmlFor="conversation-message">Conversation message</label>
                <input id="conversation-message" className="min-h-11 flex-1 rounded-lg border border-zinc-300 bg-white px-3 text-sm focus:outline-none focus:ring-2 focus:ring-teal-700 focus:ring-offset-2" onChange={(event) => setMessage(event.target.value)} placeholder="Ask about hours, availability, or booking" value={message} />
                <button className="min-h-11 rounded-lg bg-zinc-900 px-4 text-sm font-semibold text-white focus:outline-none focus:ring-2 focus:ring-zinc-900 focus:ring-offset-2 disabled:cursor-not-allowed disabled:bg-zinc-400" disabled={conversationLoading} type="submit">
                  {conversationLoading ? "Sending" : "Send"}
                </button>
              </form>
              {pendingBooking ? <p className="mt-3 rounded-lg bg-amber-50 p-3 text-sm leading-6 text-amber-800">Booking confirmation pending.</p> : null}
              {conversationError ? <p className="mt-3 rounded-lg bg-red-50 p-3 text-sm leading-6 text-red-700">{conversationError}</p> : null}
              <div className="mt-4 min-h-80 space-y-3" aria-live="polite">
                {dashboardTranscript.length === 0 ? (
                  <p className="text-sm leading-6 text-zinc-600">Transcript events will appear here.</p>
                ) : (
                  dashboardTranscript.map((item) => (
                    <article key={`${item.speaker}-${item.id}`} className="rounded-lg border border-zinc-200 p-3">
                      <p className="text-xs font-semibold uppercase tracking-wide text-zinc-500">{item.speaker}</p>
                      <p className="mt-1 text-sm leading-6 text-zinc-800">{item.text}</p>
                    </article>
                  ))
                )}
              </div>
            </section>

            <section className="rounded-lg border border-zinc-200 bg-white p-4">
              <div className="flex items-center justify-between gap-3">
                <h2 className="text-base font-semibold">Appointments</h2>
                <button className="rounded-lg border border-zinc-300 px-3 py-2 text-sm font-semibold focus:outline-none focus:ring-2 focus:ring-teal-700 focus:ring-offset-2" onClick={() => void refreshAppointments()} type="button">
                  Refresh
                </button>
              </div>
              <div className="mt-4 space-y-3" aria-live="polite">
                {appointmentsLoading ? <p className="text-sm leading-6 text-zinc-600">Loading appointments.</p> : null}
                {appointmentsError ? <p className="rounded-lg bg-red-50 p-3 text-sm leading-6 text-red-700">{appointmentsError}</p> : null}
                {!appointmentsLoading && !appointmentsError && appointments.length === 0 ? (
                  <p className="text-sm leading-6 text-zinc-600">No appointments booked yet.</p>
                ) : null}
                {appointments.map((appointment) => (
                  <article key={appointment.id} className="rounded-lg border border-zinc-200 p-3">
                    <p className="text-sm font-semibold text-zinc-900">{appointment.customer_name}</p>
                    <p className="mt-1 text-sm leading-6 text-zinc-700">{appointment.service}</p>
                    <p className="text-sm leading-6 text-zinc-600">{formatAppointmentTime(appointment.start_at)}</p>
                  </article>
                ))}
              </div>
            </section>
          </section>
        </section>
      </div>
    </main>
  );
}