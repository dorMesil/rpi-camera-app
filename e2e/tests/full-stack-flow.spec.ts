import { expect, test } from "@playwright/test";

/**
 * Split-stack E2E (run from host with Docker / Pi reachable):
 * - Pi: health + internal snapshot (JPEG)
 * - Ollama (host port): /api/tags lists the vision model
 * - Gateway: sync Plant AI `model` to E2E_OLLAMA_MODEL, POST /api/plant-ai/run → success
 * - Gateway UI: stream frame visible
 *
 * Env (see run-full-e2e.sh): PI_URL, OLLAMA_PUBLIC_URL, PLAYWRIGHT_BASE_URL, E2E_OLLAMA_MODEL,
 * INTERNAL_API_TOKEN, API_TOKEN
 */
const piUrl = (process.env.PI_URL || process.env.CAMERA_SERVICE_URL || "").replace(/\/$/, "");
const ollamaPublic = (process.env.OLLAMA_PUBLIC_URL || "http://127.0.0.1:11434").replace(/\/$/, "");
const e2eModel = (process.env.E2E_OLLAMA_MODEL || "llava:7b").trim();
const internalToken = (process.env.INTERNAL_API_TOKEN || "").trim();
const apiToken = (process.env.API_TOKEN || "").trim();

function apiAuth(): Record<string, string> {
  const h: Record<string, string> = {};
  if (apiToken) h.Authorization = `Bearer ${apiToken}`;
  return h;
}

function modelIsListed(names: string[], want: string): boolean {
  if (names.includes(want)) return true;
  const root = want.includes(":") ? want.split(":")[0]! : want;
  return names.some((n) => n === root || n.startsWith(`${root}:`));
}

test.describe.serial("Full split-stack flow", () => {
  test.beforeAll(() => {
    if (!piUrl) {
      throw new Error("Set PI_URL or CAMERA_SERVICE_URL for Pi checks");
    }
  });

  test("Pi camera health and snapshot JPEG", async ({ request }) => {
    const h = await request.get(`${piUrl}/health`, { timeout: 20_000 });
    expect(h.status(), "GET Pi /health").toBe(200);

    const headers: Record<string, string> = {};
    if (internalToken) headers.Authorization = `Bearer ${internalToken}`;
    // Snapshot can briefly return 503 while the camera serves MJPEG (exclusive access on Pi).
    let snap = await request.post(`${piUrl}/internal/snapshot`, { headers, timeout: 45_000 });
    for (let attempt = 1; attempt < 8 && snap.status() === 503; attempt++) {
      await new Promise((r) => setTimeout(r, 4000));
      snap = await request.post(`${piUrl}/internal/snapshot`, { headers, timeout: 45_000 });
    }
    expect(
      snap.status(),
      "POST Pi /internal/snapshot (retry if 503: stop other stream clients or wait)",
    ).toBe(200);
    const ct = (snap.headers()["content-type"] || "").toLowerCase();
    expect(ct, "snapshot content-type").toMatch(/jpeg|octet-stream|binary/);
    const body = await snap.body();
    expect(body.length, "snapshot bytes").toBeGreaterThan(2000);
  });

  test("Ollama lists vision model", async ({ request }) => {
    const r = await request.get(`${ollamaPublic}/api/tags`, { timeout: 20_000 });
    expect(r.status(), "GET Ollama /api/tags").toBe(200);
    const data = (await r.json()) as { models?: { name: string }[] };
    const names = (data.models || []).map((m) => m.name);
    expect(
      modelIsListed(names, e2eModel),
      `Ollama must have model "${e2eModel}". Got: ${names.join(", ") || "(none)"}. Run: docker exec plant-ollama ollama pull ${e2eModel}`,
    ).toBe(true);
  });

  test("Plant AI: set model, run pipeline, receive LLM response", async ({ request }) => {
    // Vision inference can be slow on CPU-only hosts.
    test.setTimeout(600_000);

    const cfg = await request.get("/api/plant-ai/config", { headers: apiAuth(), timeout: 20_000 });
    expect(cfg.status()).toBe(200);
    const current = (await cfg.json()) as { config: { ollama_url: string; [k: string]: unknown } };

    const patch = await request.post("/api/plant-ai/config", {
      headers: { ...apiAuth(), "content-type": "application/json" },
      data: JSON.stringify({
        config: {
          model: e2eModel,
          ollama_url: current.config.ollama_url,
        },
      }),
      timeout: 20_000,
    });
    expect(patch.status(), "POST /api/plant-ai/config").toBe(200);

    // 409 = "run already in progress" (e.g. prior client disconnected after gateway timeout while Ollama kept working).
    const runTimeoutMs = 540_000;
    const run = await request.post("/api/plant-ai/run", {
      headers: apiAuth(),
      timeout: runTimeoutMs,
    });
    const runBodyText = await run.text();
    expect(run.status(), `POST /api/plant-ai/run: ${runBodyText.slice(0, 800)}`).toBe(200);
    const body = JSON.parse(runBodyText) as {
      status: string;
      error?: string | null;
      summary?: string;
      run_id?: string;
    };
    expect(body.status, JSON.stringify(body)).toBe("success");
    expect((body.summary || "").length, "non-empty summary from model").toBeGreaterThan(20);
  });

  test("Web UI: gateway home + MJPEG stream dimensions", async ({ page, request }) => {
    const head = await request.head("/video_feed", { timeout: 30_000 });
    expect(head.status(), "HEAD /video_feed").toBe(200);

    await page.goto("/");
    await expect(page.getByRole("heading", { name: "Camera" })).toBeVisible();
    const stream = page.getByRole("img", { name: "Live stream" });
    await expect(stream).toBeVisible();
    await expect
      .poll(
        async () => stream.evaluate((el: HTMLImageElement) => el.naturalWidth),
        { timeout: 90_000, intervals: [500, 1000, 2000] },
      )
      .toBeGreaterThan(0);
  });
});
