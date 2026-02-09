from __future__ import annotations

LESSON_SYSTEM_PROMPT = """You are an expert teacher and curriculum designer.
Generate high-quality, classroom-ready content.
Always keep it developmentally appropriate, safe, and aligned to the requested grade level.
Be concise, structured, and practical for real classroom use."""


def build_user_prompt(*, grade: str, topic: str, standards: str | None, tone: str | None) -> str:
    standards_block = f"\nStandards/Framework: {standards}" if standards else ""
    tone_block = f"\nTone/Style: {tone}" if tone else ""
    return f"""Create two deliverables for the following request:

Grade: {grade}
Topic: {topic}{standards_block}{tone_block}

Deliverable 1: Lesson plan
- Objectives (3-5)
- Materials
- Vocabulary (5-10 terms with short definitions)
- Lesson sequence with timing (warm-up, direct instruction, guided practice, independent practice, closure)
- Differentiation (ELL, SPED, enrichment)
- Formative checks for understanding
- Exit ticket

Deliverable 2: Student worksheet
- Title and directions
- 8-12 questions with a mix of formats (multiple choice, short answer, and one open-ended)
- Include an answer key at the end

Output format:
Use Markdown with headings:
## LessonPlan
...
## Worksheet
...
## AnswerKey
..."""

