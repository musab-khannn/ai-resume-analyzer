import type { Advice } from "@/lib/api";

const PRIORITY_ORDER = { high: 0, medium: 1, low: 2 } as const;

export default function Suggestions({ advice }: { advice: Advice }) {
  const sorted = [...advice.suggestions].sort(
    (a, b) => (PRIORITY_ORDER[a.priority] ?? 1) - (PRIORITY_ORDER[b.priority] ?? 1),
  );

  return (
    <div className="card">
      <div className="suggestions-head">
        <h3>💡 How to improve</h3>
        <span className="badge">{advice.source === "llm" ? "AI suggestions" : "Rule-based tips"}</span>
      </div>
      <ol className="suggestions">
        {sorted.map((tip, index) => (
          <li key={`${tip.title}-${index}`}>
            <div className="tip-title">
              <span className={`dot dot-${tip.priority}`} aria-label={`${tip.priority} priority`} />
              <strong>{tip.title}</strong>
            </div>
            <p>{tip.detail}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
