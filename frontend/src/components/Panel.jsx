export default function Panel({ id, title, note, actions, children }) {
  return (
    <section id={id}>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-semibold">{title}</h2>
          <p className="text-sm text-muted">{note}</p>
        </div>
        {actions}
      </div>
      <div className="mt-3 rounded-lg border border-line bg-panel">{children}</div>
    </section>
  );
}
