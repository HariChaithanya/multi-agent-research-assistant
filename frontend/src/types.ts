export interface HealthResponse {
  status: string;
  model: string;
  checkpointer: string;
}

export interface ResearchRequest {
  topic: string;
  thread_id?: string;
}

export interface ResearchResponse {
  topic: string;
  plan: string[];
  summaries: string[];
  critique: string;
  final_report: string;
  retry_count: number;
  source_count: number;
}

export type ResearchStatus = "idle" | "loading" | "success" | "error";
