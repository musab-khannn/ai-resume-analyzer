"use client";

import { useState } from "react";
import Results from "@/components/Results";
import { analyzeResume, type MatchResult } from "@/lib/api";

const ACCEPT = ".pdf,.docx,.txt";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<MatchResult | null>(null);

  const canSubmit = !!file && jobDescription.trim().length > 30 && !loading;

  async function onSubmit(event: React.FormEvent) {
    event.preventDefault();
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      setResult(await analyzeResume(file, jobDescription));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <section className="hero">
        <h1>Will your resume pass the screen?</h1>
        <p>Upload your resume and paste a job description to get a match score and missing skills.</p>
      </section>

      <form className="card form" onSubmit={onSubmit}>
        <label className="dropzone">
          <input
            type="file"
            accept={ACCEPT}
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
          {file ? <strong>{file.name}</strong> : <span>Choose your resume (PDF, DOCX or TXT)</span>}
        </label>

        <label className="field">
          <span>Job description</span>
          <textarea
            rows={8}
            placeholder="Paste the full job description here…"
            value={jobDescription}
            onChange={(e) => setJobDescription(e.target.value)}
          />
        </label>

        <button className="btn" type="submit" disabled={!canSubmit}>
          {loading ? "Analyzing…" : "Analyze resume"}
        </button>
        {error && <p className="error" role="alert">{error}</p>}
      </form>

      {loading && (
        <div className="card skeleton" aria-busy="true">
          <div className="skeleton-ring" />
          <div className="skeleton-lines"><span /><span /><span /></div>
        </div>
      )}
      {result && !loading && <Results result={result} />}
    </>
  );
}
