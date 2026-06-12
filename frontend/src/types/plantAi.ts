/** Row from `GET /api/plant-ai/history`. */
export type PlantAIRunRow = {
  run_id: string;
  status: string;
  trigger?: string;
  started_at?: string;
  finished_at?: string;
  summary?: string;
  has_snapshot?: boolean;
};

/** Payload from `GET /api/plant-ai/history/:runId` (partial). */
export type PlantAIRunDetail = {
  run_id: string;
  status: string;
  trigger?: string;
  started_at?: string;
  finished_at?: string;
  summary?: string;
  error?: string | null;
  has_snapshot?: boolean;
  report_md?: string;
  report?: { report_text?: string };
  artifacts?: { name: string; size_bytes: number }[];
};
