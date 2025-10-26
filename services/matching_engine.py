from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta
import math

from models import Requirement, Provider, MatchResult
from schemas import MatchItem, ScoreBreakdown, MatchStats

class MatchingEngine:
    def __init__(self):
        # Weight configuration for scoring
        self.weights = {
            "skill_match": 0.6,
            "location_match": 0.2,
            "budget_compatibility": 0.2
        }

    async def find_matches(self, requirement: Requirement, db: Session, limit: int = 10) -> List[MatchItem]:
        """
        Find and rank providers for a given requirement
        """
        # Get all available providers in the same category
        providers = db.query(Provider).filter(
            Provider.availability == "Available"
        ).all()
        
        # Filter by category if provider has categories
        providers = [p for p in providers if not p.categories or requirement.category in p.categories]

        matches = []
        for provider in providers:
            score_data = self._calculate_match_score(requirement, provider)
            
            if score_data["total"] > 0:  # Only include matches with positive scores
                match_item = MatchItem(
                    provider=provider,
                    score=round(score_data["total"], 3),
                    breakdown=ScoreBreakdown(**score_data["breakdown"])
                )
                matches.append(match_item)
                
                # Store match result in database
                match_result = MatchResult(
                    requirement_id=requirement.id,
                    provider_id=provider.id,
                    score=score_data["total"],
                    skill_match=score_data["breakdown"]["skill_match"],
                    location_match=score_data["breakdown"]["location_match"],
                    budget_compatibility=score_data["breakdown"]["budget_compatibility"]
                )
                db.add(match_result)

        # Sort by score (highest first) and limit results
        matches.sort(key=lambda x: x.score, reverse=True)
        matches = matches[:limit]
        
        db.commit()
        return matches

    def _calculate_match_score(self, requirement: Requirement, provider: Provider) -> Dict[str, Any]:
        """
        Calculate match score between a requirement and provider
        """
        skill_score = self._calculate_skill_match(requirement.skills_needed, provider.skills)
        location_score = self._calculate_location_match(requirement.location, provider.location)
        budget_score = self._calculate_budget_compatibility(
            requirement.budget, 
            provider.hourly_rate, 
            requirement.deadline
        )

        total = (
            skill_score * self.weights["skill_match"] +
            location_score * self.weights["location_match"] +
            budget_score * self.weights["budget_compatibility"]
        )

        return {
            "total": round(total, 3),
            "breakdown": {
                "skill_match": round(skill_score, 3),
                "location_match": round(location_score, 3),
                "budget_compatibility": round(budget_score, 3)
            }
        }

    def _calculate_skill_match(self, required_skills: List[str], provider_skills: List[str]) -> float:
        """
        Calculate skill match score based on skill overlap
        """
        if not required_skills or not provider_skills:
            return 0.0

        # Convert to lowercase for case-insensitive matching
        required = [skill.lower().strip() for skill in required_skills]
        provided = [skill.lower().strip() for skill in provider_skills]

        # Calculate intersection
        intersection = [skill for skill in required if skill in provided]
        
        # Calculate skill match percentage
        skill_match_percentage = len(intersection) / len(required)
        
        # Bonus for additional relevant skills (up to 20% bonus)
        additional_skills = [skill for skill in provided if skill not in required]
        bonus = min(len(additional_skills) * 0.05, 0.2)
        
        return min(skill_match_percentage + bonus, 1.0)

    def _calculate_location_match(self, required_location: str, provider_location: str) -> float:
        """
        Calculate location match score
        """
        if required_location == provider_location:
            return 1.0
        
        # Remote providers can work with any location type
        if provider_location == "Remote":
            return 0.8
        
        # Hybrid providers can work with on-site or hybrid
        if provider_location == "Hybrid" and required_location == "On-site":
            return 0.6
        
        return 0.0

    def _calculate_budget_compatibility(self, budget: float, hourly_rate: float, deadline: datetime) -> float:
        """
        Calculate budget compatibility score
        """
        if not budget or not hourly_rate:
            return 0.0

        # Estimate project hours based on deadline (rough estimation)
        now = datetime.utcnow()
        days_until_deadline = max(1, (deadline - now).days)
        estimated_hours = min(days_until_deadline * 8, 200)  # Max 200 hours

        estimated_cost = hourly_rate * estimated_hours
        budget_ratio = budget / estimated_cost if estimated_cost > 0 else 0

        if budget_ratio >= 1:
            return 1.0  # Budget covers the cost
        elif budget_ratio >= 0.8:
            return 0.8  # Budget covers 80%+
        elif budget_ratio >= 0.6:
            return 0.6  # Budget covers 60%+
        elif budget_ratio >= 0.4:
            return 0.4  # Budget covers 40%+
        else:
            return 0.2  # Very tight budget

    async def get_matching_stats(self, requirement: Requirement, db: Session) -> MatchStats:
        """
        Get matching statistics for analytics
        """
        matches = await self.find_matches(requirement, db, 50)
        
        total_matches = len(matches)
        average_score = sum(match.score for match in matches) / total_matches if total_matches > 0 else 0
        
        score_distribution = {
            "excellent": len([m for m in matches if m.score >= 0.8]),
            "good": len([m for m in matches if 0.6 <= m.score < 0.8]),
            "fair": len([m for m in matches if 0.4 <= m.score < 0.6]),
            "poor": len([m for m in matches if m.score < 0.4])
        }

        return MatchStats(
            requirement_id=requirement.id,
            total_matches=total_matches,
            average_score=round(average_score, 3),
            score_distribution=score_distribution,
            generated_at=datetime.utcnow()
        )

    def update_weights(self, new_weights: Dict[str, float]) -> None:
        """
        Update weights for scoring algorithm
        """
        for key, value in new_weights.items():
            if value is not None and key in self.weights:
                self.weights[key] = value

    def get_weights(self) -> Dict[str, float]:
        """
        Get current weights
        """
        return self.weights.copy()
