"""Taxonomy-based skill extraction.

Each canonical skill has a category and a list of aliases. Matching is case-insensitive
and respects word boundaries, so "Java" does not match inside "JavaScript".
"""

import re
from dataclasses import dataclass
from functools import lru_cache

# canonical name -> (category, aliases)
SKILL_TAXONOMY: dict[str, tuple[str, list[str]]] = {
    # Languages
    "Python": ("Languages", ["python"]),
    "Java": ("Languages", ["java"]),
    "JavaScript": ("Languages", ["javascript", "js", "es6"]),
    "TypeScript": ("Languages", ["typescript", "ts"]),
    "C++": ("Languages", ["c++", "cpp"]),
    "C#": ("Languages", ["c#", "csharp"]),
    "Go": ("Languages", ["golang"]),
    "Kotlin": ("Languages", ["kotlin"]),
    "PHP": ("Languages", ["php"]),
    "SQL": ("Languages", ["sql"]),
    "Dart": ("Languages", ["dart"]),
    # Frontend
    "React": ("Frontend", ["react", "react.js", "reactjs"]),
    "Next.js": ("Frontend", ["next.js", "nextjs"]),
    "Angular": ("Frontend", ["angular"]),
    "Vue": ("Frontend", ["vue", "vue.js", "vuejs"]),
    "HTML": ("Frontend", ["html", "html5"]),
    "CSS": ("Frontend", ["css", "css3"]),
    "Tailwind CSS": ("Frontend", ["tailwind", "tailwindcss", "tailwind css"]),
    "Redux": ("Frontend", ["redux"]),
    # Backend
    "Node.js": ("Backend", ["node.js", "nodejs", "node"]),
    "Express": ("Backend", ["express", "express.js", "expressjs"]),
    "Django": ("Backend", ["django"]),
    "Flask": ("Backend", ["flask"]),
    "FastAPI": ("Backend", ["fastapi"]),
    "Spring Boot": ("Backend", ["spring boot", "springboot", "spring"]),
    "Laravel": ("Backend", ["laravel"]),
    "REST APIs": ("Backend", ["rest", "rest api", "restful", "rest apis"]),
    "GraphQL": ("Backend", ["graphql"]),
    "Microservices": ("Backend", ["microservices", "microservice"]),
    # Data
    "MySQL": ("Databases", ["mysql"]),
    "PostgreSQL": ("Databases", ["postgresql", "postgres"]),
    "MongoDB": ("Databases", ["mongodb", "mongo"]),
    "Redis": ("Databases", ["redis"]),
    "Firebase": ("Databases", ["firebase"]),
    # Mobile
    "Android": ("Mobile", ["android"]),
    "Flutter": ("Mobile", ["flutter"]),
    "React Native": ("Mobile", ["react native"]),
    # Cloud & DevOps
    "AWS": ("Cloud & DevOps", ["aws", "amazon web services"]),
    "Azure": ("Cloud & DevOps", ["azure"]),
    "GCP": ("Cloud & DevOps", ["gcp", "google cloud"]),
    "Docker": ("Cloud & DevOps", ["docker"]),
    "Kubernetes": ("Cloud & DevOps", ["kubernetes", "k8s"]),
    "CI/CD": ("Cloud & DevOps", ["ci/cd", "cicd", "github actions", "jenkins"]),
    "Git": ("Cloud & DevOps", ["git", "github", "gitlab"]),
    "Linux": ("Cloud & DevOps", ["linux"]),
    # AI / ML
    "Machine Learning": ("AI & Data", ["machine learning", "ml"]),
    "Deep Learning": ("AI & Data", ["deep learning"]),
    "NLP": ("AI & Data", ["nlp", "natural language processing"]),
    "LLMs": ("AI & Data", ["llm", "llms", "large language models", "generative ai", "genai"]),
    "TensorFlow": ("AI & Data", ["tensorflow"]),
    "PyTorch": ("AI & Data", ["pytorch"]),
    "scikit-learn": ("AI & Data", ["scikit-learn", "sklearn"]),
    "Pandas": ("AI & Data", ["pandas"]),
    "NumPy": ("AI & Data", ["numpy"]),
    # Practices & soft skills
    "Agile": ("Practices", ["agile", "scrum"]),
    "Unit Testing": ("Practices", ["unit testing", "pytest", "jest", "junit"]),
    "System Design": ("Practices", ["system design"]),
    "Data Structures & Algorithms": ("Practices", ["data structures", "algorithms", "dsa"]),
    "Communication": ("Soft Skills", ["communication"]),
    "Leadership": ("Soft Skills", ["leadership", "led a team", "team lead"]),
    "Problem Solving": ("Soft Skills", ["problem solving", "problem-solving"]),
}


@dataclass(frozen=True)
class Skill:
    name: str
    category: str


@lru_cache(maxsize=1)
def _patterns() -> list[tuple[Skill, re.Pattern]]:
    compiled = []
    for name, (category, aliases) in SKILL_TAXONOMY.items():
        alternatives = "|".join(re.escape(a) for a in sorted(aliases, key=len, reverse=True))
        # custom boundaries: alias must not touch letters, digits, '+', '#'
        pattern = re.compile(rf"(?<![\w+#.]){'(?:' + alternatives + ')'}(?![\w+#])", re.IGNORECASE)
        compiled.append((Skill(name, category), pattern))
    return compiled


def extract_skills(text: str) -> list[Skill]:
    """Return the skills mentioned in text, in taxonomy order, without duplicates."""
    return [skill for skill, pattern in _patterns() if pattern.search(text)]


def group_by_category(skills: list[Skill]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for skill in skills:
        grouped.setdefault(skill.category, []).append(skill.name)
    return grouped
