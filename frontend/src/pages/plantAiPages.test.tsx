import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { PlantAIResultsPage } from "./PlantAIResultsPage";
import { PlantAIResultDetailPage } from "./PlantAIResultDetailPage";
import { PlantAIComparePage } from "./PlantAIComparePage";

describe("PlantAIResultsPage", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn((input: RequestInfo | URL) => {
        const url = String(input);
        if (url.includes("/api/plant-ai/history") && !url.includes("/history/")) {
          return Promise.resolve({
            ok: true,
            json: () =>
              Promise.resolve({
                runs: [
                  {
                    run_id: "20260101-120000-abcd",
                    status: "success",
                    trigger: "manual",
                    started_at: "2026-01-01T12:00:00",
                    summary: "Plants look fine",
                    has_snapshot: true,
                  },
                ],
              }),
          } as Response);
        }
        return Promise.reject(new Error(`unexpected fetch: ${url}`));
      })
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows runs from history API", async () => {
    render(
      <MemoryRouter>
        <PlantAIResultsPage />
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText("Plants look fine")).toBeTruthy();
    });
    expect(screen.getByRole("heading", { name: /Plant AI results/i })).toBeTruthy();
    const view = screen.getByRole("link", { name: "View" }) as HTMLAnchorElement;
    expect(view.getAttribute("href")).toBe("/plant-ai/results/20260101-120000-abcd");
  });
});

describe("PlantAIResultDetailPage", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn((input: RequestInfo | URL) => {
        const url = String(input);
        if (url.includes("/api/plant-ai/history/20260101")) {
          return Promise.resolve({
            ok: true,
            json: () =>
              Promise.resolve({
                run_id: "20260101-120000-abcd",
                status: "success",
                has_snapshot: true,
                report_md: "## Hello\nok",
              }),
          } as Response);
        }
        return Promise.reject(new Error(`unexpected fetch: ${url}`));
      })
    );
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("loads detail for run id from route", async () => {
    render(
      <MemoryRouter initialEntries={["/plant-ai/results/20260101-120000-abcd"]}>
        <Routes>
          <Route path="/plant-ai/results/:runId" element={<PlantAIResultDetailPage />} />
        </Routes>
      </MemoryRouter>
    );
    await waitFor(() => {
      expect(screen.getByText(/## Hello\s*ok/s)).toBeTruthy();
    });
    const img = screen.getByRole("img", { name: /snapshot for run/i }) as HTMLImageElement;
    expect(img.getAttribute("src")).toBe("/api/plant-ai/history/20260101-120000-abcd/snapshot");
  });
});

describe("PlantAIComparePage", () => {
  it("shows placeholder copy", () => {
    render(
      <MemoryRouter>
        <PlantAIComparePage />
      </MemoryRouter>
    );
    expect(screen.getByRole("heading", { name: /Compare runs/i })).toBeTruthy();
    expect(screen.getByText(/side-by-side snapshots/i)).toBeTruthy();
  });
});
