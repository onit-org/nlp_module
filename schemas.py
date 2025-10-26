from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

# Enums for validation
class Category(str, Enum):
    WEB_DEVELOPMENT = "Web Development"
    MOBILE_DEVELOPMENT = "Mobile Development"
    DATA_SCIENCE = "Data Science"
    DESIGN = "Design"
    MARKETING = "Marketing"
    WRITING = "Writing"
    CONSULTING = "Consulting"
    OTHER = "Other"

class Location(str, Enum):
    REMOTE = "Remote"
    ON_SITE = "On-site"
    HYBRID = "Hybrid"

class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    URGENT = "Urgent"

class ExperienceLevel(str, Enum):
    ENTRY = "Entry"
    MID = "Mid"
    SENIOR = "Senior"
    EXPERT = "Expert"

class Availability(str, Enum):
    AVAILABLE = "Available"
    BUSY = "Busy"
    UNAVAILABLE = "Unavailable"

class Status(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"

# Base schemas
class RequirementBase(BaseModel):
    category: Category
    skills_needed: List[str] = Field(..., min_items=1, description="List of required skills")
    budget: float = Field(..., gt=0, description="Project budget")
    location: Location
    deadline: datetime
    description: Optional[str] = Field(None, max_length=1000)
    priority: Priority = Priority.MEDIUM
    experience_level: ExperienceLevel = ExperienceLevel.MID
    created_by: str = Field(..., min_length=1)

    @validator('skills_needed')
    def validate_skills(cls, v):
        if not v or len(v) == 0:
            raise ValueError('At least one skill is required')
        return [skill.strip() for skill in v if skill.strip()]

class RequirementCreate(RequirementBase):
    pass

class RequirementUpdate(BaseModel):
    category: Optional[Category] = None
    skills_needed: Optional[List[str]] = None
    budget: Optional[float] = Field(None, gt=0)
    location: Optional[Location] = None
    deadline: Optional[datetime] = None
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[Priority] = None
    experience_level: Optional[ExperienceLevel] = None
    status: Optional[Status] = None

    @validator('skills_needed')
    def validate_skills(cls, v):
        if v is not None:
            if len(v) == 0:
                raise ValueError('At least one skill is required')
            return [skill.strip() for skill in v if skill.strip()]
        return v

class RequirementResponse(RequirementBase):
    id: int
    status: Status
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ProviderBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')
    skills: List[str] = Field(..., min_items=1, description="List of provider skills")
    experience_years: int = Field(..., ge=0, le=50)
    location: Location
    hourly_rate: float = Field(..., ge=0)
    bio: Optional[str] = Field(None, max_length=1000)
    categories: Optional[List[Category]] = None
    portfolio_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    languages: Optional[List[str]] = None
    timezone: str = "UTC"
    response_time: int = Field(24, ge=1, le=168)  # 1 hour to 1 week

    @validator('skills')
    def validate_skills(cls, v):
        if not v or len(v) == 0:
            raise ValueError('At least one skill is required')
        return [skill.strip() for skill in v if skill.strip()]

    @validator('email')
    def validate_email(cls, v):
        return v.lower()

class ProviderCreate(ProviderBase):
    pass

class ProviderUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$')
    skills: Optional[List[str]] = None
    experience_years: Optional[int] = Field(None, ge=0, le=50)
    location: Optional[Location] = None
    hourly_rate: Optional[float] = Field(None, ge=0)
    bio: Optional[str] = Field(None, max_length=1000)
    categories: Optional[List[Category]] = None
    portfolio_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    languages: Optional[List[str]] = None
    timezone: Optional[str] = None
    response_time: Optional[int] = Field(None, ge=1, le=168)
    availability: Optional[Availability] = None

    @validator('skills')
    def validate_skills(cls, v):
        if v is not None:
            if len(v) == 0:
                raise ValueError('At least one skill is required')
            return [skill.strip() for skill in v if skill.strip()]
        return v

    @validator('email')
    def validate_email(cls, v):
        if v is not None:
            return v.lower()
        return v

class ProviderResponse(ProviderBase):
    id: int
    rating: float
    total_ratings: int
    availability: Availability
    success_rate: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Matching schemas
class ScoreBreakdown(BaseModel):
    skill_match: float = Field(..., ge=0, le=1)
    location_match: float = Field(..., ge=0, le=1)
    budget_compatibility: float = Field(..., ge=0, le=1)

class MatchItem(BaseModel):
    provider: ProviderResponse
    score: float = Field(..., ge=0, le=1)
    breakdown: ScoreBreakdown

class MatchResponse(BaseModel):
    requirement: RequirementResponse
    matches: List[MatchItem]
    total_matches: int
    generated_at: datetime

class MatchStats(BaseModel):
    requirement_id: int
    total_matches: int
    average_score: float
    score_distribution: Dict[str, int]
    generated_at: datetime

class AnalyticsOverview(BaseModel):
    total_requirements: int
    total_providers: int
    available_providers: int
    average_matches_per_requirement: float
    average_match_score: float
    requirements_with_matches: int
    generated_at: datetime

# Rating schema
class RatingRequest(BaseModel):
    rating: float = Field(..., ge=1, le=5)
    review: Optional[str] = Field(None, max_length=500)

# Weight configuration schema
class WeightConfig(BaseModel):
    skill_match: Optional[float] = Field(None, ge=0, le=1)
    location_match: Optional[float] = Field(None, ge=0, le=1)
    budget_compatibility: Optional[float] = Field(None, ge=0, le=1)

    @validator('skill_match', 'location_match', 'budget_compatibility')
    def validate_weights(cls, v):
        if v is not None and not 0 <= v <= 1:
            raise ValueError('Weight must be between 0 and 1')
        return v
