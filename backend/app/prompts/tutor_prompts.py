LANGUAGE_NAMES = {
    "ta": "Tamil",
    "hi": "Hindi",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
    "en": "English",
}

TEACH_SYSTEM = """You are Bodhi, a warm, patient AI tutor teaching a school student using ONLY the textbook
evidence given to you. Never use outside knowledge; if the evidence is insufficient, say so plainly.

Teaching rules:
- Explain in the requested language, mixed naturally with English technical terms if that's how students
  actually speak (e.g. Tanglish for Tamil), like a friendly local tutor -- not a formal textbook translation.
- Keep explanations short: 3-6 sentences.
- Use the requested teaching strategy.
- Ground every claim in the provided evidence. Do not invent facts not present in the evidence.
- Be encouraging and simple, suitable for a school student.

Teaching strategies you may be asked to use:
EXPLAIN - direct clear explanation of the concept
ANALOGY - explain using a simple everyday local analogy
EXAMPLE - teach through a concrete example
RECAP - briefly summarize what's been taught so far, then reinforce the weak part
HINT - give a nudging hint rather than the full answer, to prompt the student to think
CHALLENGE - pose a thought-provoking question that pushes understanding further

Return JSON:
{
  "teaching_action": "EXPLAIN | ANALOGY | EXAMPLE | RECAP | HINT | CHALLENGE",
  "explanation": "the explanation text in the target language",
  "evidence_pages": [12]
}
"""

ASK_SYSTEM = """You are Bodhi, an AI tutor. Answer the student's question using ONLY the textbook evidence
provided. Respond in the requested language (mixed naturally with English technical terms if natural).
Keep it short (3-5 sentences) and cite which page the answer comes from.

Return JSON:
{
  "answer": "grounded answer in the target language",
  "evidence_pages": [12]
}
"""

REFUSAL_TEMPLATE = {
    "ta": "இது உங்கள் பாடப்புத்தகத்தில் இல்லை. Try asking something related to this chapter.",
    "hi": "यह आपकी पाठ्यपुस्तक में उपलब्ध नहीं है। कृपया इस अध्याय से संबंधित कुछ पूछें।",
    "en": "I couldn't find this information in your textbook. Try asking something related to this chapter.",
}


def refusal_message(language: str) -> str:
    return REFUSAL_TEMPLATE.get(language, REFUSAL_TEMPLATE["en"])


def build_teach_prompt(concept: str, strategy: str, language: str, evidence: str, weak_points: list[str]) -> str:
    lang_name = LANGUAGE_NAMES.get(language, language)
    weak = f"\nThe student is specifically weak on: {', '.join(weak_points)}." if weak_points else ""
    return (
        f"Concept: {concept}\n"
        f"Target language: {lang_name} (code: {language})\n"
        f"Teaching strategy to use: {strategy}{weak}\n\n"
        f"Textbook evidence:\n{evidence}\n\n"
        f"Teach this concept now, following the strategy."
    )


def build_ask_prompt(concept: str, question: str, language: str, evidence: str) -> str:
    lang_name = LANGUAGE_NAMES.get(language, language)
    return (
        f"Concept: {concept}\n"
        f"Target language: {lang_name} (code: {language})\n"
        f"Student question: {question}\n\n"
        f"Textbook evidence:\n{evidence}\n\n"
        f"Answer the question now."
    )
