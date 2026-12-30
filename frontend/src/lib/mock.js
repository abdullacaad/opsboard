// Shown only when the API cannot be reached; the UI labels it as demo data.
const service = (id, name, status, uptime_percent, latency_ms) =>
  ({ id, name, status, uptime_percent, latency_ms, source: "simulated" });

export const mockServices = [
  service(1, "api-gateway", "healthy", 99.98, 42),
  service(2, "auth-service", "healthy", 99.95, 61),
  service(3, "payments", "degraded", 98.7, 410),
  service(4, "search", "healthy", 99.9, 88),
  service(5, "worker", "down", 95.2, 0),
];

const WAVES = {
  cpu: ["%", 34, 12],
  memory: ["%", 58, 3],
  request_rate: ["req/s", 120, 35],
  error_rate: ["%", 1.2, 0.8],
  latency: ["ms", 180, 45],
};

export function mockMetrics(minutes) {
  const now = Date.now();
  return Object.fromEntries(
    Object.entries(WAVES).map(([name, [unit, base, amplitude]]) => {
      const history = Array.from({ length: 60 }, (_, i) => ({
        timestamp: new Date(now - (59 - i) * minutes * 1000).toISOString(),
        value: Math.round((base + amplitude * Math.sin(i / 6)) * 100) / 100,
      }));
      return [name, { unit, source: "demo", current: history.at(-1).value, history }];
    }),
  );
}

const ago = (minutes) => new Date(Date.now() - minutes * 60000).toISOString();
const demo = (rows) => rows.map((row, id) => ({ id, ...row, source: "demo" }));

export const mockAlerts = demo([
  { service: "worker", severity: "critical", status: "firing", message: "No heartbeat for 5 minutes", created_at: ago(6) },
  { service: "search", severity: "info", status: "resolved", message: "Index rebuild finished", created_at: ago(180) },
]);

export const mockDeployments = demo([
  { service: "payments", version: "v2.4.1", status: "success", duration_seconds: 94, deployed_at: ago(25) },
  { service: "worker", version: "v1.9.0", status: "failed", duration_seconds: 141, deployed_at: ago(40) },
  { service: "search", version: "v1.4.0", status: "rolled_back", duration_seconds: 203, deployed_at: ago(1500) },
]);

export const mockLogs = demo([
  { service: "worker", level: "ERROR", message: "Connection to queue refused", created_at: ago(1) },
  { service: "payments", level: "WARN", message: "Upstream response slow", created_at: ago(2) },
  { service: "auth-service", level: "INFO", message: "Token issued", created_at: ago(3) },
]);
