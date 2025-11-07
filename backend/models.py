"""
Pydantic models and SQLAlchemy database setup for DocVibe.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float
from sqlalchemy.orm import declarative_base, sessionmaker

# Database setup
DATABASE_URL = "sqlite:///./docvibe.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# SQLAlchemy Models
class AnalysisResult(Base):
    """Store document analysis results"""
    __tablename__ = "analysis_results"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    file_type = Column(String)  # docx, xlsx, pdf
    created_at = Column(DateTime, default=datetime.utcnow)
    analysis_data = Column(Text)  # JSON string
    error_message = Column(String, nullable=True)
    status = Column(String, default="pending")  # pending, completed, failed


# Pydantic models (for API requests/responses)
class ColumnSumAnalysis(BaseModel):
    """Analysis of a single column's sum"""
    calculated_sum: float
    stated_sum: Optional[float]
    is_correct: Optional[bool]


class TableAnalysis(BaseModel):
    """Analysis result for a single table"""
    table_index: int | str
    has_errors: bool
    column_sums: dict[str, ColumnSumAnalysis]
    errors: list[str]


class DocumentAnalysis(BaseModel):
    """Analysis result for a document"""
    id: int
    filename: str
    file_type: str
    created_at: datetime
    status: str
    tables: list[TableAnalysis]
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    """Response from file upload"""
    id: int
    filename: str
    status: str
    created_at: datetime


def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
