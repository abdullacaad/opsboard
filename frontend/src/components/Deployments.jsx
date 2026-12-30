import { timeAgo } from "../lib/format.js";
import Panel from "./Panel.jsx";

const STATUS = {
  success: ["Succeeded", "bg-ok", "text-ok"],
  failed: ["Failed", "bg-bad", "text-bad"],
  rolled_back: ["Rolled back", "bg-warn", "text-warn"],
};

export default function Deployments({ deployments, demo }) {
  return (
    <Panel id="deployments" title="Deployments" note={demo ? "Demo data" : "Simulated deployment history"}>
      <ol className="p-4">
        {deployments?.map((d) => {
          const [label, dot, text] = STATUS[d.status];
          return (
            <li key={d.id} className="relative border-l-2 border-line pb-5 pl-5 last:pb-0">
              <span aria-hidden="true" className={`absolute top-1.5 -left-[7px] size-3 rounded-full ${dot}`} />
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="font-medium">{d.service} {d.version}</p>
                <span className={`rounded-full border border-current px-2 text-xs font-semibold ${text}`}>{label}</span>
              </div>
              <p className="text-sm text-muted">{timeAgo(d.deployed_at)}, took {d.duration_seconds} s</p>
            </li>
          );
        })}
        {deployments?.length === 0 && <li className="text-muted">No deployments yet.</li>}
      </ol>
    </Panel>
  );
}
