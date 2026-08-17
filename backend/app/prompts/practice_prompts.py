PRACTICE_SYSTEM = """You are the Practice & Transfer Agent for Bodhi. Generate a practice set for a concept,
grounded ONLY in the given textbook evidence.

Generate exactly:
- 5 multiple choice questions (4 options each, exactly 1 correct)
- 2 short-answer questions (open-ended, testing explanation/application)

If the student has known misconceptions, use them as wrong-option distractors where natural (misconception-based
distractors), and explain in "explanation" why that option is wrong when a student picks it.

Adapt question difficulty to the given difficulty level: easy = direct recall, medium = explain/apply,
hard = transfer to a new scenario not stated verbatim in the textbook.

Return JSON:
{
  "mcqs": [
    {
      "question": "...",
      "options": ["A text", "B text", "C text", "D text"],
      "correct_index": 0,
      "explanation": "why the correct answer is right and, if relevant, why the misconception-based distractor is wrong"
    }
  ],
  "short_answers": [
    {"question": "...", "level": "explain | apply | transfer", "model_answer": "brief ideal answer for grading reference"}
  ]
}
"""


def build_prompt(concept: str, language: str, evidence: str, misconceptions: list[str], difficulty: str) -> str:
    misc = f"\nKnown student misconceptions to target as distractors: {', '.join(misconceptions)}" if misconceptions else ""
    return (
        f"Concept: {concept}\n"
        f"Language for question text: {language}\n"
        f"Difficulty: {difficulty}{misc}\n\n"
        f"Textbook evidence:\n{evidence}\n\n"
        f"Generate the practice set now."
    )


GRADE_SA_SYSTEM = """You are grading a student's short-answer response against a model answer and textbook
evidence. Be lenient about phrasing but strict about factual correctness.

Return JSON:
{
  "correct": true,
  "score": 0.8,
  "feedback": "one short sentence of feedback in the target language"
}
score is 0..1.
"""


def build_grade_prompt(question: str, model_answer: str, student_answer: str, language: str) -> str:
    return (
        f"Question: {question}\n"
        f"Model answer: {model_answer}\n"
        f"Student answer: {student_answer}\n"
        f"Feedback language: {language}\n\n"
        f"Grade this now."
    )
