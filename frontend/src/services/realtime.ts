export type RealtimeEvent = {
  type: string;
  payload: any;
};

export type ConnectionStatus = "connected" | "connecting" | "down";

type EventListener = (event: RealtimeEvent) => void;
type StatusListener = (status: ConnectionStatus) => void;

const eventListeners = new Set<EventListener>();
const statusListeners = new Set<StatusListener>();
let currentStatus: ConnectionStatus = "down";
let socket: WebSocket | null = null;
let reconnectTimer: number | null = null;

function setStatus(status: ConnectionStatus) {
  currentStatus = status;
  statusListeners.forEach((fn) => fn(status));
}

function getWsUrl(): string {
  const rawBase = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");

  if (rawBase.startsWith("http://") || rawBase.startsWith("https://")) {
    const wsBase = rawBase.replace(/^http/, "ws");
    return wsBase.endsWith("/api") ? `${wsBase}/ws` : `${wsBase}/api/ws`;
  }

  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  const pathBase = rawBase || "/api";
  return pathBase.endsWith("/api")
    ? `${proto}//${window.location.host}${pathBase}/ws`
    : `${proto}//${window.location.host}${pathBase}/api/ws`;
}

function ensureConnected() {
  if (
    socket &&
    (socket.readyState === WebSocket.OPEN ||
      socket.readyState === WebSocket.CONNECTING)
  ) {
    return;
  }

  setStatus("connecting");
  socket = new WebSocket(getWsUrl());

  socket.onopen = () => {
    setStatus("connected");
    if (reconnectTimer) {
      window.clearTimeout(reconnectTimer);
      reconnectTimer = null;
    }
  };

  socket.onmessage = (msg) => {
    try {
      const parsed: RealtimeEvent = JSON.parse(msg.data);
      eventListeners.forEach((fn) => fn(parsed));
    } catch {
      // Ignore malformed frame
    }
  };

  socket.onclose = () => {
    setStatus("down");
    socket = null;
    if (eventListeners.size > 0 && !reconnectTimer) {
      reconnectTimer = window.setTimeout(() => {
        reconnectTimer = null;
        ensureConnected();
      }, 3000);
    }
  };

  socket.onerror = () => {
    socket?.close();
  };
}

export function subscribeRealtime(onEvent: EventListener): () => void {
  eventListeners.add(onEvent);
  ensureConnected();

  return () => {
    eventListeners.delete(onEvent);
    if (eventListeners.size === 0 && socket) {
      socket.close();
      socket = null;
    }
  };
}

export function subscribeConnectionStatus(onStatus: StatusListener): () => void {
  statusListeners.add(onStatus);
  onStatus(currentStatus);
  ensureConnected();

  return () => {
    statusListeners.delete(onStatus);
  };
}