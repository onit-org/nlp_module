from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Database URL - supports both PostgreSQL and SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./matching_platform.db")

# For PostgreSQL, use: postgresql://username:password@localhost/dbname
# For SQLite, use: sqlite:///./matching_platform.db

if DATABASE_URL.startswith("postgresql"):
    engine = create_engine(DATABASE_URL)
    # Use PostgreSQL ARRAY type
    ARRAY_TYPE = JSON
else:
    # SQLite - use JSON for array fields
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    ARRAY_TYPE = JSON

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db() -> Session:
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database Models
class Requirement(Base):
    __tablename__ = "requirements"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False, index=True)
    skills_needed = Column(JSON, nullable=False)
    budget = Column(Float, nullable=False)
    location = Column(String(20), nullable=False, index=True)
    deadline = Column(DateTime, nullable=False)
    description = Column(Text)
    priority = Column(String(20), default="Medium")
    experience_level = Column(String(20), default="Mid")
    created_by = Column(String(100), nullable=False)
    status = Column(String(20), default="Open", index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Provider(Base):
    __tablename__ = "providers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    skills = Column(JSON, nullable=False)
    experience_years = Column(Integer, nullable=False)
    location = Column(String(20), nullable=False, index=True)
    hourly_rate = Column(Float, nullable=False)
    bio = Column(Text)
    rating = Column(Float, default=0.0)
    total_ratings = Column(Integer, default=0)
    availability = Column(String(20), default="Available", index=True)
    categories = Column(JSON)
    portfolio_url = Column(String(200))
    linkedin_url = Column(String(200))
    github_url = Column(String(200))
    languages = Column(JSON)
    timezone = Column(String(50), default="UTC")
    response_time = Column(Integer, default=24)  # in hours
    success_rate = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MatchResult(Base):
    __tablename__ = "match_results"
    
    id = Column(Integer, primary_key=True, index=True)
    requirement_id = Column(Integer, ForeignKey("requirements.id"), nullable=False)
    provider_id = Column(Integer, ForeignKey("providers.id"), nullable=False)
    score = Column(Float, nullable=False)
    skill_match = Column(Float, nullable=False)
    location_match = Column(Float, nullable=False)
    budget_compatibility = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

# datetime is already imported at the top
