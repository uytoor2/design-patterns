export type HealthResponse = {
  status: string;
  db: "ok" | "fail";
};

export type SensorDto = {
  id: string;
  device_type: string;
  display_name: string | null;
  default_config: Record<string, unknown>;
};

export type SensorType = "moisture" | "light";

export type DeviceFamily = "simulation" | "edge";

export type DeviceDto = {
  id: string;
  device_type: string;
  role: "sensor" | "actuator";
  device_family: DeviceFamily;
  display_name: string;
  default_config: Record<string, unknown>;
  location_id?: string | null;
  zone_id?: string | null;
  state?: string;
  allowed_commands?: string[];
  sampling_interval_seconds?: number;
  tracking_enabled?: boolean;
};

export type ReadingDto = {
  device_id: string;
  value: number;
  unit: string;
  source: string;
  recorded_at: string;
};

export type ActuatorExecutionLogDto = {
  id: string;
  device_id: string;
  success: boolean;
  policy_applied: string[];
  message: string | null;
  created_at: string;
};

export type CommandLogDto = {
  id: string;
  command_type: string;
  device_id: string;
  payload: Record<string, unknown>;
  status: "success" | "failed" | "rejected";
  error_message: string | null;
  created_at: string;
};

export type AlertDto = {
  id: string;
  location_id: string | null;
  zone_id: string | null;
  device_id: string | null;
  severity: "info" | "warning" | "critical";
  message: string;
  event_type: string;
  status: "active" | "resolved";
  created_at: string;
};

export type SamplingConfigDto = {
  sampling_interval_seconds: number;
  tracking_enabled: boolean;
};

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

// --- Health ---

export function fetchHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/api/health");
}

// --- Sensors & Readings ---

export function fetchSensors(): Promise<SensorDto[]> {
  return request<SensorDto[]>("/api/sensors");
}

export function createSensor(
  type: SensorType,
  displayName?: string,
): Promise<SensorDto> {
  return request<SensorDto>("/api/sensors", {
    method: "POST",
    body: JSON.stringify({
      type,
      display_name: displayName || null,
    }),
  });
}

export function triggerSensorRead(sensorId: string): Promise<ReadingDto> {
  return request<ReadingDto>(`/api/sensors/${sensorId}/read`, {
    method: "POST",
  });
}

export function fetchSensorReadings(
  sensorId: string,
  limit = 20,
): Promise<ReadingDto[]> {
  return request<ReadingDto[]>(`/api/sensors/${sensorId}/readings?limit=${limit}`);
}

// --- Devices & Sampling (Phase 8 & Phase 12) ---

export function fetchDevices(params?: {
  family?: string;
  role?: string;
}): Promise<DeviceDto[]> {
  const query = new URLSearchParams();
  if (params?.family) query.set("family", params.family);
  if (params?.role) query.set("role", params.role);
  const qs = query.toString();
  return request<DeviceDto[]>(`/api/devices${qs ? `?${qs}` : ""}`);
}

export function transitionActuatorState(
  deviceId: string,
  target: string,
): Promise<{ device_id: string; state: string; allowed_commands: string[] }> {
  return request(`/api/devices/${deviceId}/transition`, {
    method: "POST",
    body: JSON.stringify({ target }),
  });
}

export function fetchDeviceSampling(
  deviceId: string,
): Promise<SamplingConfigDto> {
  return request<SamplingConfigDto>(`/api/devices/${deviceId}/sampling`);
}

export function postDeviceReading(
  deviceId: string,
  value: number,
  unit: string,
): Promise<ReadingDto> {
  return request<ReadingDto>(`/api/devices/${deviceId}/readings`, {
    method: "POST",
    body: JSON.stringify({ value, unit }),
  });
}

// --- Actuator Executions (Phase 9) ---

export function fetchActuatorExecutions(
  limit = 20,
): Promise<ActuatorExecutionLogDto[]> {
  return request<ActuatorExecutionLogDto[]>(
    `/api/actuators/executions?limit=${limit}`,
  );
}

// --- Commands (Phase 10) ---

export function submitCommand(
  commandType: string,
  deviceId: string,
  payload: Record<string, unknown> = {},
): Promise<CommandLogDto> {
  return request<CommandLogDto>("/api/commands", {
    method: "POST",
    body: JSON.stringify({
      command_type: commandType,
      device_id: deviceId,
      payload,
    }),
  });
}

export function fetchCommandHistory(limit = 50): Promise<CommandLogDto[]> {
  return request<CommandLogDto[]>(`/api/commands?limit=${limit}`);
}

// --- Alerts (Phase 11 & 12) ---

export function fetchAlerts(params?: {
  status?: "active" | "resolved" | "all";
  location_id?: string;
  zone_id?: string;
  since?: string;
  limit?: number;
}): Promise<AlertDto[]> {
  const query = new URLSearchParams();
  if (params?.status) query.set("status", params.status);
  if (params?.location_id) query.set("location_id", params.location_id);
  if (params?.zone_id) query.set("zone_id", params.zone_id);
  if (params?.since) query.set("since", params.since);
  if (params?.limit) query.set("limit", String(params.limit));
  const qs = query.toString();
  return request<AlertDto[]>(`/api/alerts${qs ? `?${qs}` : ""}`);
}