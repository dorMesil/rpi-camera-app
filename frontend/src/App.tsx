import { useState } from "react";
import { NavLink, Outlet, Route, Routes } from "react-router-dom";
import { StreamView } from "./components/StreamView";
import { CameraConfig } from "./components/CameraConfig";
import { PlantAIPanel } from "./components/PlantAIPanel";
import { PlantAIResultsPage } from "./pages/PlantAIResultsPage";
import { PlantAIResultDetailPage } from "./pages/PlantAIResultDetailPage";
import { PlantAIComparePage } from "./pages/PlantAIComparePage";

type Tab = "stream" | "camera" | "plant";

function navClass({ isActive }: { isActive: boolean }) {
  return `rounded px-2 py-1 text-sm ${isActive ? "bg-slate-800 text-white" : "text-slate-400 hover:text-slate-200"}`;
}

function AppShell() {
  const [open, setOpen] = useState(false);
  const [tab, setTab] = useState<Tab>("stream");

  return (
    <div className="min-h-screen flex flex-col">
      <header className="flex flex-wrap items-center justify-between gap-2 px-4 py-3 border-b border-slate-800">
        <div className="flex flex-wrap items-center gap-3 min-w-0">
          <h1 className="text-lg font-semibold tracking-tight shrink-0">Camera</h1>
          <nav className="flex flex-wrap items-center gap-1" aria-label="Primary">
            <NavLink to="/" end className={navClass}>
              Live
            </NavLink>
            <NavLink to="/plant-ai/results" className={navClass}>
              Plant AI results
            </NavLink>
            <NavLink to="/plant-ai/compare" className={navClass}>
              Compare
            </NavLink>
          </nav>
        </div>
        <button
          type="button"
          aria-label="Open settings"
          className="rounded-lg border border-slate-700 px-3 py-1.5 text-sm hover:bg-slate-800 shrink-0"
          onClick={() => setOpen(true)}
        >
          Settings
        </button>
      </header>
      <main className="flex-1 p-4">
        <Outlet />
      </main>

      <div
        className={`fixed inset-0 z-40 bg-black/60 transition ${open ? "opacity-100 pointer-events-auto" : "opacity-0 pointer-events-none"}`}
        aria-hidden={!open}
        onClick={() => setOpen(false)}
      />
      <aside
        className={`fixed top-0 right-0 z-50 h-full w-full max-w-md bg-[#0f1117] border-l border-slate-800 shadow-xl transform transition-transform ${
          open ? "translate-x-0" : "translate-x-full"
        }`}
        aria-hidden={!open}
      >
        <div className="flex flex-col h-full">
          <div className="flex items-center justify-between p-3 border-b border-slate-800">
            <span className="font-medium">Settings</span>
            <button type="button" className="text-slate-400 px-2" onClick={() => setOpen(false)}>
              Close
            </button>
          </div>
          <nav className="flex gap-1 p-2 border-b border-slate-800 text-sm">
            {(
              [
                ["stream", "Stream"],
                ["camera", "Capture"],
                ["plant", "Plant AI"],
              ] as const
            ).map(([id, label]) => (
              <button
                key={id}
                type="button"
                className={`rounded px-2 py-1 ${tab === id ? "bg-slate-800 text-white" : "text-slate-400"}`}
                onClick={() => setTab(id)}
              >
                {label}
              </button>
            ))}
          </nav>
          <div className="flex-1 overflow-y-auto p-4">
            {tab === "stream" ? (
              <p className="text-slate-400 text-sm">Live preview is on the main screen.</p>
            ) : null}
            {tab === "camera" ? <CameraConfig /> : null}
            {tab === "plant" ? <PlantAIPanel /> : null}
          </div>
        </div>
      </aside>
    </div>
  );
}

function HomePage() {
  return <StreamView />;
}

export default function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/plant-ai/results" element={<PlantAIResultsPage />} />
        <Route path="/plant-ai/results/:runId" element={<PlantAIResultDetailPage />} />
        <Route path="/plant-ai/compare" element={<PlantAIComparePage />} />
      </Route>
    </Routes>
  );
}
