import { useEffect, useState } from "react";

const LINKS = [
  ["overview", "Overview"],
  ["services", "Services"],
  ["metrics", "Metrics"],
  ["alerts", "Alerts"],
  ["deployments", "Deployments"],
  ["logs", "Logs"],
];

function useActiveSection() {
  const [active, setActive] = useState("overview");
  useEffect(() => {
    function update() {
      const atEnd = window.innerHeight + window.scrollY >= document.body.scrollHeight - 2;
      const passed = LINKS.filter(([id]) => document.getElementById(id)?.getBoundingClientRect().top <= 160);
      setActive((atEnd && window.scrollY > 0 ? LINKS.at(-1) : passed.at(-1) ?? LINKS[0])[0]);
    }
    window.addEventListener("scroll", update, { passive: true });
    return () => window.removeEventListener("scroll", update);
  }, []);
  return active;
}

export default function Sidebar() {
  const active = useActiveSection();
  return (
    <aside className="bg-rail text-white lg:sticky lg:top-0 lg:h-screen lg:w-56 lg:shrink-0">
      <p className="px-5 pt-4 font-display text-2xl font-bold lg:pt-6">OpsBoard</p>
      <nav aria-label="Sections" className="flex gap-1 overflow-x-auto p-3 lg:mt-4 lg:flex-col">
        {LINKS.map(([id, label]) => (
          <a key={id} href={`#${id}`} aria-current={active === id ? "location" : undefined} className="aria-[current]:bg-white/15 aria-[current]:text-white rounded-md px-3 py-2 text-slate-300 hover:bg-white/10 hover:text-white">
            {label}
          </a>
        ))}
      </nav>
    </aside>
  );
}
