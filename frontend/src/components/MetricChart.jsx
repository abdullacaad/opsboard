import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { SOURCES } from "../lib/sources.js";

const clock = (ms) => new Date(ms).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
const exact = (ms) => new Date(ms).toLocaleTimeString();

/** series: [{ key, name, color, dash }]; all share one unit and timestamps. */
export default function MetricChart({ title, series, metrics, minutes, domain, className = "" }) {
  const first = metrics[series[0].key];
  const rows = first.history.map((point, i) => ({
    time: Date.parse(point.timestamp),
    ...Object.fromEntries(series.map((s) => [s.key, metrics[s.key].history[i]?.value])),
  }));
  const end = rows.at(-1).time;

  return (
    <figure className={`min-w-0 rounded-lg border border-line bg-panel p-4 ${className}`}>
      <figcaption className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="font-semibold">
          {title} <span className="font-normal text-muted">({first.unit})</span>
        </h3>
        <span className="text-xs text-muted">{SOURCES[first.source]}</span>
      </figcaption>
      <div className="mt-3 h-52">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={rows} margin={{ top: 4, right: 12, bottom: 0, left: -12 }}>
            <CartesianGrid stroke="var(--line)" vertical={false} />
            <XAxis dataKey="time" type="number" domain={[end - minutes * 60000, end]} allowDataOverflow tickFormatter={clock} tickCount={4} stroke="var(--muted)" fontSize={12} />
            <YAxis domain={domain} stroke="var(--muted)" fontSize={12} />
            <Tooltip
              labelFormatter={exact}
              formatter={(value) => `${value} ${first.unit}`}
              contentStyle={{ background: "var(--panel)", borderColor: "var(--line)", borderRadius: 6 }}
              labelStyle={{ color: "var(--ink)" }}
            />
            {series.length > 1 && <Legend />}
            {series.map((s) => (
              <Line key={s.key} dataKey={s.key} name={s.name} stroke={s.color} strokeDasharray={s.dash} strokeWidth={2} dot={rows.length < 2} isAnimationActive={false} />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </figure>
  );
}
