const STATES = {
  loading: ["Connecting to API", "bg-muted"],
  live: ["Live", "bg-ok"],
  stale: ["Update failed, showing last data", "bg-warn"],
  mock: ["API unreachable, showing demo data", "bg-bad"],
};

export default function Topbar({ state, theme, onToggle }) {
  const [label, dot] = STATES[state];
  return (
    <header className="sticky top-0 z-10 flex flex-wrap items-center justify-between gap-3 border-b border-line bg-panel px-5 py-3">
      <p role="status" className="flex items-center gap-2 text-sm">
        <span aria-hidden="true" className={`size-2.5 rounded-full ${dot}`} />
        {label}
      </p>
      <button type="button" onClick={onToggle} className="cursor-pointer rounded-md border border-line px-3 py-1.5 text-sm font-medium hover:border-accent">
        {theme === "dark" ? "Use light mode" : "Use dark mode"}
      </button>
    </header>
  );
}
