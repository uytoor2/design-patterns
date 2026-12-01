import { SensorList } from "../features/sensors/SensorList";
import { CommandPanel } from "../components/commands/CommandPanel";
import { EventFeed } from "../components/alerts/EventFeed";

export function DashboardPage() {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <SensorList />

      <section id="config" className="rounded-lg border bg-white p-4">
        <h2 className="mb-2 text-lg font-semibold">Configuration</h2>
        <p className="text-sm text-slate-600">
          Placeholder for configuration UI.
        </p>
      </section>

      <section id="automation" className="rounded-lg border bg-white p-4">
        <h2 className="mb-2 text-lg font-semibold">Automation</h2>
        <p className="text-sm text-slate-600">
          Placeholder for automation rules.
        </p>
      </section>

      <section id="overview" className="rounded-lg border bg-white p-4">
        <h2 className="mb-2 text-lg font-semibold">Overview</h2>
        <p className="text-sm text-slate-600">
          Placeholder for overview data.
        </p>
      </section>

      <CommandPanel />

      <EventFeed />
    </div>
  );
}