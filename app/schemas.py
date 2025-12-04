from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


# ============ Session Schemas ============
class SessionBase(BaseModel):
    name: str
    session_type: str  # Regular, MDCAT
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_active: bool = True


class SessionCreate(SessionBase):
    pass


class SessionUpdate(BaseModel):
    name: Optional[str] = None
    session_type: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_active: Optional[bool] = None


class SessionResponse(SessionBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Student Schemas ============
class StudentBase(BaseModel):
    name: str
    contact: str
    guardian_name: Optional[str] = None
    guardian_contact: Optional[str] = None
    class_name: str
    session_id: Optional[int] = None
    address: Optional[str] = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    name: Optional[str] = None
    contact: Optional[str] = None
    guardian_name: Optional[str] = None
    guardian_contact: Optional[str] = None
    class_name: Optional[str] = None
    session_id: Optional[int] = None
    address: Optional[str] = None


class StudentResponse(StudentBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============ Teacher Schemas ============
class TeacherBase(BaseModel):
    name: str
    contact: str
    email: Optional[str] = None
    specialization: Optional[str] = None


class TeacherCreate(TeacherBase):
    pass


class TeacherUpdate(BaseModel):
    name: Optional[str] = None
    contact: Optional[str] = None
    email: Optional[str] = None
    specialization: Optional[str] = None


class TeacherResponse(TeacherBase):
    id: int
    photo_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TeacherPaymentSummary(BaseModel):
    teacher_id: int
    teacher_name: str
    teacher_photo: Optional[str] = None
    total_collected: int
    total_withdrawn: int
    net_balance: int
    total_students: int


# ============ Teacher Withdrawal Schemas ============
class TeacherWithdrawalBase(BaseModel):
    teacher_id: int
    amount: int
    reason: Optional[str] = None
    recorded_by: Optional[str] = None


class TeacherWithdrawalCreate(TeacherWithdrawalBase):
    pass


class TeacherWithdrawalResponse(TeacherWithdrawalBase):
    id: int
    withdrawal_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Subject Schemas ============
class SubjectBase(BaseModel):
    name: str
    class_name: str
    teacher_id: int
    session_id: Optional[int] = None
    fees: Optional[int] = None
    class_timing: Optional[str] = None


class SubjectCreate(SubjectBase):
    pass


class SubjectUpdate(BaseModel):
    name: Optional[str] = None
    class_name: Optional[str] = None
    teacher_id: Optional[int] = None
    session_id: Optional[int] = None
    fees: Optional[int] = None
    class_timing: Optional[str] = None


class SubjectResponse(SubjectBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============ Payment Schemas ============
class PaymentBase(BaseModel):
    student_id: int
    subject_id: int
    amount: int
    payment_method: str
    class_timing: Optional[str] = None
    received_by: str
    remarks: Optional[str] = None


class PaymentCreate(PaymentBase):
    session_id: Optional[int] = None


class PaymentResponse(PaymentBase):
    id: int
    receipt_no: str
    teacher_id: int
    session_id: Optional[int] = None
    payment_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


class PaymentWithDetails(BaseModel):
    id: int
    receipt_no: str
    amount: int
    payment_method: str
    class_timing: Optional[str]
    received_by: str
    payment_date: datetime
    student_name: str
    student_contact: str
    subject_name: str
    class_name: str
    teacher_name: str
    teacher_photo: Optional[str]
    session_name: Optional[str] = None


# ============ Employee Schemas ============
class EmployeeBase(BaseModel):
    name: str
    contact: Optional[str] = None
    role: str
    base_salary: Optional[int] = 0


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    contact: Optional[str] = None
    role: Optional[str] = None
    base_salary: Optional[int] = None


class EmployeeResponse(EmployeeBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============ Extra Payment Schemas ============
class ExtraPaymentBase(BaseModel):
    employee_id: int
    amount: int
    reason: str
    paid_by: Optional[str] = None


class ExtraPaymentCreate(ExtraPaymentBase):
    pass


class ExtraPaymentResponse(ExtraPaymentBase):
    id: int
    payment_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


class EmployeePaymentSummary(BaseModel):
    employee_id: int
    employee_name: str
    role: str
    base_salary: int
    total_extra_payments: int
    total_paid: int


# ============ Dashboard Schemas ============
class SubjectStats(BaseModel):
    subject_id: int
    subject_name: str
    class_name: str
    teacher_name: str
    total_collected: int
    student_count: int


class SessionStats(BaseModel):
    session_id: int
    session_name: str
    session_type: str
    total_students: int
    total_collected: int
    total_pending: int


class DashboardStats(BaseModel):
    total_students: int
    total_teachers: int
    total_payments_today: int
    total_amount_today: int
    total_amount_month: int
    pending_amount: int
    recent_payments: List[PaymentWithDetails]


class EnhancedDashboardStats(BaseModel):
    overall: DashboardStats
    per_subject: List[SubjectStats]
    per_teacher: List[TeacherPaymentSummary]
    per_session: List[SessionStats]
