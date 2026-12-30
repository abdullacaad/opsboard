import { cleanup, fireEvent, render, renderHook, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import Logs from "../components/Logs.jsx";
import ServiceCard from "../components/ServiceCard.jsx";
import Topbar from "../components/Topbar.jsx";
import { useApi } from "../hooks/useApi.js";

const ok = (data) => Promise.resolve({ ok: true, json: () => Promise.resolve(data) });

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("useApi returns live data", async () => {
  vi.stubGlobal("fetch", () => ok([1]));
  const { result } = renderHook(() => useApi("/api/x", []));
  await waitFor(() => expect(result.current.state).toBe("live"));
  expect(result.current.data).toEqual([1]);
});

test("useApi falls back to demo data", async () => {
  const fallback = ["demo"];
  vi.stubGlobal("fetch", () => Promise.reject(new Error("offline")));
  const { result } = renderHook(() => useApi("/api/x", fallback));
  await waitFor(() => expect(result.current.state).toBe("mock"));
  expect(result.current.data).toBe(fallback);
});

test("a down service shows no latency", () => {
  const service = { name: "worker", status: "down", uptime_percent: 95.2, latency_ms: 0 };
  render(<ServiceCard service={service} />);
  expect(screen.getByText("Down")).toBeTruthy();
  expect(screen.getByText("No response")).toBeTruthy();
});

test("log filters are sent to the API", async () => {
  const fetch = vi.fn(() => ok([]));
  vi.stubGlobal("fetch", fetch);
  render(<Logs onState={() => {}} />);
  fireEvent.change(screen.getByLabelText("Log level"), { target: { value: "ERROR" } });
  fireEvent.change(screen.getByLabelText("Search log messages"), { target: { value: "queue" } });
  await waitFor(() =>
    expect(fetch.mock.calls.at(-1)[0]).toBe("/api/logs?limit=100&level=ERROR&q=queue"),
  );
});

test("topbar labels demo data and offers the other theme", () => {
  render(<Topbar state="mock" theme="dark" onToggle={() => {}} />);
  expect(screen.getByRole("status").textContent).toContain("demo data");
  expect(screen.getByRole("button").textContent).toBe("Use light mode");
});
