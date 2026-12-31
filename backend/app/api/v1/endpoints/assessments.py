from collections import defaultdict
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models import (
    Assessment,
    AssessmentResult,
    Question,
    Skill,
    StudentAnswer,
    StudentSkill,
    User,
    UserRole,
)
from app.schemas.assessment import (
    AssessmentCreate,
    AssessmentOut,
    AssessmentResultOut,
    AssessmentSubmit,
)

router = APIRouter(prefix="/assessments", tags=["Assessments"])


@router.get("", response_model=List[AssessmentOut])
def list_assessments(db: Session = Depends(get_db)):
    return db.query(Assessment).order_by(Assessment.is_initial.desc(), Assessment.created_at.desc()).all()


@router.get("/my-results", response_model=List[AssessmentResultOut])
def my_results(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(AssessmentResult)
        .filter(AssessmentResult.student_id == current_user.id)
        .order_by(AssessmentResult.submitted_at.desc())
        .all()
    )


@router.get("/{assessment_id}", response_model=AssessmentOut)
def get_assessment(assessment_id: int, db: Session = Depends(get_db)):
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")
    return assessment


@router.post("", response_model=AssessmentOut, status_code=status.HTTP_201_CREATED)
def create_assessment(
    payload: AssessmentCreate,
    current_user: User = Depends(require_roles(UserRole.INSTRUCTOR, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    assessment = Assessment(
        title=payload.title,
        description=payload.description,
        topic=payload.topic,
        difficulty=payload.difficulty,
        is_initial=payload.is_initial,
        course_id=payload.course_id,
    )
    db.add(assessment)
    db.flush()

    for q in payload.questions:
        db.add(Question(assessment_id=assessment.id, **q.model_dump()))

    db.commit()
    db.refresh(assessment)
    return assessment


@router.post("/{assessment_id}/submit", response_model=AssessmentResultOut)
def submit_assessment(
    assessment_id: int,
    payload: AssessmentSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    assessment = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found")

    questions_by_id = {q.id: q for q in assessment.questions}
    if not questions_by_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assessment has no questions")

    topic_stats = defaultdict(lambda: {"correct": 0, "total": 0})
    correct_count = 0
    answer_records = []

    for ans in payload.answers:
        q = questions_by_id.get(ans.question_id)
        if not q:
            continue
        is_correct = ans.selected_option.upper() == q.correct_option.upper()
        if is_correct:
            correct_count += 1
            topic_stats[q.topic]["correct"] += 1
        topic_stats[q.topic]["total"] += 1
        answer_records.append((q.id, ans.selected_option.upper(), is_correct))

    total_questions = len(questions_by_id)
    score_percent = round((correct_count / total_questions) * 100, 1) if total_questions > 0 else 0.0

    weak_topics = []
    strong_topics = []
    for topic, stats in topic_stats.items():
        pct = (stats["correct"] / stats["total"]) * 100 if stats["total"] > 0 else 0.0
        if pct < 60.0:
            weak_topics.append(topic)
        else:
            strong_topics.append(topic)

        # Update StudentSkill if skill exists
        skill = db.query(Skill).filter(Skill.name.ilike(f"%{topic}%")).first()
        if skill:
            s_skill = (
                db.query(StudentSkill)
                .filter(StudentSkill.student_id == current_user.id, StudentSkill.skill_id == skill.id)
                .first()
            )
            level = "advanced" if pct >= 85 else ("intermediate" if pct >= 60 else "beginner")
            if s_skill:
                s_skill.proficiency_score = round(pct, 1)
                s_skill.level = level
            else:
                db.add(
                    StudentSkill(
                        student_id=current_user.id,
                        skill_id=skill.id,
                        proficiency_score=round(pct, 1),
                        level=level,
                    )
                )

    result = AssessmentResult(
        student_id=current_user.id,
        assessment_id=assessment_id,
        score_percent=score_percent,
        correct_count=correct_count,
        total_questions=total_questions,
        weak_topics=", ".join(weak_topics),
        strong_topics=", ".join(strong_topics),
    )
    db.add(result)
    db.flush()

    for q_id, selected, is_corr in answer_records:
        db.add(
            StudentAnswer(
                result_id=result.id,
                question_id=q_id,
                selected_option=selected,
                is_correct=is_corr,
            )
        )

    db.commit()
    db.refresh(result)
    return result
