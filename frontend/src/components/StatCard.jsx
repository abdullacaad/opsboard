import { SOURCES } from "../lib/sources.js";

export default function StatCard({ label, metric }) {
  return (
    <div className="bg-panel p-4">
      <p className="text-sm text-muted">{label}</p>
      <p className="mt-1 font-display text-3xl font-bold tabular-nums">
        {metric ? Math.round(metric.current * 10) / 10 : "–"}
        <span className="ml-1 text-base font-semibold text-muted">{metric?.unit}</span>
      </p>
      <p className={`mt-1 text-xs ${metric?.source === "real" ? "text-accent" : "text-muted"}`}>
        {metric ? SOURCES[metric.source] : "Loading"}
      </p>
    </div>
  );
}
