import { useEffect, useState } from "react";
import { Outlet, Link } from "react-router-dom";
import { HealthStatus } from "./HealthStatus";
import {
  subscribeConnectionStatus,
  type ConnectionStatus,
} from "../services/realtime";

export function AppLayout() {
  const [wsStatus, setWsStatus] = useState<ConnectionStatus>("connecting");

  useEffect(() => {
    return subscribeConnectionStatus(setWsStatus);
  }, []);

  const badgeStyle =
    wsStatus === "connected"
      ? "border-emerald-300 bg-emerald-50 text-emerald-700"
      : wsStatus === "connecting"
        ? "border-amber-300 bg-amber-50 text-amber-700"
        : "border-red-300 bg-red-50 text-red-700";

  const dotStyle =
    wsStatus === "connected"
      ? "bg-emerald-500"
      : wsStatus === "connecting"
        ? "bg-amber-500 animate-pulse"
        : "bg-red-500";

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <div className="flex items-center gap-4">
            <h1 className="text-lg font-bold text-emerald-600">
              Smart Greenhouse
            </h1>
            <nav className="flex items-center gap-3 text-sm">
              <Link className="text-slate-600 hover:text-slate-900" to="/">
                Home
              </Link>
              <Link className="text-slate-600 hover:text-slate-900" to="/dashboard">
                Dashboard
              </Link>
            </nav>
          </div>
          <div className="flex items-center gap-3">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${badgeStyle}`}
            >
              <span className={`h-2 w-2 rounded-full ${dotStyle}`} />
              WS: {wsStatus}
            </span>
            <HealthStatus />
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6">
        <Outlet />
      </main>
    </div>
  );
}