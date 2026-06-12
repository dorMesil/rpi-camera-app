import { useEffect, useState } from "react";
import { getJson, postJson } from "../api";
import {
  CAMERA_SECTIONS,
  FIELD_HELP,
  SELECT_FIELDS,
  coerceConfigForApi,
  mergeConfigFromApi,
  optionLabel,
  titleCaseKey,
} from "../cameraConfigMeta";

type ConfigResponse = { config: Record<string, unknown> };

export function CameraConfig() {
  const [cfg, setCfg] = useState<Record<string, string | number | null> | null>(null);
  const [sectionId, setSectionId] = useState(CAMERA_SECTIONS[0].id);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getJson<ConfigResponse>("/api/config")
      .then((r) => setCfg(mergeConfigFromApi(r.config)))
      .catch((e: Error) => setMsg(e.message));
  }, []);

  if (!cfg) {
    return <p className="text-slate-400 text-sm">{msg || "Loading camera config…"}</p>;
  }

  const section = CAMERA_SECTIONS.find((s) => s.id === sectionId) ?? CAMERA_SECTIONS[0];

  function choicesFor(key: string): string[] {
    const preset = SELECT_FIELDS[key];
    const current = cfg[key];
    const curS = current === null || current === undefined ? "" : String(current);
    if (!preset) return [];
    const set = new Set(preset);
    if (curS !== "" && !set.has(curS)) {
      return [curS, ...preset];
    }
    return [...preset];
  }

  return (
    <div className="space-y-3">
      <p className="text-slate-400 text-sm">{section.description}</p>
      <nav className="flex flex-wrap gap-1 text-xs border-b border-slate-800 pb-2">
        {CAMERA_SECTIONS.map((s) => (
          <button
            key={s.id}
            type="button"
            className={`rounded px-2 py-1 ${sectionId === s.id ? "bg-slate-800 text-white" : "text-slate-400 hover:text-slate-200"}`}
            onClick={() => setSectionId(s.id)}
          >
            {s.label}
          </button>
        ))}
      </nav>
      <div className="space-y-3 max-h-[min(60vh,28rem)] overflow-y-auto pr-1">
        <h3 className="text-sm font-medium text-slate-200">{section.title}</h3>
        {section.fields.map((key) => {
          const choices = choicesFor(key);
          const help = FIELD_HELP[key];
          return (
            <div key={key} className="space-y-1">
              <label className="block text-xs font-medium text-slate-400" htmlFor={`cfg-${key}`}>
                {titleCaseKey(key)}
              </label>
              {choices.length > 0 ? (
                <select
                  id={`cfg-${key}`}
                  className="w-full rounded bg-slate-900 border border-slate-700 px-2 py-1.5 text-sm"
                  value={cfg[key] === null || cfg[key] === undefined ? "" : String(cfg[key])}
                  onChange={(e) => {
                    const v = e.target.value;
                    setCfg((c) => (c ? { ...c, [key]: v === "" ? null : v } : c));
                  }}
                >
                  {choices.map((ch) => (
                    <option key={ch === "" ? "__empty" : ch} value={ch}>
                      {optionLabel(key, ch)}
                    </option>
                  ))}
                </select>
              ) : (
                <input
                  id={`cfg-${key}`}
                  className="w-full rounded bg-slate-900 border border-slate-700 px-2 py-1.5 text-sm font-mono"
                  value={cfg[key] === null || cfg[key] === undefined ? "" : String(cfg[key])}
                  onChange={(e) => setCfg((c) => (c ? { ...c, [key]: e.target.value } : c))}
                />
              )}
              {help ? <p className="text-[11px] text-slate-500 leading-snug">{help}</p> : null}
            </div>
          );
        })}
      </div>
      <button
        type="button"
        disabled={busy}
        className="rounded-lg bg-emerald-700 hover:bg-emerald-600 px-4 py-2 text-sm disabled:opacity-50"
        onClick={async () => {
          setBusy(true);
          setMsg("");
          try {
            const payload = coerceConfigForApi(cfg);
            await postJson("/api/config", { config: payload });
            setMsg("Saved. Stream will reconnect.");
            window.dispatchEvent(new Event("rpi-camera-config-saved"));
          } catch (e) {
            setMsg((e as Error).message);
          } finally {
            setBusy(false);
          }
        }}
      >
        {busy ? "Applying…" : "Apply"}
      </button>
      {msg ? <p className="text-sm text-amber-300">{msg}</p> : null}
    </div>
  );
}
