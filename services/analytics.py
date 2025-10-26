from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Dict, Any
from datetime import datetime, timedelta

from models import Requirement, Provider, MatchResult
from schemas import AnalyticsOverview

class AnalyticsService:
    def __init__(self):
        pass

    async def get_overview(self, db: Session) -> AnalyticsOverview:
        """
        Get platform analytics overview
        """
        # Basic counts
        total_requirements = db.query(Requirement).count()
        total_providers = db.query(Provider).count()
        available_providers = db.query(Provider).filter(
            Provider.availability == "Available"
        ).count()
        
        # Get recent requirements (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_requirements = db.query(Requirement).filter(
            Requirement.created_at >= thirty_days_ago
        ).all()
        
        # Calculate average matching stats for recent requirements
        total_matches = 0
        total_scores = 0
        requirements_with_matches = 0
        
        for req in recent_requirements:
            # Get match results for this requirement
            match_results = db.query(MatchResult).filter(
                MatchResult.requirement_id == req.id
            ).all()
            
            if match_results:
                total_matches += len(match_results)
                total_scores += sum(match.score for match in match_results)
                requirements_with_matches += 1
        
        average_matches_per_requirement = (
            total_matches / requirements_with_matches 
            if requirements_with_matches > 0 else 0
        )
        
        average_match_score = (
            total_scores / total_matches 
            if total_matches > 0 else 0
        )
        
        return AnalyticsOverview(
            total_requirements=total_requirements,
            total_providers=total_providers,
            available_providers=available_providers,
            average_matches_per_requirement=round(average_matches_per_requirement, 2),
            average_match_score=round(average_match_score, 3),
            requirements_with_matches=requirements_with_matches,
            generated_at=datetime.utcnow()
        )

    async def get_category_distribution(self, db: Session) -> Dict[str, int]:
        """
        Get distribution of requirements by category
        """
        results = db.query(
            Requirement.category,
            func.count(Requirement.id).label('count')
        ).group_by(Requirement.category).all()
        
        return {result.category: result.count for result in results}

    async def get_provider_skill_distribution(self, db: Session) -> Dict[str, int]:
        """
        Get distribution of skills across providers
        """
        # This is a simplified version - in a real implementation,
        # you might want to use a more sophisticated approach
        providers = db.query(Provider).all()
        skill_counts = {}
        
        for provider in providers:
            for skill in provider.skills:
                skill_counts[skill] = skill_counts.get(skill, 0) + 1
        
        return skill_counts

    async def get_match_trends(self, db: Session, days: int = 30) -> Dict[str, Any]:
        """
        Get matching trends over time
        """
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get daily match counts
        daily_matches = db.query(
            func.date(MatchResult.created_at).label('date'),
            func.count(MatchResult.id).label('count')
        ).filter(
            MatchResult.created_at >= start_date,
            MatchResult.created_at <= end_date
        ).group_by(
            func.date(MatchResult.created_at)
        ).all()
        
        # Get daily requirement counts
        daily_requirements = db.query(
            func.date(Requirement.created_at).label('date'),
            func.count(Requirement.id).label('count')
        ).filter(
            Requirement.created_at >= start_date,
            Requirement.created_at <= end_date
        ).group_by(
            func.date(Requirement.created_at)
        ).all()
        
        return {
            "daily_matches": {str(result.date): result.count for result in daily_matches},
            "daily_requirements": {str(result.date): result.count for result in daily_requirements}
        }

    async def get_top_providers(self, db: Session, limit: int = 10) -> list:
        """
        Get top providers by rating and match success
        """
        providers = db.query(Provider).filter(
            Provider.availability == "Available"
        ).order_by(
            Provider.rating.desc(),
            Provider.success_rate.desc()
        ).limit(limit).all()
        
        return providers

    async def get_requirement_success_rate(self, db: Session) -> float:
        """
        Calculate overall requirement success rate
        """
        total_requirements = db.query(Requirement).count()
        requirements_with_matches = db.query(Requirement).join(
            MatchResult, Requirement.id == MatchResult.requirement_id
        ).distinct().count()
        
        return (
            requirements_with_matches / total_requirements 
            if total_requirements > 0 else 0
        )
