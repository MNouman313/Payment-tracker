from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import Optional
from app.database import get_db
from app.models import Student, Teacher, Payment, Subject, Session as SessionModel, TeacherWithdrawal
from app.schemas import (
    DashboardStats, PaymentWithDetails, 
    SubjectStats, TeacherPaymentSummary, SessionStats,
    EnhancedDashboardStats
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


def get_payment_details(payment) -> PaymentWithDetails:
    """Helper function to convert payment to PaymentWithDetails."""
    session_name = None
    if payment.session:
        session_name = payment.session.name
    
    return PaymentWithDetails(
        id=payment.id,
        receipt_no=payment.receipt_no,
        amount=payment.amount,
        payment_method=payment.payment_method,
        class_timing=payment.class_timing,
        received_by=payment.received_by,
        payment_date=payment.payment_date,
        student_name=payment.student.name,
        student_contact=payment.student.contact,
        subject_name=payment.subject.name,
        class_name=payment.subject.class_name,
        teacher_name=payment.teacher.name,
        teacher_photo=payment.teacher.photo_path,
        session_name=session_name
    )


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    session_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get dashboard statistics with optional session filter."""
    today = datetime.utcnow().date()
    month_start = today.replace(day=1)
    
    # Base queries with session filter
    student_query = db.query(Student)
    payment_query = db.query(Payment)
    
    if session_id:
        student_query = student_query.filter(Student.session_id == session_id)
        payment_query = payment_query.filter(Payment.session_id == session_id)
    
    # Count students and teachers
    total_students = student_query.count()
    total_teachers = db.query(Teacher).count()
    
    # Today's payments
    today_payments = payment_query.filter(
        func.date(Payment.payment_date) == today
    ).all()
    total_payments_today = len(today_payments)
    total_amount_today = sum(p.amount for p in today_payments)
    
    # This month's total
    month_payments = payment_query.filter(
        Payment.payment_date >= month_start
    ).all()
    total_amount_month = sum(p.amount for p in month_payments)
    
    # Calculate pending amount
    subjects = db.query(Subject)
    if session_id:
        subjects = subjects.filter(Subject.session_id == session_id)
    subjects = subjects.all()
    
    total_expected = 0
    for subject in subjects:
        students_in_class = student_query.filter(
            Student.class_name == subject.class_name
        ).count()
        total_expected += subject.fees * students_in_class
    
    if session_id:
        total_collected = db.query(func.sum(Payment.amount)).filter(
            Payment.session_id == session_id
        ).scalar() or 0
    else:
        total_collected = db.query(func.sum(Payment.amount)).scalar() or 0
    
    pending_amount = max(0, total_expected - total_collected)
    
    # Recent payments
    recent = payment_query.order_by(
        Payment.payment_date.desc()
    ).limit(10).all()
    
    recent_payments = [get_payment_details(p) for p in recent]
    
    return DashboardStats(
        total_students=total_students,
        total_teachers=total_teachers,
        total_payments_today=total_payments_today,
        total_amount_today=total_amount_today,
        total_amount_month=total_amount_month,
        pending_amount=pending_amount,
        recent_payments=recent_payments
    )


@router.get("/enhanced-stats", response_model=EnhancedDashboardStats)
def get_enhanced_stats(db: Session = Depends(get_db)):
    """Get comprehensive statistics: overall, per-subject, per-teacher, per-session."""
    # Overall stats
    overall = get_dashboard_stats(db=db)
    
    # Per-subject stats
    per_subject = []
    subjects = db.query(Subject).all()
    for subject in subjects:
        total = db.query(func.sum(Payment.amount)).filter(
            Payment.subject_id == subject.id
        ).scalar() or 0
        
        student_count = db.query(Payment.student_id).filter(
            Payment.subject_id == subject.id
        ).distinct().count()
        
        per_subject.append(SubjectStats(
            subject_id=subject.id,
            subject_name=subject.name,
            class_name=subject.class_name,
            teacher_name=subject.teacher.name if subject.teacher else "N/A",
            total_collected=total,
            student_count=student_count
        ))
    
    # Per-teacher stats (with withdrawals)
    per_teacher = []
    teachers = db.query(Teacher).all()
    for teacher in teachers:
        collected = db.query(func.sum(Payment.amount)).filter(
            Payment.teacher_id == teacher.id
        ).scalar() or 0
        
        withdrawn = db.query(func.sum(TeacherWithdrawal.amount)).filter(
            TeacherWithdrawal.teacher_id == teacher.id
        ).scalar() or 0
        
        students = db.query(Payment.student_id).filter(
            Payment.teacher_id == teacher.id
        ).distinct().count()
        
        per_teacher.append(TeacherPaymentSummary(
            teacher_id=teacher.id,
            teacher_name=teacher.name,
            teacher_photo=teacher.photo_path,
            total_collected=collected,
            total_withdrawn=withdrawn,
            net_balance=collected - withdrawn,
            total_students=students
        ))
    
    # Per-session stats
    per_session = []
    sessions = db.query(SessionModel).all()
    for session in sessions:
        student_count = db.query(Student).filter(
            Student.session_id == session.id
        ).count()
        
        collected = db.query(func.sum(Payment.amount)).filter(
            Payment.session_id == session.id
        ).scalar() or 0
        
        # Calculate expected for this session
        session_subjects = db.query(Subject).filter(
            Subject.session_id == session.id
        ).all()
        expected = 0
        for subj in session_subjects:
            students_in_class = db.query(Student).filter(
                Student.session_id == session.id,
                Student.class_name == subj.class_name
            ).count()
            expected += subj.fees * students_in_class
        
        per_session.append(SessionStats(
            session_id=session.id,
            session_name=session.name,
            session_type=session.session_type,
            total_students=student_count,
            total_collected=collected,
            total_pending=max(0, expected - collected)
        ))
    
    return EnhancedDashboardStats(
        overall=overall,
        per_subject=per_subject,
        per_teacher=per_teacher,
        per_session=per_session
    )


@router.get("/teacher-collections")
def get_teacher_collections(db: Session = Depends(get_db)):
    """Get payment collections grouped by teacher (including withdrawals)."""
    teachers = db.query(Teacher).all()
    collections = []
    
    for teacher in teachers:
        collected = db.query(func.sum(Payment.amount)).filter(
            Payment.teacher_id == teacher.id
        ).scalar() or 0
        
        withdrawn = db.query(func.sum(TeacherWithdrawal.amount)).filter(
            TeacherWithdrawal.teacher_id == teacher.id
        ).scalar() or 0
        
        payment_count = db.query(Payment).filter(
            Payment.teacher_id == teacher.id
        ).count()
        
        collections.append({
            "teacher_id": teacher.id,
            "teacher_name": teacher.name,
            "teacher_photo": teacher.photo_path,
            "total_collected": collected,
            "total_withdrawn": withdrawn,
            "net_balance": collected - withdrawn,
            "payment_count": payment_count
        })
    
    return sorted(collections, key=lambda x: x["total_collected"], reverse=True)


@router.get("/class-summary")
def get_class_summary(
    session_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get summary of students and payments by class."""
    classes = ["9th", "10th", "11th", "12th", "MDCAT"]
    summary = []
    
    for class_name in classes:
        student_query = db.query(Student).filter(Student.class_name == class_name)
        if session_id:
            student_query = student_query.filter(Student.session_id == session_id)
        student_count = student_query.count()
        
        if student_count == 0:
            continue
        
        # Get subjects for this class
        subject_query = db.query(Subject).filter(Subject.class_name == class_name)
        if session_id:
            subject_query = subject_query.filter(Subject.session_id == session_id)
        subjects = subject_query.all()
        
        expected = sum(s.fees for s in subjects) * student_count if subjects else 0
        
        # Get actual payments for this class
        payment_query = db.query(func.sum(Payment.amount)).join(Subject).filter(
            Subject.class_name == class_name
        )
        if session_id:
            payment_query = payment_query.filter(Payment.session_id == session_id)
        collected = payment_query.scalar() or 0
        
        summary.append({
            "class_name": class_name,
            "student_count": student_count,
            "subject_count": len(subjects),
            "expected_amount": expected,
            "collected_amount": collected,
            "pending_amount": max(0, expected - collected)
        })
    
    return summary


@router.get("/session-summary")
def get_session_summary(db: Session = Depends(get_db)):
    """Get summary by session."""
    sessions = db.query(SessionModel).all()
    summary = []
    
    for session in sessions:
        student_count = db.query(Student).filter(
            Student.session_id == session.id
        ).count()
        
        collected = db.query(func.sum(Payment.amount)).filter(
            Payment.session_id == session.id
        ).scalar() or 0
        
        summary.append({
            "session_id": session.id,
            "session_name": session.name,
            "session_type": session.session_type,
            "is_active": session.is_active,
            "student_count": student_count,
            "total_collected": collected
        })
    
    return summary


# ============ Student & Teacher Portal Lookup ============

@router.get("/student-lookup")
def student_lookup(
    name: str,
    contact: str,
    db: Session = Depends(get_db)
):
    """Student portal - lookup records by name and contact."""
    student = db.query(Student).filter(
        Student.name.ilike(f"%{name}%"),
        Student.contact == contact
    ).first()
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Get all payments for this student
    payments = db.query(Payment).filter(
        Payment.student_id == student.id
    ).order_by(Payment.payment_date.desc()).all()
    
    return {
        "student": {
            "id": student.id,
            "name": student.name,
            "contact": student.contact,
            "class": student.class_name,
            "guardian": student.guardian_name
        },
        "payments": [get_payment_details(p) for p in payments],
        "total_paid": sum(p.amount for p in payments)
    }


@router.get("/teacher-lookup")
def teacher_lookup(
    name: str,
    contact: str,
    db: Session = Depends(get_db)
):
    """Teacher portal - lookup records by name and contact."""
    teacher = db.query(Teacher).filter(
        Teacher.name.ilike(f"%{name}%"),
        Teacher.contact == contact
    ).first()
    
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Get subjects taught
    subjects = db.query(Subject).filter(
        Subject.teacher_id == teacher.id
    ).all()
    
    # Get payments collected
    collected = db.query(func.sum(Payment.amount)).filter(
        Payment.teacher_id == teacher.id
    ).scalar() or 0
    
    # Get withdrawals
    withdrawn = db.query(func.sum(TeacherWithdrawal.amount)).filter(
        TeacherWithdrawal.teacher_id == teacher.id
    ).scalar() or 0
    
    # Student count
    students = db.query(Payment.student_id).filter(
        Payment.teacher_id == teacher.id
    ).distinct().count()
    
    # Recent payments
    recent_payments = db.query(Payment).filter(
        Payment.teacher_id == teacher.id
    ).order_by(Payment.payment_date.desc()).limit(20).all()
    
    # Recent withdrawals
    recent_withdrawals = db.query(TeacherWithdrawal).filter(
        TeacherWithdrawal.teacher_id == teacher.id
    ).order_by(TeacherWithdrawal.withdrawal_date.desc()).all()
    
    return {
        "teacher": {
            "id": teacher.id,
            "name": teacher.name,
            "contact": teacher.contact,
            "photo": teacher.photo_path,
            "specialization": teacher.specialization
        },
        "subjects": [{"id": s.id, "name": s.name, "class": s.class_name} for s in subjects],
        "summary": {
            "total_collected": collected,
            "total_withdrawn": withdrawn,
            "net_balance": collected - withdrawn,
            "total_students": students
        },
        "recent_payments": [get_payment_details(p) for p in recent_payments],
        "withdrawals": [
            {
                "id": w.id,
                "amount": w.amount,
                "reason": w.reason,
                "date": w.withdrawal_date
            } for w in recent_withdrawals
        ]
    }
