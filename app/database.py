from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL - SQLite for simplicity
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./payment_tracker.db")

engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize the database tables."""
    from app import models
    Base.metadata.create_all(bind=engine)
    
    # Add default data
    seed_default_data()


def seed_default_data():
    """Seed default teachers and subjects for 11th/12th classes."""
    from app.models import Teacher, Subject, Session as SessionModel
    
    db = SessionLocal()
    try:
        # Check if teachers already exist
        existing_teachers = db.query(Teacher).count()
        if existing_teachers > 0:
            return  # Already seeded
        
        # Default Teachers for 11th/12th
        default_teachers = [
            {"name": "M Bilal", "contact": "0300-0000001", "specialization": "Physics"},
            {"name": "Shah Jehan", "contact": "0300-0000002", "specialization": "Biology"},
            {"name": "Tariq Iqbal", "contact": "0300-0000003", "specialization": "Chemistry"},
            {"name": "Waqas", "contact": "0300-0000004", "specialization": "Mathematics"},
        ]
        
        teacher_objects = {}
        for t in default_teachers:
            teacher = Teacher(**t)
            db.add(teacher)
            db.flush()
            teacher_objects[t["specialization"]] = teacher
        
        # Create default session
        session = SessionModel(
            name="2024-25",
            session_type="Regular",
            is_active=True
        )
        db.add(session)
        db.flush()
        
        # Default Subjects for 11th and 12th classes
        subjects_data = [
            # 11th Class
            {"name": "Physics", "class_name": "11th", "fees": 15000},
            {"name": "Chemistry", "class_name": "11th", "fees": 15000},
            {"name": "Biology", "class_name": "11th", "fees": 15000},
            {"name": "Mathematics", "class_name": "11th", "fees": 15000},
            # 12th Class
            {"name": "Physics", "class_name": "12th", "fees": 15000},
            {"name": "Chemistry", "class_name": "12th", "fees": 15000},
            {"name": "Biology", "class_name": "12th", "fees": 15000},
            {"name": "Mathematics", "class_name": "12th", "fees": 15000},
        ]
        
        # Map subjects to teachers
        subject_teacher_map = {
            "Physics": teacher_objects["Physics"],
            "Chemistry": teacher_objects["Chemistry"],
            "Biology": teacher_objects["Biology"],
            "Mathematics": teacher_objects["Mathematics"],
        }
        
        for s in subjects_data:
            teacher = subject_teacher_map.get(s["name"])
            subject = Subject(
                name=s["name"],
                class_name=s["class_name"],
                fees=s["fees"],
                teacher_id=teacher.id if teacher else None,
                session_id=session.id
            )
            db.add(subject)
        
        db.commit()
        print("✅ Default teachers and subjects seeded successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"⚠️ Seed data error (may already exist): {e}")
    finally:
        db.close()

