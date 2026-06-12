import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getJson } from "../api";
import type { PlantAIRunRow } from "../types/plantAi";

function formatWhen(iso?: string): string {
  if (!iso) return "—";
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString();
}

function truncate(s: string, max: number): string {
  if (s.length <= max) return s;
  return s.slice(0, max).trimEnd() + "…";
}

export function PlantAIResultsPage() {
  const [runs, setRuns] = useState<PlantAIRunRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const load = useCallback(() => {
    setError(null);
    setLoading(true);
    getJson<{ runs: PlantAIRunRow[] }>("/api/plant-ai/history")
      .then((r) => setRuns(r.runs))
      .catch((e: Error) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <div className="max-w-5xl mx-auto space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-lg font-semibold text-slate-100">Plant AI results</h2>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            className="rounded-lg border border-slate-600 px-3 py-1.5 text-sm hover:bg-slate-800"
            onClick={load}
            disabled={loading}
          >
            {loading ? "Refreshing…" : "Refresh"}
          </button>
          <Link
            to="/plant-ai/compare"
            className="rounded-lg border border-slate-600 px-3 py-1.5 text-sm hover:bg-slate-800 inline-block"
          >
            Compare runs
          </Link>
        </div>
      </div>
      <p className="text-slate-400 text-sm">
        Open a run to see the snapshot image and full report. Use{" "}
        <span className="text-slate-300">Compare runs</span> to contrast two results (layout coming soon).
      </p>

      {error ? (
        <p className="text-amber-300 text-sm" role="alert">
          {error}
        </p>
      ) : null}

      {loading && runs.length === 0 ? (
        <p className="text-slate-400 text-sm">Loading history…</p>
      ) : null}

      {!loading && runs.length === 0 && !error ? (
        <p className="text-slate-400 text-sm">No runs yet. Trigger one from Settings → Plant AI → Run now.</p>
      ) : null}

      {runs.length > 0 ? (
        <div className="rounded-xl border border-slate-800 overflow-hidden">
          <table className="w-full text-sm text-left">
            <thead className="bg-slate-900/80 text-slate-400 border-b border-slate-800">
              <tr>
                <th scope="col" className="px-3 py-2 font-medium">
                  Started
                </th>
                <th scope="col" className="px-3 py-2 font-medium">
                  Status
                </th>
                <th scope="col" className="px-3 py-2 font-medium hidden sm:table-cell">
                  Trigger
                </th>
                <th scope="col" className="px-3 py-2 font-medium">
                  Summary
                </th>
                <th scope="col" className="px-3 py-2 font-medium w-24">
                  Photo
                </th>
                <th scope="col" className="px-3 py-2 font-medium w-28">
                  <span className="sr-only">Actions</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {runs.map((r) => (
                <tr
                  key={r.run_id}
                  className="border-b border-slate-800/80 hover:bg-slate-800/40 cursor-pointer"
                  tabIndex={0}
                  onClick={() => navigate(`/plant-ai/results/${encodeURIComponent(r.run_id)}`)}
                  onKeyDown={(ev) => {
                    if (ev.key === "Enter" || ev.key === " ") {
                      ev.preventDefault();
                      navigate(`/plant-ai/results/${encodeURIComponent(r.run_id)}`);
                    }
                  }}
                >
                  <td className="px-3 py-2 font-mono text-xs text-slate-300 whitespace-nowrap">
                    {formatWhen(r.started_at)}
                  </td>
                  <td className="px-3 py-2 text-slate-200">{r.status}</td>
                  <td className="px-3 py-2 text-slate-400 hidden sm:table-cell">{r.trigger ?? "—"}</td>
                  <td className="px-3 py-2 text-slate-400 max-w-[min(28rem,40vw)]">
                    {truncate(r.summary ?? "", 160) || "—"}
                  </td>
                  <td className="px-3 py-2 text-slate-500">{r.has_snapshot ? "Yes" : "—"}</td>
                  <td className="px-3 py-2">
                    <Link
                      to={`/plant-ai/results/${encodeURIComponent(r.run_id)}`}
                      className="text-emerald-400 hover:underline"
                      onClick={(e) => e.stopPropagation()}
                    >
                      View
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </div>
  );
}
