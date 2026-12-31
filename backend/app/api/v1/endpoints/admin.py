from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.models import AssessmentResult, Course, Enrollment, User, UserRole
from app.schemas.auth import UserOut

router = APIRouter(prefix="/admin", tags=["Admin & Instructor"])


@router.get("/users", response_model=List[UserOut])
def list_users(
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/toggle-active", response_model=UserOut)
def toggle_user_active(
    user_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot deactivate yourself")
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user


@router.get("/analytics")
def platform_analytics(
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    total_users = db.query(User).count()
    total_students = db.query(User).filter(User.role == UserRole.STUDENT).count()
    total_instructors = db.query(User).filter(User.role == UserRole.INSTRUCTOR).count()
    total_courses = db.query(Course).count()
    total_enrollments = db.query(Enrollment).count()
    total_assessments_taken = db.query(AssessmentResult).count()

    return {
        "total_users": total_users,
        "total_students": total_students,
        "total_instructors": total_instructors,
        "total_courses": total_courses,
        "total_enrollments": total_enrollments,
        "total_assessments_taken": total_assessments_taken,
    }


@router.get("/instructor/students")
def instructor_student_progress(
    current_user: User = Depends(require_roles(UserRole.INSTRUCTOR, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    enrollments = (
        db.query(Enrollment)
        .join(Course, Enrollment.course_id == Course.id)
        .filter(Course.instructor_id == current_user.id)
        .all()
    )
    rows = []
    for e in enrollments:
        student = db.query(User).filter(User.id == e.student_id).first()
        if student:
            rows.append(
                {
                    "student_id": student.id,
                    "student_name": student.full_name,
                    "student_email": student.email,
                    "course_id": e.course_id,
                    "course_title": e.course.title,
                    "progress_percent": e.progress_percent,
                    "enrolled_at": e.enrolled_at.isoformat(),
                }
            )
    return rows
