"use client";

import { useCallback, useEffect, useRef, useState } from "react";

import { createRealtimeSession, executeToolCall } from "../lib/api";

type ConnectionState = "idle" | "requesting-microphone" | "connecting" | "connected" | "error";

type TranscriptEvent = {
  id: number;
  source: "system" | "assistant" | "user";
  text: string;
};

type UseVoiceSessionResult = {
  connectionState: ConnectionState;
  isMuted: boolean;
  errorMessage: string | null;
  transcriptEvents: TranscriptEvent[];
  startSession: () => Promise<void>;
  endSession: () => void;
  retrySession: () => Promise<void>;
  toggleMute: () => void;
};

type RealtimeToolCall = {
  callId: string;
  name: string;
  argumentsValue: Record<string, unknown>;
};

type RealtimeEventPayload = {
  type?: string;
  call_id?: string;
  name?: string;
  arguments?: string | Record<string, unknown>;
  transcript?: string;
  text?: string;
  item?: {
    type?: string;
    call_id?: string;
    name?: string;
    arguments?: string | Record<string, unknown>;
  };
};

function appendEvent(
  events: TranscriptEvent[],
  source: TranscriptEvent["source"],
  text: string
): TranscriptEvent[] {
  return [...events, { id: events.length + 1, source, text }];
}

function parseArguments(argumentsValue: string | Record<string, unknown> | undefined): Record<string, unknown> {
  if (!argumentsValue) {
    return {};
  }
  if (typeof argumentsValue !== "string") {
    return argumentsValue;
  }
  const parsed = JSON.parse(argumentsValue) as unknown;
  return parsed && typeof parsed === "object" && !Array.isArray(parsed)
    ? (parsed as Record<string, unknown>)
    : {};
}

function extractToolCall(payload: RealtimeEventPayload): RealtimeToolCall | null {
  if (payload.type === "response.function_call_arguments.done") {
    if (!payload.call_id || !payload.name) {
      return null;
    }
    return {
      callId: payload.call_id,
      name: payload.name,
      argumentsValue: parseArguments(payload.arguments)
    };
  }

  if (payload.type === "response.output_item.done" && payload.item?.type === "function_call") {
    if (!payload.item.call_id || !payload.item.name) {
      return null;
    }
    return {
      callId: payload.item.call_id,
      name: payload.item.name,
      argumentsValue: parseArguments(payload.item.arguments)
    };
  }

  return null;
}

function sendToolOutput(dataChannel: RTCDataChannel, callId: string, output: unknown): void {
  dataChannel.send(
    JSON.stringify({
      type: "conversation.item.create",
      item: {
        type: "function_call_output",
        call_id: callId,
        output: JSON.stringify(output)
      }
    })
  );
  dataChannel.send(JSON.stringify({ type: "response.create" }));
}

export function useVoiceSession(): UseVoiceSessionResult {
  const [connectionState, setConnectionState] = useState<ConnectionState>("idle");
  const [isMuted, setIsMuted] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [transcriptEvents, setTranscriptEvents] = useState<TranscriptEvent[]>([]);
  const streamRef = useRef<MediaStream | null>(null);
  const peerConnectionRef = useRef<RTCPeerConnection | null>(null);
  const dataChannelRef = useRef<RTCDataChannel | null>(null);
  const audioElementRef = useRef<HTMLAudioElement | null>(null);

  const cleanup = useCallback(() => {
    dataChannelRef.current?.close();
    dataChannelRef.current = null;
    peerConnectionRef.current?.close();
    peerConnectionRef.current = null;
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    if (audioElementRef.current) {
      audioElementRef.current.srcObject = null;
      audioElementRef.current.remove();
      audioElementRef.current = null;
    }
  }, []);

  const endSession = useCallback(() => {
    cleanup();
    setConnectionState("idle");
    setTranscriptEvents((events) => appendEvent(events, "system", "Voice session ended."));
  }, [cleanup]);

  const startSession = useCallback(async () => {
    if (connectionState === "connecting" || connectionState === "connected") {
      return;
    }

    if (!navigator.mediaDevices?.getUserMedia || typeof RTCPeerConnection === "undefined") {
      setConnectionState("error");
      setErrorMessage("This browser does not support realtime voice sessions.");
      return;
    }

    cleanup();
    setErrorMessage(null);
    setConnectionState("requesting-microphone");

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      setConnectionState("connecting");

      const peerConnection = new RTCPeerConnection();
      peerConnectionRef.current = peerConnection;

      stream.getAudioTracks().forEach((track) => {
        peerConnection.addTrack(track, stream);
      });

      const audioElement = document.createElement("audio");
      audioElement.autoplay = true;
      audioElementRef.current = audioElement;
      peerConnection.ontrack = (event) => {
        audioElement.srcObject = event.streams[0] ?? null;
      };

      const dataChannel = peerConnection.createDataChannel("oai-events");
      dataChannelRef.current = dataChannel;
      dataChannel.onmessage = (event: MessageEvent<string>) => {
        void (async () => {
          try {
            const payload = JSON.parse(event.data) as RealtimeEventPayload;
            const toolCall = extractToolCall(payload);
            if (toolCall) {
              setTranscriptEvents((events) =>
                appendEvent(events, "system", `Running tool: ${toolCall.name}.`)
              );
              try {
                const result = await executeToolCall(toolCall.name, toolCall.argumentsValue);
                sendToolOutput(dataChannel, toolCall.callId, result);
              } catch (toolError) {
                sendToolOutput(dataChannel, toolCall.callId, {
                  ok: false,
                  error: "tool_bridge_unavailable",
                  message:
                    toolError instanceof Error
                      ? toolError.message
                      : "The scheduling system could not complete the request.",
                  receptionist_guidance:
                    "Do not say a human is being connected. Apologize briefly, say the " +
                    "scheduling system is unavailable, and offer to collect callback details."
                });
              }
              return;
            }

            const text = payload.transcript ?? payload.text;
            if (text) {
              setTranscriptEvents((events) => appendEvent(events, "assistant", text));
            }
          } catch {
            setTranscriptEvents((events) => appendEvent(events, "system", event.data));
          }
        })();
      };

      const offer = await peerConnection.createOffer();
      await peerConnection.setLocalDescription(offer);
      if (!offer.sdp) {
        throw new Error("Browser did not create a valid session offer.");
      }

      const session = await createRealtimeSession(offer.sdp);
      await peerConnection.setRemoteDescription({ type: "answer", sdp: session.sdp });
      setConnectionState("connected");
      setTranscriptEvents((events) => appendEvent(events, "system", "Voice session connected."));
    } catch (error) {
      cleanup();
      setConnectionState("error");
      setErrorMessage(error instanceof Error ? error.message : "Voice session failed.");
    }
  }, [cleanup, connectionState]);

  const retrySession = useCallback(async () => {
    cleanup();
    setConnectionState("idle");
    await startSession();
  }, [cleanup, startSession]);

  const toggleMute = useCallback(() => {
    const nextMuted = !isMuted;
    streamRef.current?.getAudioTracks().forEach((track) => {
      track.enabled = !nextMuted;
    });
    setIsMuted(nextMuted);
  }, [isMuted]);

  useEffect(() => cleanup, [cleanup]);

  return {
    connectionState,
    isMuted,
    errorMessage,
    transcriptEvents,
    startSession,
    endSession,
    retrySession,
    toggleMute
  };
}