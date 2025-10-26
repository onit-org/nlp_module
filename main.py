from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import uvicorn
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

from database import get_db, engine, Base
from models import Requirement, Provider, MatchResult
from schemas import (
    RequirementCreate, RequirementResponse, RequirementUpdate,
    ProviderCreate, ProviderResponse, ProviderUpdate,
    MatchResponse, MatchStats, AnalyticsOverview
)
from services.matching_engine import MatchingEngine
from services.analytics import AnalyticsService

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Requirement-to-Service-Provider Matching Platform",
    description="A scalable platform that intelligently matches user requirements with relevant service providers",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
matching_engine = MatchingEngine()
analytics_service = AnalyticsService()

@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint with basic information"""
    return """
    <html>
        <head>
            <title>Matching Platform API</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                .container { max-width: 800px; margin: 0 auto; }
                .endpoint { background: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; }
                .method { color: #007bff; font-weight: bold; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🚀 Requirement-to-Service-Provider Matching Platform</h1>
                <p>Welcome to the matching platform API! This service intelligently matches user requirements with relevant service providers.</p>
                
                <h2>📚 API Documentation</h2>
                <p>Visit <a href="/docs">/docs</a> for interactive API documentation (Swagger UI)</p>
                <p>Visit <a href="/redoc">/redoc</a> for alternative API documentation (ReDoc)</p>
                
                <h2>🔗 Key Endpoints</h2>
                <div class="endpoint">
                    <span class="method">GET</span> /api/health - Health check
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/requirements - List all requirements
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> /api/requirements - Create new requirement
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/providers - List all providers
                </div>
                <div class="endpoint">
                    <span class="method">POST</span> /api/providers - Create new provider
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/matching/{requirement_id} - Get matches for requirement
                </div>
                <div class="endpoint">
                    <span class="method">GET</span> /api/analytics/overview - Get platform analytics
                </div>
                
                <h2>🏗️ Architecture</h2>
                <ul>
                    <li><strong>Backend:</strong> FastAPI with SQLAlchemy ORM</li>
                    <li><strong>Database:</strong> PostgreSQL/SQLite with Alembic migrations</li>
                    <li><strong>Matching Engine:</strong> Rule-based scoring algorithm</li>
                    <li><strong>API:</strong> RESTful endpoints with automatic documentation</li>
                </ul>
                
                <h2>📊 Matching Algorithm</h2>
                <p>The platform uses a weighted scoring system:</p>
                <ul>
                    <li><strong>Skill Match (60%):</strong> Percentage of required skills matched</li>
                    <li><strong>Location Match (20%):</strong> Compatibility between locations</li>
                    <li><strong>Budget Compatibility (20%):</strong> Alignment between budget and rates</li>
                </ul>
            </div>
        </body>
    </html>
    """

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "OK",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "service": "matching-platform-api"
    }

# Requirements endpoints
@app.post("/api/requirements", response_model=RequirementResponse)
async def create_requirement(
    requirement: RequirementCreate,
    db: Session = Depends(get_db)
):
    """Create a new requirement"""
    db_requirement = Requirement(**requirement.dict())
    db.add(db_requirement)
    db.commit()
    db.refresh(db_requirement)
    return db_requirement

@app.get("/api/requirements", response_model=List[RequirementResponse])
async def get_requirements(
    skip: int = 0,
    limit: int = 10,
    status: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all requirements with optional filtering"""
    query = db.query(Requirement)
    
    if status:
        query = query.filter(Requirement.status == status)
    if category:
        query = query.filter(Requirement.category == category)
    
    requirements = query.offset(skip).limit(limit).all()
    return requirements

@app.get("/api/requirements/{requirement_id}", response_model=RequirementResponse)
async def get_requirement(
    requirement_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific requirement by ID"""
    requirement = db.query(Requirement).filter(Requirement.id == requirement_id).first()
    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")
    return requirement

@app.put("/api/requirements/{requirement_id}", response_model=RequirementResponse)
async def update_requirement(
    requirement_id: int,
    requirement_update: RequirementUpdate,
    db: Session = Depends(get_db)
):
    """Update a requirement"""
    requirement = db.query(Requirement).filter(Requirement.id == requirement_id).first()
    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")
    
    for field, value in requirement_update.dict(exclude_unset=True).items():
        setattr(requirement, field, value)
    
    requirement.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(requirement)
    return requirement

@app.delete("/api/requirements/{requirement_id}")
async def delete_requirement(
    requirement_id: int,
    db: Session = Depends(get_db)
):
    """Delete a requirement"""
    requirement = db.query(Requirement).filter(Requirement.id == requirement_id).first()
    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")
    
    db.delete(requirement)
    db.commit()
    return {"message": "Requirement deleted successfully"}

# Provider endpoints
@app.post("/api/providers", response_model=ProviderResponse)
async def create_provider(
    provider: ProviderCreate,
    db: Session = Depends(get_db)
):
    """Create a new provider"""
    db_provider = Provider(**provider.dict())
    db.add(db_provider)
    db.commit()
    db.refresh(db_provider)
    return db_provider

@app.get("/api/providers", response_model=List[ProviderResponse])
async def get_providers(
    skip: int = 0,
    limit: int = 10,
    availability: Optional[str] = None,
    category: Optional[str] = None,
    min_rating: Optional[float] = None,
    max_rate: Optional[float] = None,
    skills: Optional[str] = None,
    location: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all providers with optional filtering"""
    query = db.query(Provider)
    
    if availability:
        query = query.filter(Provider.availability == availability)
    if category:
        query = query.filter(Provider.categories.contains([category]))
    if min_rating:
        query = query.filter(Provider.rating >= min_rating)
    if max_rate:
        query = query.filter(Provider.hourly_rate <= max_rate)
    if location:
        query = query.filter(Provider.location == location)
    if skills:
        skill_list = [skill.strip() for skill in skills.split(',')]
        query = query.filter(Provider.skills.overlap(skill_list))
    
    providers = query.offset(skip).limit(limit).all()
    return providers

@app.get("/api/providers/{provider_id}", response_model=ProviderResponse)
async def get_provider(
    provider_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific provider by ID"""
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider

@app.put("/api/providers/{provider_id}", response_model=ProviderResponse)
async def update_provider(
    provider_id: int,
    provider_update: ProviderUpdate,
    db: Session = Depends(get_db)
):
    """Update a provider"""
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    for field, value in provider_update.dict(exclude_unset=True).items():
        setattr(provider, field, value)
    
    provider.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(provider)
    return provider

@app.delete("/api/providers/{provider_id}")
async def delete_provider(
    provider_id: int,
    db: Session = Depends(get_db)
):
    """Delete a provider"""
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    db.delete(provider)
    db.commit()
    return {"message": "Provider deleted successfully"}

@app.post("/api/providers/{provider_id}/rate")
async def rate_provider(
    provider_id: int,
    rating: float,
    review: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Rate a provider"""
    if not 1 <= rating <= 5:
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
    
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    
    # Update rating
    new_total_ratings = provider.total_ratings + 1
    new_rating = ((provider.rating * provider.total_ratings) + rating) / new_total_ratings
    
    provider.rating = new_rating
    provider.total_ratings = new_total_ratings
    provider.updated_at = datetime.utcnow()
    
    db.commit()
    return {
        "message": "Rating submitted successfully",
        "new_rating": round(new_rating, 2),
        "total_ratings": new_total_ratings
    }

# Matching endpoints
@app.get("/api/matching/{requirement_id}", response_model=MatchResponse)
async def get_matches(
    requirement_id: int,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get matches for a specific requirement"""
    requirement = db.query(Requirement).filter(Requirement.id == requirement_id).first()
    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")
    
    matches = await matching_engine.find_matches(requirement, db, limit)
    
    return MatchResponse(
        requirement=requirement,
        matches=matches,
        total_matches=len(matches),
        generated_at=datetime.utcnow()
    )

@app.get("/api/matching/{requirement_id}/stats", response_model=MatchStats)
async def get_matching_stats(
    requirement_id: int,
    db: Session = Depends(get_db)
):
    """Get matching statistics for a requirement"""
    requirement = db.query(Requirement).filter(Requirement.id == requirement_id).first()
    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")
    
    stats = await matching_engine.get_matching_stats(requirement, db)
    return stats

@app.get("/api/analytics/overview", response_model=AnalyticsOverview)
async def get_analytics_overview(db: Session = Depends(get_db)):
    """Get platform analytics overview"""
    analytics = await analytics_service.get_overview(db)
    return analytics

@app.get("/api/matching/engine/weights")
async def get_matching_weights():
    """Get current matching algorithm weights"""
    return {
        "weights": matching_engine.weights,
        "description": {
            "skill_match": "Weight for skill compatibility (0-1)",
            "location_match": "Weight for location compatibility (0-1)",
            "budget_compatibility": "Weight for budget compatibility (0-1)"
        }
    }

@app.put("/api/matching/engine/weights")
async def update_matching_weights(
    skill_match: Optional[float] = None,
    location_match: Optional[float] = None,
    budget_compatibility: Optional[float] = None
):
    """Update matching algorithm weights"""
    if skill_match is not None and not 0 <= skill_match <= 1:
        raise HTTPException(status_code=400, detail="skill_match must be between 0 and 1")
    if location_match is not None and not 0 <= location_match <= 1:
        raise HTTPException(status_code=400, detail="location_match must be between 0 and 1")
    if budget_compatibility is not None and not 0 <= budget_compatibility <= 1:
        raise HTTPException(status_code=400, detail="budget_compatibility must be between 0 and 1")
    
    matching_engine.update_weights({
        "skill_match": skill_match,
        "location_match": location_match,
        "budget_compatibility": budget_compatibility
    })
    
    return {
        "message": "Weights updated successfully",
        "weights": matching_engine.weights
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
