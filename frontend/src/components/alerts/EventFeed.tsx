import { useCallback, useEffect, useState } from "react";
import { fetchAlerts, type AlertDto } from "../../services/api";
import {
  subscribeConnectionStatus,
  subscribeRealtime,
  type ConnectionStatus,
} from "../../services/realtime";

export function EventFeed() {
  const [alerts, setAlerts] = useState<AlertDto[]>([]);
  const [wsStatus, setWsStatus] = useState<ConnectionStatus>("connecting");

  const loadAlerts = useCallback(async () => {
    try {
      const data = await fetchAlerts({ status: "active", limit: 20 });
      setAlerts(data);
    } catch {
      // Ignore fetch errors during polling
    }
  }, []);

  useEffect(() => {
    void loadAlerts();
  }, [loadAlerts]);

  useEffect(() => {
    const unsubStatus = subscribeConnectionStatus(setWsStatus);
    const unsubEvents = subscribeRealtime((event) => {
      if (event.type === "alert.created" && event.payload?.id) {
        const incoming = event.payload as AlertDto;
        setAlerts((prev) => {
          if (prev.some((a) => a.id === incoming.id)) return prev;
          return [incoming, ...prev];
        });
      }
    });
    return () => {
      unsubStatus();
      unsubEvents();
    };
  }, []);

  // Fallback poll only when WebSocket is not connected
  useEffect(() => {
    if (wsStatus === "connected") return;
    const timer = window.setInterval(() => {
      void loadAlerts();
    }, 5000);
    return () => window.clearInterval(timer);
  }, [wsStatus, loadAlerts]);

  return (
    <section id="events" className="rounded-lg border bg-white p-4">
      <h2 className="mb-2 text-lg font-semibold">Events</h2>
      {alerts.length === 0 ? (
        <p className="text-sm text-slate-600">No active alerts.</p>
      ) : (
        <ul className="space-y-2">
          {alerts.map((alert) => (
            <li
              key={alert.id}
              className="rounded border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-slate-800"
            >
              <span className="font-semibold uppercase text-amber-800">
                [{alert.severity}]
              </span>{" "}
              {alert.message}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}