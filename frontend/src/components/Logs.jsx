import { useEffect, useMemo, useState } from "react";
import { useApi } from "../hooks/useApi.js";
import { mockLogs } from "../lib/mock.js";
import Panel from "./Panel.jsx";

const TONE = { INFO: "text-muted", WARN: "text-warn", ERROR: "text-bad" };
const field = "rounded-md border border-line bg-panel px-3 py-1.5 text-sm";

export default function Logs({ onState }) {
  const [level, setLevel] = useState("");
  const [text, setText] = useState("");
  const [search, setSearch] = useState("");

  useEffect(() => {
    const timer = setTimeout(() => setSearch(text.trim()), 300);
    return () => clearTimeout(timer);
  }, [text]);

  const demo = useMemo(
    () => mockLogs.filter((l) => (!level || l.level === level) && l.message.toLowerCase().includes(search.toLowerCase())),
    [level, search],
  );
  const params = new URLSearchParams({ limit: 100 });
  if (level) params.set("level", level);
  if (search) params.set("q", search);
  const logs = useApi(`/api/logs?${params}`, demo);

  useEffect(() => onState(logs.state), [logs.state, onState]);

  const note = logs.state === "mock" ? "Demo data" : "Seeded demo entries, plus alert rule events";
  return (
    <Panel
      id="logs"
      title="Logs"
      note={note}
      actions={
        <div className="flex flex-wrap gap-2">
          <select aria-label="Log level" value={level} onChange={(e) => setLevel(e.target.value)} className={field}>
            <option value="">All levels</option>
            {Object.keys(TONE).map((l) => <option key={l}>{l}</option>)}
          </select>
          <input type="search" aria-label="Search log messages" placeholder="Search messages" maxLength={100} value={text} onChange={(e) => setText(e.target.value)} className={field} />
        </div>
      }
    >
      <div tabIndex={0} className="max-h-96 overflow-auto">
        <table className="w-full min-w-xl text-left text-sm">
          <thead className="sticky top-0 bg-panel text-muted">
            <tr>{["Time", "Level", "Service", "Message"].map((h) => <th key={h} className="px-4 py-2 font-medium">{h}</th>)}</tr>
          </thead>
          <tbody>
            {logs.data?.map((l) => (
              <tr key={l.id} className="border-t border-line">
                <td className="px-4 py-1.5 whitespace-nowrap tabular-nums">{new Date(l.created_at).toLocaleTimeString()}</td>
                <td className={`px-4 py-1.5 font-semibold ${TONE[l.level]}`}>{l.level}</td>
                <td className="px-4 py-1.5 whitespace-nowrap">{l.service}</td>
                <td className="px-4 py-1.5">{l.message}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {logs.data?.length === 0 && <p className="p-4 text-muted">No entries match. Clear the search or choose all levels.</p>}
      </div>
    </Panel>
  );
}
