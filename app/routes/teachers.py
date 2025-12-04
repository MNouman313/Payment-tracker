from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models import Teacher, Payment, Subject, Student
from app.schemas import TeacherCreate, TeacherUpdate, TeacherResponse, TeacherPaymentSummary
import os
import shutil
from datetime import datetime

router = APIRouter(prefix="/api/teachers", tags=["Teachers"])

UPLOAD_DIR = "app/static/uploads/teachers"


@router.get("/", response_model=List[TeacherResponse])
def get_teachers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all teachers with optional search."""
    query = db.query(Teacher)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(Teacher.name.ilike(search_term))
    
    return query.offset(skip).limit(limit).all()


@router.get("/payment-summary", response_model=List[TeacherPaymentSummary])
def get_teacher_payment_summary(db: Session = Depends(get_db)):
    """Get payment summary for all teachers."""
    from app.models import TeacherWithdrawal
    
    teachers = db.query(Teacher).all()
    summaries = []
    
    for teacher in teachers:
        # Total collected
        total_collected = db.query(func.sum(Payment.amount)).filter(
            Payment.teacher_id == teacher.id
        ).scalar() or 0
        
        # Total withdrawn
        total_withdrawn = db.query(func.sum(TeacherWithdrawal.amount)).filter(
            TeacherWithdrawal.teacher_id == teacher.id
        ).scalar() or 0
        
        # Get total expected (sum of fees for all subjects * students enrolled)
        subjects = db.query(Subject).filter(Subject.teacher_id == teacher.id).all()
        total_expected = 0
        total_students = set()
        
        for subject in subjects:
            # Count students in this class who have paid for this subject
            paid_students = db.query(Payment.student_id).filter(
                Payment.subject_id == subject.id
            ).distinct().all()
            total_students.update([s[0] for s in paid_students])
            
            # Count all students in this class
            all_students_in_class = db.query(Student).filter(
                Student.class_name == subject.class_name
            ).count()
            total_expected += subject.fees * all_students_in_class
        
        summaries.append(TeacherPaymentSummary(
            teacher_id=teacher.id,
            teacher_name=teacher.name,
            teacher_photo=teacher.photo_path,
            total_collected=total_collected,
            total_withdrawn=total_withdrawn,
            net_balance=total_collected - total_withdrawn,
            total_pending=max(0, total_expected - total_collected),
            total_students=len(total_students)
        ))
    
    return summaries


@router.get("/{teacher_id}", response_model=TeacherResponse)
def get_teacher(teacher_id: int, db: Session = Depends(get_db)):
    """Get a specific teacher by ID."""
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher


@router.post("/", response_model=TeacherResponse)
def create_teacher(teacher: TeacherCreate, db: Session = Depends(get_db)):
    """Create a new teacher."""
    db_teacher = Teacher(**teacher.model_dump())
    db.add(db_teacher)
    db.commit()
    db.refresh(db_teacher)
    return db_teacher


@router.put("/{teacher_id}", response_model=TeacherResponse)
def update_teacher(teacher_id: int, teacher: TeacherUpdate, db: Session = Depends(get_db)):
    """Update a teacher's information."""
    db_teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not db_teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    update_data = teacher.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_teacher, field, value)
    
    db.commit()
    db.refresh(db_teacher)
    return db_teacher


@router.post("/{teacher_id}/photo")
async def upload_teacher_photo(
    teacher_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a teacher's photo."""
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Create upload directory if it doesn't exist
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Generate unique filename
    file_extension = file.filename.split(".")[-1]
    filename = f"teacher_{teacher_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Save the file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Update teacher's photo path
    teacher.photo_path = f"/static/uploads/teachers/{filename}"
    db.commit()
    
    return {"message": "Photo uploaded successfully", "photo_path": teacher.photo_path}


@router.delete("/{teacher_id}")
def delete_teacher(teacher_id: int, db: Session = Depends(get_db)):
    """Delete a teacher."""
    db_teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not db_teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Delete photo file if exists
    if db_teacher.photo_path:
        try:
            os.remove(db_teacher.photo_path.lstrip("/"))
        except:
            pass
    
    db.delete(db_teacher)
    db.commit()
    return {"message": "Teacher deleted successfully"}
