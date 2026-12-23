import type { MatchResult } from "@/lib/api";
import ScoreRing, { scoreColor } from "./ScoreRing";
import Suggestions from "./Suggestions";

const BREAKDOWN_LABELS: Record<keyof MatchResult["breakdown"], string> = {
  skills: "Skill coverage",
  similarity: "Keyword similarity",
  structure: "Resume structure",
};

function Chips({ items, tone }: { items: string[]; tone: "good" | "bad" | "neutral" }) {
  if (items.length === 0) return <p className="muted">None</p>;
  return (
    <ul className="chips">
      {items.map((item) => (
        <li key={item} className={`chip chip-${tone}`}>{item}</li>
      ))}
    </ul>
  );
}

export default function Results({ result }: { result: MatchResult }) {
  return (
    <section className="results">
      <div className="card summary">
        <ScoreRing score={result.score} label={result.verdict} />
        <div className="bars">
          {(Object.keys(BREAKDOWN_LABELS) as (keyof MatchResult["breakdown"])[]).map((key) => (
            <div key={key} className="bar">
              <div className="bar-head">
                <span>{BREAKDOWN_LABELS[key]}</span>
                <span>{result.breakdown[key]}%</span>
              </div>
              <div className="bar-track">
                <div
                  className="bar-fill"
                  style={{ width: `${result.breakdown[key]}%`, background: scoreColor(result.breakdown[key]) }}
                />
              </div>
            </div>
          ))}
          <p className="muted small">
            {result.word_count} words · {result.quantified_bullets} measurable achievements found
          </p>
        </div>
      </div>

      <Suggestions advice={result.advice} />

      <div className="grid">
        <div className="card">
          <h3>✅ Matched skills</h3>
          <Chips items={result.matched_skills} tone="good" />
        </div>
        <div className="card">
          <h3>❌ Missing skills</h3>
          <Chips items={result.missing_skills} tone="bad" />
        </div>
        <div className="card">
          <h3>➕ Other skills you have</h3>
          <Chips items={result.extra_skills} tone="neutral" />
        </div>
        <div className="card">
          <h3>🧱 Missing sections</h3>
          <Chips items={result.sections_missing} tone="bad" />
        </div>
      </div>
    </section>
  );
}
