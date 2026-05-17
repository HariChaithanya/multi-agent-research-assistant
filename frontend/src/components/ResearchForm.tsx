import { FormEvent } from "react";
import { LoadingPipeline } from "./LoadingPipeline";

interface ResearchFormProps {
  topic: string;
  loading: boolean;
  pipelineStep: number;
  onTopicChange: (value: string) => void;
  onSubmit: () => void;
  onClear: () => void;
}

export function ResearchForm({
  topic,
  loading,
  pipelineStep,
  onTopicChange,
  onSubmit,
  onClear,
}: ResearchFormProps) {
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit();
  };

  return (
    <section className="card form">
      <h2>Research topic</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="topic">What should the agents investigate?</label>
        <textarea
          id="topic"
          value={topic}
          onChange={(event) => onTopicChange(event.target.value)}
          placeholder="e.g. LangGraph multi-agent orchestration patterns"
          disabled={loading}
          minLength={3}
          required
        />
        <div className="form-actions">
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? "Researching…" : "Run research"}
          </button>
          <button
            type="button"
            className="btn btn-ghost"
            onClick={onClear}
            disabled={loading}
          >
            Clear
          </button>
        </div>
        {loading && <LoadingPipeline activeIndex={pipelineStep} />}
      </form>
    </section>
  );
}
