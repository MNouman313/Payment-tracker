from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.database import get_db
from app.models import Employee, ExtraPayment
from app.schemas import (
    EmployeeCreate, EmployeeUpdate, EmployeeResponse,
    ExtraPaymentCreate, ExtraPaymentResponse, EmployeePaymentSummary
)

router = APIRouter(prefix="/api/employees", tags=["Employees"])


@router.get("/", response_model=List[EmployeeResponse])
def get_employees(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all employees with optional search."""
    query = db.query(Employee)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(Employee.name.ilike(search_term))
    
    return query.offset(skip).limit(limit).all()


@router.get("/payment-summary", response_model=List[EmployeePaymentSummary])
def get_employee_payment_summary(db: Session = Depends(get_db)):
    """Get payment summary for all employees including extra payments."""
    employees = db.query(Employee).all()
    summaries = []
    
    for employee in employees:
        total_extra = db.query(func.sum(ExtraPayment.amount)).filter(
            ExtraPayment.employee_id == employee.id
        ).scalar() or 0
        
        summaries.append(EmployeePaymentSummary(
            employee_id=employee.id,
            employee_name=employee.name,
            role=employee.role,
            base_salary=employee.base_salary,
            total_extra_payments=total_extra,
            total_paid=employee.base_salary + total_extra
        ))
    
    return summaries


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    """Get a specific employee by ID."""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.post("/", response_model=EmployeeResponse)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    """Create a new employee."""
    db_employee = Employee(**employee.model_dump())
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: int, employee: EmployeeUpdate, db: Session = Depends(get_db)):
    """Update an employee's information."""
    db_employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    update_data = employee.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_employee, field, value)
    
    db.commit()
    db.refresh(db_employee)
    return db_employee


@router.delete("/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    """Delete an employee."""
    db_employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not db_employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    db.delete(db_employee)
    db.commit()
    return {"message": "Employee deleted successfully"}


# ============ Extra Payment Endpoints ============

@router.get("/{employee_id}/extra-payments", response_model=List[ExtraPaymentResponse])
def get_employee_extra_payments(employee_id: int, db: Session = Depends(get_db)):
    """Get all extra payments for an employee."""
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    return db.query(ExtraPayment).filter(
        ExtraPayment.employee_id == employee_id
    ).order_by(ExtraPayment.payment_date.desc()).all()


@router.post("/extra-payments", response_model=ExtraPaymentResponse)
def create_extra_payment(payment: ExtraPaymentCreate, db: Session = Depends(get_db)):
    """Record an extra payment for an employee."""
    # Verify employee exists
    employee = db.query(Employee).filter(Employee.id == payment.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    db_payment = ExtraPayment(**payment.model_dump())
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment


@router.delete("/extra-payments/{payment_id}")
def delete_extra_payment(payment_id: int, db: Session = Depends(get_db)):
    """Delete an extra payment record."""
    db_payment = db.query(ExtraPayment).filter(ExtraPayment.id == payment_id).first()
    if not db_payment:
        raise HTTPException(status_code=404, detail="Extra payment not found")
    
    db.delete(db_payment)
    db.commit()
    return {"message": "Extra payment deleted successfully"}
