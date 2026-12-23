export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface Suggestion {
  title: string;
  detail: string;
  priority: "high" | "medium" | "low";
}

export interface Advice {
  source: "llm" | "rules";
  suggestions: Suggestion[];
}

export interface MatchResult {
  score: number;
  verdict: string;
  breakdown: { skills: number; similarity: number; structure: number };
  matched_skills: string[];
  missing_skills: string[];
  extra_skills: string[];
  sections_found: string[];
  sections_missing: string[];
  quantified_bullets: number;
  word_count: number;
  advice: Advice;
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    return typeof body.detail === "string" ? body.detail : `Request failed (${response.status})`;
  } catch {
    return `Request failed (${response.status})`;
  }
}

export async function analyzeResume(file: File, jobDescription: string): Promise<MatchResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("job_description", jobDescription);
  const response = await fetch(`${API_URL}/api/analyze`, { method: "POST", body: form });
  if (!response.ok) throw new Error(await errorMessage(response));
  return response.json();
}
