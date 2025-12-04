from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Subject, Teacher
from app.schemas import SubjectCreate, SubjectUpdate, SubjectResponse

router = APIRouter(prefix="/api/subjects", tags=["Subjects"])


@router.get("/", response_model=List[SubjectResponse])
def get_subjects(
    skip: int = 0,
    limit: int = 100,
    class_name: Optional[str] = None,
    teacher_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get all subjects with optional filtering."""
    query = db.query(Subject)
    
    if class_name:
        query = query.filter(Subject.class_name == class_name)
    
    if teacher_id:
        query = query.filter(Subject.teacher_id == teacher_id)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{subject_id}", response_model=SubjectResponse)
def get_subject(subject_id: int, db: Session = Depends(get_db)):
    """Get a specific subject by ID."""
    subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject


@router.post("/", response_model=SubjectResponse)
def create_subject(subject: SubjectCreate, db: Session = Depends(get_db)):
    """Create a new subject."""
    # Verify teacher exists
    teacher = db.query(Teacher).filter(Teacher.id == subject.teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Set default fees based on class if not provided
    if not subject.fees:
        subject.fees = Subject.get_default_fees(subject.class_name)
    
    db_subject = Subject(**subject.model_dump())
    db.add(db_subject)
    db.commit()
    db.refresh(db_subject)
    return db_subject


@router.put("/{subject_id}", response_model=SubjectResponse)
def update_subject(subject_id: int, subject: SubjectUpdate, db: Session = Depends(get_db)):
    """Update a subject's information."""
    db_subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not db_subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    
    # If teacher_id is being updated, verify new teacher exists
    if subject.teacher_id:
        teacher = db.query(Teacher).filter(Teacher.id == subject.teacher_id).first()
        if not teacher:
            raise HTTPException(status_code=404, detail="Teacher not found")
    
    update_data = subject.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_subject, field, value)
    
    db.commit()
    db.refresh(db_subject)
    return db_subject


@router.delete("/{subject_id}")
def delete_subject(subject_id: int, db: Session = Depends(get_db)):
    """Delete a subject."""
    db_subject = db.query(Subject).filter(Subject.id == subject_id).first()
    if not db_subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    
    db.delete(db_subject)
    db.commit()
    return {"message": "Subject deleted successfully"}
