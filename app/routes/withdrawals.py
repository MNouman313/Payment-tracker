from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models import TeacherWithdrawal, Teacher, Payment
from app.schemas import (
    TeacherWithdrawalCreate, 
    TeacherWithdrawalResponse,
    TeacherPaymentSummary
)

router = APIRouter(prefix="/api/withdrawals", tags=["Withdrawals"])


@router.get("/", response_model=List[TeacherWithdrawalResponse])
def get_all_withdrawals(
    skip: int = 0,
    limit: int = 100,
    teacher_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get all teacher withdrawals."""
    query = db.query(TeacherWithdrawal)
    
    if teacher_id:
        query = query.filter(TeacherWithdrawal.teacher_id == teacher_id)
    
    return query.order_by(TeacherWithdrawal.withdrawal_date.desc()).offset(skip).limit(limit).all()


@router.get("/teacher/{teacher_id}", response_model=List[TeacherWithdrawalResponse])
def get_teacher_withdrawals(teacher_id: int, db: Session = Depends(get_db)):
    """Get withdrawals for a specific teacher."""
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    return db.query(TeacherWithdrawal).filter(
        TeacherWithdrawal.teacher_id == teacher_id
    ).order_by(TeacherWithdrawal.withdrawal_date.desc()).all()


@router.get("/teacher-summary", response_model=List[TeacherPaymentSummary])
def get_teacher_summary_with_withdrawals(db: Session = Depends(get_db)):
    """Get payment summary for all teachers including withdrawals (net balance)."""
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
        
        # Count unique students
        student_count = db.query(Payment.student_id).filter(
            Payment.teacher_id == teacher.id
        ).distinct().count()
        
        summaries.append(TeacherPaymentSummary(
            teacher_id=teacher.id,
            teacher_name=teacher.name,
            teacher_photo=teacher.photo_path,
            total_collected=total_collected,
            total_withdrawn=total_withdrawn,
            net_balance=total_collected - total_withdrawn,
            total_students=student_count
        ))
    
    return summaries


@router.post("/", response_model=TeacherWithdrawalResponse)
def create_withdrawal(withdrawal: TeacherWithdrawalCreate, db: Session = Depends(get_db)):
    """Record a new withdrawal by a teacher."""
    # Verify teacher exists
    teacher = db.query(Teacher).filter(Teacher.id == withdrawal.teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    db_withdrawal = TeacherWithdrawal(**withdrawal.model_dump())
    db.add(db_withdrawal)
    db.commit()
    db.refresh(db_withdrawal)
    return db_withdrawal


@router.delete("/{withdrawal_id}")
def delete_withdrawal(withdrawal_id: int, db: Session = Depends(get_db)):
    """Delete a withdrawal record."""
    db_withdrawal = db.query(TeacherWithdrawal).filter(
        TeacherWithdrawal.id == withdrawal_id
    ).first()
    if not db_withdrawal:
        raise HTTPException(status_code=404, detail="Withdrawal not found")
    
    db.delete(db_withdrawal)
    db.commit()
    return {"message": "Withdrawal deleted successfully"}
