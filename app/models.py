from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Session(Base):
    """Session model for tracking academic sessions."""
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # e.g., "2024-25", "MDCAT-2024"
    session_type = Column(String(50), nullable=False)  # Regular, MDCAT
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    students = relationship("Student", back_populates="session")
    subjects = relationship("Subject", back_populates="session")
    payments = relationship("Payment", back_populates="session")


class Student(Base):
    """Student model for tracking enrolled students."""
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    contact = Column(String(20), nullable=False)
    guardian_name = Column(String(100))
    guardian_contact = Column(String(20))
    class_name = Column(String(20), nullable=False)  # 9th, 10th, 11th, 12th, MDCAT
    session_id = Column(Integer, ForeignKey("sessions.id"))
    address = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    session = relationship("Session", back_populates="students")
    payments = relationship("Payment", back_populates="student")


class Teacher(Base):
    """Teacher model for managing teachers and their photos."""
    __tablename__ = "teachers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    contact = Column(String(20), nullable=False)
    email = Column(String(100))
    photo_path = Column(String(255))  # Path to teacher's photo
    specialization = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    subjects = relationship("Subject", back_populates="teacher")
    payments = relationship("Payment", back_populates="teacher")
    withdrawals = relationship("TeacherWithdrawal", back_populates="teacher")


class TeacherWithdrawal(Base):
    """Track money withdrawals/collections by teachers."""
    __tablename__ = "teacher_withdrawals"
    
    id = Column(Integer, primary_key=True, index=True)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    amount = Column(Integer, nullable=False)
    reason = Column(Text)
    withdrawal_date = Column(DateTime, default=datetime.utcnow)
    recorded_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    teacher = relationship("Teacher", back_populates="withdrawals")


class Subject(Base):
    """Subject model linking teachers to subjects and classes."""
    __tablename__ = "subjects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # Physics, Chemistry, Biology, Mathematics
    class_name = Column(String(20), nullable=False)  # 9th, 10th, 11th, 12th, MDCAT
    teacher_id = Column(Integer, ForeignKey("teachers.id"))
    session_id = Column(Integer, ForeignKey("sessions.id"))
    fees = Column(Integer, nullable=False)  # 10000 for 9th/10th, 15000 for 11th/12th
    class_timing = Column(String(50))  # e.g., "Mon-Wed 4:00 PM - 5:30 PM"
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    teacher = relationship("Teacher", back_populates="subjects")
    session = relationship("Session", back_populates="subjects")
    payments = relationship("Payment", back_populates="subject")
    
    @staticmethod
    def get_default_fees(class_name: str) -> int:
        """Get default fees based on class."""
        if class_name in ["11th", "12th", "MDCAT"]:
            return 15000
        return 10000  # 9th, 10th


class Payment(Base):
    """Payment model for tracking student payments."""
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    receipt_no = Column(String(20), unique=True, nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("teachers.id"), nullable=False)
    session_id = Column(Integer, ForeignKey("sessions.id"))
    amount = Column(Integer, nullable=False)
    payment_method = Column(String(50), nullable=False)  # Cash, Bank Transfer, JazzCash, etc.
    class_timing = Column(String(50))
    received_by = Column(String(100), nullable=False)
    remarks = Column(Text)
    payment_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("Student", back_populates="payments")
    subject = relationship("Subject", back_populates="payments")
    teacher = relationship("Teacher", back_populates="payments")
    session = relationship("Session", back_populates="payments")


class Employee(Base):
    """Employee model for staff members."""
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    contact = Column(String(20))
    role = Column(String(100), nullable=False)  # Admin, Receptionist, etc.
    base_salary = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    extra_payments = relationship("ExtraPayment", back_populates="employee")


class ExtraPayment(Base):
    """Extra payment model for tracking additional payments to employees."""
    __tablename__ = "extra_payments"
    
    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    amount = Column(Integer, nullable=False)
    reason = Column(Text, nullable=False)
    payment_date = Column(DateTime, default=datetime.utcnow)
    paid_by = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    employee = relationship("Employee", back_populates="extra_payments")
