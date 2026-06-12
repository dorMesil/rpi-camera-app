import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getJson } from "../api";
import type { PlantAIRunDetail } from "../types/plantAi";

function formatWhen(iso?: string): string {
  if (!iso) return "—";
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleString();
}

export function PlantAIResultDetailPage() {
  const { runId: runIdParam } = useParams<{ runId: string }>();
  const runId = runIdParam ? decodeURIComponent(runIdParam) : "";
  const [detail, setDetail] = useState<PlantAIRunDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [snapBroken, setSnapBroken] = useState(false);

  useEffect(() => {
    if (!runId) return;
    setError(null);
    setSnapBroken(false);
    getJson<PlantAIRunDetail>(`/api/plant-ai/history/${encodeURIComponent(runId)}`)
      .then(setDetail)
      .catch((e: Error) => {
        setDetail(null);
        setError(e.message);
      });
  }, [runId]);

  if (!runId) {
    return (
      <p className="text-slate-400 text-sm">
        Missing run id.{" "}
        <Link to="/plant-ai/results" className="text-emerald-400 hover:underline">
          Back to history
        </Link>
      </p>
    );
  }

  if (error) {
    return (
      <div className="max-w-3xl mx-auto space-y-3">
        <p className="text-amber-300 text-sm" role="alert">
          {error}
        </p>
        <Link to="/plant-ai/results" className="text-emerald-400 hover:underline text-sm">
          ← Back to history
        </Link>
      </div>
    );
  }

  if (!detail) {
    return <p className="text-slate-400 text-sm">Loading run…</p>;
  }

  const snapshotSrc = `/api/plant-ai/history/${encodeURIComponent(runId)}/snapshot`;
  const bodyText = detail.report_md ?? detail.report?.report_text ?? "";
  const compareHref = `/plant-ai/compare?left=${encodeURIComponent(runId)}`;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex flex-wrap items-center gap-3">
        <Link to="/plant-ai/results" className="text-emerald-400 hover:underline text-sm">
          ← Plant AI results
        </Link>
        <span className="text-slate-600">|</span>
        <Link to={compareHref} className="text-slate-400 hover:text-slate-200 text-sm">
          Use in compare
        </Link>
      </div>

      <div>
        <h2 className="text-base font-semibold text-slate-100 font-mono break-all">{detail.run_id}</h2>
        <dl className="mt-2 grid gap-1 text-sm sm:grid-cols-2 text-slate-400">
          <div>
            <dt className="inline text-slate-500">Status: </dt>
            <dd className="inline text-slate-200">{detail.status}</dd>
          </div>
          <div>
            <dt className="inline text-slate-500">Trigger: </dt>
            <dd className="inline text-slate-200">{detail.trigger ?? "—"}</dd>
          </div>
          <div>
            <dt className="inline text-slate-500">Started: </dt>
            <dd className="inline">{formatWhen(detail.started_at)}</dd>
          </div>
          <div>
            <dt className="inline text-slate-500">Finished: </dt>
            <dd className="inline">{formatWhen(detail.finished_at)}</dd>
          </div>
        </dl>
        {detail.error ? <p className="mt-2 text-amber-200 text-sm">Error: {String(detail.error)}</p> : null}
      </div>

      {detail.has_snapshot ? (
        <figure className="rounded-xl border border-slate-800 overflow-hidden bg-slate-950">
          {!snapBroken ? (
            <img
              src={snapshotSrc}
              alt={`Plant AI snapshot for run ${detail.run_id}`}
              className="w-full max-h-[min(70vh,720px)] object-contain mx-auto block"
              onError={() => setSnapBroken(true)}
            />
          ) : (
            <figcaption className="p-4 text-slate-400 text-sm">Snapshot could not be loaded.</figcaption>
          )}
        </figure>
      ) : (
        <p className="text-slate-500 text-sm">No snapshot for this run.</p>
      )}

      <section aria-labelledby="report-heading">
        <h3 id="report-heading" className="text-slate-300 text-sm font-medium mb-2">
          Report
        </h3>
        <div className="rounded-xl border border-slate-800 p-4 text-sm text-slate-200 max-h-[min(50vh,480px)] overflow-y-auto whitespace-pre-wrap bg-slate-950/50">
          {bodyText || <span className="text-slate-500">No report text.</span>}
        </div>
      </section>
    </div>
  );
}
