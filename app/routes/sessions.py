from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession
from typing import List, Optional
from app.database import get_db
from app.models import Session
from app.schemas import SessionCreate, SessionUpdate, SessionResponse

router = APIRouter(prefix="/api/sessions", tags=["Sessions"])


@router.get("/", response_model=List[SessionResponse])
def get_sessions(
    skip: int = 0,
    limit: int = 100,
    session_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: DBSession = Depends(get_db)
):
    """Get all sessions with optional filtering."""
    query = db.query(Session)
    
    if session_type:
        query = query.filter(Session.session_type == session_type)
    
    if is_active is not None:
        query = query.filter(Session.is_active == is_active)
    
    return query.order_by(Session.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/active", response_model=List[SessionResponse])
def get_active_sessions(db: DBSession = Depends(get_db)):
    """Get only active sessions."""
    return db.query(Session).filter(Session.is_active == True).all()


@router.get("/{session_id}", response_model=SessionResponse)
def get_session(session_id: int, db: DBSession = Depends(get_db)):
    """Get a specific session by ID."""
    session = db.query(Session).filter(Session.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/", response_model=SessionResponse)
def create_session(session: SessionCreate, db: DBSession = Depends(get_db)):
    """Create a new session."""
    db_session = Session(**session.model_dump())
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session


@router.put("/{session_id}", response_model=SessionResponse)
def update_session(session_id: int, session: SessionUpdate, db: DBSession = Depends(get_db)):
    """Update a session's information."""
    db_session = db.query(Session).filter(Session.id == session_id).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    update_data = session.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_session, field, value)
    
    db.commit()
    db.refresh(db_session)
    return db_session


@router.delete("/{session_id}")
def delete_session(session_id: int, db: DBSession = Depends(get_db)):
    """Delete a session."""
    db_session = db.query(Session).filter(Session.id == session_id).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    db.delete(db_session)
    db.commit()
    return {"message": "Session deleted successfully"}
