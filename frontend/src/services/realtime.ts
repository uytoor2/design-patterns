export type RealtimeEvent = {
  type: string;
  payload: unknown;
};

// Stub for Phase 11: Phase 12 replaces this no-op with the live dashboard WebSocket connection.
export function subscribeRealtime(
  _onEvent: (event: RealtimeEvent) => void
): () => void {
  return () => {
    // No-op unsubscribe
  };
}