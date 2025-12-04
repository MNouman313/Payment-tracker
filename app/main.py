from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os

from app.database import init_db
from app.routes import students, teachers, subjects, payments, employees, dashboard
from app.routes import sessions, withdrawals


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_db()
    # Create upload directories
    os.makedirs("app/static/uploads/teachers", exist_ok=True)
    yield


app = FastAPI(
    title="Quaid Academy Payment Tracker",
    description="Quaid Academy, Peshawar - Payment Tracking System",
    version="2.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Templates
templates = Jinja2Templates(directory="app/templates")

# Include API routers
app.include_router(students.router)
app.include_router(teachers.router)
app.include_router(subjects.router)
app.include_router(payments.router)
app.include_router(employees.router)
app.include_router(dashboard.router)
app.include_router(sessions.router)
app.include_router(withdrawals.router)


# ============ Template Routes ============

@app.get("/")
async def home(request: Request):
    """Dashboard page."""
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/students")
async def students_page(request: Request):
    """Students management page."""
    return templates.TemplateResponse("students.html", {"request": request})


@app.get("/teachers")
async def teachers_page(request: Request):
    """Teachers management page."""
    return templates.TemplateResponse("teachers.html", {"request": request})


@app.get("/subjects")
async def subjects_page(request: Request):
    """Subjects management page."""
    return templates.TemplateResponse("subjects.html", {"request": request})


@app.get("/payments")
async def payments_page(request: Request):
    """Payments management page."""
    return templates.TemplateResponse("payments.html", {"request": request})


@app.get("/receipts/{receipt_no}")
async def receipt_page(request: Request, receipt_no: str):
    """Receipt view page."""
    return templates.TemplateResponse("receipt.html", {
        "request": request,
        "receipt_no": receipt_no
    })


@app.get("/employees")
async def employees_page(request: Request):
    """Employees management page."""
    return templates.TemplateResponse("employees.html", {"request": request})


@app.get("/reports")
async def reports_page(request: Request):
    """Reports page."""
    return templates.TemplateResponse("reports.html", {"request": request})


@app.get("/sessions")
async def sessions_page(request: Request):
    """Sessions management page."""
    return templates.TemplateResponse("sessions.html", {"request": request})


@app.get("/my-records")
async def student_portal(request: Request):
    """Student portal - view own records."""
    return templates.TemplateResponse("student_portal.html", {"request": request})


@app.get("/teacher-portal")
async def teacher_portal(request: Request):
    """Teacher portal - view own records."""
    return templates.TemplateResponse("teacher_portal.html", {"request": request})


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
