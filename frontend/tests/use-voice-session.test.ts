import { act, renderHook } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { useVoiceSession } from "../hooks/use-voice-session";

const originalMediaDevices = navigator.mediaDevices;
const originalPeerConnection = globalThis.RTCPeerConnection;

describe("useVoiceSession", () => {
  it("reports unsupported browser APIs safely", async () => {
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: undefined
    });
    Object.defineProperty(globalThis, "RTCPeerConnection", {
      configurable: true,
      value: undefined
    });

    const { result } = renderHook(() => useVoiceSession());

    await act(async () => {
      await result.current.startSession();
    });

    expect(result.current.connectionState).toBe("error");
    expect(result.current.errorMessage).toBe("This browser does not support realtime voice sessions.");

    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: originalMediaDevices
    });
    Object.defineProperty(globalThis, "RTCPeerConnection", {
      configurable: true,
      value: originalPeerConnection
    });
  });

  it("cleans up media tracks when ending a session", async () => {
    const stop = vi.fn();
    const track = { enabled: true, stop } as unknown as MediaStreamTrack;
    const stream = { getAudioTracks: () => [track], getTracks: () => [track] } as unknown as MediaStream;

    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: { getUserMedia: vi.fn().mockResolvedValue(stream) }
    });

    class FakePeerConnection {
      ontrack: ((event: RTCTrackEvent) => void) | null = null;
      addTrack = vi.fn();
      close = vi.fn();
      createDataChannel = vi.fn(() => ({ close: vi.fn(), onmessage: null }));
      createOffer = vi.fn().mockResolvedValue({ type: "offer", sdp: "v=0\r\n" });
      setLocalDescription = vi.fn().mockResolvedValue(undefined);
      setRemoteDescription = vi.fn().mockResolvedValue(undefined);
    }

    Object.defineProperty(globalThis, "RTCPeerConnection", {
      configurable: true,
      value: FakePeerConnection
    });
    globalThis.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ call_id: "call_test", sdp: "v=0\r\n", provider: "openai_realtime" })
    }) as unknown as typeof fetch;

    const { result } = renderHook(() => useVoiceSession());

    await act(async () => {
      await result.current.startSession();
    });
    act(() => {
      result.current.endSession();
    });

    expect(stop).toHaveBeenCalled();
    expect(result.current.connectionState).toBe("idle");
  });
});