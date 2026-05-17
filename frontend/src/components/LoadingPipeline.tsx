const STEPS = [
  "Planner",
  "Searcher",
  "Summarizer",
  "Critic",
  "Writer",
] as const;

interface LoadingPipelineProps {
  activeIndex: number;
}

export function LoadingPipeline({ activeIndex }: LoadingPipelineProps) {
  return (
    <div className="pipeline" aria-label="Research pipeline progress">
      {STEPS.map((step, index) => {
        const done = index < activeIndex;
        const active = index === activeIndex;
        const className = [
          "pipeline-step",
          done ? "done" : "",
          active ? "active" : "",
        ]
          .filter(Boolean)
          .join(" ");

        return (
          <div key={step} className={className}>
            <span className="step-icon">{done ? "✓" : index + 1}</span>
            <span>{step} agent{active ? "…" : ""}</span>
          </div>
        );
      })}
    </div>
  );
}
