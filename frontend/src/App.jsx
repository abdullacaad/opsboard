import Alerts from "./components/Alerts.jsx";
import Deployments from "./components/Deployments.jsx";
import Logs from "./components/Logs.jsx";
import ServiceCard from "./components/ServiceCard.jsx";
import Sidebar from "./components/Sidebar.jsx";
import StatCard from "./components/StatCard.jsx";
import Topbar from "./components/Topbar.jsx";
import { lazy, Suspense, useMemo, useState } from "react";
import { useApi } from "./hooks/useApi.js";
import { useTheme } from "./hooks/useTheme.js";
import { mockAlerts, mockDeployments, mockMetrics, mockServices } from "./lib/mock.js";

// Charting is the heaviest code, so it loads after the rest of the page.
const MetricsCharts = lazy(() => import("./components/MetricsCharts.jsx"));

const STATS = [
  ["cpu", "CPU"],
  ["memory", "Memory"],
  ["request_rate", "Request rate"],
  ["error_rate", "Error rate"],
  ["latency", "Latency"],
];

// The topbar reports the worse of the two feeds.
const PRIORITY = ["mock", "stale", "loading", "live"];

function headline(services) {
  if (!services) return "Checking services";
  const count = services.filter((s) => s.status !== "healthy").length;
  if (count === 0) return "All services are healthy";
  return `${count} of ${services.length} services need attention`;
}

export default function App() {
  const [theme, toggle] = useTheme();
  const services = useApi("/api/services", mockServices);
  const [minutes, setMinutes] = useState(5);
  const demo = useMemo(() => mockMetrics(minutes), [minutes]);
  const metrics = useApi(`/api/metrics?window=${minutes}`, demo);
  const alerts = useApi("/api/alerts", mockAlerts);
  const rules = useApi("/api/alert-rules", null, 60000);
  const deployments = useApi("/api/deployments", mockDeployments);
  const [logState, setLogState] = useState("loading");
  const feeds = [services.state, metrics.state, alerts.state, deployments.state, logState];
  const state = PRIORITY.find((s) => feeds.includes(s));

  return (
    <div className="min-h-screen lg:flex">
      <Sidebar />
      <div className="min-w-0 flex-1">
        <Topbar state={state} theme={theme} onToggle={toggle} />
        <main className="mx-auto max-w-7xl space-y-8 p-5">
          <section id="overview">
            <h1 className="font-display text-3xl font-bold">{headline(services.data)}</h1>
            <div className="mt-4 grid grid-cols-2 gap-px overflow-hidden rounded-lg border border-line bg-line md:grid-cols-5">
              {STATS.map(([key, label]) => (
                <div key={key} className="bg-panel last:col-span-2 md:last:col-span-1">
                  <StatCard label={label} metric={metrics.data?.[key]} />
                </div>
              ))}
            </div>
          </section>

          <section id="services">
            <h2 className="font-display text-xl font-semibold">Services</h2>
            <p className="text-sm text-muted">Simulated service data</p>
            <div className="mt-3 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
              {services.data?.map((s) => <ServiceCard key={s.id} service={s} />)}
            </div>
            {services.data?.length === 0 && <p className="text-muted">No services yet. Restart the API to seed demo data.</p>}
          </section>

          <Suspense fallback={<section id="metrics" className="min-h-96 text-muted">Loading charts</section>}>
            <MetricsCharts metrics={metrics.data} minutes={minutes} onMinutes={setMinutes} />
          </Suspense>
          <Alerts alerts={alerts.data} rules={rules.data} />
          <Deployments deployments={deployments.data} demo={deployments.state === "mock"} />
          <Logs onState={setLogState} />
        </main>
      </div>
    </div>
  );
}
