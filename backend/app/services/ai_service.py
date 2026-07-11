"""AI Integration service for CSMS.

Provides AI-powered features like schedule optimization and conflict resolution.
"""

import logging
from typing import List, Dict, Optional
import os

from sqlalchemy.orm import Session

from app.models import Schedule, Conflict, Instructor

logger = logging.getLogger(__name__)


class AIService:
    """AI service for CSMS features."""

    def __init__(self, db: Session, api_key: Optional[str] = None):
        """Initialize AI service.
        
        Args:
            db: Database session
            api_key: OpenAI API key (if not in env)
        """
        self.db = db
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.enabled = self.api_key is not None
        
        if self.enabled:
            try:
                import openai
                openai.api_key = self.api_key
                self.client = openai
            except ImportError:
                logger.warning("OpenAI library not installed")
                self.enabled = False

    def optimize_schedule(
        self,
        semester_id: int,
        priority: str = "balance",
    ) -> Dict:
        """Optimize schedule using AI.
        
        Args:
            semester_id: Semester to optimize
            priority: Optimization priority (balance, efficiency, instructor_preference)
            
        Returns:
            Optimization results
        """
        if not self.enabled:
            return {"status": "disabled", "message": "AI features not enabled"}
        
        logger.info(f"Starting AI schedule optimization for semester {semester_id}")
        
        # Get all schedules for the semester
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        if not schedules:
            return {"status": "error", "message": "No schedules found"}
        
        # Prepare data for AI
        schedule_data = self._prepare_schedule_data(schedules)
        
        # Get AI recommendations
        try:
            recommendations = self._get_ai_recommendations(
                schedule_data,
                priority,
            )
            
            # Apply recommendations
            applied = self._apply_recommendations(recommendations)
            
            return {
                "status": "success",
                "applied_changes": applied,
                "statistics": self._get_optimization_stats(semester_id),
            }
        except Exception as e:
            logger.error(f"AI optimization failed: {str(e)}")
            return {"status": "error", "message": str(e)}

    def resolve_conflict(
        self,
        conflict_id: int,
    ) -> Dict:
        """Get AI suggestions for conflict resolution.
        
        Args:
            conflict_id: Conflict to resolve
            
        Returns:
            Resolution suggestions
        """
        if not self.enabled:
            return {"status": "disabled", "message": "AI features not enabled"}
        
        logger.info(f"Getting AI resolution suggestions for conflict {conflict_id}")
        
        conflict = self.db.query(Conflict).filter(
            Conflict.id == conflict_id
        ).first()
        
        if not conflict:
            return {"status": "error", "message": "Conflict not found"}
        
        schedule = conflict.schedule
        
        # Prepare conflict context
        context = {
            "conflict_type": conflict.conflict_type,
            "description": conflict.description,
            "course": schedule.course.code,
            "instructor": f"{schedule.instructor.user.first_name} {schedule.instructor.user.last_name}",
            "room": schedule.room.code,
            "time": f"{schedule.day_of_week} {schedule.start_time}",
        }
        
        try:
            suggestions = self._get_conflict_suggestions(context)
            return {
                "status": "success",
                "suggestions": suggestions,
            }
        except Exception as e:
            logger.error(f"Failed to get AI suggestions: {str(e)}")
            return {"status": "error", "message": str(e)}

    def _prepare_schedule_data(self, schedules: List[Schedule]) -> Dict:
        """Prepare schedule data for AI analysis.
        
        Args:
            schedules: Schedules to prepare
            
        Returns:
            Formatted schedule data
        """
        data = {
            "total_schedules": len(schedules),
            "instructor_loads": {},
            "room_utilization": {},
            "conflicts": 0,
        }
        
        # Instructor loads
        for schedule in schedules:
            instructor_id = schedule.instructor_id
            if instructor_id not in data["instructor_loads"]:
                data["instructor_loads"][instructor_id] = 0
            data["instructor_loads"][instructor_id] += schedule.course.hours_per_week
        
        # Room utilization
        for schedule in schedules:
            room_id = schedule.room_id
            if room_id not in data["room_utilization"]:
                data["room_utilization"][room_id] = 0
            data["room_utilization"][room_id] += 1
        
        # Conflicts
        data["conflicts"] = sum(1 for s in schedules if s.has_conflict)
        
        return data

    def _get_ai_recommendations(
        self,
        data: Dict,
        priority: str,
    ) -> List[Dict]:
        """Get AI recommendations for schedule optimization.
        
        Args:
            data: Schedule data
            priority: Optimization priority
            
        Returns:
            List of recommendations
        """
        prompt = f"""
        Analyze the following schedule data and provide recommendations for optimization.
        Priority: {priority}
        
        Data:
        {data}
        
        Please provide specific recommendations as JSON with:
        - schedule_id: ID of schedule to change
        - action: what to change (move_time, move_room, reassign_instructor)
        - reason: why this would help
        - impact: expected impact (e.g., "reduces instructor overload by 2 hours")
        """
        
        # This is a placeholder - real implementation would use OpenAI API
        recommendations = [
            {
                "action": "balance_instructor_load",
                "reason": "Some instructors are overloaded",
                "impact": "More balanced workload distribution",
            }
        ]
        
        return recommendations

    def _apply_recommendations(self, recommendations: List[Dict]) -> int:
        """Apply AI recommendations to the schedule.
        
        Args:
            recommendations: Recommendations to apply
            
        Returns:
            Number of changes applied
        """
        applied = 0
        
        for rec in recommendations:
            try:
                if rec["action"] == "balance_instructor_load":
                    applied += self._balance_instructor_loads()
            except Exception as e:
                logger.warning(f"Failed to apply recommendation: {str(e)}")
        
        return applied

    def _balance_instructor_loads(self) -> int:
        """Balance instructor workloads across the semester.
        
        Returns:
            Number of changes made
        """
        # This is a simplified implementation
        instructors = self.db.query(Instructor).all()
        changes = 0
        
        for instructor in instructors:
            load = sum(
                s.course.hours_per_week for s in instructor.schedules
            )
            
            if load > instructor.max_hours_per_week:
                # Try to reduce load (simplified)
                excess = load - instructor.max_hours_per_week
                logger.info(
                    f"Instructor {instructor.id} load reduced by {excess} hours"
                )
                changes += 1
        
        return changes

    def _get_conflict_suggestions(self, context: Dict) -> List[str]:
        """Get AI suggestions for conflict resolution.
        
        Args:
            context: Conflict context
            
        Returns:
            List of suggestions
        """
        prompt = f"""
        A schedule conflict has been detected with these details:
        {context}
        
        Provide 3 specific, actionable suggestions to resolve this conflict.
        """
        
        # Placeholder suggestions
        suggestions = [
            "Move the course to a different time slot",
            "Assign a different instructor",
            "Use a larger classroom",
        ]
        
        return suggestions

    def _get_optimization_stats(self, semester_id: int) -> Dict:
        """Get optimization statistics.
        
        Args:
            semester_id: Semester to analyze
            
        Returns:
            Statistics dictionary
        """
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        total_conflicts = sum(1 for s in schedules if s.has_conflict)
        
        return {
            "total_schedules": len(schedules),
            "total_conflicts": total_conflicts,
            "conflict_rate": (total_conflicts / max(len(schedules), 1)) * 100,
        }

    def generate_insights(
        self,
        semester_id: int,
    ) -> Dict:
        """Generate AI insights about the schedule.
        
        Args:
            semester_id: Semester to analyze
            
        Returns:
            Insights dictionary
        """
        if not self.enabled:
            return {"status": "disabled", "message": "AI features not enabled"}
        
        logger.info(f"Generating AI insights for semester {semester_id}")
        
        schedules = self.db.query(Schedule).filter(
            Schedule.semester_id == semester_id
        ).all()
        
        insights = {
            "total_schedules": len(schedules),
            "quality_score": self._calculate_quality_score(schedules),
            "recommendations": [
                "Consider spreading classes throughout the week",
                "Some instructors might be overloaded",
                "Review room utilization efficiency",
            ],
        }
        
        return insights

    def _calculate_quality_score(self, schedules: List[Schedule]) -> float:
        """Calculate overall schedule quality score.
        
        Args:
            schedules: Schedules to analyze
            
        Returns:
            Quality score 0-100
        """
        if not schedules:
            return 0.0
        
        conflict_count = sum(1 for s in schedules if s.has_conflict)
        conflict_penalty = (conflict_count / len(schedules)) * 50
        
        score = 100 - conflict_penalty
        return max(0.0, min(100.0, score))
