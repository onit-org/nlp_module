import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, Requirement, Provider
from services.matching_engine import MatchingEngine
from schemas import Category, Location, Priority, ExperienceLevel, Availability

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def matching_engine():
    return MatchingEngine()

@pytest.fixture
def sample_requirement(db):
    requirement = Requirement(
        category=Category.WEB_DEVELOPMENT,
        skills_needed=["React", "Node.js", "MongoDB"],
        budget=5000.0,
        location=Location.REMOTE,
        deadline=datetime.utcnow() + timedelta(days=30),
        description="Test requirement",
        priority=Priority.HIGH,
        experience_level=ExperienceLevel.SENIOR,
        created_by="test_user",
        status="Open"
    )
    db.add(requirement)
    db.commit()
    db.refresh(requirement)
    return requirement

@pytest.fixture
def sample_providers(db):
    providers = [
        Provider(
            name="Alice Johnson",
            email="alice@test.com",
            skills=["React", "Node.js", "MongoDB", "Express"],
            experience_years=5,
            location=Location.REMOTE,
            hourly_rate=75.0,
            bio="Test bio",
            rating=4.8,
            total_ratings=24,
            availability=Availability.AVAILABLE,
            categories=[Category.WEB_DEVELOPMENT]
        ),
        Provider(
            name="Bob Smith",
            email="bob@test.com",
            skills=["Python", "Django", "PostgreSQL"],
            experience_years=3,
            location=Location.ON_SITE,
            hourly_rate=60.0,
            bio="Test bio",
            rating=4.5,
            total_ratings=15,
            availability=Availability.AVAILABLE,
            categories=[Category.WEB_DEVELOPMENT]
        ),
        Provider(
            name="Charlie Brown",
            email="charlie@test.com",
            skills=["Vue.js", "PHP", "MySQL"],
            experience_years=4,
            location=Location.REMOTE,
            hourly_rate=50.0,
            bio="Test bio",
            rating=4.2,
            total_ratings=12,
            availability=Availability.BUSY,
            categories=[Category.WEB_DEVELOPMENT]
        )
    ]
    
    for provider in providers:
        db.add(provider)
    db.commit()
    
    for provider in providers:
        db.refresh(provider)
    
    return providers

class TestMatchingEngine:
    def test_skill_match_calculation(self, matching_engine):
        """Test skill match calculation"""
        required_skills = ["React", "Node.js", "MongoDB"]
        provider_skills = ["React", "Node.js", "MongoDB", "Express"]
        
        score = matching_engine._calculate_skill_match(required_skills, provider_skills)
        assert score == 1.0  # Perfect match + bonus for extra skill
        
        # Test partial match
        provider_skills_partial = ["React", "Node.js", "Vue.js"]
        score_partial = matching_engine._calculate_skill_match(required_skills, provider_skills_partial)
        assert 0.6 <= score_partial <= 0.7  # 2/3 match
        
        # Test no match
        provider_skills_no_match = ["Python", "Django", "PostgreSQL"]
        score_no_match = matching_engine._calculate_skill_match(required_skills, provider_skills_no_match)
        assert score_no_match == 0.0

    def test_location_match_calculation(self, matching_engine):
        """Test location match calculation"""
        # Perfect match
        assert matching_engine._calculate_location_match("Remote", "Remote") == 1.0
        
        # Remote provider can work with any location
        assert matching_engine._calculate_location_match("On-site", "Remote") == 0.8
        assert matching_engine._calculate_location_match("Hybrid", "Remote") == 0.8
        
        # Hybrid provider with on-site requirement
        assert matching_engine._calculate_location_match("On-site", "Hybrid") == 0.6
        
        # No match
        assert matching_engine._calculate_location_match("On-site", "On-site") == 1.0
        assert matching_engine._calculate_location_match("Remote", "On-site") == 0.0

    def test_budget_compatibility_calculation(self, matching_engine):
        """Test budget compatibility calculation"""
        budget = 5000.0
        hourly_rate = 75.0
        deadline = datetime.utcnow() + timedelta(days=30)
        
        score = matching_engine._calculate_budget_compatibility(budget, hourly_rate, deadline)
        assert 0.0 <= score <= 1.0
        
        # Test with very high budget
        high_budget = 50000.0
        high_score = matching_engine._calculate_budget_compatibility(high_budget, hourly_rate, deadline)
        assert high_score == 1.0
        
        # Test with very low budget
        low_budget = 100.0
        low_score = matching_engine._calculate_budget_compatibility(low_budget, hourly_rate, deadline)
        assert low_score == 0.2

    def test_find_matches(self, matching_engine, db, sample_requirement, sample_providers):
        """Test finding matches for a requirement"""
        matches = matching_engine.find_matches(sample_requirement, db, limit=10)
        
        # Should find matches (Alice and Bob, but not Charlie who is busy)
        assert len(matches) == 2
        
        # Alice should have the highest score (perfect skill match + remote location)
        assert matches[0].provider.name == "Alice Johnson"
        assert matches[0].score > matches[1].score
        
        # All matches should have positive scores
        for match in matches:
            assert match.score > 0
            assert 0 <= match.breakdown.skill_match <= 1
            assert 0 <= match.breakdown.location_match <= 1
            assert 0 <= match.breakdown.budget_compatibility <= 1

    def test_matching_stats(self, matching_engine, db, sample_requirement, sample_providers):
        """Test matching statistics calculation"""
        stats = matching_engine.get_matching_stats(sample_requirement, db)
        
        assert stats.requirement_id == sample_requirement.id
        assert stats.total_matches >= 0
        assert 0 <= stats.average_score <= 1
        assert "excellent" in stats.score_distribution
        assert "good" in stats.score_distribution
        assert "fair" in stats.score_distribution
        assert "poor" in stats.score_distribution

    def test_weight_update(self, matching_engine):
        """Test updating matching weights"""
        original_weights = matching_engine.get_weights()
        
        # Update weights
        matching_engine.update_weights({
            "skill_match": 0.8,
            "location_match": 0.1,
            "budget_compatibility": 0.1
        })
        
        new_weights = matching_engine.get_weights()
        assert new_weights["skill_match"] == 0.8
        assert new_weights["location_match"] == 0.1
        assert new_weights["budget_compatibility"] == 0.1
        
        # Restore original weights
        matching_engine.update_weights(original_weights)

if __name__ == "__main__":
    pytest.main([__file__])
