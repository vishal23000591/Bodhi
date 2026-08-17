from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class Misconception(BaseModel):
    concept: str
    belief: str
    confidence: float = 0.0
    status: Literal["active", "resolved"] = "active"


class ConceptMastery(BaseModel):
    concept: str
    mastery: float = 0.0
    sub_scores: dict[str, float] = Field(default_factory=dict)
    evidence_count: int = 0


class DiagnosisResult(BaseModel):
    understood: list[str] = Field(default_factory=list)
    partial: list[str] = Field(default_factory=list)
    missing: list[str] = Field(default_factory=list)
    misconceptions: list[Misconception] = Field(default_factory=list)
    confidence: float = 0.0
    mastery_delta: float = 0.0
    feedback: str = ""


class StudentLearningState(BaseModel):
    student_id: str
    document_id: str
    current_concept: str = ""
    language: str = "ta"

    mastery: float = 0.0
    concept_mastery: dict[str, ConceptMastery] = Field(default_factory=dict)
    misconceptions: list[Misconception] = Field(default_factory=list)
    weak_concepts: list[str] = Field(default_factory=list)

    difficulty: Literal["easy", "medium", "hard"] = "medium"
    teach_strategy_index: int = 0
    last_teach_back: Optional[str] = None
    last_diagnosis: Optional[DiagnosisResult] = None

    next_action: str = "TEACH"
    history: list[dict[str, Any]] = Field(default_factory=list)

    def touch(self, event_type: str, payload: dict[str, Any]) -> None:
        self.history.append({"type": event_type, "payload": payload})
