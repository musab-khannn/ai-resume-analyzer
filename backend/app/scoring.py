"""Resume vs. job-description match scoring.

Final score (0-100) blends three signals:
  * skill coverage   55%: share of JD skills that appear in the resume
  * text similarity  30%: TF-IDF cosine similarity of the two documents
  * resume structure 15%: presence of standard sections + measurable impact
"""

import re
from dataclasses import asdict, dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.skills import extract_skills

WEIGHTS = {"skills": 0.55, "similarity": 0.30, "structure": 0.15}

SECTIONS = {
    "Summary": ["summary", "objective", "profile", "about me"],
    "Experience": ["experience", "employment", "internship", "work history"],
    "Education": ["education", "academic", "qualification"],
    "Skills": ["skills", "technical skills", "tech stack"],
    "Projects": ["projects", "personal projects", "academic projects"],
}

METRIC_PATTERN = re.compile(r"\b\d+(\.\d+)?\s*(%|x|k|\+|users|ms|hrs?|hours|students|requests)", re.I)


@dataclass
class MatchResult:
    score: int
    verdict: str
    breakdown: dict[str, int]
    matched_skills: list[str]
    missing_skills: list[str]
    extra_skills: list[str]
    sections_found: list[str]
    sections_missing: list[str]
    quantified_bullets: int
    word_count: int

    def to_dict(self) -> dict:
        return asdict(self)


def text_similarity(resume: str, job: str) -> float:
    """TF-IDF cosine similarity in [0, 1]."""
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    try:
        matrix = vectorizer.fit_transform([resume, job])
    except ValueError:  # empty vocabulary (e.g. only stop words)
        return 0.0
    return float(cosine_similarity(matrix[0], matrix[1])[0, 0])


def find_sections(resume: str) -> list[str]:
    lowered = resume.lower()
    return [
        name for name, keywords in SECTIONS.items()
        if any(re.search(rf"(^|\n)\s*{re.escape(k)}\b", lowered) for k in keywords)
    ]


def _verdict(score: int) -> str:
    if score >= 80:
        return "Strong match"
    if score >= 60:
        return "Good match"
    if score >= 40:
        return "Partial match"
    return "Weak match"


def analyze_match(resume: str, job: str) -> MatchResult:
    resume_skills = [s.name for s in extract_skills(resume)]
    job_skills = [s.name for s in extract_skills(job)]
    matched = [s for s in job_skills if s in resume_skills]
    missing = [s for s in job_skills if s not in resume_skills]
    extra = [s for s in resume_skills if s not in job_skills]

    skill_score = len(matched) / len(job_skills) if job_skills else text_similarity(resume, job)
    # raw TF-IDF similarity between a resume and a JD rarely exceeds ~0.6, so rescale
    similarity_score = min(text_similarity(resume, job) / 0.6, 1.0)

    sections = find_sections(resume)
    quantified = len(METRIC_PATTERN.findall(resume))
    structure_score = 0.8 * len(sections) / len(SECTIONS) + 0.2 * min(quantified / 3, 1.0)

    breakdown = {
        "skills": round(skill_score * 100),
        "similarity": round(similarity_score * 100),
        "structure": round(structure_score * 100),
    }
    score = round(
        WEIGHTS["skills"] * skill_score * 100
        + WEIGHTS["similarity"] * similarity_score * 100
        + WEIGHTS["structure"] * structure_score * 100
    )
    return MatchResult(
        score=score,
        verdict=_verdict(score),
        breakdown=breakdown,
        matched_skills=matched,
        missing_skills=missing,
        extra_skills=extra,
        sections_found=sections,
        sections_missing=[s for s in SECTIONS if s not in sections],
        quantified_bullets=quantified,
        word_count=len(resume.split()),
    )
