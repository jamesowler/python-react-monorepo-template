import { expect, test } from "@playwright/test";

test("nginx serves the app and proxies the health API", async ({ page, request }) => {
  const health = await request.get("/api/v1/health");
  expect(health.status()).toBe(200);
  expect(await health.json()).toEqual({ status: "ok", database: "ok" });

  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Backend Health", level: 2 })).toBeVisible();
  await expect(page.locator("dd")).toHaveText(["ok", "ok"]);
});
