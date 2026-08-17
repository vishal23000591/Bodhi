import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.agents import practice_agent
from app.db import practice_col
from app.graph.nodes import practice_node
from app.state.student_state import get_or_create_state, save_state

router = APIRouter(prefix="/practice", tags=["practice"])


class GenerateRequest(BaseModel):
    student_id: str
    document_id: str
    concept: str


class AnswerRequest(BaseModel):
    student_id: str
    document_id: str
    set_id: str
    question_id: str
    answer: str  # MCQ: option index as string; SA: free text


@router.post("/generate")
def generate(req: GenerateRequest):
    state = get_or_create_state(req.student_id, req.document_id, req.concept)
    result = practice_node(state)
    save_state(state)

    set_id = f"set_{uuid.uuid4().hex[:8]}"
    mcqs = [{"question_id": f"mcq_{i+1}", "attempted": False, **q} for i, q in enumerate(result.get("mcqs", []))]
    sas = [{"question_id": f"sa_{i+1}", "attempted": False, **q} for i, q in enumerate(result.get("short_answers", []))]

    practice_col.insert_one(
        {
            "set_id": set_id,
            "student_id": req.student_id,
            "document_id": req.document_id,
            "concept": req.concept,
            "difficulty": state.difficulty,
            "mcqs": mcqs,
            "short_answers": sas,
            "score": 0,
            "total": len(mcqs) + len(sas),
        }
    )

    public_mcqs = [{"question_id": q["question_id"], "question": q["question"], "options": q["options"]} for q in mcqs]
    public_sas = [{"question_id": q["question_id"], "question": q["question"], "level": q.get("level")} for q in sas]

    return {"set_id": set_id, "mcqs": public_mcqs, "short_answers": public_sas}


@router.post("/answer")
def answer(req: AnswerRequest):
    pset = practice_col.find_one({"set_id": req.set_id, "student_id": req.student_id, "document_id": req.document_id})
    if not pset:
        raise HTTPException(status_code=404, detail="Practice set not found")

    is_mcq = req.question_id.startswith("mcq_")
    collection_key = "mcqs" if is_mcq else "short_answers"
    questions = pset[collection_key]
    question = next((q for q in questions if q["question_id"] == req.question_id), None)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    if is_mcq:
        correct = int(req.answer) == question["correct_index"]
        feedback = question["explanation"]
        score = 1.0 if correct else 0.0
    else:
        state = get_or_create_state(req.student_id, req.document_id, pset["concept"])
        grading = practice_agent.grade_short_answer(question["question"], question["model_answer"], req.answer, state.language)
        correct = grading["correct"]
        feedback = grading["feedback"]
        score = grading["score"]

    question["attempted"] = True
    question["correct"] = correct
    question["score"] = score
    practice_col.update_one(
        {"set_id": req.set_id, f"{collection_key}.question_id": req.question_id},
        {"$set": {f"{collection_key}.$.attempted": True, f"{collection_key}.$.correct": correct, f"{collection_key}.$.score": score}},
    )

    updated = practice_col.find_one({"set_id": req.set_id})
    attempted = [q for q in updated["mcqs"] + updated["short_answers"] if q.get("attempted")]
    total_attempted = len(attempted)
    total_score = sum(q.get("score", 0) for q in attempted)
    score_ratio = total_score / total_attempted if total_attempted else 0.0

    complete = all(q.get("attempted") for q in updated["mcqs"] + updated["short_answers"])
    next_action = None
    if complete:
        state = get_or_create_state(req.student_id, req.document_id, pset["concept"])
        state.difficulty = practice_agent.adjust_difficulty(state.difficulty, score_ratio)
        state.mastery = max(0.0, min(1.0, state.mastery + (score_ratio - 0.5) * 0.2))
        state.next_action = "RETEACH" if score_ratio < 0.5 else "MASTERY"
        state.touch("practice_complete", {"score_ratio": score_ratio, "difficulty": state.difficulty})
        save_state(state)
        next_action = state.next_action

    return {
        "correct": correct,
        "score": score,
        "feedback": feedback,
        "set_complete": complete,
        "set_score_ratio": score_ratio if complete else None,
        "next_action": next_action,
    }
