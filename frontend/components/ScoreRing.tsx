interface Props {
  score: number;
  label: string;
}

export function scoreColor(score: number): string {
  if (score >= 75) return "var(--good)";
  if (score >= 50) return "var(--warn)";
  return "var(--bad)";
}

export default function ScoreRing({ score, label }: Props) {
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - Math.min(Math.max(score, 0), 100) / 100);

  return (
    <div className="ring" role="img" aria-label={`Match score ${score} out of 100: ${label}`}>
      <svg viewBox="0 0 140 140" width="140" height="140">
        <circle cx="70" cy="70" r={radius} className="ring-track" />
        <circle
          cx="70"
          cy="70"
          r={radius}
          className="ring-value"
          stroke={scoreColor(score)}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform="rotate(-90 70 70)"
        />
      </svg>
      <div className="ring-label">
        <strong>{score}</strong>
        <span>{label}</span>
      </div>
    </div>
  );
}
