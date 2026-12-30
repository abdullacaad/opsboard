import { useEffect, useState } from "react";

/** Polls an endpoint. state: "loading" | "live" | "stale" (old data) | "mock". */
export function useApi(path, fallback, interval = 5000) {
  const [result, setResult] = useState({ data: null, state: "loading" });

  useEffect(() => {
    let timer;
    const controller = new AbortController();

    async function load() {
      const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(4000)]);
      try {
        const res = await fetch(path, { signal });
        if (!res.ok) throw new Error(res.statusText);
        const data = await res.json();
        setResult({ data, state: "live", path });
      } catch {
        if (controller.signal.aborted) return;
        setResult((prev) =>
          prev.path === path && prev.state !== "mock"
            ? { ...prev, state: "stale" }
            : { data: fallback, state: "mock", path },
        );
      }
      if (!controller.signal.aborted) timer = setTimeout(load, interval);
    }

    load();
    return () => {
      controller.abort();
      clearTimeout(timer);
    };
  }, [path, fallback, interval]);

  return result;
}
