const STATUS = {
  healthy: ["Healthy", "border-t-ok", "text-ok"],
  degraded: ["Degraded", "border-t-warn", "text-warn"],
  down: ["Down", "border-t-bad", "text-bad"],
};

export default function ServiceCard({ service }) {
  const [label, border, text] = STATUS[service.status];
  return (
    <article className={`rounded-lg border border-t-4 border-line bg-panel p-4 ${border}`}>
      <div className="flex items-baseline justify-between gap-2">
        <h3 className="font-semibold break-all">{service.name}</h3>
        <span className={`text-sm font-semibold ${text}`}>{label}</span>
      </div>
      <dl className="mt-4 flex justify-between text-sm">
        <div>
          <dt className="text-muted">Uptime</dt>
          <dd className="font-medium tabular-nums">{service.uptime_percent.toFixed(2)}%</dd>
        </div>
        <div className="text-right">
          <dt className="text-muted">Latency</dt>
          <dd className="font-medium tabular-nums">
            {service.status === "down" ? "No response" : `${Math.round(service.latency_ms)} ms`}
          </dd>
        </div>
      </dl>
    </article>
  );
}
