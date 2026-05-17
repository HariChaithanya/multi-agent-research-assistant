import { useState } from "react";
import ReactMarkdown from "react-markdown";
import type { ResearchResponse } from "../types";

type TabId = "report" | "plan" | "summaries" | "critique";

interface ResearchResultsProps {
  result: ResearchResponse | null;
  error: string | null;
}

export function ResearchResults({ result, error }: ResearchResultsProps) {
  const [tab, setTab] = useState<TabId>("report");

  if (error) {
    return (
      <section className="card">
        <div className="error-banner" role="alert">
          {error}
        </div>
      </section>
    );
  }

  if (!result) {
    return (
      <section className="card">
        <h2>Results</h2>
        <p className="results-empty">
          Submit a research topic to run the multi-agent pipeline. The planner,
          searcher, summarizer, critic, and writer agents will collaborate and
          return a structured technical report.
        </p>
      </section>
    );
  }

  const tabs: { id: TabId; label: string }[] = [
    { id: "report", label: "Report" },
    { id: "plan", label: "Plan" },
    { id: "summaries", label: "Summaries" },
    { id: "critique", label: "Critique" },
  ];

  return (
    <section className="card">
      <h2>Results</h2>

      <div className="meta-grid">
        <div className="meta-item">
          <span>Sources</span>
          <strong>{result.source_count}</strong>
        </div>
        <div className="meta-item">
          <span>Retries</span>
          <strong>{result.retry_count}</strong>
        </div>
        <div className="meta-item">
          <span>Plan tasks</span>
          <strong>{result.plan.length}</strong>
        </div>
      </div>

      <div className="tabs" role="tablist">
        {tabs.map((item) => (
          <button
            key={item.id}
            type="button"
            role="tab"
            aria-selected={tab === item.id}
            className={`tab ${tab === item.id ? "active" : ""}`}
            onClick={() => setTab(item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="panel" role="tabpanel">
        {tab === "report" && (
          <article className="report-markdown">
            <ReactMarkdown>{result.final_report}</ReactMarkdown>
          </article>
        )}
        {tab === "plan" && (
          <ol>
            {result.plan.map((task) => (
              <li key={task}>{task}</li>
            ))}
          </ol>
        )}
        {tab === "summaries" &&
          result.summaries.map((summary, index) => (
            <pre key={index} className="summary-block">
              {summary}
            </pre>
          ))}
        {tab === "critique" && <pre className="summary-block">{result.critique}</pre>}
      </div>
    </section>
  );
}
