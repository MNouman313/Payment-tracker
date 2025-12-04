from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.models import Payment, Student, Subject, Teacher
from app.schemas import PaymentCreate, PaymentResponse, PaymentWithDetails
from app.services.receipt_generator import generate_receipt_pdf

router = APIRouter(prefix="/api/payments", tags=["Payments"])


def generate_receipt_number() -> str:
    """Generate a unique receipt number."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"RCP-{timestamp}"


@router.get("/", response_model=List[PaymentWithDetails])
def get_payments(
    skip: int = 0,
    limit: int = 100,
    student_id: Optional[int] = None,
    teacher_id: Optional[int] = None,
    subject_id: Optional[int] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all payments with optional filtering."""
    query = db.query(Payment).join(Student).join(Subject).join(Teacher)
    
    if student_id:
        query = query.filter(Payment.student_id == student_id)
    
    if teacher_id:
        query = query.filter(Payment.teacher_id == teacher_id)
    
    if subject_id:
        query = query.filter(Payment.subject_id == subject_id)
    
    if date_from:
        query = query.filter(Payment.payment_date >= datetime.fromisoformat(date_from))
    
    if date_to:
        query = query.filter(Payment.payment_date <= datetime.fromisoformat(date_to))
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Student.name.ilike(search_term),
                Payment.receipt_no.ilike(search_term)
            )
        )
    
    payments = query.order_by(Payment.payment_date.desc()).offset(skip).limit(limit).all()
    
    result = []
    for payment in payments:
        result.append(PaymentWithDetails(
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
            teacher_photo=payment.teacher.photo_path
        ))
    
    return result


@router.get("/{payment_id}", response_model=PaymentWithDetails)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """Get a specific payment by ID."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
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
        teacher_photo=payment.teacher.photo_path
    )


@router.get("/receipt/{receipt_no}")
def get_payment_by_receipt(receipt_no: str, db: Session = Depends(get_db)):
    """Get a payment by receipt number."""
    payment = db.query(Payment).filter(Payment.receipt_no == receipt_no).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Receipt not found")
    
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
        teacher_photo=payment.teacher.photo_path
    )


@router.post("/", response_model=PaymentWithDetails)
def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    """Create a new payment and generate receipt."""
    # Verify student exists
    student = db.query(Student).filter(Student.id == payment.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Verify subject exists and get teacher
    subject = db.query(Subject).filter(Subject.id == payment.subject_id).first()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")
    
    # Generate unique receipt number
    receipt_no = generate_receipt_number()
    
    # Use class timing from subject if not provided
    class_timing = payment.class_timing or subject.class_timing
    
    db_payment = Payment(
        receipt_no=receipt_no,
        student_id=payment.student_id,
        subject_id=payment.subject_id,
        teacher_id=subject.teacher_id,
        amount=payment.amount,
        payment_method=payment.payment_method,
        class_timing=class_timing,
        received_by=payment.received_by,
        remarks=payment.remarks
    )
    
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    
    return PaymentWithDetails(
        id=db_payment.id,
        receipt_no=db_payment.receipt_no,
        amount=db_payment.amount,
        payment_method=db_payment.payment_method,
        class_timing=db_payment.class_timing,
        received_by=db_payment.received_by,
        payment_date=db_payment.payment_date,
        student_name=student.name,
        student_contact=student.contact,
        subject_name=subject.name,
        class_name=subject.class_name,
        teacher_name=subject.teacher.name,
        teacher_photo=subject.teacher.photo_path
    )


@router.get("/{payment_id}/pdf")
def get_payment_pdf(payment_id: int, db: Session = Depends(get_db)):
    """Generate and return PDF receipt for a payment."""
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    payment_data = PaymentWithDetails(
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
        teacher_photo=payment.teacher.photo_path
    )
    
    pdf_bytes = generate_receipt_pdf(payment_data)
    
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=receipt_{payment.receipt_no}.pdf"
        }
    )


@router.delete("/{payment_id}")
def delete_payment(payment_id: int, db: Session = Depends(get_db)):
    """Delete a payment (admin only)."""
    db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    db.delete(db_payment)
    db.commit()
    return {"message": "Payment deleted successfully"}
