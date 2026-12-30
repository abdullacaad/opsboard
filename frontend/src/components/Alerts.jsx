import { timeAgo } from "../lib/format.js";
import { SOURCES } from "../lib/sources.js";
import Panel from "./Panel.jsx";

const TONE = { critical: "text-bad", warning: "text-warn", info: "text-accent" };
const BAR = { critical: "border-l-bad", warning: "border-l-warn", info: "border-l-accent", resolved: "border-l-line" };

export default function Alerts({ alerts, rules }) {
  const firing = alerts?.filter((a) => a.status === "firing").length;
  return (
    <Panel id="alerts" title="Alerts" note={alerts ? `${firing} firing` : "Loading"}>
      <ul className="max-h-80 overflow-y-auto">
        {alerts?.map((a) => (
          <li key={a.id} className={`flex flex-wrap justify-between gap-2 border-b border-l-4 border-b-line px-4 py-3 ${TONE[a.severity]} ${BAR[a.status === "firing" ? a.severity : "resolved"]}`}>
            <div className="text-ink">
              <p className="font-medium">{a.message}</p>
              <p className="text-sm text-muted">{a.service}, {timeAgo(a.created_at)}. {SOURCES[a.source]}</p>
            </div>
            <p className="text-sm font-semibold capitalize">{a.severity}, {a.status}</p>
          </li>
        ))}
        {alerts?.length === 0 && <li className="p-4 text-muted">No alerts.</li>}
      </ul>
      {rules && (
        <details className="p-4 text-sm">
          <summary className="cursor-pointer font-medium">Alert rules</summary>
          <ul className="mt-2 space-y-1 text-muted">
            {rules.map((r) => <li key={r.metric}>{r.message} ({r.severity}, {r.source} data)</li>)}
          </ul>
          <p className="mt-2 text-muted">A rule fires or resolves after 3 samples in a row. Other alerts are seeded demo data.</p>
        </details>
      )}
    </Panel>
  );
}
