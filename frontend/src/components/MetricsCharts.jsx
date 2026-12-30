import MetricChart from "./MetricChart.jsx";

const WINDOWS = [5, 15, 60];
const CHARTS = [
  {
    title: "CPU and memory",
    domain: [0, 100],
    className: "xl:col-span-3",
    series: [
      { key: "cpu", name: "CPU", color: "var(--accent)" },
      { key: "memory", name: "Memory", color: "var(--series)", dash: "6 3" },
    ],
  },
  { title: "Request rate", series: [{ key: "request_rate", name: "Requests", color: "var(--accent)" }] },
  { title: "Error rate", series: [{ key: "error_rate", name: "Errors", color: "var(--bad)" }] },
  { title: "Latency", series: [{ key: "latency", name: "Latency", color: "var(--series)" }] },
];

export default function MetricsCharts({ metrics, minutes, onMinutes }) {
  return (
    <section id="metrics">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h2 className="font-display text-xl font-semibold">Metrics</h2>
        <div role="group" aria-label="Time window" className="flex rounded-md border border-line bg-panel p-0.5">
          {WINDOWS.map((w) => (
            <button key={w} type="button" aria-pressed={w === minutes} onClick={() => onMinutes(w)} className="cursor-pointer rounded px-3 py-1 text-sm aria-pressed:bg-ink aria-pressed:text-bg">
              {w} min
            </button>
          ))}
        </div>
      </div>
      <p className="text-sm text-muted">CPU and memory history starts when the API starts.</p>
      <div className="mt-3 grid gap-3 xl:grid-cols-3">
        {metrics ? (
          CHARTS.map((chart) => <MetricChart key={chart.title} {...chart} metrics={metrics} minutes={minutes} />)
        ) : (
          <p className="text-muted">Loading charts</p>
        )}
      </div>
    </section>
  );
}
