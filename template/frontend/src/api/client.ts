import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

export type HealthResponse = components["schemas"]["HealthResponse"];

export const api = createClient<paths>({
  baseUrl: window.location.origin,
  fetch: (request) => fetch(request),
});

export async function fetchHealth(signal?: AbortSignal): Promise<HealthResponse> {
  const { data, error, response } = await api.GET("/api/v1/health", { signal });
  if (data?.status === "ok" && data.database === "ok") return data;
  if (response.status === 503 && error?.status === "degraded" && error.database === "error") {
    return error;
  }
  throw new Error(`Unexpected health response (${response.status})`);
}
