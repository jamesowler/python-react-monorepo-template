import { useEffect, useState } from "react";

import { fetchHealth, type HealthResponse } from "./api/client";

export function App() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    fetchHealth()
      .then((data) => {
        if (!cancelled) setHealth(data);
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to reach backend");
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <main className="mx-auto max-w-2xl px-6 py-12 text-slate-900 dark:text-slate-100">
      <h1 className="text-3xl font-semibold tracking-tight">__PROJECT_TITLE__</h1>
      <p className="mt-2 text-slate-600 dark:text-slate-400">__PROJECT_DESCRIPTION__</p>

      <section className="mt-8 rounded-xl border border-slate-200 p-5 dark:border-slate-800">
        <h2 className="text-base font-medium">Backend Health</h2>
        {error ? (
          <p className="mt-3 text-sm text-red-600 dark:text-red-400">{error}</p>
        ) : health ? (
          <dl className="mt-4 grid grid-cols-2 gap-4">
            <div>
              <dt className="text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
                API
              </dt>
              <dd className="mt-1 font-semibold">{health.status}</dd>
            </div>
            <div>
              <dt className="text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Database
              </dt>
              <dd className="mt-1 font-semibold">{health.database}</dd>
            </div>
          </dl>
        ) : (
          <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">Checking backend...</p>
        )}
      </section>
    </main>
  );
}
