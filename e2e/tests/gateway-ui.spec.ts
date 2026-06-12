import { expect, test } from "@playwright/test";

test.describe("Gateway + Plant AI UI", () => {
  test("loads shell and stream image receives MJPEG frames", async ({ page, request }) => {
    // HEAD only — do not GET /video_feed (multipart body never ends).
    const head = await request.head("/video_feed", { timeout: 30_000 });
    expect(head.status(), "gateway → Pi /video_feed (HEAD)").toBe(200);

    await page.goto("/");
    await expect(page.getByRole("heading", { name: "Camera" })).toBeVisible();

    // `alt` is stable across builds; `data-testid` requires a rebuilt Plant AI image.
    const stream = page.getByRole("img", { name: "Live stream" });
    await expect(stream).toBeVisible();

    await expect
      .poll(
        async () => stream.evaluate((el: HTMLImageElement) => el.naturalWidth),
        { timeout: 90_000, intervals: [500, 1000, 2000] },
      )
      .toBeGreaterThan(0);
  });

  test("Plant AI results route serves SPA shell", async ({ page }) => {
    await page.goto("/plant-ai/results");
    await expect(page.getByRole("heading", { name: "Plant AI results" })).toBeVisible();
  });
});
