import React, { useEffect, useState } from "react";

interface AlertItem {
  id: string;
  location_id: string | null;
  zone_id: string | null;
  device_id: string | null;
  severity: "info" | "warning" | "critical";
  message: string;
  event_type: string;
  status: string;
  created_at: string;
}

interface EventFeedProps {
  locationId?: string;
  zoneId?: string;
}

export const EventFeed: React.FC<EventFeedProps> = ({ locationId, zoneId }) => {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);

  useEffect(() => {
    let active = true;

    const fetchAlerts = async () => {
      const params = new URLSearchParams({ status: "active", limit: "50" });
      if (locationId) params.set("location_id", locationId);
      if (zoneId) params.set("zone_id", zoneId);

      const res = await fetch(`/api/alerts?${params.toString()}`);
      if (res.ok && active) {
        const data = await res.json();
        setAlerts(data);
      }
    };

    fetchAlerts();
    const interval = setInterval(fetchAlerts, 5000);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [locationId, zoneId]);

  const badgeClass = (severity: string) => {
    if (severity === "critical") return "bg-red-100 text-red-800 border-red-300";
    if (severity === "warning") return "bg-amber-100 text-amber-800 border-amber-300";
    return "bg-slate-100 text-slate-800 border-slate-300";
  };

  return (
    <div id="events" className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-slate-900">Alerts &amp; Event Feed</h2>
        <span className="text-xs text-slate-500">Polling every 5s</span>
      </div>

      {alerts.length === 0 ? (
        <p className="rounded border border-dashed border-slate-200 p-6 text-center text-sm text-slate-500">
          No active alerts for the selected scope.
        </p>
      ) : (
        <ul className="space-y-2">
          {alerts.map((alert) => (
            <li
              key={alert.id}
              className="flex items-start justify-between rounded border border-slate-100 bg-slate-50 p-3"
            >
              <div>
                <div className="flex items-center gap-2">
                  <span
                    className={`rounded border px-2 py-0.5 text-xs font-medium uppercase ${badgeClass(
                      alert.severity
                    )}`}
                  >
                    {alert.severity}
                  </span>
                  <span className="font-mono text-xs text-slate-500">{alert.event_type}</span>
                </div>
                <p className="mt-1 text-sm font-medium text-slate-800">{alert.message}</p>
              </div>
              <span className="text-xs text-slate-400">
                {new Date(alert.created_at).toLocaleTimeString()}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
};