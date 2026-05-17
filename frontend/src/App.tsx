import { useCallback, useEffect, useRef, useState } from "react";
import { fetchHealth, runResearch } from "./api/client";
import { ResearchForm } from "./components/ResearchForm";
import { ResearchResults } from "./components/ResearchResults";
import { StatusBadge } from "./components/StatusBadge";
import type { HealthResponse, ResearchResponse } from "./types";
import "./App.css";

const PIPELINE_STEPS = 5;
const STEP_INTERVAL_MS = 12_000;

export default function App() {
  const [topic, setTopic] = useState("");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [pipelineStep, setPipelineStep] = useState(0);
  const [result, setResult] = useState<ResearchResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const timerRef = useRef<number | null>(null);

  const loadHealth = useCallback(async () => {
    try {
      const data = await fetchHealth();
      setHealth(data);
      setHealthError(null);
    } catch (err) {
      setHealth(null);
      setHealthError(err instanceof Error ? err.message : "API unreachable");
    }
  }, []);

  useEffect(() => {
    void loadHealth();
  }, [loadHealth]);

  useEffect(() => {
    if (!loading) {
      if (timerRef.current !== null) {
        window.clearInterval(timerRef.current);
        timerRef.current = null;
      }
      return;
    }

    setPipelineStep(0);
    timerRef.current = window.setInterval(() => {
      setPipelineStep((prev) => Math.min(prev + 1, PIPELINE_STEPS - 1));
    }, STEP_INTERVAL_MS);

    return () => {
      if (timerRef.current !== null) {
        window.clearInterval(timerRef.current);
      }
    };
  }, [loading]);

  const handleSubmit = async () => {
    const trimmed = topic.trim();
    if (trimmed.length < 3) {
      setError("Topic must be at least 3 characters.");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await runResearch({ topic: trimmed });
      setResult(data);
      setPipelineStep(PIPELINE_STEPS - 1);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Research failed");
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setTopic("");
    setResult(null);
    setError(null);
    setPipelineStep(0);
  };

  const apiStatus = healthError
    ? { label: "API offline", variant: "error" as const }
    : loading
      ? { label: "Researching", variant: "loading" as const }
      : health
        ? { label: "API connected", variant: "ok" as const }
        : { label: "Checking API", variant: "loading" as const };

  return (
    <div className="app">
      <header className="header">
        <div>
          <h1>Multi-Agent Research Assistant</h1>
          <p>
            Planner, searcher, summarizer, critic, and writer agents collaborate
            to produce structured technical reports.
          </p>
        </div>
        <div className="status-row">
          <StatusBadge label={apiStatus.label} variant={apiStatus.variant} />
          {health && (
            <>
              <StatusBadge label={`Model: ${health.model}`} variant="neutral" />
              <StatusBadge
                label={`Checkpointer: ${health.checkpointer}`}
                variant="neutral"
              />
            </>
          )}
        </div>
      </header>

      <main className="layout">
        <ResearchForm
          topic={topic}
          loading={loading}
          pipelineStep={pipelineStep}
          onTopicChange={setTopic}
          onSubmit={() => void handleSubmit()}
          onClear={handleClear}
        />
        <ResearchResults result={result} error={error} />
      </main>
    </div>
  );
}
