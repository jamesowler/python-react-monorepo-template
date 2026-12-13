// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "./App";
import project from "./project.json";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

test("shows the project and loads the health endpoint", async () => {
  const request = vi.fn().mockResolvedValue(Response.json({ status: "ok", database: "ok" }));
  vi.stubGlobal("fetch", request);
  render(<App />);
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(project.title);
  expect(screen.getByText("Checking backend...")).toBeTruthy();
  expect(await screen.findAllByText("ok")).toHaveLength(2);
  expect(request.mock.calls[0][0].url).toBe(new URL("/api/v1/health", window.location.origin).href);
});

test("displays the database error from a degraded API", async () => {
  vi.stubGlobal("fetch", async () =>
    Response.json({ status: "degraded", database: "error" }, { status: 503 }),
  );
  render(<App />);
  expect(await screen.findByText("degraded")).toBeTruthy();
  expect(screen.getByText("error")).toBeTruthy();
});

test("handles an unreachable backend", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("offline")));
  render(<App />);
  expect((await screen.findByRole("alert")).textContent).toBe("Could not load backend health.");
});

test("rejects an empty response where the contract requires a body", async () => {
  vi.stubGlobal("fetch", async () => new Response(null, { status: 204 }));
  render(<App />);
  expect(await screen.findByRole("alert")).toBeTruthy();
});
