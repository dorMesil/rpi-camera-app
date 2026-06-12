import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getJson, postJson } from "../api";

type PaiCfg = {
  enabled: boolean;
  daily_run_time: string;
  model: string;
  ollama_url: string;
  prompt_template_version: string;
};

const MODEL_OPTIONS = ["llava:7b", "ALIENTELLIGENCE/plantdoctor", "gemma4:e2b", "gemma3:1b", "gemma3:4b"] as const;

export function PlantAIPanel() {
  const [cfg, setCfg] = useState<PaiCfg | null>(null);
  const [status, setStatus] = useState("");
  const [running, setRunning] = useState(false);

  const loadConfig = () => {
    getJson<{ config: PaiCfg }>("/api/plant-ai/config").then((r) => setCfg(r.config));
  };

  useEffect(() => {
    loadConfig();
  }, []);

  if (!cfg) return <p className="text-slate-400 text-sm">Loading Plant AI…</p>;

  return (
    <div className="space-y-4">
      <p className="text-slate-400 text-sm">
        <Link to="/plant-ai/results" className="text-emerald-400 hover:underline">
          Open full Plant AI history
        </Link>{" "}
        to review past runs, photos, and reports.
      </p>
      <div className="grid gap-2 text-sm">
        <label className="flex gap-2 items-center">
          <span className="w-32 text-slate-400">Enabled</span>
          <select
            className="rounded bg-slate-900 border border-slate-700 px-2 py-1"
            value={cfg.enabled ? "true" : "false"}
            onChange={(e) => setCfg({ ...cfg, enabled: e.target.value === "true" })}
          >
            <option value="false">false</option>
            <option value="true">true</option>
          </select>
        </label>
        <label className="flex gap-2 items-center">
          <span className="w-32 text-slate-400">Daily time</span>
          <input
            className="rounded bg-slate-900 border border-slate-700 px-2 py-1"
            value={cfg.daily_run_time}
            onChange={(e) => setCfg({ ...cfg, daily_run_time: e.target.value })}
          />
        </label>
        <label className="flex gap-2 items-center">
          <span className="w-32 text-slate-400">Model</span>
          <select
            className="flex-1 rounded bg-slate-900 border border-slate-700 px-2 py-1"
            value={cfg.model}
            onChange={(e) => setCfg({ ...cfg, model: e.target.value })}
          >
            {MODEL_OPTIONS.map((model) => (
              <option key={model} value={model}>
                {model}
              </option>
            ))}
          </select>
        </label>
        <label className="flex gap-2 items-center">
          <span className="w-32 text-slate-400">Ollama URL</span>
          <input
            className="flex-1 rounded bg-slate-900 border border-slate-700 px-2 py-1"
            value={cfg.ollama_url}
            onChange={(e) => setCfg({ ...cfg, ollama_url: e.target.value })}
          />
        </label>
      </div>
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          className="rounded-lg bg-slate-700 px-3 py-1.5 text-sm"
          onClick={async () => {
            setStatus("");
            try {
              await postJson("/api/plant-ai/config", { config: cfg });
              setStatus("Config saved.");
            } catch (e) {
              setStatus((e as Error).message);
            }
          }}
        >
          Save config
        </button>
        <button
          type="button"
          disabled={running}
          className="rounded-lg bg-emerald-700 px-3 py-1.5 text-sm disabled:opacity-50"
          onClick={async () => {
            setRunning(true);
            setStatus("");
            try {
              const r = await fetch("/api/plant-ai/run", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: "{}",
              });
              const data = (await r.json()) as Record<string, unknown>;
              setStatus(JSON.stringify(data, null, 2));
              loadConfig();
            } catch (e) {
              setStatus((e as Error).message);
            } finally {
              setRunning(false);
            }
          }}
        >
          {running ? "Running…" : "Run now"}
        </button>
      </div>
      {status ? <p className="text-sm text-amber-200">{status}</p> : null}
    </div>
  );
}
