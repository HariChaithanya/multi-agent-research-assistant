interface StatusBadgeProps {
  label: string;
  variant: "ok" | "error" | "loading" | "neutral";
}

export function StatusBadge({ label, variant }: StatusBadgeProps) {
  return (
    <span className={`badge ${variant === "neutral" ? "" : variant}`}>
      {variant !== "neutral" && <span className="dot" aria-hidden />}
      {label}
    </span>
  );
}
