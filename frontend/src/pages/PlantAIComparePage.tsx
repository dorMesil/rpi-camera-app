import { Link, useSearchParams } from "react-router-dom";

/**
 * Placeholder for side-by-side comparison of two runs (images + LLM text).
 * Pass run ids as query params: `?left=<run_id>&right=<run_id>`.
 */
export function PlantAIComparePage() {
  const [params] = useSearchParams();
  const left = params.get("left") ?? "";
  const right = params.get("right") ?? "";

  return (
    <div className="max-w-3xl mx-auto space-y-4">
      <Link to="/plant-ai/results" className="text-emerald-400 hover:underline text-sm">
        ← Plant AI results
      </Link>
      <h2 className="text-lg font-semibold text-slate-100">Compare runs</h2>
      <p className="text-slate-400 text-sm">
        Pick two runs from{" "}
        <Link to="/plant-ai/results" className="text-emerald-400 hover:underline">
          history
        </Link>{" "}
        and open this page with{" "}
        <span className="font-mono text-slate-300">{"?left=…&right=…"}</span> in the URL, or
        use <span className="text-slate-300">Use in compare</span> on a detail page and add a second id. Full
        side-by-side snapshots and reports will ship in a follow-up.
      </p>
      {(left || right) && (
        <div className="rounded-lg border border-slate-800 p-3 text-sm font-mono text-slate-400 break-all space-y-1">
          {left ? <p>left={left}</p> : <p className="text-slate-600">left=(not set)</p>}
          {right ? <p>right={right}</p> : <p className="text-slate-600">right=(not set)</p>}
        </div>
      )}
    </div>
  );
}
