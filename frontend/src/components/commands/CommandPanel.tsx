import { useEffect, useState } from "react";
import { fetchDevices, submitCommand, type DeviceDto } from "../../services/api";

export function CommandPanel() {
  const [actuators, setActuators] = useState<DeviceDto[]>([]);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  useEffect(() => {
    fetchDevices({ role: "actuator" })
      .then(setActuators)
      .catch(() => {});
  }, []);

  async function handleRun(deviceId: string, commandType: string) {
    try {
      const res = await submitCommand(commandType, deviceId);
      setStatusMsg(`Command ${res.command_type}: ${res.status}`);
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : "Command failed");
    }
  }

  return (
    <section id="controls" className="rounded-lg border bg-white p-4">
      <h2 className="mb-2 text-lg font-semibold">Controls</h2>
      {statusMsg && (
        <p className="mb-2 text-xs font-medium text-emerald-700">{statusMsg}</p>
      )}
      {actuators.length === 0 ? (
        <p className="text-sm text-slate-600">No actuators found.</p>
      ) : (
        <ul className="space-y-2">
          {actuators.map((dev) => (
            <li
              key={dev.id}
              className="flex items-center justify-between rounded border bg-slate-50 px-3 py-2 text-sm"
            >
              <span>{dev.display_name || dev.device_type}</span>
              <button
                type="button"
                onClick={() => void handleRun(dev.id, "turn_on")}
                className="rounded bg-emerald-600 px-2.5 py-1 text-xs font-medium text-white hover:bg-emerald-700"
              >
                Turn on
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}