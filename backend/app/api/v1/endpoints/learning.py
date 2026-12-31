from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import (
    AssessmentResult,
    Course,
    Enrollment,
    LearningPath,
    LearningPathItem,
    LearningProgress,
    Recommendation,
    StudentSkill,
    User,
)
from app.schemas.learning import LearningPathOut, RecommendationOut
from ml.path_generator import generate_learning_path_items
from ml.recommender import recommend_courses

router = APIRouter(prefix="/learning", tags=["Personalized Learning & Analytics"])


def _get_student_weak_and_strong_topics(db: Session, student_id: int) -> tuple[List[str], List[str]]:
    latest = (
        db.query(AssessmentResult)
        .filter(AssessmentResult.student_id == student_id)
        .order_by(AssessmentResult.submitted_at.desc())
        .first()
    )
    if not latest:
        return [], []
    weak = [t.strip() for t in latest.weak_topics.split(",") if t.strip()]
    strong = [t.strip() for t in latest.strong_topics.split(",") if t.strip()]
    return weak, strong


@router.get("/path", response_model=LearningPathOut)
def get_learning_path(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    path = (
        db.query(LearningPath)
        .filter(LearningPath.student_id == current_user.id, LearningPath.status == "active")
        .order_by(LearningPath.updated_at.desc())
        .first()
    )
    if not path:
        return generate_learning_path(current_user=current_user, db=db)
    return path


@router.post("/path/generate", response_model=LearningPathOut)
def generate_learning_path(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Archive previous active paths
    db.query(LearningPath).filter(
        LearningPath.student_id == current_user.id, LearningPath.status == "active"
    ).update({"status": "archived"})

    profile = current_user.student_profile
    skill_level = profile.skill_level if profile else "beginner"
    weak_topics, strong_topics = _get_student_weak_and_strong_topics(db, current_user.id)

    courses = [
        {
            "id": c.id,
            "title": c.title,
            "category": c.category,
            "level": c.level,
            "tags": c.tags,
        }
        for c in db.query(Course).filter(Course.is_published == True).all()
    ]

    items_data = generate_learning_path_items(
        skill_level=skill_level,
        weak_topics=weak_topics,
        strong_topics=strong_topics,
        courses=courses,
    )

    target_level = "intermediate" if skill_level == "beginner" else "advanced"
    path = LearningPath(
        student_id=current_user.id,
        title=f"Personalized {skill_level.title()} to {target_level.title()} Roadmap",
        target_level=target_level,
        status="active",
    )
    db.add(path)
    db.flush()

    for item in items_data:
        db.add(LearningPathItem(learning_path_id=path.id, **item))

    db.commit()
    db.refresh(path)
    return path


@router.patch("/path/items/{item_id}")
def update_path_item_status(
    item_id: int,
    status_value: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if status_value not in {"pending", "in_progress", "completed"}:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid status")

    item = (
        db.query(LearningPathItem)
        .join(LearningPath, LearningPathItem.learning_path_id == LearningPath.id)
        .filter(LearningPathItem.id == item_id, LearningPath.student_id == current_user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning path item not found")

    item.status = status_value
    db.commit()
    return {"id": item.id, "status": item.status}


@router.get("/recommendations", response_model=List[RecommendationOut])
def get_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = current_user.student_profile
    interests = profile.interests if profile else ""
    goals = profile.learning_goals if profile else ""
    skill_level = profile.skill_level if profile else "beginner"
    weak_topics, _ = _get_student_weak_and_strong_topics(db, current_user.id)

    enrolled_ids = {
        e.course_id for e in db.query(Enrollment).filter(Enrollment.student_id == current_user.id).all()
    }
    courses = [
        {
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "category": c.category,
            "level": c.level,
            "tags": c.tags,
            "is_published": c.is_published,
        }
        for c in db.query(Course).filter(Course.is_published == True).all()
    ]

    recs = recommend_courses(
        student_interests=interests,
        learning_goals=goals,
        skill_level=skill_level,
        weak_topics=weak_topics,
        courses=courses,
        enrolled_course_ids=enrolled_ids,
        top_n=4,
    )

    # Clear old non-dismissed recommendations and store fresh ones
    db.query(Recommendation).filter(
        Recommendation.student_id == current_user.id, Recommendation.is_dismissed == False
    ).delete()
    db.flush()

    saved_recs = []
    for r in recs:
        rec = Recommendation(
            student_id=current_user.id,
            course_id=r["course_id"],
            score=r["score"],
            reason=r["reason"],
        )
        db.add(rec)
        saved_recs.append(rec)

    db.commit()
    for r in saved_recs:
        db.refresh(r)
    return saved_recs


@router.get("/analytics/student")
def get_student_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    enrollments = db.query(Enrollment).filter(Enrollment.student_id == current_user.id).all()
    results = (
        db.query(AssessmentResult)
        .filter(AssessmentResult.student_id == current_user.id)
        .order_by(AssessmentResult.submitted_at.asc())
        .all()
    )
    completed_lessons = (
        db.query(LearningProgress)
        .filter(LearningProgress.student_id == current_user.id, LearningProgress.completed == True)
        .all()
    )
    skills = db.query(StudentSkill).filter(StudentSkill.student_id == current_user.id).all()

    avg_score = round(sum(r.score_percent for r in results) / len(results), 1) if results else 0.0
    total_minutes = sum(lp.time_spent_minutes for lp in completed_lessons)
    avg_progress = (
        round(sum(e.progress_percent for e in enrollments) / len(enrollments), 1) if enrollments else 0.0
    )

    weak_topics, strong_topics = _get_student_weak_and_strong_topics(db, current_user.id)

    return {
        "enrolled_courses": len(enrollments),
        "completed_lessons": len(completed_lessons),
        "total_study_minutes": total_minutes,
        "average_assessment_score": avg_score,
        "average_course_progress": avg_progress,
        "weak_topics": weak_topics,
        "strong_topics": strong_topics,
        "assessment_history": [
            {
                "id": r.id,
                "score_percent": r.score_percent,
                "submitted_at": r.submitted_at.isoformat(),
            }
            for r in results
        ],
        "skills": [
            {
                "name": s.skill.name,
                "proficiency_score": s.proficiency_score,
                "level": s.level,
            }
            for s in skills
        ],
    }
